#!/usr/bin/env python3
"""PREREG_2026-12-05_option-money-tree_v1.md, Amendment 4: adds the inputs on their own timeframes to om_v1 -> om_v2. Prints counts only, never a result.
Every value uses candles finished at or before the decision minute m (SPY minute labels are the END of the minute)."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
O = os.path.join(HERE, "om_out"); R = pd.read_parquet(os.path.join(O, "om_v1.parquet")); n0 = len(R); R = R.sort_values(["di", "m"]).reset_index(drop=True); r = LC.data("SPY"); r = r[r["di"].isin(R["di"].unique())].copy()


def last(src, cols, old):                                                                       # newest finished row of the same day, at most `old` minutes old
    s = src[["di", "m"] + cols].sort_values(["di", "m"]); s["key"] = s["di"].astype(np.int64) * 1000 + s["m"]; k = R["di"].astype(np.int64) * 1000 + R["m"]; a = pd.merge_asof(pd.DataFrame({"key": k.to_numpy()}), s, on="key"); ok = (a["di"].to_numpy() == R["di"].to_numpy()) & (R["m"].to_numpy() - a["m"].to_numpy() <= old); return a[cols].where(pd.Series(ok)).to_numpy(float)


fs = pd.read_parquet(os.path.join(HERE, "lw_out", "feat_SPY.parquet"), columns=None); print("feature grid", fs["di"].min(), fs["di"].max(), "minutes", sorted(fs["m"].unique())[:3], "...", "sides" if "side" in fs else "no side column"); sg = "b0_e60_20" in fs
fs = fs[fs["side"] == 1] if "side" in fs else fs.drop_duplicates(["di", "m"]); R[["h1", "m15"]] = last(fs, ["b0_e60_20", "b0_rsi15"], 5)
w1 = r[["di", "m"]].copy(); w1["wick1"] = ((np.minimum(r["open"], r["close"]) - r["low"]) - (r["high"] - np.maximum(r["open"], r["close"]))).to_numpy(); R["wick1"] = last(w1, ["wick1"], 1)[:, 0] / R["u"]
b = LC.W.bars(r, 5).reset_index(drop=True); b["body"] = b["c"] - b["o"]; b["body0"] = b.groupby("di")["body"].shift(1); R[["body", "body0"]] = last(b, ["body", "body0"], 5) / R["u"].to_numpy()[:, None]
assert len(R) == n0 and abs(R["m15"].mean()) < 15 and R["m15"].min() < 0 < R["m15"].max(); R.to_parquet(os.path.join(O, "om_v2.parquet"), index=False); print("rows", n0); print(R[["h1", "m15", "wick1", "body", "body0"]].describe().T[["mean", "std", "min", "max"]].round(3)); print("missing", R[["h1", "m15", "wick1", "body", "body0"]].isna().mean().round(3).to_dict()); print("OM_ADD_END")
