"""0DTE MACD (5m) + KDJ (1m) pullback rule, stage 1: identification on SPY's own moves
(PREREG_2026-11-24_0dte-macd-kdj_v1.md). Laptop.
python -I zdte_macd_kdj_s1_v1.py <anatomy dir> <minute panel parquet>
Writes zdte_out_v1/: s1_run.log (stdout), s1_result_v1.json, s1_signals_v1.csv (every signal with its standalone
underlying exit, the input of stage 2), s1_controls_v1.csv.
"""
import contextlib
import io
import json
import os
import sys

import numpy as np
import pandas as pd

A, PAN = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "zdte_out_v1"); os.makedirs(OUTD, exist_ok=True)
sys.path.insert(0, A)
from context_lib import Panel  # noqa: E402

P = lambda *a: print(*a, flush=True)  # noqa: E731
NM = 390; J0, J1, JHARD = 14, 119, 299           # decision bar index (bar start 9:44 .. 11:29, closes 9:45 .. 11:30); 14:29 bar closes 14:30
with contextlib.redirect_stdout(io.StringIO()):
    PN = Panel(PAN)
DAYS = PN.DAYS; ND = len(DAYS); G = PN.G
O, H, L, C = (G[k].ravel() for k in ("open", "high", "low", "close")); V = G["volume"].ravel(); N = len(C)
DAYIX = np.repeat(np.arange(ND), NM); JJ = np.tile(np.arange(NM), ND)
P(f"days {ND} ({DAYS[0]} .. {DAYS[-1]}), 1m bars {N}")


def sma_cn(x, n):
    return pd.Series(x).ewm(alpha=1 / n, adjust=False).mean().values


def kdj(h, l, c):
    hh, ll = pd.Series(h).rolling(9, min_periods=1).max().values, pd.Series(l).rolling(9, min_periods=1).min().values
    rsv = np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)
    k = sma_cn(rsv, 3); d = sma_cn(k, 3); return k, d, 3 * k - 2 * d


def agg(nb):
    """per-day bars of nb minutes; returns flattened o,h,l,c (ND*NM/nb) and, per 1m index, the index of the last bar
    closed by that minute's close (-1 based on flattened order, may point to the previous day)."""
    g = {k: G[k].reshape(ND, NM // nb, nb) for k in ("open", "high", "low", "close")}
    o, h, l, c = g["open"][:, :, 0].ravel(), g["high"].max(2).ravel(), g["low"].min(2).ravel(), g["close"][:, :, -1].ravel()
    last = DAYIX * (NM // nb) + (JJ + 1) // nb - 1
    return o, h, l, c, last


def macd(c, f, s, sig):
    dif = pd.Series(c).ewm(span=f, adjust=False).mean().values - pd.Series(c).ewm(span=s, adjust=False).mean().values
    dea = pd.Series(dif).ewm(span=sig, adjust=False).mean().values; return dif, dea, dif - dea


# VWAP and opening range
tp = ((H + L + C) / 3).reshape(ND, NM); vv = V.reshape(ND, NM)
cv = np.cumsum(tp * vv, 1); cvol = np.cumsum(vv, 1)
VWAP = np.where(cvol > 0, cv / np.where(cvol > 0, cvol, 1), np.cumsum(tp, 1) / np.arange(1, NM + 1)).ravel()
ORH = np.repeat(G["high"][:, :15].max(1), NM); ORL = np.repeat(G["low"][:, :15].min(1), NM)


def build(kdj_tf=1, macd_tf=5, fsl=(12, 26, 9), setup=(20, 80), structure=False):
    # KDJ on the trigger timeframe, mapped to each 1m close as the last closed bar's value
    if kdj_tf == 1:
        K, D, Jv = kdj(H, L, C); last_k = np.arange(N); dec = np.ones(N, bool)
        kh, kl = H, L
    else:
        _, kh, kl, kc, last_k = agg(kdj_tf); K, D, Jv = kdj(kh, kl, kc); dec = (JJ + 1) % kdj_tf == 0
    lk = np.clip(last_k, 0, None)
    Km, Dm, Jm = K[lk], D[lk], Jv[lk]
    Kp, Dp, Jp = K[np.clip(lk - 1, 0, None)], D[np.clip(lk - 1, 0, None)], Jv[np.clip(lk - 1, 0, None)]
    Jser = pd.Series(Jv)
    jmin5 = Jser.shift(1).rolling(5).min().values[lk]; jmax5 = Jser.shift(1).rolling(5).max().values[lk]
    swl = pd.Series(kl).rolling(6).min().values[lk]; swh = pd.Series(kh).rolling(6).max().values[lk]
    _, _, _, mc, last_m = agg(macd_tf); dif, dea, hist = macd(mc, *fsl); lm = np.clip(last_m, 0, None)
    DIF, DEA, HIST = dif[lm], dea[lm], hist[lm]; HISTp = hist[np.clip(lm - 1, 0, None)]
    newm = (JJ + 1) % macd_tf == 0
    win = (JJ >= J0) & (JJ <= J1) & dec
    filt_c = (C > VWAP) & (DIF > 0) & (DEA > 0); filt_p = (C < VWAP) & (DIF < 0) & (DEA < 0)
    trig_c = (jmin5 < setup[0]) & (Jm > Jp) & (Km > Dm) & (Kp <= Dp)
    trig_p = (jmax5 > setup[1]) & (Jm < Jp) & (Km < Dm) & (Kp >= Dp)
    sc = win & filt_c & trig_c; sp = win & filt_p & trig_p
    if structure:
        sc &= ~((C < ORH) & (C >= ORH * (1 - 0.001))); sp &= ~((C > ORL) & (C <= ORL * (1 + 0.001)))
    return dict(sc=np.nan_to_num(sc).astype(bool), sp=np.nan_to_num(sp).astype(bool), Jm=Jm, HIST=HIST, HISTp=HISTp, newm=newm,
                swl=swl, swh=swh, fc=np.nan_to_num(win & filt_c & ~trig_c).astype(bool), fp=np.nan_to_num(win & filt_p & ~trig_p).astype(bool),
                wn=np.nan_to_num((JJ >= J0) & (JJ <= J1) & dec).astype(bool))


def exit_of(S, i, side):
    """standalone underlying exit for an entry at the close of 1m index i; returns (exit index, reason)."""
    day = DAYIX[i]; end = day * NM + JHARD; px = C[i]; lvl = S["swl"][i] if side > 0 else S["swh"][i]
    for t in range(i + 1, end + 1):
        if (S["Jm"][t] > 100) if side > 0 else (S["Jm"][t] < 0):
            return t, "target_J"
        if (C[t] < lvl) if side > 0 else (C[t] > lvl):
            return t, "swing_break"
        if S["newm"][t] and ((S["HIST"][t] < 0 <= S["HISTp"][t]) if side > 0 else (S["HIST"][t] > 0 >= S["HISTp"][t])):
            return t, "macd_flip"
        if t == i + 30 and side * (C[t] - px) <= 0:
            return t, "time_stop"
    return end, "hard_1430"


def simulate(sig):
    """sig: sorted list of (i, side, exit_i, reason); one position at a time."""
    taken, busy = [], -1
    for i, side, xi, rs in sig:
        if i > busy:
            taken.append((i, side, xi, rs)); busy = xi
    return taken


PER = (("P1 2016-2019", "2016", "2019"), ("P2 2020-2023", "2020", "2023"), ("P3 2024-Jul 2026", "2024", "2026"))
YR = np.array([d[:4] for d in DAYS])
VAR = (("V1 base", {}), ("V2 strict J<0 / >100", dict(setup=(0, 100))), ("V3 KDJ on 3m", dict(kdj_tf=3)),
       ("V4 MACD on 15m", dict(macd_tf=15)), ("V5 MACD 6,13,5", dict(fsl=(6, 13, 5))), ("V6 base + opening-range structure", dict(structure=True)))
rng = np.random.default_rng(20261124)
RES, SIGROWS, CTLROWS = {}, [], []


def frame(rows):
    D = pd.DataFrame(rows, columns=["i", "side", "xi", "reason"])
    D["day"] = DAYIX[D.i]; D["date"] = DAYS[D.day]; D["yr"] = YR[D.day]
    D["ret"] = D.side * (C[D.xi] - C[D.i]) / C[D.i] * 100; D["hold"] = D.xi - D.i; return D


for lab, kw in VAR:
    S = build(**kw)
    idx = sorted([(int(i), 1) for i in np.flatnonzero(S["sc"])] + [(int(i), -1) for i in np.flatnonzero(S["sp"])])
    allsig = [(i, s, *exit_of(S, i, s)) for i, s in idx]
    for i, s, xi, rs in allsig:
        SIGROWS.append(dict(variant=lab, date=DAYS[DAYIX[i]], j_entry=int(JJ[i]), side=s, j_exit=int(JJ[xi]), reason=rs))
    T = frame(simulate(allsig))
    ctl = {"C-filter": [], "C-any": []}
    for (day, side), _ in T.groupby(["day", "side"]):
        lo, hi = day * NM + J0, day * NM + J1
        for nm, pool in (("C-filter", S["fc"] if side > 0 else S["fp"]), ("C-any", S["wn"])):
            cand = np.flatnonzero(pool[lo:hi + 1]) + lo
            if len(cand):
                i = int(rng.choice(cand)); xi, rs = exit_of(S, i, side); ctl[nm].append((i, side, xi, rs))
                CTLROWS.append(dict(variant=lab, control=nm, date=DAYS[day], j_entry=int(JJ[i]), side=side, j_exit=int(JJ[xi]), reason=rs))
    CF, CA = frame(ctl["C-filter"]), frame(ctl["C-any"])
    out = dict(signals=len(allsig), trades=len(T))
    P(f"\n{lab}: signals {len(allsig)}, trades taken {len(T)} (calls {int((T.side > 0).sum())}, puts {int((T.side < 0).sum())}); exits {T.reason.value_counts().to_dict()}")
    okA = True
    for nm, a, b in PER:
        m = lambda X: X[(X.yr >= a) & (X.yr <= b)]  # noqa: E731
        t, cf, ca = m(T), m(CF), m(CA); yrs = len(set(YR[(YR >= a) & (YR <= b)]))
        r = dict(n=len(t), per_year=round(len(t) / max(yrs, 1), 1), mean=round(float(t.ret.mean()), 4), win=round(float((t.ret > 0).mean() * 100), 1),
                 hold=round(float(t.hold.mean()), 1), cf_mean=round(float(cf.ret.mean()), 4), ca_mean=round(float(ca.ret.mean()), 4),
                 call_mean=round(float(t[t.side > 0].ret.mean()), 4), put_mean=round(float(t[t.side < 0].ret.mean()), 4))
        okA &= r["mean"] > r["cf_mean"]; out[nm] = r
        P(f"   {nm:17s} trades {r['n']:4d} ({r['per_year']:5.1f}/yr) | mean {r['mean']:+.4f}% (calls {r['call_mean']:+.4f}, puts {r['put_mean']:+.4f}) | win {r['win']:4.1f}% | hold {r['hold']:4.1f} min"
          f" | C-filter {r['cf_mean']:+.4f}% | C-any {r['ca_mean']:+.4f}%")
    # (b) day-block permutation: signal vs C-filter, labels shuffled within days
    X = pd.concat([T.assign(g=1), CF.assign(g=0)]); obs = X[X.g == 1].ret.mean() - X[X.g == 0].ret.mean()
    gi = X.groupby("day").indices; ret = X.ret.values; lab0 = X.g.values; cnt = 0
    for _ in range(2000):
        g2 = lab0.copy()
        for ix in gi.values():
            g2[ix] = rng.permutation(lab0[ix])
        cnt += (ret[g2 == 1].mean() - ret[g2 == 0].mean()) >= obs
    p = (cnt + 1) / 2001
    best2 = T.groupby("day").ret.sum().nlargest(2).index; okC = T[~T.day.isin(best2)].ret.mean() > CF.ret.mean()
    out.update(diff_vs_cfilter=round(float(obs), 4), perm_p=round(float(p), 4), without_best2_above=bool(okC), every_period_above=bool(okA),
               IDENTIFIES=bool(okA and p < 0.05 and okC))
    P(f"   READING: above C-filter in every period {okA} | permutation p {p:.4f} (diff {obs:+.4f}%) | without 2 best days still above {okC} -> IDENTIFIES: {out['IDENTIFIES']}")
    RES[lab] = out
json.dump(RES, open(os.path.join(OUTD, "s1_result_v1.json"), "w"), indent=1)
pd.DataFrame(SIGROWS).to_csv(os.path.join(OUTD, "s1_signals_v1.csv"), index=False)
pd.DataFrame(CTLROWS).to_csv(os.path.join(OUTD, "s1_controls_v1.csv"), index=False)
P("\ndone")
