"""v2 structural multi-day sleeves on SPY. Rules: PREREG_2026-11-22_v2-structural-swing.md (29 trials, fixed rules, no search).
python -I v2_structural_v1.py <panel parquet> <spy_daily.csv> <VIX csv> <VIX3M csv> <events csv> <dividends csv> <out dir>
2024-25 is never read (all inputs cut at 2023-12-31)."""
import math
import os
import sys
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.stats import norm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402
from a100_features_v2 import afml_bar, _adf_t  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
PANEL, DAILY, VIXF, VIX3F, EVF, DIVF, OUT = sys.argv[1:8]
END = "2023-12-31"
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
COMM, SLIP, BORROW = 0.009, 0.01, 0.003
N_V1 = 428235 + 56
rng = np.random.default_rng(2026)


# ------------------------------------------------------------------ data
def load(cut=END):
    S = pd.read_csv(DAILY); S["date"] = S.date.astype(str).str[:10]; S = S[(S.date >= "2015-01-01") & (S.date <= cut)].reset_index(drop=True)
    dt = pd.to_datetime(S.date); n = len(S); fac = np.ones(n)
    dv = pd.read_csv(DIVF); dv = dv[(dv.ex_date <= cut)]
    exd = [(e, a) for e, a in zip(dv.ex_date, dv.amount)]
    for y in range(2015, 2019):                                   # before the SSGA file starts (2018-03-16): 0.40% on the 3rd Friday
        for m in (3, 6, 9, 12):
            f = pd.Timestamp(y, m, 1); f = f + pd.Timedelta(days=(4 - f.weekday()) % 7 + 14)
            if f.strftime("%Y-%m-%d") < "2018-03-16":
                exd.append((f.strftime("%Y-%m-%d"), None))
    # FORWARD total-return adjustment (look-ahead fix 22 Nov): tr_t = tr_{t-1} x (C_t + D_t) / C_{t-1}; a day's prices are scaled
    # by tr_t / C_t, which uses only dividends paid on or before t (back-adjustment used later dividends -> look-ahead check FAIL).
    Dv = np.zeros(n); cl = S.close.values
    for e, a in exd:
        k = int(np.searchsorted(S.date.values, e))                # first trading day on / after the ex-date
        if 0 < k < n:
            Dv[k] += a if a is not None else 0.004 * cl[k - 1]
    tr = np.empty(n); tr[0] = cl[0]
    for k in range(1, n):
        tr[k] = tr[k - 1] * (cl[k] + Dv[k]) / cl[k - 1]
    fac = tr / cl
    for c in ("open", "high", "low", "close"):
        S[c] = S[c] * fac
    V = pd.read_csv(VIXF); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); V = V.set_index("d")
    V3 = pd.read_csv(VIX3F); V3["d"] = pd.to_datetime(V3.DATE).dt.strftime("%Y-%m-%d"); V3 = V3.set_index("d")
    S["vix"] = V.CLOSE.reindex(S.date).values; S["vix3m"] = V3.CLOSE.reindex(S.date).values
    E = pd.read_csv(EVF); E = E[(E.unscheduled == 0) & (E.date <= cut)]
    P = Panel(PANEL); keep = np.array([d <= cut for d in P.DAYS])
    pidx = {d: i for i, d in enumerate(P.DAYS) if d <= cut}
    pf = np.array([fac[k] if (k := int(np.searchsorted(S.date.values, d))) < n and S.date.values[k] == d else np.nan for d in P.DAYS])
    G = {c: P.G[c] * pf[:, None] for c in ("open", "close")}
    return S, E, P, pidx, G, fac, keep


# ------------------------------------------------------------------ indicators
def rsi(x, p):
    s = pd.Series(x); d = s.diff(); u = d.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


def third_friday(y, m):
    f = pd.Timestamp(y, m, 1); return f + pd.Timedelta(days=(4 - f.weekday()) % 7 + 14)


# ------------------------------------------------------------------ trades
def build(S, E, P, pidx, G):
    """Every sleeve's trades. Trade = dict(trial, i_in, i_out (daily row of the exit), side, ret (net), kind, h, cost, date_in, date_out)."""
    o, h, l, c, v = S.open.values, S.high.values, S.low.values, S.close.values, S.volume.values; n = len(S); dates = S.date.values
    yr = S.date.str[:4].values; vix, v3 = S.vix.values, S.vix3m.values
    sma = lambda k: pd.Series(c).rolling(k).mean().values
    s200, s5, s20 = sma(200), sma(5), sma(20)
    r2 = rsi(c, 2); ret = np.r_[np.nan, c[1:] / c[:-1] - 1]
    sig90 = pd.Series(ret).rolling(90).std().shift(1).values
    ivts = vix / v3
    pi = np.array([pidx.get(d, -1) for d in dates])                # panel row of each daily row (-1 = half-day / missing)
    P931 = np.where(pi >= 0, G["close"][np.clip(pi, 0, None), 0], np.nan)
    P1400 = np.where(pi >= 0, G["close"][np.clip(pi, 0, None), 269], np.nan)       # 13:59-14:00 bar close
    O930 = np.where(pi >= 0, G["open"][np.clip(pi, 0, None), 0], np.nan)
    T = []

    def add(trial, i_in, i_out, side, px_in, px_out, kind, hd, mkt_legs, days_short=0):
        if not (np.isfinite(px_in) and np.isfinite(px_out)) or px_in <= 0:
            return
        cost = (COMM + SLIP * mkt_legs) / px_in + (BORROW * days_short / 252 if side < 0 else 0)
        T.append(dict(trial=trial, i_in=i_in, i_out=i_out, side=side, gross=side * (px_out / px_in - 1), cost=cost,
                      ret=side * (px_out / px_in - 1) - cost, kind=kind, h=hd, date_in=dates[i_in], date_out=dates[i_out], yr=yr[i_in]))
    idx = {d: k for k, d in enumerate(dates)}
    st = int(np.argmax(dates >= "2016-01-01"))
    # T1 macro days, T2 FOMC drift
    macro = sorted(set(E[E.event.isin(["CPI", "NFP", "FOMC_RATE"])].date))
    for d in macro:
        k = idx.get(d)
        if k is not None and k - 1 >= st:
            add("T1", k - 1, k, 1, c[k - 1], c[k], "cc", 1, 0)
    for d in sorted(set(E[E.event == "FOMC_RATE"].date)):
        k = idx.get(d)
        if k is not None and k - 2 >= st and pi[k] >= 0:
            add("T2", k - 2, k, 1, c[k - 2], P1400[k], "c1400", 2, 0)
    # T3 turn of the month
    mon = S.date.str[:7].values; last = np.r_[mon[1:] != mon[:-1], False]
    for k in np.where(last)[0]:
        if k - 1 >= st and k + 3 < n:
            add("T3", k - 1, k + 3, 1, c[k - 1], c[k + 3], "cc", 4, 0)
    # T4-T6 Connors (enter at the close, exit at the close)
    def connors(trial, sig, exitf):
        i = st
        while i < n - 1:
            if sig[i]:
                j = i + 1
                while j < n - 1 and not exitf(j):
                    j += 1
                add(trial, i, j, 1, c[i], c[j], "cc", j - i, 0); i = j + 1
            else:
                i += 1
    above = c > s200
    connors("T4", above & (r2 < 5), lambda j: c[j] > s5[j])
    connors("T5", above & (r2 + np.r_[np.nan, r2[:-1]] < 35), lambda j: c[j] > s5[j])
    lo7, hi7 = pd.Series(c).rolling(7).min().values, pd.Series(c).rolling(7).max().values
    connors("T6", above & (c <= lo7), lambda j: c[j] >= hi7[j])
    # T7-T10 Chan buy-on-gap (09:31 entry), T11 gap-up breakout
    for trial, k_, exit_close in (("T7", 0.5, True), ("T8", 1.0, True), ("T9", 0.5, False), ("T10", 1.0, False)):
        i = st
        while i < n - 1:
            if pi[i] >= 0 and np.isfinite(sig90[i]) and O930[i] < l[i - 1] * (1 - k_ * sig90[i]) and O930[i] > s20[i - 1]:
                if exit_close:
                    add(trial, i, i, 1, P931[i] + SLIP * 0, c[i], "m931c", 0, 1); i += 1
                else:
                    j = i
                    while j < n - 1 and not (c[j] > s5[j]):
                        j += 1
                    add(trial, i, j, 1, P931[i], c[j], "m931c", j - i, 1); i = j + 1
            else:
                i += 1
    for i in range(st, n):
        if pi[i] >= 0 and np.isfinite(sig90[i]) and vix[i - 1] <= 35 and O930[i] > h[i - 1] * (1 + 0.1 * sig90[i]):
            add("T11", i, i, 1, P931[i], c[i], "m931c", 0, 1)
    # T12 late-day fade: 15:50 -> 15:59, |r| > 1.5 sd of the same window over the previous 60 panel days; close -> next open
    C1 = G["close"]; rwin = C1[:, 388] / C1[:, 379] - 1; sdw = pd.Series(rwin).rolling(60).std().shift(1).values
    for i in range(st, n - 1):
        p_ = pi[i]
        if p_ >= 0 and np.isfinite(sdw[p_]) and abs(rwin[p_]) > 1.5 * sdw[p_]:
            side = -int(np.sign(rwin[p_])); add("T12", i, i + 1, side, c[i], o[i + 1], "co", 1, 0, days_short=1)
    # T13 OpEx week, T14 post-OpEx unwind
    for y in range(2016, 2024):
        for m in range(1, 13):
            f = third_friday(y, m).strftime("%Y-%m-%d")
            b = int(np.searchsorted(dates, f, side="right")) - 1                     # expiry trading day (Thursday if Friday is a holiday)
            a = int(np.searchsorted(dates, (third_friday(y, m) - pd.Timedelta(days=4)).strftime("%Y-%m-%d")))
            if a < st or b >= n - 2 or a > b:
                continue
            add("T13", a, b, 1, o[a], c[b], "oc", b - a, 0)
            add("T14", b + 1, b + 2, -1, o[b + 1], c[b + 2], "oc", 1, 0, days_short=2)
    # T15 / T16 Giot
    p90 = pd.Series(vix).shift(1).rolling(504).quantile(0.90).values
    for trial, H in (("T15", 5), ("T16", 20)):
        i = st
        while i < n - H:
            if np.isfinite(p90[i]) and vix[i] >= p90[i]:
                add(trial, i, i + H, 1, c[i], c[i + H], "cc", H, 0); i += H
            else:
                i += 1
    TR = pd.DataFrame(T)
    # T19-T23 IVTS filters on T1, T3, T4, T6, T15 (decision at the entry close for cc kinds)
    for src, dst in (("T1", "T19"), ("T3", "T20"), ("T4", "T21"), ("T6", "T22"), ("T15", "T23")):
        X = TR[TR.trial == src]; X = X[ivts[X.i_in.values] <= 1.00].assign(trial=dst); TR = pd.concat([TR, X], ignore_index=True)
    # continuous sleeves: position decided at close i, held close i -> close i+1
    POS = {}
    lc = pd.Series(c); sigma = c * lc.pct_change().ewm(span=36, adjust=False).std().values
    fc = np.zeros(n)
    for f_, sl_, sc in ((16, 64, 3.75), (32, 128, 2.65), (64, 256, 1.87)):
        fc += np.clip(sc * (lc.ewm(span=f_, adjust=False).mean() - lc.ewm(span=sl_, adjust=False).mean()).values / sigma, -20, 20)
    fc = np.clip(fc / 3 * 1.10, -20, 20)
    vol_a = lc.pct_change().ewm(span=36, adjust=False).std().values * math.sqrt(252)
    ideal = np.clip(fc / 10 * 0.16 / vol_a, -2, 2); pos = np.zeros(n); cur = 0.0
    # inertia threshold = 10% of the average |position| SO FAR (look-ahead fix 22 Nov: was the whole-sample mean)
    avg_so_far = pd.Series(np.abs(ideal)).expanding(min_periods=20).mean().values
    for i in range(n):
        if np.isfinite(ideal[i]) and np.isfinite(avg_so_far[i]) and abs(ideal[i] - cur) > 0.10 * avg_so_far[i]:
            cur = ideal[i]
        pos[i] = cur
    POS["T17"] = pos
    POS["T18"] = np.where(ivts < 0.92, 1.0, 0.0)
    ew = pd.Series(vix).ewm(alpha=0.05, adjust=False).mean().values
    POS["T24"] = np.where((vix < 35) & (vix < ew), 1.0, 0.0)
    for k_ in POS:
        POS[k_][:st] = 0.0; POS[k_] = np.nan_to_num(POS[k_])
    aux = dict(ret=ret, yr=yr, dates=dates, c=c, o=o, P931=P931, P1400=P1400, pi=pi, ivts=ivts, st=st, n=n)
    return TR, POS, aux


# ------------------------------------------------------------------ evaluation helpers
def ydrift_of(aux):
    r = pd.Series(aux["ret"]); yr = aux["yr"]
    cc = r.groupby(yr).mean().to_dict()
    oc = pd.Series(aux["c"] / aux["o"] - 1).groupby(yr).mean().to_dict()                       # open -> close same day
    mc = pd.Series(aux["c"] / aux["P931"] - 1).groupby(yr).mean().to_dict()                    # 09:31 -> close
    co = pd.Series(np.r_[aux["o"][1:] / aux["c"][:-1] - 1, np.nan]).groupby(yr).mean().to_dict()   # close -> next open
    c14 = pd.Series(aux["P1400"] / np.r_[np.nan, np.nan, aux["c"][:-2]] - 1).groupby(yr).mean().to_dict()
    return dict(cc=cc, oc=oc, mc=mc, co=co, c14=c14)


def excess(TR, YD):
    b = []
    for r in TR.itertuples(index=False):
        y = r.yr
        if r.kind == "cc":
            base = r.h * YD["cc"][y]
        elif r.kind == "oc":
            base = YD["oc"][y] + r.h * YD["cc"][y]
        elif r.kind == "m931c":
            base = YD["mc"][y] + r.h * YD["cc"][y]
        elif r.kind == "co":
            base = YD["co"][y]
        else:
            base = YD["c14"][y]
        b.append(r.ret - r.side * base)
    return np.array(b)


def daily_series(TR, aux, trial):
    """net P&L lumped on the exit day (trade sleeves) - documented approximation."""
    d = np.zeros(aux["n"]); X = TR[TR.trial == trial]
    np.add.at(d, X.i_out.values, X.ret.values)
    return d


def pos_series(pos, aux):
    r = np.nan_to_num(aux["ret"]); c = aux["c"]; n = aux["n"]
    pnl = np.r_[0.0, pos[:-1] * r[1:]]
    dpos = np.abs(np.diff(np.r_[0.0, pos]))
    cost = dpos * (COMM / 2) / c + np.where(pos < 0, -pos * BORROW / 252, 0.0)
    pnl = pnl - np.r_[0.0, cost[:-1]]
    yd = pd.Series(r).groupby(aux["yr"]).mean().to_dict(); base = np.array([yd[y] for y in aux["yr"]])
    exc = np.r_[0.0, pos[:-1] * (r[1:] - base[1:])] - np.r_[0.0, cost[:-1]]
    return pnl, exc


def tstat(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return (x.mean(), x.mean() / (x.std(ddof=1) + 1e-18) * math.sqrt(len(x)), len(x)) if len(x) > 2 else (np.nan, np.nan, len(x))


def psr(d, sr0=0.0):
    d = np.asarray(d, float); sr = d.mean() / d.std() if d.std() > 0 else 0.0
    g3 = float(pd.Series(d).skew()); g4 = float(pd.Series(d).kurt() + 3)              # raw kurtosis
    den = 1 - g3 * sr + (g4 - 1) / 4 * sr * sr
    return float(norm.cdf((sr - sr0) * math.sqrt(len(d) - 1) / math.sqrt(den))) if den > 0 else float("nan"), sr


def sr0_of(srs, N):
    V = float(np.var(srs)); e = 0.5772156649
    return math.sqrt(V) * ((1 - e) * norm.ppf(1 - 1 / N) + e * norm.ppf(1 - 1 / (N * math.e))) if N > 1 and V > 0 else 0.0


def hhi(x):
    x = np.asarray(x, float)
    if len(x) < 2 or x.sum() == 0:
        return float("nan")
    w = x / x.sum(); return float(((w ** 2).sum() - 1 / len(x)) / (1 - 1 / len(x)))


def p_star(pi_p, pi_m, nyr, target=1.0):
    lo, hi = 1e-4, 1 - 1e-4
    f = lambda p: (p * pi_p - (1 - p) * pi_m) / ((pi_p + pi_m) * math.sqrt(p * (1 - p))) * math.sqrt(nyr) - target
    if f(hi) < 0:
        return 1.0
    if f(lo) > 0:
        return 0.0
    for _ in range(80):
        m = (lo + hi) / 2; lo, hi = (m, hi) if f(m) < 0 else (lo, m)
    return (lo + hi) / 2


# ------------------------------------------------------------------ run
S, E, P, pidx, G, fac, keep = load()
TR, POS, aux = build(S, E, P, pidx, G)
YD = ydrift_of(aux); TR["exc"] = excess(TR, YD); TR = TR[TR.yr.isin(DES + CON)].reset_index(drop=True)
dates, yrv, n = aux["dates"], aux["yr"], aux["n"]
inper = lambda yrs: np.isin(yrv, yrs)
SEEN = {"T1", "T2", "T3", "T4", "T6", "T7", "T8", "T9", "T10", "T11", "T13", "T15", "T16", "T19", "T20", "T21", "T22", "T23"}
TRIALS = [f"T{k}" for k in range(1, 25)]
res, M = {}, {}
for t_ in TRIALS:
    if t_ in POS:
        pnl, exc = pos_series(POS[t_], aux); M[t_] = pnl
        inm = POS[t_] != 0; inm = np.r_[False, inm[:-1]]
        r = {}
        for per, yrs in (("D", DES), ("C", CON)):
            m = inm & inper(yrs); r[per] = tstat(exc[m]); r[per + "n"] = int(m.sum())
        r["yrs"] = sum(exc[inm & (yrv == y)].sum() > 0 for y in CON); r["cont"] = True
    else:
        X = TR[TR.trial == t_]; M[t_] = daily_series(TR, aux, t_); r = {}
        for per, yrs in (("D", DES), ("C", CON)):
            xx = X[X.yr.isin(yrs)]; r[per] = tstat(xx.exc); r[per + "n"] = len(xx)
        r["yrs"] = sum(X[X.yr == y].exc.sum() > 0 for y in CON); r["cont"] = False
        r["win"] = float((X.ret > 0).mean()) if len(X) else np.nan; r["mean_net"] = float(X.ret.mean()) if len(X) else np.nan
    res[t_] = r
# gate 1 with Holm across T1-T24
pv = {t_: (1 - norm.cdf(res[t_]["C"][1]) if np.isfinite(res[t_]["C"][1]) else 1.0) for t_ in TRIALS}
order = sorted(TRIALS, key=lambda t_: pv[t_]); alive = True
for k, t_ in enumerate(order):
    alive = alive and pv[t_] <= 0.05 / (len(TRIALS) - k); res[t_]["holm"] = alive
    need = 200 if res[t_]["cont"] else 20
    res[t_]["g1"] = bool(alive and res[t_]["Cn"] >= need and res[t_]["C"][0] > 0 and res[t_]["yrs"] >= 3)
# gates 2-3, reported stats (every trial, so the scorecard is complete)
all_days = inper(DES + CON); con_days = inper(CON)
SR_C = {t_: (M[t_][con_days].mean() / M[t_][con_days].std() if M[t_][con_days].std() > 0 else 0.0) for t_ in TRIALS}
SR0_v2, SR0_strict = sr0_of(list(SR_C.values()), 29), sr0_of(list(SR_C.values()), 29 + N_V1)
cache = {}


def rand_returns(kind, hd, years):
    key = (kind, hd, tuple(years))
    if key in cache:
        return cache[key]
    c, o, P931, P1400 = aux["c"], aux["o"], aux["P931"], aux["P1400"]; out = {}
    for y in years:
        js = np.where(yrv == y)[0]; js = js[js + hd + 1 < n]
        if kind == "cc":
            rr = c[js + hd] / c[js] - 1
        elif kind == "oc":
            rr = c[js + hd] / o[js] - 1
        elif kind == "m931c":
            rr = c[js + hd] / P931[js] - 1
        elif kind == "co":
            rr = o[js + 1] / c[js] - 1
        else:
            js = js[js >= 2]; rr = P1400[js] / c[js - 2] - 1
        out[y] = rr[np.isfinite(rr)]
    cache[key] = out; return out


NMONK, NMC = 8000, 2500
for t_ in TRIALS:
    r = res[t_]; d = M[t_][all_days]
    if r["cont"]:
        pos = POS[t_]; base = pos.copy(); real = M[t_][all_days].sum(); sims = np.empty(NMONK)
        st_ = aux["st"]; seg = slice(st_, n); L_ = n - st_
        for k in range(NMONK):
            sh = rng.integers(60, L_ - 60); pp = base.copy(); pp[seg] = np.roll(base[seg], sh)
            sims[k] = pos_series(pp, aux)[0][all_days].sum()
    else:
        X = TR[TR.trial == t_]; real = X.ret.sum(); sims = np.zeros(NMONK)
        for (kind, hd, side, y), g in X.groupby(["kind", "h", "side", "yr"]):
            pool = rand_returns(kind, hd, [y])[y]
            if len(pool) == 0:
                continue
            draws = pool[rng.integers(0, len(pool), size=(NMONK, len(g)))]
            sims += (side * draws - g.cost.mean()).sum(1)
    r["monkey"] = float((sims < real).mean()); r["g2"] = r["monkey"] >= 0.90
    boot = rng.choice(d, size=(NMC, len(d)), replace=True); eq = boot.cumsum(1)
    r["mc_p_neg"] = float((eq[:, -1] < 0).mean()); r["mc_dd95"] = float(np.percentile((np.maximum.accumulate(eq, 1) - eq).max(1), 95))
    r["g3"] = r["mc_p_neg"] < 0.05
    dc = M[t_][con_days]; r["psr"], r["sr_c"] = psr(dc); r["dsr"] = psr(dc, SR0_v2)[0]; r["dsr_strict"] = psr(dc, SR0_strict)[0]
    r["hhi_pos"], r["hhi_neg"] = hhi(dc[dc > 0]), hhi(-dc[dc < 0]); r["no2best"] = float(dc.sum() - np.sort(dc)[-2:].sum())
    if r["cont"]:
        cost_bp = (np.abs(np.diff(np.r_[0, POS[t_]])) * (COMM / 2) / aux["c"])[all_days].sum() / 8 * 1e4
    else:
        X = TR[TR.trial == t_]; cost_bp = X.cost.sum() / 8 * 1e4
    r["cost_sr"] = float(cost_bp / (d.std() * 1e4 * math.sqrt(252))) if d.std() > 0 else float("nan")
    if not r["cont"]:
        X = TR[(TR.trial == t_) & TR.yr.isin(CON)]
        if len(X) >= 10 and (X.ret > 0).any() and (X.ret < 0).any():
            pp_, pm_ = X.ret[X.ret > 0].mean(), -X.ret[X.ret < 0].mean(); ps = p_star(pp_, pm_, len(X) / 4)
            bs = rng.choice((X.ret > 0).values, size=(10000, len(X))).mean(1); r["p_fail"] = float((bs < ps).mean()); r["p_star"] = ps
        Xa = TR[TR.trial == t_]
        atr = pd.Series(np.maximum(S.high - S.low, np.maximum((S.high - S.close.shift()).abs(), (S.low - S.close.shift()).abs()))).rolling(14).mean().values / S.close.values
        if len(Xa):
            R = Xa.ret.values / atr[Xa.i_in.values]; r["E_R"] = float(np.nanmean(R)); r["E_R_opp"] = float(np.nanmean(R) * len(Xa) / all_days.sum())
FINAL = [t_ for t_ in TRIALS if res[t_]["g1"] and res[t_]["g2"] and res[t_]["g3"]]

# ------------------------------------------------------------------ look-ahead check (cut 2020-12-31, compare entries <= 2020-12-23)
S2, E2, P2, pidx2, G2, _, _ = load("2020-12-31")
TR2, POS2, aux2 = build(S2, E2, P2, pidx2, G2)
diff_tr = 0
for t_ in TRIALS:
    if t_ in POS:
        a_ = POS[t_][:len(POS2[t_])]; m = aux2["dates"] <= "2020-12-23"
        diff_tr += int((~np.isclose(a_[m], POS2[t_][m], atol=1e-9)).sum())
    else:
        A_ = set(TR[(TR.trial == t_) & (TR.date_in <= "2020-12-23")].date_in); B_ = set(TR2[(TR2.trial == t_) & (TR2.date_in <= "2020-12-23")].date_in)
        diff_tr += len(A_ ^ B_)

# ------------------------------------------------------------------ stage 2 meta-labeler (T25 bagged trees, T26 L2 logit)
from sklearn.ensemble import BaggingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

B = dict(h=S.high.values, l=S.low.values, c=S.close.values, v=S.volume.values.astype(float), n=len(S), yr=S.date.str[:4].values)
FA, dstar = afml_bar(B)
lc = np.log(S.close.values); adf60 = np.array([_adf_t(lc[max(0, i - 59):i + 1]) if i >= 59 else np.nan for i in range(len(S))])
o_, h_, l_, c_ = (S[k].values for k in ("open", "high", "low", "close"))
lo_ = np.log(o_ / np.r_[np.nan, c_[:-1]]); lcc = np.log(c_ / o_); rs = np.log(h_ / c_) * np.log(h_ / o_) + np.log(l_ / c_) * np.log(l_ / o_)
kyz = 0.34 / (1.34 + 21 / 19)
yz = np.sqrt((pd.Series(lo_).rolling(20).var() + kyz * pd.Series(lcc).rolling(20).var() + (1 - kyz) * pd.Series(rs).rolling(20).mean()).values * 252)
tr_ = np.maximum(h_ - l_, np.maximum(np.abs(h_ - np.r_[np.nan, c_[:-1]]), np.abs(l_ - np.r_[np.nan, c_[:-1]])))
atr14, atr100 = pd.Series(tr_).rolling(14).mean().values, pd.Series(tr_).rolling(100).mean().values
vix = S.vix.values; vpct = pd.Series(vix).rolling(252, min_periods=60).rank(pct=True).values
FEAT = {"vix": vix, "vix_chg": np.r_[np.nan, np.diff(vix)], "vix_pct": vpct, "ivts": aux["ivts"], "yz20": yz, "atr_ratio": atr14 / atr100,
        "ffd": FA["a_ffd"], "cs": FA["a_cs_bp"], "roll": FA["a_roll_bp"], "amihud": FA["a_amihud"], "vpin": FA["a_vpin"],
        "entropy": FA["a_entropy"], "adf60": adf60, "r5": c_ / np.r_[np.full(5, np.nan), c_[:-5]] - 1, "r20": c_ / np.r_[np.full(20, np.nan), c_[:-20]] - 1}
CAN = TR[TR.trial.isin([f"T{k}" for k in range(1, 17)])].copy()
fdate = np.where(CAN.kind.isin(["m931c", "oc"]), CAN.i_in.values - 1, CAN.i_in.values)          # last close known at the decision
X_ = pd.DataFrame({k: v[fdate] for k, v in FEAT.items()}); X_["sleeve"] = CAN.trial.str[1:].astype(int).values; X_["side"] = CAN.side.values
CAN = CAN.reset_index(drop=True); X_ = X_.reset_index(drop=True); ylab = (CAN.exc.values > 0).astype(int)
des_m, con_m = CAN.yr.isin(DES).values, CAN.yr.isin(CON).values
med = X_[des_m].median(); Xf = X_.fillna(med)
# uniqueness + weights (AFML 4): concurrency on daily rows over all canonical trades
conc = np.zeros(n)
for a_, b_ in zip(CAN.i_in, CAN.i_out):
    conc[a_:b_ + 1] += 1
uniq = np.array([np.mean(1 / conc[a_:b_ + 1]) for a_, b_ in zip(CAN.i_in, CAN.i_out)])
attr = np.abs(CAN.ret.values) * uniq; attr = attr / attr[des_m].mean()
order_ = np.argsort(CAN.i_in.values); cu = np.cumsum(uniq[order_]); dec = np.empty(len(CAN)); dec[order_] = 0.5 + 0.5 * cu / cu[-1]   # linear decay c = 0.5
wgt = attr * dec; avgU = float(uniq[des_m].mean())


def rf(seed=0, n_est=1000):
    return BaggingClassifier(estimator=DecisionTreeClassifier(criterion="entropy", max_features=1, min_weight_fraction_leaf=0.05, class_weight="balanced"),
                             n_estimators=n_est, max_samples=max(avgU, 0.05), random_state=seed, n_jobs=-1)


# purged 5-fold MDA on design trades (embargo 1% of days)
D_idx = np.where(des_m)[0]; D_idx = D_idx[np.argsort(CAN.i_in.values[D_idx])]; folds = np.array_split(D_idx, 5); emb = int(0.01 * n)
mda = {c_: [] for c_ in Xf.columns}
for fo in folds:
    t0_, t1_ = CAN.i_in.values[fo].min() - emb, CAN.i_out.values[fo].max() + emb
    tr_i = np.array([j for j in D_idx if j not in set(fo) and (CAN.i_out.values[j] < t0_ or CAN.i_in.values[j] > t1_)])
    if len(tr_i) < 50 or len(np.unique(ylab[fo])) < 2:
        continue
    mdl = rf(1, 200).fit(Xf.values[tr_i], ylab[tr_i], sample_weight=wgt[tr_i])
    base_ = -log_loss(ylab[fo], mdl.predict_proba(Xf.values[fo])[:, 1], labels=[0, 1])
    for q, c_ in enumerate(Xf.columns):
        Xp = Xf.values[fo].copy(); Xp[:, q] = rng.permutation(Xp[:, q])
        mda[c_].append(base_ - (-log_loss(ylab[fo], mdl.predict_proba(Xp)[:, 1], labels=[0, 1])))
mda_m = {c_: float(np.mean(v_)) if v_ else 0.0 for c_, v_ in mda.items()}
KEEP = [c_ for c_ in Xf.columns if mda_m[c_] > 0]
s2 = {}
if KEEP:
    Xk = Xf[KEEP].values
    m25 = rf(7).fit(Xk[des_m], ylab[des_m], sample_weight=wgt[des_m])
    sc = StandardScaler().fit(Xk[des_m]); m26 = LogisticRegression(C=1.0, max_iter=2000).fit(sc.transform(Xk[des_m]), ylab[des_m], sample_weight=wgt[des_m])
    for name, prob in (("T25", m25.predict_proba(Xk[con_m])[:, 1]), ("T26", m26.predict_proba(sc.transform(Xk[con_m]))[:, 1])):
        keepm = prob > 0.5; C_ = CAN[con_m].reset_index(drop=True)
        draw = lambda mask: pd.Series(np.where(mask, C_.exc.values, 0.0)).groupby(C_.date_out.values).sum()
        raw_d, ml_d = draw(np.ones(len(C_), bool)), draw(keepm)
        dif = ml_d - raw_d; t_dif = tstat(dif.values)[1]; p_dif = 1 - norm.cdf(t_dif) if np.isfinite(t_dif) else 1.0
        tot = C_.exc[keepm].sum(); no2 = tot - np.sort(ml_d.values)[-2:].sum()
        rnd = np.array([C_.exc.values[rng.permutation(len(C_))[:keepm.sum()]].sum() for _ in range(2000)])
        s2[name] = dict(kept=int(keepm.sum()), of=len(C_), tot=tot, raw=C_.exc.sum(), p=p_dif, no2=no2, rnd=float((rnd < tot).mean()),
                        mean=C_.exc[keepm].mean() if keepm.any() else np.nan, t=tstat(C_.exc[keepm])[1])
        s2[name]["pass"] = bool(p_dif < 0.05 and no2 > 0 and s2[name]["rnd"] >= 0.90)

# ------------------------------------------------------------------ report
L = ["v2 STRUCTURAL MULTI-DAY SLEEVES ON SPY - SCORECARD (PREREG_2026-11-22_v2-structural-swing.md; 2024-25 NOT read)", "",
     f"look-ahead check (cut 2020-12-31, entries / positions <= 2020-12-23): differing items {diff_tr} -> {'PASS' if diff_tr == 0 else 'FAIL'}",
     f"trial ledger: 29 v2 trials; DSR thresholds SR0 per day: v2 N=29 {SR0_v2:.4f} | strict N=29+v1 {SR0_strict:.4f}", "",
     "excess = vs that year's average for the same window; t = trade-level (continuous sleeves: days in the market); SEEN = already tested on 2016-23", ""]
NAMES = {"T1": "macro days CPI/NFP/FOMC", "T2": "FOMC t-2 close -> 14:00", "T3": "turn of the month", "T4": "RSI2<5 >SMA200, exit >SMA5",
         "T5": "cum RSI2<35, exit >SMA5", "T6": "Double 7's", "T7": "buy-on-gap k0.5 -> close", "T8": "buy-on-gap k1.0 -> close",
         "T9": "buy-on-gap k0.5 -> >SMA5", "T10": "buy-on-gap k1.0 -> >SMA5", "T11": "gap-up breakout VIX<=35", "T12": "late-day fade overnight",
         "T13": "OpEx week long", "T14": "post-OpEx short Mon-Tue", "T15": "Giot VIX90 5d", "T16": "Giot VIX90 20d", "T17": "EWMAC daily continuous",
         "T18": "IVTS < 0.92 long", "T19": "T1 + IVTS<=1", "T20": "T3 + IVTS<=1", "T21": "T4 + IVTS<=1", "T22": "T6 + IVTS<=1", "T23": "T15 + IVTS<=1",
         "T24": "VIX<35 & < EWMA long"}
for t_ in TRIALS:
    r = res[t_]; f = lambda x: f"{1e4 * x:+.1f}" if np.isfinite(x) else "nan"
    L.append(f"{t_:4s} {NAMES[t_]:28s}{' [SEEN]' if t_ in SEEN else '       '} n {r['Dn']}/{r['Cn']} | excess {f(r['D'][0])} bp (t {r['D'][1]:+.2f}) / "
             f"{f(r['C'][0])} bp (t {r['C'][1]:+.2f}) | conf yrs+ {r['yrs']}/4 holm {'Y' if r['holm'] else 'n'} | monkey {100 * r['monkey']:.0f}% | "
             f"MC P(<0) {r['mc_p_neg']:.3f} -> {'PASS' if t_ in FINAL else 'FAIL'}")
    L.append(f"{'':12s}[rep] conf SR/day {r['sr_c']:+.3f} PSR {r['psr']:.2f} DSR {r['dsr']:.2f} (strict {r['dsr_strict']:.2f}) | HHI+ {r['hhi_pos']:.3f} "
             f"HHI- {r['hhi_neg']:.3f} | conf w/o 2 best days {1e4 * r['no2best']:+.0f} bp | cost speed {r['cost_sr']:.3f}"
             + (f" | P[fail] {r.get('p_fail', float('nan')):.2f} (p* {r.get('p_star', float('nan')):.2f}) | E_R {r.get('E_R', float('nan')):+.3f}, x opp {r.get('E_R_opp', float('nan')):+.4f}" if not r["cont"] else ""))
L.append(""); L.append(f"SLEEVES PASSING ALL GATES: {len(FINAL)} {FINAL}")
L.append(f"\nSTAGE 2 (trained on {int(des_m.sum())} canonical 2016-19 trades of T1-T16; avg uniqueness {avgU:.2f}; FFD d* {dstar})")
L.append("  purged-MDA (neg log loss, design): " + ", ".join(f"{k} {v:+.4f}" for k, v in sorted(mda_m.items(), key=lambda kv: -kv[1])))
L.append(f"  kept inputs (MDA > 0): {KEEP if KEEP else 'NONE -> stage 2 not fitted'}")
for name, z in s2.items():
    L.append(f"  {name} {'bagged trees' if name == 'T25' else 'L2 logit'}: confirm keeps {z['kept']}/{z['of']} trades, excess {1e4 * z['tot']:+.0f} bp vs raw {1e4 * z['raw']:+.0f} bp | "
             f"paired p {z['p']:.3f} | w/o 2 best days {1e4 * z['no2']:+.0f} bp | beats {100 * z['rnd']:.0f}% of random filters -> {'PASS' if z['pass'] else 'FAIL'}")
L.append(f"\nPORTFOLIO (T27-T29): {'built' if len(FINAL) >= 2 else 'not applicable - fewer than 2 passing sleeves'}")
L.append("\nLOCKBOX 2024-25: CLOSED (opens only on the owner's explicit approval). Massive holdout: sealed.")
txt = "\n".join(L); print(txt)
open(os.path.join(OUT, "v2_structural_v1_report.txt"), "w", encoding="utf-8").write(txt)
pd.DataFrame({t_: M[t_] for t_ in TRIALS}, index=dates).loc[lambda d: d.index >= "2016-01-01"].to_csv(os.path.join(OUT, "v2_trial_matrix_M.csv"))
