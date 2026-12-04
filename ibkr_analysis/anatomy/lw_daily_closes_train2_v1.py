#!/usr/bin/env python3
"""PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md, section 0: the ONE script that reads reserved-window 1-minute files.
It writes, per symbol, a daily table for Nov 2018 - 19 Nov 2025: for kept / ordinary days o, h, l, c, v, n (regular hours);
for reserved-window days (holdout_2021: 2021 and its margins) ONLY the close (o, h, l, v set to NaN). Closes are split-adjusted
continuously (ratio of next open, or next close for reserved days, to the previous close outside 0.65 - 1.5 -> integer split
factor); the script stops if any jump remains. SPY / QQQ / DIA free daily files are joined before Nov 2018 only if their closes
match within 0.2% on >= 99% of overlapping days. Output: lw_out/daily_<SYM>.parquet + lw_out/daily_report.json. No outcome."""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
MM = os.path.expanduser("~/mm"); OUT = os.path.join(HERE, "lw_out"); os.makedirs(OUT, exist_ok=True)
SYMS = ["SPY", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "QQQ", "IWM", "DIA", "SMH", "XLF", "XLE", "XLK", "GLD", "TLT"]
FREE = {"SPY": ["~/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv", "~/fwdD/data/SPY_daily_current.csv"],
        "QQQ": ["~/fwdD/data/QQQ_daily.csv", "~/fwdD/data/QQQ_daily_current.csv"], "DIA": ["~/fwdD/data/DIA_daily.csv", "~/fwdD/data/DIA_daily_current.csv"]}
REP = {}
for sym in SYMS:
    fs = sorted(f for f in glob.glob(os.path.join(MM, "in", "moomoo", "1m", sym, "*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2025-11")
    r = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close", "volume"]) for f in fs], ignore_index=True)
    ts = pd.to_datetime(r["time_key"]); r["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); r["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
    r = r[(r["m"] >= 571) & (r["m"] <= 960) & (r["di"] <= 20251119)].drop_duplicates(["di", "m"]).sort_values(["di", "m"])
    r["oc_hi"] = r[["open", "close"]].max(axis=1); r["oc_lo"] = r[["open", "close"]].min(axis=1)
    d = r.groupby("di").agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), v=("volume", "sum"), n=("m", "size"), h_co=("oc_hi", "max"), l_co=("oc_lo", "min")).reset_index()
    res = ~H.keep(d["di"].to_numpy()) & (d["di"] <= 20251119); d["reserved"] = res
    d.loc[res, ["o", "h", "l", "v", "h_co", "l_co"]] = np.nan; del r                                       # reserved days: close only, from here on
    nxt = np.where(d["reserved"].shift(-1).fillna(False), d["c"].shift(-1), d["o"].shift(-1)); ratio = pd.Series(nxt / d["c"].to_numpy(), index=d.index)
    fixes = []
    for i in d.index[((ratio < 0.65) | (ratio > 1.5)).fillna(False)]:
        q = float(ratio[i]); f = (1.0 / round(1.0 / q)) if q < 1 else float(round(q)); cols = ["o", "h", "l", "c", "h_co", "l_co"]
        d.loc[:i, cols] *= f; d.loc[:i, "v"] /= f; fixes.append([int(d.loc[i, "di"]), round(q, 4), f])
    nxt = np.where(d["reserved"].shift(-1).fillna(False), d["c"].shift(-1), d["o"].shift(-1)); ratio = pd.Series(nxt / d["c"].to_numpy())
    assert not ((ratio < 0.65) | (ratio > 1.5)).fillna(False).any(), sym + ": split jump left in the daily series"
    rep = {"days": int(len(d)), "reserved_close_only": int(res.sum()), "split_fixes": fixes, "free_file": None}
    if sym in FREE:
        a = pd.concat([pd.read_csv(os.path.expanduser(p)) for p in FREE[sym] if os.path.exists(os.path.expanduser(p))], ignore_index=True)
        a.columns = [c.lower() for c in a.columns]; a["di"] = a["date"].astype(str).str[:10].str.replace("-", "").astype(np.int64)
        a = a.drop_duplicates("di").sort_values("di")[["di", "close"]]
        j = d[~d["reserved"]].merge(a, on="di"); ok = (np.abs(j["close"] / j["c"] - 1) <= 0.002).mean() if len(j) else 0.0
        rep["free_file"] = {"overlap_days": int(len(j)), "share_within_0.2pct": round(float(ok), 4)}
        if ok >= 0.99:
            early = a[a["di"] < d["di"].min()].rename(columns={"close": "c"}); early["reserved"] = False
            d = pd.concat([early, d], ignore_index=True); rep["free_file"]["joined_days"] = int(len(early))
    d.to_parquet(os.path.join(OUT, f"daily_{sym}.parquet"), index=False); REP[sym] = rep; print(sym, rep, flush=True)
json.dump(REP, open(os.path.join(OUT, "daily_report.json"), "w"), indent=1); print("LW_DAILY_END")
