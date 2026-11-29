"""Layer 4 identification - owner's reversal rule marks 15m swing tops / bottoms? PREREG_2026-11-22_layer4-identification-owner-rule-v1.md.
Owner's rule is confidential and stays local.  python -I layer4_identify_owner_v1.py <panel parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); OUT = sys.argv[2]
B = P.bars("15m"); H = P.bars("1h")
c, h, l = B["c"], B["h"], B["l"]; s = pd.Series(c); n = B["n"]; yr = B["yr"]
ma, sd = s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values
d_ = s.diff(); up = d_.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
rsi = (100 * up / (up + dn)).values
hh, ll = pd.Series(h).rolling(21).max().values, pd.Series(l).rolling(21).min().values
mid = pd.Series(np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values
hs = pd.Series(H["c"]).diff(); hu = hs.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); hd = (-hs.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
hrsi = (100 * hu / (hu + hd)).values; j = np.searchsorted(H["key"], B["key"], side="right") - 1; hr = np.where(j >= 0, hrsi[np.clip(j, 0, None)], np.nan)
st1h = np.where(j >= 0, H["st"][np.clip(j - 1, 0, None)], 0)          # 1h Layer 1 state known before the signal bar's hour closes
bear = (c > ma + 2 * sd) & (rsi > 80) & (mid > 80) & (hr > 80); bull = (c < ma - 2 * sd) & (rsi < 25) & (mid < 20) & (hr < 25)
stretched_up, stretched_dn = c > ma + 2 * sd, c < ma - 2 * sd

# truth: pivot bar in [k, k+3]
isH = np.zeros(n, bool); isL = np.zeros(n, bool); pH = np.full(n, np.nan); pL = np.full(n, np.nan)
for known, i, kind, p in B["piv"]:
    if kind == "H":
        isH[i] = True; pH[i] = p
    else:
        isL[i] = True; pL[i] = p
def window_hit(flag):
    w = np.zeros(n, bool)
    for dk in range(4):
        w[:n - dk] |= flag[dk:]
    return w
hitH, hitL = window_hit(isH), window_hit(isL)
valid = np.isfinite(ma) & np.isfinite(hr) & (np.arange(n) < n - 10)
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
lines = ["LAYER 4 IDENTIFICATION - OWNER'S REVERSAL RULE: does a signal mark a 15m swing top / bottom (Layer 1, N=5) within the signal bar + 3?", ""]


def z2(a, na, b, nb):
    p = (a + b) / (na + nb); se = np.sqrt(p * (1 - p) * (1 / na + 1 / nb)); return (a / na - b / nb) / se if se > 0 else np.nan


for name, sig, hit, stretch, pv in (("BEARISH -> swing TOP", bear, hitH, stretched_up, pH), ("BULLISH -> swing BOTTOM", bull, hitL, stretched_dn, pL)):
    lines.append(name)
    res = {}
    for per, yrs in (("DESIGN 2016-19", DES), ("CONFIRM 2020-23", CON)):
        m = valid & np.isin(yr, yrs); s_ = m & sig; st_ = m & stretch
        a, na, b, nb = hit[s_].sum(), s_.sum(), hit[m].sum(), m.sum()
        res[per] = (a / na - b / nb, z2(a, na, b, nb))
        lines.append(f"   {per}: signals {na} | hit {100 * a / na:.1f}% vs every bar {100 * b / nb:.1f}% (z {res[per][1]:+.2f}) | "
                     f"[info] vs stretched-only bars {100 * hit[st_].mean():.1f}% (z {z2(a, na, hit[st_].sum(), st_.sum()):+.2f})")
    py = {}
    for y in DES + CON:
        m = valid & (yr == y); s_ = m & sig
        py[y] = hit[s_].mean() - hit[m].mean() if s_.sum() else np.nan
    pos = sum(v > 0 for v in py.values() if np.isfinite(v))
    ok = all(res[p][0] > 0 and res[p][1] >= 2 for p in res) and pos >= 6
    lines.append("   by year (hit minus every bar, pts): " + " ".join(f"{y} {100 * v:+.0f}" for y, v in py.items()) + f" -> {pos}/8 -> {'PASS' if ok else 'FAIL'}")
    # info: distance to the true extreme, lag, by 1h state
    k = np.where(valid & sig & hit)[0]; dist, lag = [], []
    for kk in k:
        for dk in range(4):
            if np.isfinite(pv[kk + dk]):
                dist.append(abs(pv[kk + dk] - c[kk]) / B["atr"][kk]); lag.append(dk); break
    lines.append(f"   [info] when it hits: true extreme {np.median(dist):.2f} ATR from the signal close (median; 75th pct {np.percentile(dist, 75):.2f}) | "
                 f"pivot on the signal bar {100 * np.mean(np.array(lag) == 0):.0f}%, +1 {100 * np.mean(np.array(lag) == 1):.0f}%, +2 {100 * np.mean(np.array(lag) == 2):.0f}%, +3 {100 * np.mean(np.array(lag) == 3):.0f}%")
    parts = []
    for stv in (2, 1, -1, -2):
        m = valid & sig & (st1h == stv)
        if m.sum() >= 20:
            parts.append(f"1h state {stv:+d}: {100 * hit[m].mean():.0f}% (n {m.sum()})")
    lines.append("   [info] by 1h Layer 1 state: " + " | ".join(parts))
    lines.append("")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4_identify_owner_v1_report.txt"), "w", encoding="utf-8").write(txt)
