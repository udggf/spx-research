"""Build D:\\0dte\\market_data\\hf_spy_stock_1m_clean.parquet (27 Nov 2026, owner: "make sure the backtest u ran had right data").
Same rows, columns and opens / closes / volumes as hf_spy_stock_1m.parquet; only highs and lows are repaired:
1. where hf's high or low is more than 0.2% beyond the moomoo bar of the same minute (moomoo scaled by that minute's close ratio), the hf high /
   low is replaced by the moomoo one (kept outside the hf open / close);
2. then spy_clean_wicks_v1.clean clamps any remaining bad-print wick (also covers 2016 - Nov 2018, before moomoo starts).
A log of every changed minute goes to make_spy_1m_clean_v1_changes.csv."""
import glob, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from spy_clean_wicks_v1 import clean  # noqa: E402

h = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m.parquet")
ny = h.ts.dt.tz_convert("America/New_York")
h["date"] = ny.dt.strftime("%Y-%m-%d"); h["m"] = ny.dt.hour * 60 + ny.dt.minute
MM = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(r"D:\0dte\market_data\moomoo\1m\SPY\*.parquet"))], ignore_index=True)
t0 = pd.to_datetime(MM.time_key) - pd.Timedelta(minutes=1)
M = pd.DataFrame(dict(date=t0.dt.strftime("%Y-%m-%d"), m=t0.dt.hour * 60 + t0.dt.minute, H=MM.high.values, L=MM.low.values, C=MM.close.values)).drop_duplicates(["date", "m"])
J = h.merge(M, on=["date", "m"], how="left")
r = J.C / J.close
badH = (J.high * r - J.H) / J.H > 0.002; badL = (J.L - J.low * r) / J.L > 0.002
oc_hi, oc_lo = J[["open", "close"]].max(axis=1), J[["open", "close"]].min(axis=1)
newH = np.maximum(J.H / r, oc_hi); newL = np.minimum(J.L / r, oc_lo)
J["high0"], J["low0"] = J.high, J.low
J.loc[badH, "high"] = newH[badH]; J.loc[badL, "low"] = newL[badL]
print("step 1, replaced from moomoo: highs", int(badH.sum()), "lows", int(badL.sum()))
X = J[["date", "m", "open", "high", "low", "close"]].rename(columns=dict(open="o", high="h", low="l", close="c"))
X["idx"] = np.arange(len(X))
reg = (X.m >= 570) & (X.m < 960)
C = clean(X[reg]); print("step 2, clamped by the wick rule:", C.attrs["n_clamped"])
C = C.set_index("idx")
J.loc[C.index, "high"] = C.h.values; J.loc[C.index, "low"] = C.l.values
chg = J[(abs(J.high - J.high0) > 1e-9) | (abs(J.low - J.low0) > 1e-9)]
chg[["date", "m", "open", "high0", "high", "low0", "low", "close"]].to_csv("make_spy_1m_clean_v1_changes.csv", index=False)
out = J[["ts", "symbol", "open", "high", "low", "close", "volume"]]
assert len(out) == len(h) and (out.close.values == h.close.values).all() and (out.open.values == h.open.values).all()
assert (out.high >= out[["open", "close"]].max(axis=1) - 1e-9).all() and (out.low <= out[["open", "close"]].min(axis=1) + 1e-9).all()
out.to_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_clean.parquet", index=False)
print("changed minutes:", len(chg), "on", chg.date.nunique(), "days; by year:", chg.date.str[:4].value_counts().sort_index().to_dict())
