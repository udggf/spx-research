"""Layer 4 group C - Shannon AVWAP cross purchase / short sale. PREREG_2026-11-22_layer4C-avwap-cross.md.
python -I layer4C.py <spy_1m_2016_2023.parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel, day_t, forward  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); OUT = sys.argv[2]
DES = [str(y) for y in range(2016, 2020)]; CON = [str(y) for y in range(2020, 2024)]
Dd = P.bars("daily"); s50 = pd.Series(Dd["c"]).rolling(50).mean().values
stage = np.where((Dd["c"] > s50) & (s50 > np.r_[np.nan, s50[:-1]]) & (Dd["st"] > 0), 1,
                 np.where((Dd["c"] < s50) & (s50 < np.r_[np.nan, s50[:-1]]) & (Dd["st"] < 0), -1, 0))
stage_prev = np.r_[0, stage[:-1]]                                   # known before the day starts
lines = ["LAYER 4 GROUP C - SHANNON AVWAP CROSS (entry B) vs BUYING THE DIP (entry A), verdict 6 candles", ""]
RES, SEL = {}, []
for tf in ("15m", "1h"):
    B = P.bars(tf); same = tf == "15m"; f = forward(B, 6, same)
    t4 = (B["o"] + B["h"] + B["l"] + B["c"]) / 4; C1, C0 = np.cumsum(t4 * B["v"]), np.cumsum(B["v"])
    evA, evB = [], []
    for known, p, kind, price in B["piv"]:
        d = -1 if kind == "H" else 1                                # a swing HIGH starts a pullback in an uptrend -> long setup
        d = 1 if kind == "H" else -1
        if stage_prev[B["day"][known]] != d:
            continue
        base1, base0 = (C1[p - 1], C0[p - 1]) if p > 0 else (0.0, 0.0)
        av = lambda t: (C1[t] - base1) / (C0[t] - base0)
        a_idx = b_idx = -1
        for t in range(known, min(known + 50, B["n"])):
            if (d > 0 and B["h"][t] > price) or (d < 0 and B["l"][t] < price):
                break                                               # new extreme first: no pullback setup
            below = (B["c"][t] < av(t)) if d > 0 else (B["c"][t] > av(t))
            if a_idx < 0 and below:
                a_idx = t
            elif a_idx >= 0 and not below:
                b_idx = t
                break
        if a_idx >= 0:
            evA.append((a_idx, d))
        if b_idx >= 0:
            evB.append((b_idx, d))

    def frame(ev, yrs):
        if not ev:
            return pd.DataFrame(columns=["day", "yr", "edge"])
        ent = np.array([e for e, _ in ev]); dd = np.array([x for _, x in ev]); ff = f[ent]
        ok = np.isfinite(ff) & np.isin(B["yr"][ent], yrs); ent, dd, ff = ent[ok], dd[ok], ff[ok]
        allm = np.isfinite(f) & np.isin(B["yr"], yrs); fa = f[allm]
        base = {1: np.mean(np.where(fa > 0, 1, np.where(fa == 0, .5, 0))), -1: np.mean(np.where(fa < 0, 1, np.where(fa == 0, .5, 0)))}
        hit = np.where(ff * dd > 0, 1.0, np.where(ff == 0, .5, 0.0))
        return pd.DataFrame({"day": B["day"][ent], "yr": B["yr"][ent], "edge": hit - np.array([base[x] for x in dd])})
    fa_, fb_ = frame(evA, DES), frame(evB, DES); ea, ta = day_t(fa_); eb, tb = day_t(fb_)
    nl = sum(1 for _, x in evB if x > 0); ns = len(evB) - nl
    lines.append(f"  {tf}: DESIGN 2016-19 entry A (buy the dip) {len(fa_)} cases edge {ea:+.1f} (t {ta:+.2f}) | entry B (AVWAP cross) {len(fb_)} cases "
                 f"edge {eb:+.1f} (t {tb:+.2f}) | all years B longs {nl}, shorts {ns}")
    RES[tf] = (evB, frame)
    if len(fb_) >= 30 and eb >= 3 and tb >= 2 and eb - ea >= 2:
        SEL.append(tf)
lines.append(f"\nSELECTED ON DESIGN: {SEL or 'none'}")
if SEL:
    zc = norm.ppf(1 - 0.05 / len(SEL))
    for tf in SEL:
        evB, frame = RES[tf]; df = frame(evB, CON); e, t = day_t(df)
        py = [day_t(df[df.yr == y])[0] if (df.yr == y).sum() > 2 else np.nan for y in CON]
        ok = e >= 3 and t >= zc and sum(x > 0 for x in py if np.isfinite(x)) >= 3
        lines.append(f"  CONFIRM {tf}: {len(df)} cases edge {e:+.1f} (t {t:+.2f}, need {zc:.2f}) by year " + " ".join(f"{y} {x:+.1f}" for y, x in zip(CON, py))
                     + f" -> {'CONFIRMED' if ok else 'NOT CONFIRMED'}")
else:
    lines.append("Nothing selected -> fails; CONFIRM years not looked at.")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4C_report.txt"), "w", encoding="utf-8").write(txt)
