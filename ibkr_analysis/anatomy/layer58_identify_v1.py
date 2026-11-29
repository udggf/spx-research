"""Layers 5 and 8 identification. PREREG_2026-11-22_layer5-8-identification-v1.md. Owner's rule is confidential and stays local.
python -I layer58_identify_v1.py <panel parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402
from nison_patterns import detect as nison_detect  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); OUT = sys.argv[2]; G = P.G; rng = np.random.default_rng(22)
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
B = P.bars("15m"); H = P.bars("1h"); n = B["n"]
o, h, l, c, atr, yr = B["o"], B["h"], B["l"], B["c"], B["atr"], B["yr"]
s = pd.Series(c); ma, sd = s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values
d_ = s.diff(); up = d_.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
rsi = (100 * up / (up + dn)).values
hh, ll = pd.Series(h).rolling(21).max().values, pd.Series(l).rolling(21).min().values
mid = pd.Series(np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values
hs = pd.Series(H["c"]).diff(); hu = hs.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); hd = (-hs.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
hrsi = (100 * hu / (hu + hd)).values; j = np.searchsorted(H["key"], B["key"], side="right") - 1; hr = np.where(j >= 0, hrsi[np.clip(j, 0, None)], np.nan)
bear = (c > ma + 2 * sd) & (rsi > 80) & (mid > 80) & (hr > 80); bull = (c < ma - 2 * sd) & (rsi < 25) & (mid < 20) & (hr < 25)
S1 = [(k, 1) for k in np.where(bull)[0]] + [(k, -1) for k in np.where(bear)[0]]
# S2: pooled passing 15m reversal candles + Crabel upthrust / spring
F = nison_detect(o, h, l, c, B["st"])
codes = {"HAM": 1, "SS": -1, "SE": -1, "DCC": -1, "PRC": 1, "DJS_T": -1, "DJS_B": 1, "HX_B": 1, "CA_B": 1, "CA_S": -1}
s2 = {}
for cd, d in codes.items():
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
isH, isL = np.zeros(n, bool), np.zeros(n, bool); pv = np.full(n, np.nan)
for known, i, kind, p in B["piv"]:
    (isH if kind == "H" else isL)[i] = True; pv[i] = p
Cm, Hm, Lm, Om = G["close"], G["high"], G["low"], G["open"]
SW = pd.DataFrame([(B["day"][kn], B["endm"][kn], kind, p) for kn, i, kind, p in B["piv"]], columns=["day", "m", "kind", "px"])
SWd = {k: g for k, g in SW.groupby("day")}
# baselines over every minute 09:31-15:00 (same day)
mins = np.arange(1, 330)
f30 = Cm[:, mins + 30] - Cm[:, mins]; f60 = Cm[:, mins + 60] - Cm[:, mins]
Y = np.repeat(P.YEAR[:, None], len(mins), 1)
base = {"down30": (f30 < 0, Y), "up30": (f30 > 0, Y), "notup60": (f60 <= 0, Y), "notdown60": (f60 >= 0, Y)}


def build(sigs):
    rows = []
    for k, d in sigs:
        i, e = B["day"][k], B["endm"][k]
        if e >= 380 or k + 4 >= n or not np.isfinite(atr[k]):
            continue
        true_rev = any((isH if d < 0 else isL)[k + dk] for dk in range(4))
        conf = any(B["day"][k + dk] == i and ((c[k + dk] < l[k]) if d < 0 else (c[k + dk] > h[k])) for dk in (1, 2, 3))
        p0 = Cm[i, e]; t_end = min(e + 90, 389)
        # L5-2 structural stop at the signal candle's extreme (and +0.5 ATR)
        stop = h[k] if d < 0 else l[k]; stop2 = stop - d * 0.5 * atr[k]
        path_hi, path_lo = Hm[i, e + 1:t_end + 1], Lm[i, e + 1:t_end + 1]
        hitm = np.where(path_hi >= stop)[0] if d < 0 else np.where(path_lo <= stop)[0]
        hit2 = (path_hi >= stop2).any() if d < 0 else (path_lo <= stop2).any()
        st_hit = len(hitm) > 0
        after = np.nan
        if st_hit:
            tm = e + 1 + hitm[0]
            if tm + 30 <= 389:
                after = float((Cm[i, tm + 30] > stop) if d < 0 else (Cm[i, tm + 30] < stop))     # kept going against the trade
        # L8-2 trailing exit (layer58_owner TRAIL)
        tstop = stop; g = SWd.get(i); tr_exit = None
        for t in range(e + 1, 390):
            if g is not None:
                for px_ in g[(g.m == t) & (g.kind == ("L" if d > 0 else "H"))].px:
                    tstop = max(tstop, px_) if d > 0 else min(tstop, px_)
            if (d > 0 and Lm[i, t] <= tstop) or (d < 0 and Hm[i, t] >= tstop):
                tr_exit = (t, tstop); break
        trail_over = np.nan
        if tr_exit and tr_exit[0] + 60 <= 389 and tr_exit[0] > e + 15:   # only exits after at least one candle (a real trail)
            t, px = tr_exit; trail_over = float((Cm[i, t + 60] <= px) if d > 0 else (Cm[i, t + 60] >= px))
        # L8-3 Crabel clock
        t10 = min(e + 10, 389); not_prof = d * (Cm[i, t10] - p0) <= 0; loser90 = d * (Cm[i, t_end] - p0) <= 0
        # info: time exits share of the 90-min best
        best = (d * (path_hi - p0)).max() if d > 0 else (d * (path_lo - p0)).max()
        best = max(best, 1e-9); share = {m_: d * (Cm[i, min(e + m_, 389)] - p0) / best for m_ in (30, 60, 90)}
        # info: entry distance from the true extreme
        ext = np.nan
        for dk in range(4):
            if np.isfinite(pv[k + dk]) and (isH if d < 0 else isL)[k + dk]:
                ext = pv[k + dk]; break
        e1 = Om[i, min(e + 1, 389)]; dist = lambda px: abs(px - ext) / atr[k] if np.isfinite(ext) else np.nan
        cfc = np.nan
        for dk in (1, 2, 3):
            if B["day"][k + dk] == i and ((c[k + dk] < l[k]) if d < 0 else (c[k + dk] > h[k])):
                cfc = c[k + dk]; break
        rows.append(dict(yr=P.YEAR[i], d=d, true=true_rev, conf=conf, st_hit=st_hit, hit2=hit2, after=after, trail_over=trail_over,
                         not_prof=not_prof, loser90=loser90, sh30=share[30], sh60=share[60], sh90=share[90],
                         dE0=dist(p0), dE1=dist(e1), dE2=dist(cfc) if np.isfinite(cfc) else np.nan))
    return pd.DataFrame(rows)


def z2(a, na, b, nb):
    p = (a + b) / (na + nb); se = np.sqrt(p * (1 - p) * (1 / na + 1 / nb)); return (a / na - b / nb) / se if se > 0 and na and nb else np.nan


def gate(name, x_by, ref_by, years_x, years_ref):
    """x_by / ref_by: functions(yrs) -> boolean arrays (claimed rate) for the item and its comparison."""
    out = []; ok = True
    for per, yrs in (("2016-19", DES), ("2020-23", CON)):
        a, b = x_by(yrs), ref_by(yrs)
        z = z2(a.sum(), len(a), b.sum(), len(b)); out.append(f"{per}: {100 * a.mean():.1f}% (n {len(a)}) vs {100 * b.mean():.1f}% (z {z:+.1f})")
        ok &= len(a) >= 30 and a.mean() > b.mean() and z >= 2
    ys = [y for y in DES + CON if len(x_by([y])) >= 5]; good = sum(x_by([y]).mean() > ref_by([y]).mean() for y in ys)
    ok &= good >= 0.75 * max(len(ys), 1)
    return f"  {name}: " + " | ".join(out) + f" | years {good}/{len(ys)} -> {'PASS' if ok else 'FAIL'}"


lines = ["LAYERS 5 AND 8 - IDENTIFICATION (does each part of the trade plan do what it claims?)", ""]
for setname, sigs in (("S1 OWNER'S REVERSAL RULE (15m)", S1), ("S2 POOLED PASSING 15m REVERSAL CANDLES + CRABEL UPTHRUST / SPRING", S2)):
    T = build(sigs); lines.append(f"== {setname}: {len(T)} signals | true reversals {100 * T.true.mean():.0f}%")
    sel = lambda m, yrs: T[m & T.yr.isin(yrs)]
    lines.append(gate("L5-1 confirmed signals are true reversals more often (vs all signals)",
                      lambda yrs: sel(T.conf, yrs).true.values, lambda yrs: sel(T.true == T.true, yrs).true.values, None, None))
    lines.append(gate("L5-2 signal-extreme stop is hit more on FALSE signals than on TRUE reversals",
                      lambda yrs: sel(~T.true, yrs).st_hit.values, lambda yrs: sel(T.true, yrs).st_hit.values, None, None))
    lines.append(f"     [info] stopped within 90 min: true reversals {100 * T[T.true].st_hit.mean():.0f}%, false {100 * T[~T.true].st_hit.mean():.0f}% | "
                 f"stop 0.5 ATR further: true {100 * T[T.true].hit2.mean():.0f}%, false {100 * T[~T.true].hit2.mean():.0f}%")
    for dd, bk in ((1, "down30"), (-1, "up30")):
        pass
    def after_by(yrs):
        x = sel(T.after.notna(), yrs); return x.after.values.astype(bool)
    def after_ref(yrs):
        m = np.isin(Y, yrs); x = sel(T.after.notna(), yrs)
        # direction-matched every-minute base: long stopped -> 'down30', short stopped -> 'up30'
        wl = (x.d > 0).mean() if len(x) else 0.5
        dn_, up_ = base["down30"][0][m], base["up30"][0][m]
        k_ = 20000; return np.r_[rng.choice(dn_, int(k_ * wl)), rng.choice(up_, k_ - int(k_ * wl))]
    lines.append(gate("L8-1 after a stop-out price keeps going against the trade (30 min, vs every minute)", after_by, after_ref, None, None))
    def trail_by(yrs):
        x = sel(T.trail_over.notna(), yrs); return x.trail_over.values.astype(bool)
    def trail_ref(yrs):
        m = np.isin(Y, yrs); x = sel(T.trail_over.notna(), yrs); wl = (x.d > 0).mean() if len(x) else 0.5
        k_ = 20000; return np.r_[rng.choice(base["notup60"][0][m], int(k_ * wl)), rng.choice(base["notdown60"][0][m], k_ - int(k_ * wl))]
    lines.append(gate("L8-2 after a trailing exit the favourable move is over (60 min, vs every minute)", trail_by, trail_ref, None, None))
    lines.append(gate("L8-3 Crabel clock: not in profit at 10 min -> loser at 90 min (vs all trades)",
                      lambda yrs: sel(T.not_prof, yrs).loser90.values, lambda yrs: sel(T.true == T.true, yrs).loser90.values, None, None))
    lines.append(f"     [info, no claim] time exits, median share of the 90-min best price reached: T30 {T.sh30.median():.2f}, T60 {T.sh60.median():.2f}, T90 {T.sh90.median():.2f}")
    lines.append(f"     [info] distance from the true extreme (median ATR, true reversals): signal close {T.dE0.median():.2f}, next open {T.dE1.median():.2f}, "
                 f"confirmation close {T.dE2.median():.2f}")
    lines.append("")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer58_identify_v1_report.txt"), "w", encoding="utf-8").write(txt)
