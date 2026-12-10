#!/usr/bin/env python3
"""N1 design plan section 7: the plain reversal benchmark on the same sessions as gate G, beside the tree.
The rule is the control of A17d / K1, unchanged: every 15 minutes 09:45-15:30, fade the last 15 minutes' move when its size is at or above
the 90th percentile of the previous 60 sessions (none before 20); enter at the next minute's close, exit 15 minutes later; one position at
a time. Its history starts inside each test year, so its trades count from session 21, like the tree's. SPY, allowed rows only. No model."""
import glob, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

MM = os.path.expanduser("~/mm"); OUT = os.path.join(HERE, "n1_out"); COST = 9.0
YEARS = (("2022", 20220110, 20221231), ("2023", 20230101, 20231231), ("2024", 20240101, 20241231), ("2025", 20250101, 20251119))
fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2022-01" <= os.path.basename(f)[:7] <= "2025-11"]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "close"]) for f in fs], ignore_index=True)
ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
raw = raw[H.keep(raw["di"].to_numpy())]; H.refuse(raw["di"].to_numpy(), "N1 benchmark bars")
b = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["di", "m"])
o = {(int(d), int(m)): v for d, m, v in zip(b["di"], b["m"], b["open"])}; c = {(int(d), int(m)): v for d, m, v in zip(b["di"], b["m"], b["close"])}
alldays = np.sort(b["di"].unique())


def stats(v, d):
    if not len(v): return {"trades": 0}
    m = v.mean(); se = float(np.sqrt((pd.Series(v - m).groupby(d).sum() ** 2).sum()) / len(v))
    return {"trades": int(len(v)), "mean_c": round(float(m), 2), "after_cost_c": round(float(m - COST), 2), "t_before_cost": round(float(m / se), 2), "winners_pct": round(100 * float((v > 0).mean()), 1)}


out = {"years": {}}; TR = []; counted_days = []
for nm, lo, hi in YEARS:
    days = alldays[(alldays >= lo) & (alldays <= hi)]; rows = []
    for d in days:
        for m in range(585, 931, 15):
            if all(k in c for k in ((d, m), (d, m + 1), (d, m + 16))) and (d, m - 14) in o:
                rows.append((int(d), m, -(c[(d, m)] / o[(d, m - 14)] - 1.0), (c[(d, m + 16)] / c[(d, m + 1)] - 1.0) * 68000.0))
    R = pd.DataFrame(rows, columns=["date", "m", "score", "fwd_c"]); tr = []
    for i, d in enumerate(days):
        if i < 20: continue
        counted_days.append(int(d))
        prev = R[R["date"].isin(days[max(0, i - 60):i])]["score"].abs().to_numpy(); thr = float(np.quantile(prev, 0.90)); busy = -1
        for _, r in R[R["date"] == d].iterrows():
            if abs(r["score"]) >= thr and r["score"] != 0 and r["m"] > busy:
                tr.append((int(d), int(r["m"]), float(np.sign(r["score"]) * r["fwd_c"]))); busy = r["m"] + 16
    T = pd.DataFrame(tr, columns=["date", "tm", "result_c"]); T["year"] = nm; TR.append(T)
    out["years"][nm] = dict(stats(T["result_c"].to_numpy(), T["date"].to_numpy()), counted_sessions=int(len(days)) - 20)
    print("[benchmark] %s: %s" % (nm, out["years"][nm]), flush=True)
TT = pd.concat(TR, ignore_index=True); out["pooled"] = stats(TT["result_c"].to_numpy(), TT["date"].to_numpy())
print("[benchmark] pooled: %s" % out["pooled"], flush=True)
p = os.path.join(OUT, "n1_gate_trades_v1.csv")
if os.path.exists(p):
    N = pd.read_csv(p); cd = pd.Index(sorted(set(counted_days)))
    dn = (N["result_c"] - COST).groupby(N["date"]).sum().reindex(cd, fill_value=0.0); db = (TT["result_c"] - COST).groupby(TT["date"]).sum().reindex(cd, fill_value=0.0)
    diff = (dn - db).to_numpy(); se = diff.std(ddof=1) / np.sqrt(len(diff))
    out["paired"] = {"counted_sessions": int(len(cd)), "tree_net_c_a_day": round(float(dn.mean()), 2), "benchmark_net_c_a_day": round(float(db.mean()), 2), "diff_c_a_day": round(float(diff.mean()), 2), "t": round(float(diff.mean() / se), 2)}
    print("[benchmark] paired by day, each net of 9 cents a trade: %s" % out["paired"], flush=True)
json.dump(out, open(os.path.join(OUT, "n1_gate_benchmark_v1.json"), "w"), indent=1)
print("BENCH_END", flush=True)
