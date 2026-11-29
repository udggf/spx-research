"""Layer 4 G - five methods from the paper round. PREREG_2026-11-22_layer4G-papers.md.
python -I layer4G.py <spy panel parquet> <es parquet> <VIX_History.csv> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); ESF, VIXF, OUT = sys.argv[2], sys.argv[3], sys.argv[4]
G = P.G; D = P.D; DAYS = P.DAYS; YR = P.YEAR
DES = [str(y) for y in range(2016, 2020)]; CON = [str(y) for y in range(2020, 2024)]
O, C = G["open"], G["close"]; dates = pd.to_datetime(DAYS)
cost = lambda px: 2 * (0.0035 + 0.001) / px * 1e4
lines = ["LAYER 4 G - FIVE METHODS FROM THE PAPER ROUND (one hypothesis each; t >= 2 on DESIGN and CONFIRM; >= 3 of 4 CONFIRM years)", ""]


def tstat(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (x.mean(), x.mean() / (x.std(ddof=1) + 1e-12) * np.sqrt(len(x)), len(x)) if len(x) > 2 else (np.nan, np.nan, len(x))


def diff_t(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); a, b = a[np.isfinite(a)], b[np.isfinite(b)]
    if len(a) < 3 or len(b) < 3:
        return np.nan, np.nan
    d = a.mean() - b.mean(); return d, d / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))


def verdict(name, dD, tD, dC, tC, py):
    ok = dD > 0 and tD >= 2 and dC > 0 and tC >= 2 and sum(x > 0 for x in py if np.isfinite(x)) >= 3
    lines.append(f"  {name}: DESIGN {dD:+.2f} (t {tD:+.2f}) | CONFIRM {dC:+.2f} (t {tC:+.2f}) | CONFIRM years " +
                 " ".join(f"{y} {x:+.1f}" for y, x in zip(CON, py)) + f" -> {'PASS' if ok else 'FAIL'}")


# ---- G1 third-Friday reversal (monthly a.m. expiry)
is_fri = dates.weekday == 4
third = is_fri & (dates.day >= 15) & (dates.day <= 21)
prev_close = np.r_[np.nan, C[:-1, -1]]
leg1 = (O[:, 0] / prev_close - 1) * 1e4; leg2 = (C[:, -1] / O[:, 0] - 1) * 1e4
combo = leg1 - leg2 - 2 * cost(O[:, 0])
other = is_fri & ~third
r = {}
for per, yrs in (("D", DES), ("C", CON)):
    m = np.isin(YR, yrs); r[per] = diff_t(combo[third & m], combo[other & m])
py = [diff_t(combo[third & (YR == y)], combo[other & (YR == y)])[0] for y in CON]
lines.append(f"G1 third-Friday reversal: expiry Fridays {third.sum()} | mean combo (bp) expiry {np.nanmean(combo[third]):+.1f}, other Fridays {np.nanmean(combo[other]):+.1f}"
             f" | overnight leg expiry {np.nanmean(leg1[third]):+.1f} vs {np.nanmean(leg1[other]):+.1f}; intraday leg {np.nanmean(leg2[third]):+.1f} vs {np.nanmean(leg2[other]):+.1f}")
verdict("G1 expiry minus other Fridays (bp, net)", *r["D"], *r["C"], py)

# ---- G2 agreement rule
r1 = (C[:, 29] / prev_close - 1); r2 = (C[:, 359] / prev_close - 1)
side = np.where((r1 > 0) & (r2 > 0), 1, np.where((r1 < 0) & (r2 < 0), -1, 0))
lh = (C[:, 389] / C[:, 359] - 1) * 1e4; net = side * lh - cost(C[:, 359])
res = {per: tstat(net[(side != 0) & np.isin(YR, yrs)]) for per, yrs in (("D", DES), ("C", CON))}
py = [tstat(net[(side != 0) & (YR == y)])[0] for y in CON]
lines.append(f"\nG2 agreement rule: trades {int((side != 0).sum())} of {D} days ({100 * (side != 0).mean():.0f}%) | always-long last half hour on those days "
             f"{np.nanmean(lh[side != 0]):+.2f} bp gross")
verdict("G2 net bp per trade", res["D"][0], res["D"][1], res["C"][0], res["C"][1], py)

# ---- Noise Area (paper's base strategy, 30-minute marks, 1x, net) for G3 / G4
mv = np.abs(C / O[:, :1] - 1); SIG = np.full(C.shape, np.nan)
for i in range(14, D):
    SIG[i] = mv[i - 14:i].mean(0)
UB = np.maximum(O[:, :1], prev_close[:, None]) * (1 + SIG); LB = np.minimum(O[:, :1], prev_close[:, None]) * (1 - SIG)
V = G["volume"]; TP = (G["high"] + G["low"] + C) / 3; VW = np.cumsum(TP * V, 1) / np.maximum(np.cumsum(V, 1), 1)
marks = list(range(29, 360, 30))
na = np.full(D, np.nan)
for i in range(15, D):
    pos, ent, tot = 0, 0.0, 0.0
    for j in marks:
        c = C[i, j]
        if pos == 1 and c < max(UB[i, j], VW[i, j]):
            tot += (O[i, j + 1] / ent - 1) * 1e4 - cost(ent); pos = 0
        elif pos == -1 and c > min(LB[i, j], VW[i, j]):
            tot += -(O[i, j + 1] / ent - 1) * 1e4 - cost(ent); pos = 0
        if pos == 0:
            if c > UB[i, j]:
                pos, ent = 1, O[i, j + 1]
            elif c < LB[i, j]:
                pos, ent = -1, O[i, j + 1]
    if pos:
        tot += pos * (C[i, -1] / ent - 1) * 1e4 - cost(ent)
    na[i] = tot
lines.append(f"\nNoise Area base strategy (net bp/day): DESIGN {tstat(na[np.isin(YR, DES)])[0]:+.2f} | CONFIRM {tstat(na[np.isin(YR, CON)])[0]:+.2f}")
# G3 RSI(5) of daily closes at t-1
dc = pd.Series(C[:, -1]); dd = dc.diff(); up = dd.clip(lower=0).ewm(alpha=1 / 5, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / 5, adjust=False).mean()
rsi_prev = np.r_[np.nan, (100 * up / (up + dn)).values[:-1]]
lo_c, hi_c = np.nanpercentile(rsi_prev[np.isin(YR, DES)], [100 / 3, 200 / 3])
res = {per: diff_t(na[(rsi_prev <= lo_c) & np.isin(YR, yrs)], na[(rsi_prev >= hi_c) & np.isin(YR, yrs)]) for per, yrs in (("D", DES), ("C", CON))}
py = [diff_t(na[(rsi_prev <= lo_c) & (YR == y)], na[(rsi_prev >= hi_c) & (YR == y)])[0] for y in CON]
verdict(f"G3 low-RSI5 minus high-RSI5 days (cuts {lo_c:.0f} / {hi_c:.0f})", res["D"][0], res["D"][1], res["C"][0], res["C"][1], py)
# G4 VIX at open, weekday
vx = pd.read_csv(VIXF); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vopen = vx.set_index("d").OPEN.reindex(DAYS).values
lo_v, hi_v = np.nanpercentile(vopen[np.isin(YR, DES)], [100 / 3, 200 / 3])
res = {per: diff_t(na[(vopen >= hi_v) & np.isin(YR, yrs)], na[(vopen <= lo_v) & np.isin(YR, yrs)]) for per, yrs in (("D", DES), ("C", CON))}
py = [diff_t(na[(vopen >= hi_v) & (YR == y)], na[(vopen <= lo_v) & (YR == y)])[0] for y in CON]
verdict(f"G4a high-VIX minus low-VIX days (cuts {lo_v:.1f} / {hi_v:.1f})", res["D"][0], res["D"][1], res["C"][0], res["C"][1], py)
wd = dates.weekday.values; late, early = wd >= 2, wd <= 1
res = {per: diff_t(na[late & np.isin(YR, yrs)], na[early & np.isin(YR, yrs)]) for per, yrs in (("D", DES), ("C", CON))}
py = [diff_t(na[late & (YR == y)], na[early & (YR == y)])[0] for y in CON]
verdict("G4b Wed-Fri minus Mon-Tue", res["D"][0], res["D"][1], res["C"][0], res["C"][1], py)

# ---- G5 ES overnight drift 02:00-03:00 New York
E = pd.read_parquet(ESF, columns=["ts", "symbol", "close", "volume"])
ts = pd.to_datetime(E.ts, utc=True).dt.tz_convert("America/New_York"); E["date"] = ts.dt.strftime("%Y-%m-%d"); E["hm"] = ts.dt.hour * 60 + ts.dt.minute
E = E[(E.date >= "2016-01-01") & (E.date <= "2023-12-31") & (E.hm >= 119) & (E.hm <= 180)]
front = E.groupby(["date", "symbol"]).volume.sum().reset_index().sort_values("volume").drop_duplicates("date", keep="last")
E = E.merge(front[["date", "symbol"]], on=["date", "symbol"])
p2 = E[E.hm == 119].set_index("date").close; p3 = E[E.hm == 179].set_index("date").close     # closes of the 01:59 and 02:59 bars
j = p2.index.intersection(p3.index); ret = ((p3[j] / p2[j] - 1) * 1e4).values; tick = (0.25 / p2[j] * 1e4).values; yrs_es = np.array([d[:4] for d in j])
net = ret - tick
res = {per: tstat(net[np.isin(yrs_es, yrs)]) for per, yrs in (("D", DES), ("C", CON))}
py = [tstat(net[yrs_es == y])[0] for y in CON]
lines.append(f"\nG5 ES overnight drift: nights {len(j)} | gross mean {ret.mean():+.2f} bp (DESIGN {ret[np.isin(yrs_es, DES)].mean():+.2f}, CONFIRM {ret[np.isin(yrs_es, CON)].mean():+.2f}) | one tick ~{tick.mean():.2f} bp")
verdict("G5 net bp per night", res["D"][0], res["D"][1], res["C"][0], res["C"][1], py)
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer4G_report.txt"), "w", encoding="utf-8").write(txt)
