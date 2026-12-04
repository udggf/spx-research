# diagnostic on REHEARSAL (scrambled + planted) outcomes only: the best any model could score on the planted effect
import os, sys, numpy as np, pandas as pd
HERE = os.path.expanduser("~/mm/ag_work"); os.chdir(HERE); sys.path.insert(0, HERE)
import lw_common as LC
O = "lw_out/"; c = 0.45; pm = LC.push_moments("SPY")
F = pd.read_parquet(O + "feat_SPY.parquet", columns=["di", "m", "b2_m5_0_uw", "b2_m5_0_lw"])
F["orc"] = -0.15 * ((F["b2_m5_0_uw"] >= c) & (F["b2_m5_0_uw"] > F["b2_m5_0_lw"])) + 0.15 * ((F["b2_m5_0_lw"] >= c) & (F["b2_m5_0_lw"] > F["b2_m5_0_uw"]))
def load(mode, r): o = pd.read_parquet(f"{O}oof_{mode}_folds_{r}.parquet"); return o[o["sym"] == "SPY"][["di", "m", "fold", "score", "y"]]
def G(x, sc, yy="y"):
    x = x.copy(); x["ps"] = x["s"] * x[sc]; x["py"] = x["s"] * x[yy]; x["key"] = np.random.default_rng(20261204).random(len(x)); b = np.zeros(len(x), bool)
    for f, g in x.groupby("fold"):
        q = g.sort_values(["ps", "key"]).index[: int(round(0.15 * len(g)))]; b |= x.index.isin(q)
    return float(x.loc[b, "py"].mean() - x.loc[~b, "py"].mean())
x = pm.merge(load("planted", "B0").rename(columns={"score": "B0"}), on=["di", "m"]).merge(F, on=["di", "m"])
for r in ("B1", "B2", "N2", "N0"): x = x.merge(load("planted", r)[["di", "m", "score"]].rename(columns={"score": r}), on=["di", "m"])
x = x[np.isfinite(x["y"])].reset_index(drop=True); x["pure"] = x["orc"]
x = x.merge(load("noise", "B0")[["di", "m", "score", "y"]].rename(columns={"score": "nB0", "y": "ynoise"}), on=["di", "m"], how="left")
print("rows", len(x), "against-push share", round(float(((x.s * x.orc) < 0).mean()), 4), "with-push share", round(float(((x.s * x.orc) > 0).mean()), 4))
print("G on planted outcomes:", {k: round(G(x, k), 4) for k in ("orc", "B2", "B1", "B0", "N2", "N0")})
print("G on the planted part alone (no noise):", {k: round(G(x, k, "pure"), 4) for k in ("orc", "B2", "B1", "B0", "N2", "N0")})
print("G of the same buckets on the noise outcomes without the plant:", {k: round(G(x, k, "ynoise"), 4) for k in ("orc", "B2", "B1", "B0", "N2")})
