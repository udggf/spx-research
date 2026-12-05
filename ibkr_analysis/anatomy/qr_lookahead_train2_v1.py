#!/usr/bin/env python3
"""Amendment 3: 150 random touches; the bar inputs of feat_SPY rebuilt from data cut at the last finished 5-minute close used for that touch."""
import os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC, lw_features_train2_v1 as LF
OUT = os.path.join(HERE, "lw_out"); E = pd.read_csv(os.path.join(HERE, "qr_out", "events_dev_v2.csv")); FS = pd.read_parquet(os.path.join(OUT, "feat_SPY.parquet")); C11 = ["b0_rsi5", "b0_rsi15", "b0_rsi60", "b0_z5", "b0_z15", "b0_e5_20", "b0_e15_20", "b0_ed_20", "b0_stack5", "b0_v", "b0_vol5"]
K = FS[["di", "m"]].drop_duplicates(); BY = {d: np.sort(g["m"].to_numpy()) for d, g in K.groupby("di")}; picks = []
rng = np.random.default_rng(5)
for i in rng.permutation(len(E)):
    d, m = int(E["di"].iloc[i]), int(E["m"].iloc[i]); ms = BY.get(d); ms = ms[(ms <= m - 1) & (ms >= m - 6)] if ms is not None else []
    if len(ms): picks.append((d, int(ms[-1])))
    if len(picks) == 150: break


def one(a):
    d, m = a; r = LC.data("SPY"); cut = r[(r["di"] < d) | ((r["di"] == d) & (r["m"] <= m))].copy(); dly = pd.read_parquet(os.path.join(OUT, "daily_SPY.parquet")); dly = dly[dly["di"] < d]
    G = LF.build("SPY", r=cut, daily=dly, vix=LF.VIX[LF.VIX["di"] < d]); g = G[(G["di"] == d) & (G["m"] == m)]; f = FS[(FS["di"] == d) & (FS["m"] == m)]; x, y = g[C11].to_numpy(float)[0], f[C11].to_numpy(float)[0]
    return float(np.nanmax(np.abs(x - y))), int((np.isnan(x) != np.isnan(y)).sum())


if __name__ == "__main__":
    with Pool(4) as p: res = p.map(one, picks)
    print("touches checked", len(res), "| largest difference %.2e" % max(r[0] for r in res if np.isfinite(r[0])), "| missing-value mismatches", sum(r[1] for r in res)); print("QR_LA_END")
