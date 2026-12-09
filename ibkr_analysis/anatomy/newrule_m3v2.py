"""M3 v2, live inputs (9 Dec 2026; PREREG_2026-12-08_crypto-m3-v2_v1.md; independent review 8 Dec: RECORDED ONLY, no vote). Computes, for one window
open t0, exactly the inputs crypto_m3_v2_v1.build() computed in development (the frame lines below are build()'s, unchanged), from minute candles of
1-second MID prices aligned to END at t0 - 5 s (minute id = (second + 5) // 60; open = first mid, close = last mid, high / low = highest / lowest
mid, volume = sum of the 1-second volumes):
  agg[coin] = {minute id: [open, high, low, close, volume]}   (needs the 240 minutes before the decision; a missing minute is a gap, as in build)
The other coin's inputs (XB) come from BTC for every other coin and from ETH for BTC. Frozen model m3_v2_v1.json (sha256 checked at load)."""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import xgboost as xgb

TFS = {"m1": 1, "m5": 5, "m15": 15}
BASE = ["ll", "lh", "hh", "hl", "turn_up", "turn_dn", "trend", "pos", "ret", "body"]
EXTRA = ["vol_rel", "vol_at_low", "vol_at_high", "vol_slope", "wick_lo", "wick_hi", "wick_lo3", "wick_hi3", "stall", "shrink"]
M60 = ["m60_hh", "m60_ll", "m60_lh", "m60_hl", "m60_trend", "m60_pos"]
XB = ["xb_m1_ret", "xb_m5_trend", "xb_m5_pos", "xb_m15_trend", "xb_m15_pos"]
F1 = [f"{tf}_{n}" for tf in TFS for n in BASE] + ["rv60"]
F2 = F1 + [f"{tf}_{n}" for tf in TFS for n in EXTRA] + M60 + XB
SHA = "fd63ddbb0b311569"          # first 16 hex of the frozen model file's sha256
NEED_MIN = 240


def own(agg: dict, t0: int) -> dict:
    """One coin's inputs (all of F2 but XB) for the window opening at t0; NaN where build() would give NaN."""
    ids = np.arange(t0 // 60 - NEED_MIN, t0 // 60)
    one = pd.DataFrame([agg.get(int(i), [np.nan] * 5)[:5] for i in ids], index=ids, columns=["o", "h", "l", "c", "v"]).astype(float)
    t0s = np.array([t0]); W = pd.DataFrame({"t0": t0s}); n = len(t0s); ar = np.arange(n)
    # ---- from here to the end of the 60-minute frame: crypto_m3_v2_v1.build(), unchanged
    r1 = np.log(one.c).diff() * 1e4; rv = r1.rolling(60).std(); W["rv60"] = rv.reindex(t0s // 60 - 1).values; rvn = np.maximum(W.rv60.values, 0.5)
    x8 = np.arange(8) - 3.5; w8 = x8 / (x8 ** 2).sum(); x4 = np.arange(4) - 1.5; w4 = x4 / (x4 ** 2).sum()
    for tf, k in TFS.items():
        cd = one if k == 1 else one.groupby(one.index // k).agg(o=("o", "first"), c=("c", "last"), h=("h", "max"), l=("l", "min"), v=("v", "sum"))
        cd = cd.reindex(np.arange(cd.index.min(), cd.index.max() + 1)); i = t0s // (60 * k) - 1
        L = {j: cd.l.reindex(i - j).values for j in range(9)}; H = {j: cd.h.reindex(i - j).values for j in range(9)}; C = {j: cd.c.reindex(i - j).values for j in range(9)}
        O = {j: cd.o.reindex(i - j).values for j in range(4)}; V = {j: cd.v.reindex(i - j).values for j in range(9)}
        W[f"{tf}_ll"] = sum((L[j] < L[j + 1]).astype(float) for j in range(3)); W[f"{tf}_lh"] = sum((H[j] < H[j + 1]).astype(float) for j in range(3))
        W[f"{tf}_hh"] = sum((H[j] > H[j + 1]).astype(float) for j in range(3)); W[f"{tf}_hl"] = sum((L[j] > L[j + 1]).astype(float) for j in range(3))
        W[f"{tf}_turn_up"] = ((L[0] > L[1]) & (L[1] < L[2])).astype(float); W[f"{tf}_turn_dn"] = ((H[0] < H[1]) & (H[1] > H[2])).astype(float)
        W[f"{tf}_trend"] = sum(w8[7 - j] * C[j] for j in range(8)) / C[0] * 1e4 / rvn
        lo8 = np.minimum.reduce([L[j] for j in range(8)]); hi8 = np.maximum.reduce([H[j] for j in range(8)])
        W[f"{tf}_pos"] = np.where(hi8 > lo8, (C[0] - lo8) / np.where(hi8 > lo8, hi8 - lo8, 1), 0.5)
        W[f"{tf}_ret"] = (C[0] / O[0] - 1) * 1e4 / rvn; W[f"{tf}_body"] = np.where(H[0] > L[0], (C[0] - O[0]) / np.where(H[0] > L[0], H[0] - L[0], 1), 0.0)
        eps = 1e-9; mv8 = np.mean([V[j] for j in range(1, 9)], axis=0); mv07 = np.mean([V[j] for j in range(8)], axis=0)
        W[f"{tf}_vol_rel"] = np.log((V[0] + eps) / (mv8 + eps))
        Ls = np.vstack([L[j] for j in range(8)]); Hs = np.vstack([H[j] for j in range(8)]); Vs = np.vstack([V[j] for j in range(8)])
        jl = np.argmin(np.where(np.isfinite(Ls), Ls, np.inf), axis=0); jh = np.argmax(np.where(np.isfinite(Hs), Hs, -np.inf), axis=0)
        W[f"{tf}_vol_at_low"] = np.log((Vs[jl, ar] + eps) / (mv07 + eps)); W[f"{tf}_vol_at_high"] = np.log((Vs[jh, ar] + eps) / (mv07 + eps))
        W[f"{tf}_vol_slope"] = sum(w4[3 - j] * V[j] for j in range(4)) / (np.mean([V[j] for j in range(4)], axis=0) + eps)
        rng = {j: H[j] - L[j] for j in range(4)}
        wl = {j: np.where(rng[j] > 0, (np.minimum(O[j], C[j]) - L[j]) / np.where(rng[j] > 0, rng[j], 1), 0.0) for j in range(3)}
        wh = {j: np.where(rng[j] > 0, (H[j] - np.maximum(O[j], C[j])) / np.where(rng[j] > 0, rng[j], 1), 0.0) for j in range(3)}
        W[f"{tf}_wick_lo"] = wl[0]; W[f"{tf}_wick_hi"] = wh[0]
        W[f"{tf}_wick_lo3"] = np.maximum.reduce([wl[j] for j in range(3)]); W[f"{tf}_wick_hi3"] = np.maximum.reduce([wh[j] for j in range(3)])
        er = C[0] * 1e-7
        W[f"{tf}_stall"] = np.log((rng[0] + er) / (np.mean([rng[j] for j in range(1, 4)], axis=0) + er)); W[f"{tf}_shrink"] = sum((rng[j] < rng[j + 1]).astype(float) for j in range(3))
        bad = ~np.isfinite(C[8]) | ~np.isfinite(L[3]) | ~np.isfinite(V[8])
        for nm in BASE + EXTRA: W.loc[bad, f"{tf}_{nm}"] = np.nan
    h60 = one.h.rolling(60).max(); l60 = one.l.rolling(60).min(); i1 = t0s // 60 - 1
    H6 = {j: h60.reindex(i1 - 60 * j).values for j in range(4)}; L6 = {j: l60.reindex(i1 - 60 * j).values for j in range(4)}; C6 = {j: one.c.reindex(i1 - 60 * j).values for j in range(4)}
    W["m60_hh"] = sum((H6[j] > H6[j + 1]).astype(float) for j in range(3)); W["m60_ll"] = sum((L6[j] < L6[j + 1]).astype(float) for j in range(3))
    W["m60_lh"] = sum((H6[j] < H6[j + 1]).astype(float) for j in range(3)); W["m60_hl"] = sum((L6[j] > L6[j + 1]).astype(float) for j in range(3))
    W["m60_trend"] = sum(w4[3 - j] * C6[j] for j in range(4)) / C6[0] * 1e4 / (rvn * np.sqrt(60))
    lo4 = np.minimum.reduce([L6[j] for j in range(4)]); hi4 = np.maximum.reduce([H6[j] for j in range(4)])
    W["m60_pos"] = np.where(hi4 > lo4, (C6[0] - lo4) / np.where(hi4 > lo4, hi4 - lo4, 1), 0.5)
    bad = ~np.isfinite(H6[3]) | ~np.isfinite(L6[3]) | ~np.isfinite(C6[3])
    for nm in M60: W.loc[bad, nm] = np.nan
    # ---- end of build()'s lines
    return {k: float(W[k].iloc[0]) for k in F2 if k not in XB}


def other(coin: str) -> str:
    return "ETH" if coin == "BTC" else "BTC"


def features(own_by_coin: dict, coin: str) -> dict | None:
    """The full F2 inputs of `coin` from own() of it and of its other coin, or None when any input cannot be formed (then no p5)."""
    f, o = own_by_coin.get(coin), own_by_coin.get(other(coin))
    if f is None or o is None: return None
    f = dict(f); f.update({nm: o[nm[3:]] for nm in XB})
    return f if all(np.isfinite(f[k]) for k in F2) else None


class M3v2:
    def __init__(self, d: Path):
        fp = d / "m3_v2_v1.json"
        assert hashlib.sha256(open(fp, "rb").read()).hexdigest().startswith(SHA), "M3 v2 model file changed"
        self.m = xgb.XGBClassifier(); self.m.load_model(str(fp))

    def p(self, f: dict) -> float:
        return float(self.m.predict_proba(pd.DataFrame([{k: f[k] for k in F2}]))[:, 1][0])
