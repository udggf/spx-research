"""Shared signal sets for Layers 5, 7, 8 (owner's rule is confidential: local only).
S1 = owner's reversal rule (15m); S2 = pooled 15m reversal candles that passed Layer 4 identification + Crabel upthrust / spring."""
import numpy as np
import pandas as pd

from nison_patterns import detect as nison_detect

S2_CODES = {"HAM": 1, "SS": -1, "SE": -1, "DCC": -1, "PRC": 1, "DJS_T": -1, "DJS_B": 1, "HX_B": 1, "CA_B": 1, "CA_S": -1}


def build(P):
    B = P.bars("15m"); H = P.bars("1h"); n = B["n"]
    o, h, l, c = B["o"], B["h"], B["l"], B["c"]
    s = pd.Series(c); ma, sd = s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values
    d_ = s.diff(); up = d_.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
    rsi = (100 * up / (up + dn)).values
    hh, ll = pd.Series(h).rolling(21).max().values, pd.Series(l).rolling(21).min().values
    mid = pd.Series(np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values
    hs = pd.Series(H["c"]).diff(); hu = hs.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); hd = (-hs.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
    hrsi = (100 * hu / (hu + hd)).values; j = np.searchsorted(H["key"], B["key"], side="right") - 1
    hr = np.where(j >= 0, hrsi[np.clip(j, 0, None)], np.nan)
    bear = (c > ma + 2 * sd) & (rsi > 80) & (mid > 80) & (hr > 80); bull = (c < ma - 2 * sd) & (rsi < 25) & (mid < 20) & (hr < 25)
    S1 = [(k, 1) for k in np.where(bull)[0]] + [(k, -1) for k in np.where(bear)[0]]
    F = nison_detect(o, h, l, c, B["st"]); s2 = {}
    for cd, d in S2_CODES.items():
        for k in np.where(F[cd])[0]:
            s2[k] = d
    Rg = h - l
    for t in range(6, n):                                # Crabel strict upthrust / spring (layer4B2.py)
        if Rg[t] <= Rg[t - 1]:
            continue
        m_ = (h[t] + l[t]) / 2
        if any(h[p] > h[p - 1] and h[p] > h[p + 1] and h[t] > h[p] and c[t] < min(c[t - 1], c[t - 2]) and c[t] < h[p] and c[t] < o[t] and c[t] < m_ for p in range(t - 5, t - 1)):
            s2[t] = -1
        elif any(l[p] < l[p - 1] and l[p] < l[p + 1] and l[t] < l[p] and c[t] > max(c[t - 1], c[t - 2]) and c[t] > l[p] and c[t] > o[t] and c[t] > m_ for p in range(t - 5, t - 1)):
            s2[t] = 1
    s1k = {k for k, _ in S1}
    S2 = [(k, d) for k, d in s2.items() if k not in s1k]
    isH, isL = np.zeros(n, bool), np.zeros(n, bool)
    for known, i, kind, p in B["piv"]:
        (isH if kind == "H" else isL)[i] = True
    return B, S1, S2, isH, isL
