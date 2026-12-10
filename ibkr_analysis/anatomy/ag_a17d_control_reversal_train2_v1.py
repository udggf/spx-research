#!/usr/bin/env python3
"""Cycle A17d (`ag_a17d_control_reversal_train2_v1.py`): the no-model benchmark beside the forward books. The plain reversal rule,
exactly as the control in the K1 plan: every 15 minutes 09:45-15:30, fade the last 15 minutes' move when its size is at or above
the 90th percentile of the previous 60 trading days (none before 20); enter at the next minute's close, exit 15 minutes later;
one position at a time. A control only: it can never pass. Bars: moomoo where it has them, then the Yahoo store, from 2 Nov 2026."""
import glob, json, os, sys, time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B

MM = os.path.expanduser("~/mm"); FWD = os.path.join(HERE, "a17_fwd"); COUNT_FROM = 20261202
PRE = os.path.join(FWD, "a17ctl_forward_")

fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if os.path.basename(f)[:7] == "2026-11"] + [os.path.join(FWD, "yahoo_SPY_1m.parquet")]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close"]).assign(_y=("yahoo_" in os.path.basename(f))) for f in fs], ignore_index=True)
ts = pd.to_datetime(raw["time_key"].astype(str)); raw["date"] = ts.dt.strftime("%Y-%m-%d"); raw["m"] = ts.dt.hour * 60 + ts.dt.minute
raw = raw[raw["_y"] | (raw["date"] <= "2026-11-25")]  # moomoo history frozen at 25 Nov 2026 (audit of 2 Dec 2026)
b = raw[(raw["date"] >= "2026-11-02") & (raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"])
o = {(d, int(m)): v for d, m, v in zip(b["date"], b["m"], b["open"])}; c = {(d, int(m)): v for d, m, v in zip(b["date"], b["m"], b["close"])}
rows = []
for d in sorted(b["date"].unique()):
    for m in range(585, 931, 15):
        if all(k in c for k in ((d, m), (d, m + 1), (d, m + 16))) and (d, m - 14) in o:
            rows.append((int(d.replace("-", "")), d, m, -(c[(d, m)] / o[(d, m - 14)] - 1.0), (c[(d, m + 16)] / c[(d, m + 1)] - 1.0) * 68000.0))
R = pd.DataFrame(rows, columns=["date_int", "date", "m", "score", "fwd_c"])
dt = R["date_int"].to_numpy(); sc = R["score"].to_numpy(); thr = B.rolling_thr(dt, np.abs(sc), 0.90)
tr, cur, busy = [], None, -1
for i in range(len(R)):
    if dt[i] != cur: cur, busy = dt[i], -1
    if abs(sc[i]) >= thr[i] and sc[i] != 0 and R["m"].iat[i] > busy:
        tr.append(dict(date_int=int(dt[i]), date=R["date"].iat[i], tm=int(R["m"].iat[i]), side=int(np.sign(sc[i])), mv_c=round(float(np.sign(sc[i]) * R["fwd_c"].iat[i]), 2), counted=int(dt[i] >= COUNT_FROM)))
        busy = R["m"].iat[i] + 16
T = pd.DataFrame(tr, columns=["date_int", "date", "tm", "side", "mv_c", "counted"])
stamp = time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()); rows = []
for d in np.unique(dt):
    m = dt == d; t_d = T[T["date_int"] == d]
    rows.append(dict(date_int=int(d), decisions=int(m.sum()), threshold_bp=(round(1e4 * float(thr[m][0]), 2) if np.isfinite(thr[m][0]) else None), trades=int(len(t_d)), pnl_c=round(float(t_d["mv_c"].sum()), 2), counted=int(d >= COUNT_FROM), recorded_utc=stamp))
days = pd.DataFrame(rows)
old = pd.read_csv(PRE + "days.csv") if os.path.exists(PRE + "days.csv") else days.iloc[:0]
new_days = days[~days["date_int"].isin(set(old["date_int"]))]
chk = old.merge(days, on="date_int", suffixes=("_ledger", "_now")); bad = chk[(chk["trades_ledger"] != chk["trades_now"]) | ((chk["pnl_c_ledger"] - chk["pnl_c_now"]).abs() > 0.05)]
if len(bad):
    with open(PRE + "mismatch.log", "a") as f:
        for _, r in bad.iterrows(): f.write("%s day %d: ledger %d trades %.2fc, recomputed %d trades %.2fc\n" % (stamp, r["date_int"], r["trades_ledger"], r["pnl_c_ledger"], r["trades_now"], r["pnl_c_now"]))
if len(new_days):
    new_days.to_csv(PRE + "days.csv", mode="a", header=not os.path.exists(PRE + "days.csv"), index=False)
    t_new = T[T["date_int"].isin(set(new_days["date_int"]))]
    if len(t_new): t_new.assign(recorded_utc=stamp).to_csv(PRE + "trades.csv", mode="a", header=not os.path.exists(PRE + "trades.csv"), index=False)
led_d = pd.read_csv(PRE + "days.csv"); led_d = led_d[led_d["counted"] == 1]
led_t = pd.read_csv(PRE + "trades.csv") if os.path.exists(PRE + "trades.csv") else T.iloc[:0]
led_t = led_t[led_t["counted"] == 1] if len(led_t) else led_t
v = led_t["mv_c"].to_numpy(float) if len(led_t) else np.array([])
json.dump({"book": "CONTROL: plain 15-minute reversal (no model; can never pass)", "updated_utc": stamp, "counted_from": COUNT_FROM, "counted_days": int(len(led_d)), "trades": int(len(v)),
           "mean_c": (round(float(v.mean()), 2) if len(v) else None), "total_c": round(float(v.sum()), 2) if len(v) else 0.0, "ledger_mismatch_days": int(len(bad))}, open(PRE + "summary.json", "w"), indent=1)
print("[A17d control] %s | new days written %d | counted days %d, trades %d, mean %s cents | mismatch days %d" % (stamp, len(new_days), len(led_d), len(v), (round(float(v.mean()), 2) if len(v) else None), len(bad)), flush=True)
