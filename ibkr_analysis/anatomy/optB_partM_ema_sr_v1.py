"""OPT-B Part M: EMAs as moving support and resistance, and on the dip-buy rule (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part M). Laptop.
python -I optB_partM_ema_sr_v1.py <anatomy dir>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A = sys.argv[1]; OUTD = os.path.join(A, "optB_out_v1"); CUT = "2026-07-09"; COMM = 0.009
PER = (("P1 1994-2007", "1994-01-01", "2007-12-31"), ("P2 2008-2015", "2008-01-01", "2015-12-31"),
       ("P3 2016-2023", "2016-01-01", "2023-12-31"), ("P4 2024-Jul 2026", "2024-01-01", CUT))
PN = [p[0] for p in PER]
P = lambda *a: print(*a, flush=True)  # noqa: E731
S = pd.read_csv(os.path.join(OUTD, "stitched_daily.csv")); dvf = pd.read_csv(os.path.join(OUTD, "stitched_div.csv"))
d = S.date.astype(str).str[:10].values; n = len(S); o, h, l, c = (S[k].values.astype(float) for k in ("open", "high", "low", "close"))
Dv = np.zeros(n)
for e, am in zip(dvf.ex_date, dvf.amount):
    k = int(np.searchsorted(d, e))
    if k < n:
        Dv[k] += am
ac = np.empty(n); ac[0] = c[0]
for k in range(1, n):
    ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
fac = ac / c; ah, al = h * fac, l * fac; cumDv = np.cumsum(Dv)


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


nz = lambda x, v: np.nan_to_num(x, nan=v)  # noqa: E731
EL = (8, 20, 60, 120, 250)
EMA = {L: pd.Series(ac).ewm(span=L, adjust=False).mean().values for L in EL}
for L in EL:
    EMA[L][:L] = np.nan                                         # no reading before the EMA has L days of data
pc = shift(ac, 1); per_idx = {nm: (int(np.argmax(d >= lo)), int(np.where(d <= hi)[0][-1])) for nm, lo, hi in PER}

# ---------------- M-a identification
DEL = (-0.04, -0.03, -0.02, -0.015, -0.01, 0.01, 0.015, 0.02, 0.03, 0.04)


def sr_stats(level, t0, t1, kind):
    lv = level; prev = shift(lv, 1)
    if kind == "support":
        ev = (pc > prev) & (al <= lv)
        good = ac >= lv
    else:
        ev = (pc < prev) & (ah >= lv)
        good = ac <= lv
    idx = np.flatnonzero(ev[t0:t1 - 5] & np.isfinite(lv[t0:t1 - 5]) & np.isfinite(prev[t0:t1 - 5])) + t0
    if len(idx) < 20:
        return None
    g = good[idx]
    kept = np.array([np.all(ac[i + 1:i + 6] > lv[i + 1:i + 6]) if kind == "support" else np.all(ac[i + 1:i + 6] < lv[i + 1:i + 6]) for i in idx])
    f5 = ac[idx + 5] / ac[idx] - 1
    return dict(events=int(len(idx)), held=round(float(g.mean() * 100), 1), kept=round(float(kept[g].mean() * 100), 1) if g.any() else None,
                f5_held=round(float(f5[g].mean() * 100), 3) if g.any() else None, f5_broke=round(float(f5[~g].mean() * 100), 3) if (~g).any() else None)


RES = {"identification": {}}
P("M-a: does each EMA act as support / resistance better than nearby non-EMA levels? (held% = closed on the right side that day; kept% = next 5 closes stayed on that side, of the held)")
for kind in ("support", "resistance"):
    P(f"\n  {kind.upper()}")
    for L in EL:
        line = []; RES["identification"].setdefault(kind, {})[L] = {}
        for nm in PN:
            t0, t1 = per_idx[nm]; s = sr_stats(EMA[L], t0, t1, kind)
            pl = [sr_stats(EMA[L] * (1 + dl), t0, t1, kind) for dl in DEL]; pl = [x for x in pl if x]
            if s is None or not pl:
                line.append(f"{nm[:2]} n/a"); continue
            ph = max(x["held"] for x in pl); pk = max(x["kept"] or 0 for x in pl)
            ok = s["held"] > ph and (s["kept"] or 0) > pk
            RES["identification"][kind][L][nm] = dict(ema=s, placebo_best_held=ph, placebo_best_kept=pk, placebo_median_held=float(np.median([x["held"] for x in pl])),
                                                       placebo_median_kept=float(np.median([x["kept"] or 0 for x in pl])), acts=bool(ok))
            line.append(f"{nm[:2]} n {s['events']:3d} held {s['held']:4.1f}% (placebo median {np.median([x['held'] for x in pl]):4.1f}, best {ph:4.1f}) kept {s['kept']}% (placebo median {np.median([x['kept'] or 0 for x in pl]):4.1f}, best {pk:4.1f}) {'ACTS' if ok else '-'}")
        P(f"   EMA{L:<3d} " + "\n           ".join(line))

# ---------------- M-b on the dip-buy
r2 = rsi(ac, 2); cum = r2 + shift(r2, 1); sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
rtr = ac / shift(ac, 1) - 1; mu252 = pd.Series(rtr).rolling(252, min_periods=200).mean().values
book = (nz(cum, 1e9) < 35) & (nz(ac - sma200, -1) > 0); ex5 = nz(ac - sma5, -1) > 0
held_any = np.zeros(n, bool); broke_slow = np.zeros(n, bool); broke_fast = np.zeros(n, bool); held_slow = np.zeros(n, bool)
for L in EL:
    e = EMA[L]; pe = shift(e, 1); was_above = nz(pc - pe, -1) > 0
    held = was_above & (al <= e) & (ac >= e); broke = was_above & (ac < e)
    held_any |= nz(held, 0).astype(bool)
    if L >= 60:
        broke_slow |= nz(broke, 0).astype(bool); held_slow |= nz(held, 0).astype(bool)
    else:
        broke_fast |= nz(broke, 0).astype(bool)


def nearest_below(t, Ls):
    cand = [(ac[t] - EMA[L][t], L) for L in Ls if np.isfinite(EMA[L][t]) and EMA[L][t] < ac[t]]
    return min(cand)[1] if cand else None


def run(lo, hi, mask, exitLs=None):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); yrs = (pd.Timestamp(d[t1]) - pd.Timestamp(d[t0])).days / 365.25
    eq, pk, mdd, pos, T = 1.0, 1.0, 0.0, None, []
    for t in range(t0, t1 + 1):
        done = False
        if pos is not None and t > pos[0]:
            i, sL = pos; why = "close>SMA5" if ex5[t] else ("support failed" if (sL is not None and ac[t] < EMA[sL][t]) else None)
            if why:
                raw = (c[t] + cumDv[t] - cumDv[i] - c[i] - COMM) / c[i]; eq = eq0 * (1 + raw); pk = max(pk, eq); mdd = max(mdd, 1 - eq / pk)
                T.append(dict(entry=d[i], exit=d[t], raw=raw, exc=raw - (t - i) * mu252[i], why=why, i=i)); pos = None; done = True
            else:
                v = eq0 * ac[t] / ac[i]; pk = max(pk, v); mdd = max(mdd, 1 - v / pk)
        if pos is None and not done and mask[t] and t < t1:
            pos = (t, nearest_below(t, exitLs) if exitLs else None); eq0 = eq
    D = pd.DataFrame(T)
    return dict(trades=int(len(D)), mean=round(float(D.raw.mean() * 100), 3), E=round(float(D.exc.sum() * 100 / yrs), 2), cagr=round((eq ** (1 / yrs) - 1) * 100, 2),
                drop=round(mdd * 100, 1), worst=round(float(D.raw.min() * 100), 2), extra_exits=int((D.why == "support failed").sum())), D


BK = pd.concat([run(lo, hi, book)[1].assign(per=nm) for nm, lo, hi in PER])
cls = np.where(broke_slow[BK.i.values], "broke the 60/120/250 EMA", np.where(held_any[BK.i.values], "held at an EMA support", np.where(broke_fast[BK.i.values], "broke only the 8/20 EMA", "no EMA contact")))
BK["cls"] = cls
P("\nM-b: the book rule's trades by what the signal day did at the EMAs (all four periods; per period in brackets: n / mean %)")
RES["classes"] = {}
for k, g in BK.groupby("cls"):
    per = " | ".join(f"{p[:2]} {len(gg)} / {gg.raw.mean() * 100:+.2f}" for p, gg in g.groupby("per"))
    RES["classes"][k] = dict(trades=int(len(g)), mean=round(float(g.raw.mean() * 100), 3), winners=round(float((g.raw > 0).mean() * 100), 1))
    P(f"   {k:28s} trades {len(g):3d} | winners {(g.raw > 0).mean() * 100:4.0f}% | mean {g.raw.mean() * 100:+.2f}% | worst {g.raw.min() * 100:+.2f}%   ({per})")

LINES = (("M0 book rule", book, None), ("M1 skip if the close broke the 60/120/250 EMA", book & ~broke_slow, None), ("M2 buy only if the dip held at an EMA", book & held_any, None),
         ("M3 sell when the nearest EMA support (20/60/120/250) fails", book, (20, 60, 120, 250)), ("M4 sell when the nearest EMA support (60/120/250) fails", book, (60, 120, 250)))
RES["lines"] = {}; ALLT = {}
for lab, mask, xl in LINES:
    RES["lines"][lab] = {}; ALLT[lab] = []
    P(f"\n{lab}")
    for nm, lo, hi in PER:
        s, D = run(lo, hi, mask, xl); RES["lines"][lab][nm] = s; ALLT[lab].append(D)
        P(f"   {nm:18s} trades {s['trades']:3d} | mean {s['mean']:+.2f}% | edge a year {s['E']:+5.2f} | CAGR {s['cagr']:+5.2f}% | largest drop {s['drop']:5.1f}% | worst {s['worst']:+6.2f}% | support exits {s['extra_exits']}")
base = RES["lines"]["M0 book rule"]; BKALL = pd.concat(ALLT["M0 book rule"])
P("\nREADING (fixed): better = edge a year above the book's in all four periods AND worst trade no worse in any period")
for lab, _, xl in LINES[1:]:
    e4 = sum(RES["lines"][lab][p]["E"] > base[p]["E"] for p in PN); w4 = all(RES["lines"][lab][p]["worst"] >= base[p]["worst"] for p in PN); cut = ""
    if xl:
        D = pd.concat(ALLT[lab]); m = D.merge(BKALL[["entry", "raw"]], on="entry", suffixes=("", "_book")); xx = m[m.why == "support failed"]
        cut = f" | support exits {len(xx)}: saved on {int((xx.raw > xx.raw_book).sum())}, cost on {int((xx.raw < xx.raw_book).sum())}"
    RES["lines"][lab]["verdict"] = dict(edge_above_in=int(e4), worst_no_worse=bool(w4), better=bool(e4 == 4 and w4))
    P(f"   {lab:55s} edge above in {e4}/4 | worst no worse: {w4} -> BETTER: {e4 == 4 and w4}{cut}")
P("\nTHE TEN WORST BOOK TRADES (x = not bought)")
P("   entry       book    class                         " + " ".join(f"{lab.split()[0]:>7s}" for lab, _, _ in LINES[1:]))
for x in BKALL.sort_values("raw").head(10).itertuples():
    cells = []
    for lab, _, _ in LINES[1:]:
        D = pd.concat(ALLT[lab]); m = D[D.entry == x.entry]; cells.append(f"{m.raw.iloc[0] * 100:+6.2f}%" if len(m) else "      x")
    t = x.i; rel = " ".join(f"E{L}:{(ac[t] / EMA[L][t] - 1) * 100:+.1f}%" for L in EL)
    P(f"   {x.entry} {x.raw * 100:+6.2f}% {BK.loc[BK.entry == x.entry, 'cls'].iloc[0]:28s} " + " ".join(cells) + f"   close vs {rel}")
json.dump(RES, open(os.path.join(OUTD, "optB_partM_result_v1.json"), "w"), indent=1, default=str)
P("\ndone")
