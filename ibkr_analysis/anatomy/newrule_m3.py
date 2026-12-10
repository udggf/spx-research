"""M3 chart-structure model, live inputs (8 Dec 2026; PREREG_2026-12-08_crypto-m3-chart-structure_v1.md). Computes, for one window open t0, exactly
the inputs crypto_m3_structure_v1.build() computed in development, from minute candles of 1-second MID prices aligned to END at t0 - 5 s:
minute id = (second + 5) // 60, candle open = first mid, close = last mid, high / low = highest / lowest mid in it.
  agg[coin] = {minute id: [open, high, low, close]}   (needs the 136 minutes before the decision)
Frozen model m3_structure_v1.json (sha256 checked)."""
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import xgboost as xgb

TFS = {"m1": 1, "m5": 5, "m15": 15}
NAMES = ["ll", "lh", "hh", "hl", "turn_up", "turn_dn", "trend", "pos", "ret", "body"]
FEATS = [f"{tf}_{n}" for tf in TFS for n in NAMES] + ["rv60"]
SHA = "3414b5da2a441702"          # first 16 hex of the frozen model file's sha256
NEED_MIN = 136


def features(agg: dict, t0: int) -> dict | None:
    """M3 inputs for one coin, or None when any input cannot be formed (then M3 has no vote)."""
    if not agg: return None
    ids = np.arange(t0 // 60 - NEED_MIN, t0 // 60)
    one = pd.DataFrame([agg.get(int(i), [np.nan] * 4) for i in ids], index=ids, columns=["o", "h", "l", "c"])
    if one.c.isna().sum() > 3: return None
    f = {}
    r1 = np.log(one.c).diff() * 1e4; rv = r1.rolling(60).std(); f["rv60"] = float(rv.iloc[-1]); rvn = max(f["rv60"], 0.5) if np.isfinite(f["rv60"]) else np.nan
    x = np.arange(8) - 3.5; wts = x / (x ** 2).sum()
    for tf, k in TFS.items():
        cd = one if k == 1 else one.groupby(one.index // k).agg(o=("o", "first"), c=("c", "last"), h=("h", "max"), l=("l", "min"))
        cd = cd.reindex(np.arange(cd.index.min(), cd.index.max() + 1)); i = t0 // (60 * k) - 1
        L = {j: cd.l.get(i - j, np.nan) for j in range(8)}; H = {j: cd.h.get(i - j, np.nan) for j in range(8)}; C = {j: cd.c.get(i - j, np.nan) for j in range(8)}
        O0 = cd.o.get(i, np.nan)
        if not (np.isfinite(C[7]) and np.isfinite(L[3])): return None
        f[f"{tf}_ll"] = float(sum(L[j] < L[j + 1] for j in range(3))); f[f"{tf}_lh"] = float(sum(H[j] < H[j + 1] for j in range(3)))
        f[f"{tf}_hh"] = float(sum(H[j] > H[j + 1] for j in range(3))); f[f"{tf}_hl"] = float(sum(L[j] > L[j + 1] for j in range(3)))
        f[f"{tf}_turn_up"] = float((L[0] > L[1]) and (L[1] < L[2])); f[f"{tf}_turn_dn"] = float((H[0] < H[1]) and (H[1] > H[2]))
        slope = sum(wts[7 - j] * C[j] for j in range(8)); f[f"{tf}_trend"] = slope / C[0] * 1e4 / rvn
        lo8 = min(L[j] for j in range(8)); hi8 = max(H[j] for j in range(8))
        f[f"{tf}_pos"] = (C[0] - lo8) / (hi8 - lo8) if hi8 > lo8 else 0.5
        f[f"{tf}_ret"] = (C[0] / O0 - 1) * 1e4 / rvn; f[f"{tf}_body"] = (C[0] - O0) / (H[0] - L[0]) if H[0] > L[0] else 0.0
    return f if all(np.isfinite(v) for v in f.values()) else None


class M3:
    def __init__(self, d: Path):
        fp = d / "m3_structure_v1.json"
        assert hashlib.sha256(open(fp, "rb").read()).hexdigest().startswith(SHA), "M3 model file changed"
        self.m = xgb.XGBClassifier(); self.m.load_model(str(fp))

    def p(self, f: dict) -> float:
        return float(self.m.predict_proba(pd.DataFrame([{k: f[k] for k in FEATS}]))[:, 1][0])
