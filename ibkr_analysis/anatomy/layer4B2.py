"""Layer 4 group B part 2 - Crabel strict upthrust / spring. PREREG_2026-11-22_layer4B2-crabel-upthrust-spring.md.
python -I layer4B2.py <spy_1m_2016_2023.parquet> <out dir>"""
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


def detect(B):
    o, h, l, c = B["o"], B["h"], B["l"], B["c"]; n = len(c); R = h - l; out = []
    for t in range(6, n):
        mid = (h[t] + l[t]) / 2
        if R[t] <= R[t - 1]:
            continue
        for p in range(t - 5, t - 1):
            if h[p] > h[p - 1] and h[p] > h[p + 1] and h[t] > h[p] and c[t] < min(c[t - 1], c[t - 2]) and c[t] < h[p] and c[t] < o[t] and c[t] < mid:
                out.append((t, -1)); break
        else:
            for p in range(t - 5, t - 1):
                if l[p] < l[p - 1] and l[p] < l[p + 1] and l[t] < l[p] and c[t] > max(c[t - 1], c[t - 2]) and c[t] > l[p] and c[t] > o[t] and c[t] > mid:
                    out.append((t, 1)); break
    return out


lines = ["LAYER 4 GROUP B part 2 - CRABEL STRICT UPTHRUST / SPRING", ""]
CL, SEL = {}, []
for name, tf, K, flip in (("B2-1 1h, book direction, 6 candles", "1h", 6, 1), ("B2-2 daily, REVERSED (Crabel S&P warning), next day", "daily", 1, -1)):
    B = P.bars(tf); f = forward(B, K, False); ev = detect(B)

    def frame(yrs, ev=ev, f=f, B=B, flip=flip):
        ent = np.array([e for e, _ in ev]); dd = np.array([d for _, d in ev]) * flip; ff = f[ent]
        ok = np.isfinite(ff) & np.isin(B["yr"][ent], yrs); ent, dd, ff = ent[ok], dd[ok], ff[ok]
        allm = np.isfinite(f) & np.isin(B["yr"], yrs); fa = f[allm]
        base = {1: np.mean(np.where(fa > 0, 1, np.where(fa == 0, .5, 0))), -1: np.mean(np.where(fa < 0, 1, np.where(fa == 0, .5, 0)))}
        hit = np.where(ff * dd > 0, 1.0, np.where(ff == 0, .5, 0.0))
        return pd.DataFrame({"day": B["day"][ent], "yr": B["yr"][ent], "edge": hit - np.array([base[x] for x in dd])})
    df = frame(DES); e, t = day_t(df) if len(df) > 2 else (np.nan, np.nan)
    nu = sum(1 for _, d in ev if d < 0); ns = len(ev) - nu
    lines.append(f"  {name}: 2016-2023 upthrusts {nu}, springs {ns} | DESIGN 2016-19 {len(df)} cases edge {e:+.1f} pts (t {t:+.2f})")
    CL[name] = frame
    if len(df) >= 30 and e >= 3 and t >= 2:
        SEL.append(name)
lines.append(f"\nSELECTED ON DESIGN: {SEL or 'none'}")
if SEL:
    zc = norm.ppf(1 - 0.05 / len(SEL))
    for name in SEL:
        df = CL[name](CON); e, t = day_t(df); py = [day_t(df[df.yr == y])[0] if (df.yr == y).sum() > 2 else np.nan for y in CON]
        ok = e >= 3 and t >= zc and sum(x > 0 for x in py if np.isfinite(x)) >= 3
        lines.append(f"  CONFIRM {name}: {len(df)} cases edge {e:+.1f} (t {t:+.2f}, need {zc:.2f}) by year " + " ".join(f"{y} {x:+.1f}" for y, x in zip(CON, py))
                     + f" -> {'CONFIRMED' if ok else 'NOT CONFIRMED'}")
else:
    lines.append("Nothing selected -> fails; CONFIRM years not looked at.")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4B2_report.txt"), "w", encoding="utf-8").write(txt)
