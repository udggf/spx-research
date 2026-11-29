"""Layer 4 group B part 1 - volume sequences as setups with caution checks. PREREG_2026-11-22_layer4B-volume-sequences.md.
python -I layer4B.py <spy_1m_2016_2023.parquet> <out dir>"""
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
VARS = ["a every event", "b confirmed", "c confirmed, not against bigger trend", "d c + no climax failure"]
lines = ["LAYER 4 GROUP B part 1 - VOLUME SEQUENCES AS SETUPS (verdict 6 candles, edge vs drift baseline)", ""]
RES, SEL = {}, []
for tf in ("15m", "1h", "4h"):
    B = P.bars(tf); same = tf == "15m"; f = forward(B, 6, same)
    E = pd.read_csv(os.path.join(OUT, f"sequences_events_{tf}.csv.gz"))
    assert (B["day"][E.bar_index.values] == np.array([P.di[d] for d in E.date])).all(), "index mismatch"

    def frame(sub, yrs, use_conf):
        ent = sub.confirmed_index.values if use_conf else sub.bar_index.values
        d = sub.direction.values; k = ent >= 0; ent, d = ent[k], d[k]
        ff = f[ent]; ok = np.isfinite(ff) & np.isin(B["yr"][ent], yrs); ent, d, ff = ent[ok], d[ok], ff[ok]
        allm = np.isfinite(f) & np.isin(B["yr"], yrs); fa = f[allm]
        base = {1: np.mean(np.where(fa > 0, 1, np.where(fa == 0, .5, 0))), -1: np.mean(np.where(fa < 0, 1, np.where(fa == 0, .5, 0)))}
        hit = np.where(ff * d > 0, 1.0, np.where(ff == 0, .5, 0.0))
        return pd.DataFrame({"day": B["day"][ent], "yr": B["yr"][ent], "edge": hit - np.array([base[x] for x in d])})
    SUB = {VARS[0]: (E, False), VARS[1]: (E[E.confirmed_index >= 0], True),
           VARS[2]: (E[(E.confirmed_index >= 0) & ~E.against_bigger_tf], True),
           VARS[3]: (E[(E.confirmed_index >= 0) & ~E.against_bigger_tf & ~E.climax_failure], True)}
    RES[tf] = (SUB, frame)
    lines.append(f"==== {tf} ====")
    ea = None
    for v, (sub, uc) in SUB.items():
        df = frame(sub, DES, uc); e, t = day_t(df) if len(df) > 2 else (np.nan, np.nan)
        ea = e if ea is None else ea
        lines.append(f"  DESIGN 2016-19 {v:40s} cases {len(df):5d} edge {e:+5.1f} pts (t {t:+.2f})")
        if v != VARS[0] and len(df) >= 30 and e >= 3 and t >= 2 and e - ea >= 2:
            SEL.append((tf, v))
    # information: per code, variant c
    sub = SUB[VARS[2]][0]
    lines.append("    by code (variant c, DESIGN): " + " | ".join(
        f"{k} {day_t(frame(sub[sub.code == k], DES, True))[0]:+.0f} ({len(frame(sub[sub.code == k], DES, True))})" for k in sorted(sub.code.unique())
        if len(frame(sub[sub.code == k], DES, True)) > 2))
lines.append(f"\nSELECTED ON DESIGN: {SEL or 'none'}")
if SEL:
    zc = norm.ppf(1 - 0.05 / len(SEL))
    for tf, v in SEL:
        SUB, frame = RES[tf]; sub, uc = SUB[v]; df = frame(sub, CON, uc); e, t = day_t(df)
        py = [day_t(df[df.yr == y])[0] if (df.yr == y).sum() > 2 else np.nan for y in CON]
        ok = e >= 3 and t >= zc and sum(x > 0 for x in py if np.isfinite(x)) >= 3
        lines.append(f"  CONFIRM {tf} {v}: cases {len(df)} edge {e:+.1f} (t {t:+.2f}, need {zc:.2f}) by year "
                     + " ".join(f"{y} {x:+.1f}" for y, x in zip(CON, py)) + f" -> {'CONFIRMED' if ok else 'NOT CONFIRMED'}")
else:
    lines.append("Nothing selected -> fails; CONFIRM years not looked at.")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4B_report.txt"), "w", encoding="utf-8").write(txt)
