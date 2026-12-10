#!/usr/bin/env python3
"""PREREG_2026-12-05_air-pockets_v1.md: adds the thickness of the volume-at-price zones above and below price to om_v2 -> om_v3. Counts only, never a result. Uses volume up to and including the decision minute."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
O = os.path.join(HERE, "om_out"); R = pd.read_parquet(os.path.join(O, "om_v2.parquet")).sort_values(["di", "m"]).reset_index(drop=True); r = LC.data("SPY").sort_values(["di", "m"]); BY = {d: g[["m", "low", "high", "volume", "close", "era"]].to_numpy(float) for d, g in r.groupby("di")}; days = np.array(sorted(BY)); ix = {d: i for i, d in enumerate(days)}; W = 0.05; up, dn = np.full(len(R), np.nan), np.full(len(R), np.nan)


def bin_(x): return int(np.floor(x * 20 + 1e-9))                                                  # 5-cent bins on a fixed grid, so the day's later prices cannot move them


def spread(H, lo0, a):                                                                          # spread each minute's volume evenly from its low to its high
    for _, lo, hi, v, _, _ in a:
        if not (np.isfinite(lo) and np.isfinite(hi) and np.isfinite(v) and hi >= lo): continue
        i, j = bin_(lo) - lo0, bin_(hi) - lo0; H[i:j + 1] += v / (j - i + 1)


for d, g in R.groupby("di"):
    k = ix[d]; prev = [BY[days[q]] for q in (k - 1, k - 2) if q >= 0 and BY[days[q]][0, 5] == BY[d][0, 5]]
    if len(prev) < 2: continue
    al = np.concatenate(prev + [BY[d]]); lo0 = bin_(np.nanmin(al[:, 1])) - 600; n = bin_(np.nanmax(al[:, 2])) + 600 - lo0 + 2; H = np.zeros(n)
    for a in prev: spread(H, lo0, a)
    p = 0; T = BY[d]
    for i, m, u in zip(g.index, g["m"], g["u"]):
        q = int(np.searchsorted(T[:, 0], m, side="right")); spread(H, lo0, T[p:q]); p = q
        if q == 0: continue
        s0 = T[q - 1, 4]
        if T[q - 1, 0] != m or not np.isfinite(s0): continue
        nz = np.where(H > 0)[0]; avg = H.sum() / (nz[-1] - nz[0] + 1); b0 = bin_(s0) - lo0; w = min(max(int(round(u / W)), 1), 500); up[i] = np.log(H[b0 + 1:b0 + 1 + w].mean() / avg + 0.05); dn[i] = np.log(H[b0 - w:b0].mean() / avg + 0.05)
R["thin_up"], R["thin_dn"] = up, dn; R.to_parquet(os.path.join(O, "om_v3.parquet"), index=False); print(R[["thin_up", "thin_dn"]].describe().T.round(3)); print("missing", R[["thin_up", "thin_dn"]].isna().mean().round(3).to_dict(), "rows", len(R)); print("OM_AP_END")
