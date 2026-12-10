#!/usr/bin/env python3
"""Design N3 (amendment 1): the 42 cross-market columns of cycle A15 at EVERY one-minute decision of `ag_n1m_dataset.npz`.
Same arithmetic as `ag_a15_addon_prep_train2_v1.py` (14 symbols x 3 returns, scaled by the past 10 days, known at the decision minute).
Bars are read to 19 Nov 2025 only; 2021 bars serve as lookback for the 10-day scale, no 2021 decision is written.
Integrity: on every (date, minute) that the A15 file also holds on allowed dates, the columns must be identical. Exit 0 = pass."""
import glob, json, os, sys, time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

MM = os.path.expanduser("~/mm"); CUT = "2025-11-20"
SYMS = ["SPY", "QQQ", "IWM", "DIA", "VXX", "TLT", "HYG", "GLD", "SMH", "XLF", "XLE", "NVDA", "AAPL", "MSFT"]
t0 = time.time()


def load_rth(sym, cols):
    fs = sorted(glob.glob(os.path.join(MM, "in", "moomoo", "1m", sym, "*.parquet")))
    fs = [f for f in fs if "2018-11" <= os.path.basename(f)[:7] <= "2025-11"]
    raw = pd.concat([pd.read_parquet(f, columns=cols) for f in fs], ignore_index=True)
    ts = pd.to_datetime(raw["time_key"]); raw["date"] = ts.dt.strftime("%Y-%m-%d"); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int16)
    return raw[(raw["date"] < CUT) & (raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["date", "m"]).sort_values(["date", "m"]).reset_index(drop=True)


rth = load_rth("SPY", ["time_key", "open", "high", "low", "close", "volume"])
nb = rth.groupby("date", sort=True)["m"].size(); rth = rth[rth["date"].isin(nb.index[nb >= 180])].copy().reset_index(drop=True)
loc_in_day = rth.groupby("date", sort=False).cumcount().to_numpy(); first_idx = np.arange(len(rth)) - loc_in_day
key = pd.MultiIndex.from_frame(rth[["date", "m"]]); cols = []
for sym in SYMS:
    s = rth[["date", "m", "close"]] if sym == "SPY" else load_rth(sym, ["time_key", "close"])[["date", "m", "close"]]
    c = s.set_index(["date", "m"])["close"].reindex(key).ffill().bfill().to_numpy(np.float64)
    lc = np.log(np.maximum(c, 1e-6)); since_open = lc - lc[first_idx]
    lc5 = pd.Series(lc).shift(5).to_numpy(); lc30 = pd.Series(lc).shift(30).to_numpy()
    r5 = np.where(loc_in_day >= 5, lc - lc5, since_open); r30 = np.where(loc_in_day >= 30, lc - lc30, since_open)
    for x in (r5, r30, since_open):
        sd = pd.Series(x).rolling(3900, min_periods=390).std(ddof=0).shift(1).to_numpy()
        z = np.clip(x / np.where(np.isfinite(sd) & (sd > 1e-7), sd, np.nan), -6.0, 6.0)
        cols.append(np.nan_to_num(z, nan=0.0).astype(np.float32))
    print("[N3 xmkt] %s done [%.0fs]" % (sym, time.time() - t0), flush=True)
cross = np.column_stack(cols)
di = (rth["date"].str[:4].astype(int) * 10000 + rth["date"].str[5:7].astype(int) * 100 + rth["date"].str[8:10].astype(int)).to_numpy(np.int64)
k_bar = di * 1000 + rth["m"].to_numpy(np.int64)

B = np.load(os.path.join(HERE, "ag_n1m_dataset.npz")); bdt = B["dec_dt"].astype(np.int64); btm = B["dec_tm"].astype(np.int64)
pairs = np.unique(bdt * 1000 + btm); pos = np.searchsorted(k_bar, pairs, side="right") - 1
assert (pos >= 0).all() and (k_bar[pos] // 1000 == pairs // 1000).all(), "a decision has no SPY bar on its day at or before its minute"
exact = int((k_bar[pos] == pairs).sum()); XM = cross[pos]
p_dt = pairs // 1000; p_tm = pairs % 1000; H.refuse(p_dt, "N3 cross-market rows"); assert H.keep(p_dt).all() and np.isfinite(XM).all()
A = np.load(os.path.join(HERE, "ag_a15_dataset.npz")); ka = A["dec_dt"].astype(np.int64) * 1000 + A["dec_tm"].astype(np.int64)
j = np.searchsorted(pairs, ka); hit = (j < len(pairs)) & (pairs[np.minimum(j, len(pairs) - 1)] == ka)
diff = float(np.abs(A["Xctx"][hit][:, 48:90].astype(np.float32) - XM[j[hit]]).max())
res = {"pairs": int(len(pairs)), "with_an_exact_spy_bar": exact, "shared_with_a15": int(hit.sum()), "largest_difference_on_shared_rows": diff, "pass": bool(diff == 0.0)}
np.savez_compressed(os.path.join(HERE, "ag_n1m_xmkt.npz"), dec_dt=p_dt.astype(np.int32), dec_tm=p_tm.astype(np.int16), XM=XM)
print(json.dumps(res)); json.dump(res, open(os.path.join(HERE, "n3_out", "n3_xmkt_check_v1.json"), "w"), indent=1)
print("N3 XMKT %s [%.0fs]" % ("PASS" if res["pass"] else "FAIL", time.time() - t0), flush=True)
sys.exit(0 if res["pass"] else 1)
