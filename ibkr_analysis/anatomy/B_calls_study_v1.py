"""Playbook B with multi-day calls (PREREG_2026-11-24_B-calls_v1.md).
Per B trade and arm (ATM / ITM1 = PRIMARY / ITM2):
- buy the call at the ASK stamped 15:59 on the entry day; sell at the BID stamped 15:59 on the exit day;
- commission $0.70 a contract a side.
Beside each: the same premium dollars in SPY shares (B's own net return), and the measured round-trip cost as a % of premium.
python -I B_calls_study_v1.py <plan json> <quote dir> <anatomy dir> <fwd trades csv> <out dir>"""
import json
import os
import sys

import numpy as np
import pandas as pd

PLAN, QD, ANAT, FWD, OUT = sys.argv[1:6]
os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from databento_opra_b_calls_v1 import trades  # noqa: E402

ARMS = {"ATM": 1.00, "ITM1": 0.99, "ITM2": 0.98}
COMM = 0.014
T = trades(ANAT, FWD).merge(pd.concat([
    pd.read_csv(os.path.join(ANAT, "playbook_B_blotter_unit_v1.csv")).query("config.str.startswith('BASE')", engine="python")[["entry_date", "raw_ret"]],
    pd.read_csv(os.path.join(ANAT, "lockbox_BE_out_v1", "lockbox_B_base_trades_v1.csv"))[["entry_date", "raw_ret"]],
    pd.read_csv(os.path.join(ANAT, "massive_BE_out_v1", "B_base_trades_v1.csv"))[["entry_date", "raw_ret"]],
    pd.read_csv(FWD)[["entry_date", "raw_ret"]] if os.path.exists(FWD) else pd.DataFrame(columns=["entry_date", "raw_ret"])]).drop_duplicates("entry_date"),
    on="entry_date", how="left")
plan = {p["entry"]: p for p in json.load(open(PLAN))}


def q1559(fn, day):
    if not os.path.exists(fn):
        return None
    q = pd.read_parquet(fn, columns=["bid_px_00", "ask_px_00", "symbol"])
    if not len(q):
        return None
    ts = q.index.tz_convert("America/New_York")
    q = q[(ts.strftime("%Y-%m-%d") == day) & (ts.hour * 60 + ts.minute == 15 * 60 + 59)]
    return pd.DataFrame({"K": q.symbol.astype(str).str[13:21].astype(int) / 1000.0, "bid": q.bid_px_00.values, "ask": q.ask_px_00.values}).drop_duplicates("K", keep="last").set_index("K")


rows = []
for t in T.itertuples():
    p = plan.get(t.entry_date)
    if p is None:
        continue
    e = q1559(os.path.join(QD, f"{t.entry_date}_w0.parquet"), t.entry_date); x = q1559(os.path.join(QD, f"{t.entry_date}_w1.parquet"), t.exit_date)
    for arm, f in ARMS.items():
        rec = dict(entry_date=t.entry_date, exit_date=t.exit_date, period=t.period, arm=arm, usable=0, share_ret=t.raw_ret)
        if e is not None and x is not None:
            target = float(t.entry_px) * f
            ok = e[(e.ask >= 0.05) & (e.ask >= e.bid) & (e.bid >= 0)]
            if len(ok):
                K = ok.index[np.argmin(np.abs(ok.index - target))]
                if abs(K - target) <= 1.0 and K in x.index and np.isfinite(x.loc[K, "bid"]) and x.loc[K, "bid"] >= 0:
                    ea, eb = float(ok.loc[K, "ask"]), float(ok.loc[K, "bid"]); xb, xa = float(x.loc[K, "bid"]), float(x.loc[K, "ask"])
                    r = (xb - ea - COMM) / ea
                    cost = ((ea - (ea + eb) / 2) + ((xa + xb) / 2 - xb) + COMM) / ea
                    rec.update(usable=1, K=K, entry_ask=ea, exit_bid=xb, r=r, usd=100 * (xb - ea) - 1.40, premium_usd=100 * ea,
                               shares_usd=100 * ea * t.raw_ret, cost_pct_of_premium=cost)
        rows.append(rec)
R = pd.DataFrame(rows); R.to_csv(os.path.join(OUT, "B_calls_trades_v1.csv"), index=False)
U = R[R.usable == 1]


def stats(d):
    if not len(d):
        return dict(n=0)
    ex2 = d.sort_values("usd", ascending=False).iloc[2:]
    los = d[d.r <= 0]
    return dict(n=int(len(d)), win=round(float((d.r > 0).mean()), 3), mean_r=round(float(d.r.mean()), 4), median_r=round(float(d.r.median()), 4),
                usd_per=round(float(d.usd.mean()), 2), usd_total=round(float(d.usd.sum()), 2), worst_r=round(float(d.r.min()), 3),
                usd_total_ex2best=round(float(ex2.usd.sum()), 2), typical_loss_r=round(float(los.r.median()), 3) if len(los) else None,
                mean_premium_usd=round(float(d.premium_usd.mean()), 2), cost_pct=round(float(d.cost_pct_of_premium.median()) * 100, 2),
                shares_usd_total=round(float(d.shares_usd.sum()), 2), shares_mean_ret=round(float(d.share_ret.mean()), 4),
                by_year={y: round(float(g.usd.sum()), 2) for y, g in d.groupby(d.entry_date.str[:4])})


res = {"coverage": R.groupby(["period", "arm"]).usable.agg(["size", "sum"]).reset_index().to_dict("records")}
for per in ["2016-23", "lockbox 2024-25", "massive 2025-26", "catch-up", "forward"]:
    for arm in ARMS:
        s = stats(U[(U.period == per) & (U.arm == arm)])
        if s.get("n"):
            res[f"{per} | {arm}"] = s
json.dump(res, open(os.path.join(OUT, "B_calls_study_v1.json"), "w"), indent=1, default=str)
for k, v in res.items():
    print(k, v if k == "coverage" else {kk: v[kk] for kk in ("n", "win", "mean_r", "median_r", "usd_per", "usd_total", "worst_r", "usd_total_ex2best", "typical_loss_r", "mean_premium_usd", "cost_pct", "shares_usd_total")})
