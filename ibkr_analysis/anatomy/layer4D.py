"""Layer 4 group D - Crabel opening-range breakout. PREREG_2026-11-22_layer4D-crabel-orb.md.
python -I layer4D.py <spy_1m_2016_2023.parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); OUT = sys.argv[2]; G = P.G; D = P.D
O = G["open"][:, 0]; H = G["high"].max(1); L = G["low"].min(1); C = G["close"][:, -1]
dist = np.minimum(H - O, O - L); stretch = pd.Series(dist).rolling(10).mean().shift(1).values
R = H - L; Rs = pd.Series(R)
NR4 = R < Rs.rolling(3).min().shift(1).values; NR7 = R < Rs.rolling(6).min().shift(1).values
ID = (H < np.r_[np.nan, H[:-1]]) & (L > np.r_[np.nan, L[:-1]])
span = lambda k: (pd.Series(H).rolling(k).max() - pd.Series(L).rolling(k).min()).values
N2 = span(2) <= pd.Series(span(2)).rolling(20).min().values; N3 = span(3) <= pd.Series(span(3)).rolling(20).min().values
WS4 = R > Rs.rolling(3).max().shift(1).values; WS7 = R > Rs.rolling(6).max().shift(1).values
prev = lambda x: np.r_[False, x[:-1]]
contraction = prev(NR4 | NR7 | (ID & NR4) | N2 | N3); expansion = prev(WS4 | WS7)
pcl = np.r_[np.nan, C[:-1]]; gap = (O - pcl) / stretch
# hooks: about day t-1 relative to t-2 -> used on day t
O1, L2, H2, C1, C2 = np.r_[np.nan, O[:-1]], np.r_[np.nan, np.nan, L[:-2]], np.r_[np.nan, np.nan, H[:-2]], np.r_[np.nan, C[:-1]], np.r_[np.nan, np.nan, C[:-2]]
R1, R2 = np.r_[np.nan, R[:-1]], np.r_[np.nan, np.nan, R[:-2]]
bear_hook = (O1 < L2) & (C1 > C2) & (R1 < R2); bull_hook = (O1 > H2) & (C1 < C2) & (R1 < R2)
rows = []
for i in range(11, D):
    s = stretch[i]
    if not np.isfinite(s) or s <= 0:
        continue
    up, dn = O[i] + s, O[i] - s; hh, ll = G["high"][i, 1:], G["low"][i, 1:]
    tu = np.where(hh >= up)[0]; td = np.where(ll <= dn)[0]
    fu, fd = (tu[0] if len(tu) else 10 ** 6), (td[0] if len(td) else 10 ** 6)
    if fu == fd == 10 ** 6:
        continue
    side = 1 if fu < fd else -1 if fd < fu else 0
    if side == 0:
        continue
    t0 = min(fu, fd); entry = up if side > 0 else dn; stop = dn if side > 0 else up
    after_l, after_h = ll[t0 + 1:], hh[t0 + 1:]
    stopped = (after_l <= stop).any() if side > 0 else (after_h >= stop).any()
    res = (stop - entry) * side / s if stopped else (C[i] - entry) * side / s
    rows.append((i, P.YEAR[i], side, res, res > 0, contraction[i], expansion[i], gap[i], bear_hook[i], bull_hook[i]))
T = pd.DataFrame(rows, columns=["day", "yr", "side", "res", "win", "contr", "expan", "gap", "bearhook", "bullhook"])
DES = [str(y) for y in range(2016, 2020)]; CON = [str(y) for y in range(2020, 2024)]


def diff(a, b):
    pa, pb = a.win.mean(), b.win.mean()
    se = np.sqrt(pa * (1 - pa) / max(len(a), 1) + pb * (1 - pb) / max(len(b), 1))
    return 100 * (pa - pb), (pa - pb) / se if se > 0 else np.nan, len(a), len(b)


CLAIMS = {
    "D1 after contraction vs all days (book: more wins)": (lambda t: t[t.contr], lambda t: t, +1),
    "D2 after expansion vs all days (book: fewer wins)": (lambda t: t[t.expan], lambda t: t, -1),
    "D3 ORB with the gap vs against it (gap >= 0.5 stretch)": (lambda t: t[(t.gap.abs() >= 0.5) & (np.sign(t.gap) == t.side)],
                                                               lambda t: t[(t.gap.abs() >= 0.5) & (np.sign(t.gap) == -t.side)], +1),
    "D4a down ORB after a bear hook vs all down ORBs": (lambda t: t[t.bearhook & (t.side < 0)], lambda t: t[t.side < 0], +1),
    "D4b up ORB after a bull hook vs all up ORBs": (lambda t: t[t.bullhook & (t.side > 0)], lambda t: t[t.side > 0], +1),
}
lines = ["LAYER 4 GROUP D - CRABEL OPENING-RANGE BREAKOUT, SPY 2016-2023 (one ORB per day, stop at the opposite level, exit at the close)",
         f"days with an ORB trade: {len(T)} | all-days win rate {100 * T.win.mean():.1f}% | average result {T.res.mean():+.2f} stretch", ""]
SEL = []
for name, (fa, fb, sg) in CLAIMS.items():
    d_, t_, na, nb = diff(fa(T[T.yr.isin(DES)]), fb(T[T.yr.isin(DES)]))
    a_ = fa(T[T.yr.isin(DES)])
    lines.append(f"  DESIGN {name}: {na} vs {nb} trades, win {100 * a_.win.mean():.1f}%, diff {d_:+.1f} pts (t {t_:+.2f}), avg result {a_.res.mean():+.2f} stretch")
    if sg * d_ >= 3 and sg * t_ >= 2:
        SEL.append(name)
lines.append(f"\nSELECTED ON DESIGN: {SEL or 'none'}")
if SEL:
    zc = norm.ppf(1 - 0.05 / len(SEL))
    for name in SEL:
        fa, fb, sg = CLAIMS[name]
        d_, t_, na, nb = diff(fa(T[T.yr.isin(CON)]), fb(T[T.yr.isin(CON)]))
        py = [diff(fa(T[T.yr == y]), fb(T[T.yr == y]))[0] for y in CON]
        ok = sg * d_ >= 3 and sg * t_ >= zc and sum(sg * x > 0 for x in py) >= 3
        lines.append(f"  CONFIRM {name}: diff {d_:+.1f} pts (t {t_:+.2f}, need {zc:.2f}) by year " + " ".join(f"{y} {x:+.1f}" for y, x in zip(CON, py))
                     + f" -> {'CONFIRMED' if ok else 'NOT CONFIRMED'}")
else:
    lines.append("Nothing selected -> group D fails; CONFIRM years not looked at.")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4D_report.txt"), "w", encoding="utf-8").write(txt)
