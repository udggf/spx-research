"""Engulfing (吞没) measurement - PREREG_2026-11-21_engulfing.md. Definition identical to engulfing_v2.py (Nison ch. 4 + ch. 15).
python -I engulfing_measure.py <spy_1m_2016_2023.parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PARQ, OUT = sys.argv[1], sys.argv[2]
NM = 390
A = pd.read_parquet(PARQ); A["d"] = A["d"].astype(str)
cnt = A.groupby("d").m.agg(["max", "size"])
DAYS = np.array(sorted(cnt[(cnt["max"] == 959) & (cnt["size"] >= 300)].index)); D = len(DAYS)
A = A[A.d.isin(DAYS)]; di = {d: i for i, d in enumerate(DAYS)}
G = {}
for c in ("open", "high", "low", "close", "volume"):
    g = np.full((D, NM), np.nan); g[A.d.map(di).values, A.m.values - 570] = A[c].values
    G[c] = pd.DataFrame(g.T).ffill().bfill().values.T if c != "volume" else np.nan_to_num(g)
YEAR = np.array([d[:4] for d in DAYS])
TF_ENDS = {"1m": list(range(NM)), "15m": list(range(14, NM, 15)), "1h": list(range(59, 360, 60)) + [389],
           "4h": [239, 389], "daily": [389]}
N_OF = {"1m": 5, "15m": 5, "1h": 4, "4h": 3, "daily": 3}
DESIGN = [str(y) for y in range(2016, 2020)]; CONFIRM = [str(y) for y in range(2020, 2024)]
print(f"days {D}: {DAYS[0]} .. {DAYS[-1]}", flush=True)


def slot_median(x):
    out = np.full(x.shape, np.nan)
    for i in range(20, D):
        out[i] = np.median(x[i - 20:i], 0)
    return out


def layer1_state(h, l, c, N):
    n = len(h); piv = []
    for i in range(N, n - N):
        if h[i] > h[i - N:i].max() and h[i] >= h[i + 1:i + N + 1].max():
            piv.append((i + N, "H", h[i]))
        if l[i] < l[i - N:i].min() and l[i] <= l[i + 1:i + N + 1].min():
            piv.append((i + N, "L", l[i]))
    piv.sort(); Hs, Ls, j, cur = [], [], 0, 0; st = np.zeros(n, int)
    for t in range(n):
        while j < len(piv) and piv[j][0] <= t:
            (Hs if piv[j][1] == "H" else Ls).append(piv[j][2]); j += 1
        a = 0
        if len(Hs) >= 2 and len(Ls) >= 2:
            a = 1 if (Hs[-1] > Hs[-2] and Ls[-1] > Ls[-2]) else -1 if (Hs[-1] < Hs[-2] and Ls[-1] < Ls[-2]) else 0
        if Hs and c[t] > Hs[-1]:
            cur = 1
        elif Ls and c[t] < Ls[-1]:
            cur = -1
        st[t] = (2 if a == 1 else 1) if cur == 1 else (-2 if a == -1 else -1) if cur == -1 else 0
    return st


def frames(tf):
    ends = TF_ENDS[tf]; starts = [0] + [e + 1 for e in ends[:-1]]; nb = len(ends)
    o = G["open"][:, starts].ravel(); c = G["close"][:, ends].ravel()
    h = np.stack([G["high"][:, s:e + 1].max(1) for s, e in zip(starts, ends)], 1).ravel()
    l = np.stack([G["low"][:, s:e + 1].min(1) for s, e in zip(starts, ends)], 1).ravel()
    v = np.stack([G["volume"][:, s:e + 1].sum(1) for s, e in zip(starts, ends)], 1)
    rv = (v / slot_median(v)).ravel()
    day = np.repeat(np.arange(D), nb); yr = YEAR[day]
    st = layer1_state(h, l, c, N_OF[tf])
    bh, bl = np.maximum(o, c), np.minimum(o, c)
    pbh, pbl = np.r_[np.nan, bh[:-1]], np.r_[np.nan, bl[:-1]]
    bull, bear = c > o, c < o
    pbull, pbear = np.r_[False, bull[:-1]], np.r_[False, bear[:-1]]
    covers = (bh > pbh) & (bl < pbl)
    pst = np.r_[0, st[:-1]]
    sb, ss = pbear & bull & covers, pbull & bear & covers
    BE, SE = sb & (pst < 0), ss & (pst > 0)
    NB, NS = sb & ~(pst < 0), ss & ~(pst > 0)
    heavier = rv > np.r_[np.nan, rv[:-1]]
    valid = np.isfinite(rv) & (day >= 20)
    fwd = {}
    for K in (1, 3, 6):
        f = np.full(c.shape, np.nan); f[:-K] = c[K:] / c[:-K] - 1
        if tf in ("1m", "15m"):
            f[:-K][day[K:] != day[:-K]] = np.nan
        fwd[K] = f
    return dict(BE=BE & valid, SE=SE & valid, NB=NB & valid, NS=NS & valid, heavier=heavier, day=day, yr=yr, fwd=fwd, valid=valid)


def cases(F, kind, K, years, extra=None):
    """DataFrame of hits relative to the direction baseline for engulfing kind 'E' (with trend) or 'N' (shape without trend)."""
    out = []
    for sgn, key in ((1, "BE" if kind == "E" else "NB"), (-1, "SE" if kind == "E" else "NS")):
        m = F[key] & np.isin(F["yr"], years) & np.isfinite(F["fwd"][K])
        if extra is not None:
            m &= extra
        f = F["fwd"][K][m]
        hit = np.where(f * sgn > 0, 1.0, np.where(f == 0, 0.5, 0.0))
        out.append(pd.DataFrame({"day": F["day"][m], "yr": F["yr"][m], "hit": hit, "sgn": sgn}))
    df = pd.concat(out)
    # baseline: share of ALL bars in the same years moving in that direction over K
    allm = F["valid"] & np.isin(F["yr"], years) & np.isfinite(F["fwd"][K])
    fa = F["fwd"][K][allm]
    base = {1: np.mean(np.where(fa > 0, 1.0, np.where(fa == 0, 0.5, 0.0))), -1: np.mean(np.where(fa < 0, 1.0, np.where(fa == 0, 0.5, 0.0)))}
    df["edge"] = df.hit - df.sgn.map(base)
    return df, base


def tday(x):
    g = x.groupby("day").edge.mean()
    return 100 * x.edge.mean(), g.mean() / (g.std(ddof=1) + 1e-12) * np.sqrt(len(g)) if len(g) > 2 else np.nan


def welch(a, b):
    if len(a) < 30 or len(b) < 30:
        return np.nan, np.nan
    ga, gb = a.groupby("day").hit.mean(), b.groupby("day").hit.mean()
    d_ = 100 * (a.hit.mean() - b.hit.mean()); se = 100 * np.sqrt(ga.var(ddof=1) / len(ga) + gb.var(ddof=1) / len(gb))
    return d_, d_ / se if se > 0 else np.nan


lines = ["ENGULFING (吞没) - SPY 2016-2023 (PREREG_2026-11-21_engulfing.md)",
         "edge = % of engulfing cases followed by a move in the engulfing direction, minus the share of ALL candles moving that way",
         "(removes SPY's upward drift). Verdict horizon = 3 candles. DESIGN 2016-2019 chooses, CONFIRM 2020-2023 checks once.", ""]
SEL = {"C1": [], "C2": []}
RES = {}
for tf in TF_ENDS:
    print(f"running {tf} ...", flush=True)
    F = frames(tf); RES[tf] = F
    lines.append(f"==================== {tf} ====================")
    for per, yrs in (("DESIGN 2016-19", DESIGN),):
        for K in (1, 3, 6):
            e, base = cases(F, "E", K, yrs); n_, _ = cases(F, "N", K, yrs)
            ed, te = tday(e); nd, tn = tday(n_)
            lines.append(f"  {per} K={K}: engulfing {len(e):6d} cases, right {100 * e.hit.mean():5.1f}% (baseline up {100 * base[1]:.1f}% / down {100 * base[-1]:.1f}%) "
                         f"edge {ed:+5.1f} pts (t {te:+4.1f}) | shape WITHOUT trend {len(n_):6d}: edge {nd:+5.1f} (t {tn:+4.1f})")
        e3, _ = cases(F, "E", 3, DESIGN); ed, te = tday(e3)
        if len(e3) >= 30 and ed >= 3 and te >= 2:
            SEL["C1"].append(tf)
        hv = F["heavier"]
        a, _ = cases(F, "E", 3, DESIGN, extra=hv); b, _ = cases(F, "E", 3, DESIGN, extra=~hv)
        d_, t_ = welch(a, b)
        lines.append(f"  DESIGN K=3 volume (ch. 15): heavier 2nd candle {len(a):6d} right {100 * a.hit.mean():5.1f}% | not heavier {len(b):6d} right "
                     f"{100 * b.hit.mean():5.1f}% | diff {d_:+5.1f} pts (t {t_:+4.1f})")
        if np.isfinite(d_) and d_ >= 3 and t_ >= 2:
            SEL["C2"].append(tf)
    lines.append("")
lines.append(f"SELECTED ON DESIGN 2016-2019: C1 (engulfing edge) {SEL['C1'] or 'none'} | C2 (heavier volume helps) {SEL['C2'] or 'none'}")
lines.append("\n==================== CONFIRM 2020-2023 (only selected timeframes) ====================")
if not SEL["C1"] and not SEL["C2"]:
    lines.append("  nothing selected on DESIGN -> both claims FAIL; CONFIRM years not looked at.")
for tf in SEL["C1"]:
    F = RES[tf]; e, _ = cases(F, "E", 3, CONFIRM); ed, te = tday(e)
    py = [tday(e[e.yr == y])[0] for y in CONFIRM]; pos = sum(x > 0 for x in py)
    ok = ed >= 3 and te >= 2.33 and pos >= 3
    lines.append(f"  C1 {tf}: {len(e)} cases, edge {ed:+.1f} pts (t {te:+.2f}); by year " + " ".join(f"{y} {x:+.1f}" for y, x in zip(CONFIRM, py))
                 + f" -> {'CONFIRMED' if ok else 'NOT CONFIRMED'}")
for tf in SEL["C2"]:
    F = RES[tf]; hv = F["heavier"]
    a, _ = cases(F, "E", 3, CONFIRM, extra=hv); b, _ = cases(F, "E", 3, CONFIRM, extra=~hv); d_, t_ = welch(a, b)
    py = []
    for y in CONFIRM:
        ay, by = a[a.yr == y], b[b.yr == y]; py.append(100 * (ay.hit.mean() - by.hit.mean()))
    pos = sum(x > 0 for x in py); ok = d_ >= 3 and t_ >= 2.33 and pos >= 3
    lines.append(f"  C2 {tf}: heavier {len(a)} vs not {len(b)}: diff {d_:+.1f} pts (t {t_:+.2f}); by year " + " ".join(f"{y} {x:+.1f}" for y, x in zip(CONFIRM, py))
                 + f" -> {'CONFIRMED' if ok else 'NOT CONFIRMED'}")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "engulfing_report.txt"), "w", encoding="utf-8").write(txt)
