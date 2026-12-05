"""Shared by the setup-first scripts: the three confluence readings (Amendment 1), thresholds trailing over 252 sessions of earlier trigger events."""
import numpy as np, pandas as pd


def add_readings(E):
    E = E.sort_values(["di", "m"]).reset_index(drop=True); s = E["side"].to_numpy()
    E["R1"] = ((np.sign(E["tr_h1"]) == s) & (np.sign(E["tr_w"]) == s) & (E["ema_side"] == s)).astype(int)
    days = np.sort(E["di"].unique()); pos = {d: i for i, d in enumerate(days)}; E["dpos"] = E["di"].map(pos)
    for c in ("rj_w", "rj_h4"):
        thr = np.full(len(E), np.nan); a = np.abs(E[c].to_numpy(float)); dp = E["dpos"].to_numpy()
        for i in range(len(E)):
            w = (dp < dp[i]) & (dp >= dp[i] - 252) & np.isfinite(a)
            if w.sum() >= 100: thr[i] = np.percentile(a[w], 70)
        E["thr_" + c] = thr
    E["R2"] = (((s * E["rj_w"]) >= E["thr_rj_w"]) | ((s * E["rj_h4"]) >= E["thr_rj_h4"])).astype(int)
    E["R3"] = (E["ema_rej"] == s).astype(int); E["k"] = E["R1"] + E["R2"] + E["R3"]
    return E
