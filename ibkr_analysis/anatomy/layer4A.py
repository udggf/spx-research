"""Layer 4 group A - candle patterns in context. PREREG_2026-11-22_layer4A-patterns-in-context.md.
python -I layer4A.py <spy_1m_2016_2023.parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel, day_t, first_touch, forward  # noqa: E402
from nison_patterns import detect  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PARQ, OUT = sys.argv[1], sys.argv[2]
P = Panel(PARQ)
BULL = ["HAM", "IH+", "BE", "PRC", "MS", "DJS_B", "HAR_B", "HX_B", "TWB", "BH_B", "CA_B", "DD", "DJ_S", "TS_B", "3WS"]
BEAR = ["HM+", "SE", "DCC", "ES", "DJS_T", "SS", "HAR_S", "HX_S", "TWT", "BH_S", "CA_S", "GD", "DJ_N", "TS_T", "UG2C", "3BC"]
LEN = {k: 1 for k in ("HAM", "SS", "DJ_N", "DJ_S", "GD", "DD", "BH_B", "BH_S")}
LEN.update({k: 3 for k in ("MS", "ES", "UG2C", "3BC", "3WS", "TS_T", "TS_B")})
DESIGN = [str(y) for y in range(2016, 2020)]; CONFIRM = [str(y) for y in range(2020, 2024)]
VARS = ["a alone", "b at level", "c level+volume", "d level+volume+confirmed", "e cluster at level"]
lines = ["LAYER 4 GROUP A - CANDLE PATTERNS IN CONTEXT, SPY 2016-2023 (verdict horizon 6 candles; edge = % right minus drift baseline)", ""]
RES = {}
for tf in ("15m", "1h", "4h", "daily"):
    print(f"building {tf} ...", flush=True)
    B = P.bars(tf); F = detect(B["o"], B["h"], B["l"], B["c"], B["st"]); same = tf == "15m"
    ev = []
    for codes, d in ((BULL, 1), (BEAR, -1)):
        for k in codes:
            for j in np.where(F[k])[0]:
                L = LEN.get(k, 2); j0 = max(j - L + 1, 0)
                ext = B["l"][j] if d > 0 else B["h"][j]
                lvl = P.near_level(tf, j, ext, 0.1 * B["atr"][j])
                vol = (B["rv"][j] >= 1.5) if L == 1 else (B["rv"][j] > B["rv"][j0])
                hi, lo = B["h"][j0:j + 1].max(), B["l"][j0:j + 1].min(); conf = -1
                for u in range(j + 1, min(j + 4, B["n"])):
                    if same and B["day"][u] != B["day"][j]:
                        break
                    if (d > 0 and B["c"][u] > hi) or (d < 0 and B["c"][u] < lo):
                        conf = u; break
                ev.append((j, k, d, lvl, bool(vol) if np.isfinite(B["rv"][j]) else False, conf))
    E = pd.DataFrame(ev, columns=["j", "code", "d", "lvl", "vol", "conf"])
    # cluster: >= 2 different codes of the same direction completing within the last 3 candles, both at a level
    E["cluster"] = False
    lv = E[E.lvl]
    for d in (1, -1):
        s = lv[lv.d == d].sort_values("j")
        for idx, r in s.iterrows():
            w = s[(s.j <= r.j) & (s.j >= r.j - 2) & (s.code != r.code)]
            if len(w):
                E.loc[idx, "cluster"] = True
    E = E.drop_duplicates(subset=["j", "d", "code"])
    f6 = {K: forward(B, K, same) for K in (3, 6, 12)}
    base = {}
    for K in (3, 6, 12):
        for yrs, nm in ((DESIGN, "D"), (CONFIRM, "C")):
            m = np.isin(B["yr"], yrs) & np.isfinite(f6[K]) & np.isfinite(B["rv"])
            x = f6[K][m]
            base[(K, nm, 1)] = np.mean(np.where(x > 0, 1, np.where(x == 0, 0.5, 0))); base[(K, nm, -1)] = np.mean(np.where(x < 0, 1, np.where(x == 0, 0.5, 0)))

    def frame(sub, K, nm, yrs, use_conf):
        ent = np.where(use_conf, sub.conf.values, sub.j.values)
        keep = ent >= 0; ent = ent[keep]; dd = sub.d.values[keep]
        f = f6[K][ent]; ok = np.isfinite(f) & np.isin(B["yr"][ent], yrs)
        ent, dd, f = ent[ok], dd[ok], f[ok]
        hit = np.where(f * dd > 0, 1.0, np.where(f == 0, 0.5, 0.0))
        b = np.array([base[(K, nm, x)] for x in dd])
        return pd.DataFrame({"day": B["day"][ent], "yr": B["yr"][ent], "edge": hit - b, "hit": hit, "ent": ent, "d": dd})
    SUB = {VARS[0]: (E, False), VARS[1]: (E[E.lvl], False), VARS[2]: (E[E.lvl & E.vol], False),
           VARS[3]: (E[E.lvl & E.vol & (E.conf >= 0)], True), VARS[4]: (E[E.cluster].drop_duplicates(subset=["j", "d"]), False)}
    lines.append(f"==================== {tf} ====================")
    RES[tf] = {}
    for v, (sub, uc) in SUB.items():
        dfD = frame(sub, 6, "D", DESIGN, uc); e6, t6 = day_t(dfD) if len(dfD) > 2 else (np.nan, np.nan)
        e3 = day_t(frame(sub, 3, "D", DESIGN, uc))[0] if len(sub) else np.nan; e12 = day_t(frame(sub, 12, "D", DESIGN, uc))[0] if len(sub) else np.nan
        ft = first_touch(B, dfD.ent.values, dfD.d.values, 6, same) if len(dfD) else np.array([])
        RES[tf][v] = (e6, t6, len(dfD), sub, uc)
        lines.append(f"  DESIGN 2016-19 {v:28s} cases {len(dfD):6d} | edge 3/6/12: {e3:+5.1f} / {e6:+5.1f} / {e12:+5.1f} pts (t6 {t6:+4.1f}) | "
                     f"+1 ATR first {100 * (ft == 1).mean() if len(ft) else float('nan'):4.1f}% vs -1 ATR first {100 * (ft == -1).mean() if len(ft) else float('nan'):4.1f}%")
    RES[tf]["frame"] = frame
lines.append("")
SEL = []
for tf in RES:
    ea = RES[tf][VARS[0]][0]
    for v in VARS[1:]:
        e6, t6, n6, _, _ = RES[tf][v]
        if n6 >= 30 and e6 >= 3 and t6 >= 2 and e6 - ea >= 2:
            SEL.append((tf, v))
lines.append(f"SELECTED ON DESIGN: {SEL or 'none'}")
if SEL:
    zc = norm.ppf(1 - 0.05 / len(SEL))
    lines.append(f"==================== CONFIRM 2020-2023 (t needed {zc:.2f}) ====================")
    for tf, v in SEL:
        _, _, _, sub, uc = RES[tf][v]; df = RES[tf]["frame"](sub, 6, "C", CONFIRM, uc); e, t = day_t(df)
        py = [day_t(df[df.yr == y])[0] if (df.yr == y).sum() > 2 else np.nan for y in CONFIRM]
        ok = e >= 3 and t >= zc and sum(x > 0 for x in py if np.isfinite(x)) >= 3
        lines.append(f"  {tf} {v}: cases {len(df)} edge {e:+.1f} pts (t {t:+.2f}) by year " + " ".join(f"{y} {x:+.1f}" for y, x in zip(CONFIRM, py))
                     + f" -> {'CONFIRMED' if ok else 'NOT CONFIRMED'}")
else:
    lines.append("Nothing selected -> group A fails; CONFIRM years not looked at.")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4A_report.txt"), "w", encoding="utf-8").write(txt)
