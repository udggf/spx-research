"""Layer 4 group E - pivot setup and FOMC drift. PREREG_2026-11-22_layer4E-simple.md.
python -I layer4E.py <spy_1m_2016_2023.parquet> <us_events_2018_2024.csv> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel, day_t, forward  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); EVF = sys.argv[2]; OUT = sys.argv[3]; G = P.G; D = P.D
Hd, Ld, Cd = G["high"].max(1), G["low"].min(1), G["close"][:, -1]
Cp = (Hd + Ld + Cd) / 3; Rp, Sp = 2 * Cp - Ld, 2 * Cp - Hd
DES = [str(y) for y in range(2016, 2020)]; CON = [str(y) for y in range(2020, 2024)]
lines = ["LAYER 4 GROUP E - SIMPLE SETUPS, SPY", ""]
SEL, FR = [], {}
for tf in ("15m", "1h"):
    B = P.bars(tf); same = tf == "15m"; i = B["day"]; ok = i >= 1
    c_, r_, s_ = np.r_[np.nan, Cp[:-1]][i], np.r_[np.nan, Rp[:-1]][i], np.r_[np.nan, Sp[:-1]][i]
    st = np.where(ok & (B["c"] > c_) & (B["c"] < r_), 1, np.where(ok & (B["c"] < c_) & (B["c"] > s_), -1, 0))
    f = forward(B, 6, same)

    def frame(yrs):
        m = (st != 0) & np.isfinite(f) & np.isin(B["yr"], yrs)
        allm = np.isfinite(f) & np.isin(B["yr"], yrs); fa = f[allm]
        base = {1: np.mean(np.where(fa > 0, 1, np.where(fa == 0, .5, 0))), -1: np.mean(np.where(fa < 0, 1, np.where(fa == 0, .5, 0)))}
        hit = np.where(f[m] * st[m] > 0, 1.0, np.where(f[m] == 0, .5, 0.0))
        return pd.DataFrame({"day": B["day"][m], "yr": B["yr"][m], "edge": hit - np.array([base[x] for x in st[m]])})
    FR[tf] = frame
    e, t = day_t(frame(DES))
    lines.append(f"  E1 pivot state {tf}: DESIGN 2016-19 edge {e:+.1f} pts (t {t:+.2f})")
    if e >= 3 and t >= 2:
        SEL.append(tf)
lines.append(f"  E1 selected on DESIGN: {SEL or 'none'}")
if SEL:
    zc = norm.ppf(1 - 0.05 / len(SEL))
    for tf in SEL:
        df = FR[tf](CON); e, t = day_t(df); py = [day_t(df[df.yr == y])[0] for y in CON]
        ok_ = e >= 3 and t >= zc and sum(x > 0 for x in py) >= 3
        lines.append(f"  E1 CONFIRM {tf}: edge {e:+.1f} (t {t:+.2f}) by year " + " ".join(f"{y} {x:+.1f}" for y, x in zip(CON, py)) + f" -> {'CONFIRMED' if ok_ else 'NOT CONFIRMED'}")
# ---- E2 FOMC drift
ev = pd.read_csv(EVF); ev = ev[(ev.event == "FOMC_RATE") & (ev.unscheduled == 0)]
fomc = sorted({d for d in ev.date.astype(str) if d in P.di})
c14 = G["close"][:, 269]                                   # close of the 13:59 bar = price at 14:00
win = np.full(D, np.nan); win[2:] = c14[2:] / Cd[:-2] - 1  # close of day t-2 -> 14:00 of day t
fi = np.array([P.di[d] for d in fomc]); is_f = np.zeros(D, bool); is_f[fi] = True
yrs = [str(y) for y in range(2018, 2024)]; inr = np.isin(P.YEAR, yrs)
a, b = win[is_f & inr] * 1e4, win[~is_f & inr & np.isfinite(win)] * 1e4
t = (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
py = {y: win[is_f & (P.YEAR == y)].mean() * 1e4 for y in yrs}
ok_ = t >= 2 and sum(v > 0 for v in py.values()) >= 4
lines += ["", f"  E2 FOMC drift 2018-2023: {len(a)} meetings, mean {a.mean():+.1f} bp vs other windows {b.mean():+.1f} bp, difference t {t:+.2f}; "
          "by year " + " ".join(f"{y} {v:+.0f}" for y, v in py.items()) + f" -> {'PASS' if ok_ else 'FAIL'}"]
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4E_report.txt"), "w", encoding="utf-8").write(txt)
