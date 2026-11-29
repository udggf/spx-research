# A100 search v1 (PREREG_2026-11-22_a100-search-v1.md). Cells are split on the "# %%" markers by build_a100_nb.py.
# Local smoke test: set A100_KIT=<folder with the unzipped kit> and A100_SMOKE=1, then run this file with python.
# %% [1] setup and data
import io
import json
import math
import os
import subprocess
import sys
import time
import zipfile

import numpy as np
import pandas as pd

try:
    import google.colab  # noqa: F401
    IN_COLAB = True
except ImportError:
    IN_COLAB = False
for _pkg in ("numba", "lightgbm"):                    # auto-install only on Colab; elsewhere install by hand
    try:
        __import__(_pkg)
    except ImportError:
        if IN_COLAB:
            subprocess.run([sys.executable, "-m", "pip", "-q", "install", _pkg], check=False)
try:
    from numba import njit, prange
    HAVE_NUMBA = True
except ImportError:                                   # local smoke test without numba
    HAVE_NUMBA = False
    prange = range

    def njit(*a, **k):
        if a and callable(a[0]):
            return a[0]
        return lambda f: f
from math import erf, sqrt


def norm_sf(x):
    return 0.5 * (1 - erf(x / sqrt(2)))


def norm_ppf(p):                                      # Acklam approximation, |error| < 1.2e-9
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    d = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    pl = 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p)); return (((((c[0] * q + c[1]) * q + c[2]) * q + c[3]) * q + c[4]) * q + c[5]) / ((((d[0] * q + d[1]) * q + d[2]) * q + d[3]) * q + 1)
    if p > 1 - pl:
        return -norm_ppf(1 - p)
    q = p - 0.5; r = q * q
    return (((((a[0] * r + a[1]) * r + a[2]) * r + a[3]) * r + a[4]) * r + a[5]) * q / (((((b[0] * r + b[1]) * r + b[2]) * r + b[3]) * r + b[4]) * r + 1)


SMOKE = os.environ.get("A100_SMOKE") == "1"
KIT = os.environ.get("A100_KIT", "kit")
OUTD = os.environ.get("A100_OUT", "a100_out"); os.makedirs(OUTD, exist_ok=True)
if not os.path.exists(os.path.join(KIT, "events.parquet")):
    from google.colab import files                    # Colab: ask for a100_main.zip
    up = files.upload(); zipfile.ZipFile(io.BytesIO(up[next(iter(up))])).extractall(KIT)
print(open(os.path.join(KIT, "export_log.txt"), encoding="utf-8").read())
TFM = {"15m": 15, "1h": 60, "4h": 240, "daily": 390}
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]


def load_px(px):
    days = np.array(sorted(px.d.unique())); di = {d: i for i, d in enumerate(days)}
    r, cix = px.d.map(di).values, px.m.values - 570; arr = []
    for col in ("open", "high", "low", "close"):
        g = np.full((len(days), 390), np.nan); g[r, cix] = px[col].values
        arr.append(np.ascontiguousarray(pd.DataFrame(g.T).ffill().bfill().values.T, dtype=np.float64))
    return days, arr


def prep(E, days):
    """signal day / bar end -> trade day and first tradable minute (a 16:00 signal trades the next session)."""
    di = {d: i for i, d in enumerate(days)}
    sday = E.date.map(di).values.astype(np.int64); endm = E.endm.values.astype(np.int64)
    nxt = endm >= 389; tday = np.where(nxt, sday + 1, sday); s = np.where(nxt, 0, endm + 1)
    X = E.assign(sday=sday, tday=tday, s=s, sig=sday * 390 + endm, tfm=E.tf.map(TFM).values)
    X = X[(X.tday < len(days)) & np.isfinite(X.atr)].copy()
    X["year"] = days[X.tday.values].astype("U4")
    return X.sort_values(["sig", "setup"]).reset_index(drop=True)


px = pd.read_parquet(os.path.join(KIT, "spy_1m.parquet")); DAYS, (O, H, L, C) = load_px(px)
EV = prep(pd.read_parquet(os.path.join(KIT, "events.parquet")), DAYS)
POOL = prep(pd.read_parquet(os.path.join(KIT, "bar_pool.parquet")).assign(setup="POOL", dir=0), DAYS)
SET = pd.read_csv(os.path.join(KIT, "setups.csv"))
NDAYS = {per: int(np.isin(DAYS.astype("U4"), yrs).sum()) for per, yrs in (("D", DES), ("C", CON))}
print(f"{len(DAYS)} days, {len(EV)} events, {len(SET)} setups; design days {NDAYS['D']}, confirm days {NDAYS['C']}; numba {HAVE_NUMBA}")

# %% [2] trade simulator and governor (Layers 5-8, costs Layer 7, governor Layer 6)
COMM, SLIP = 0.009, 0.01


@njit
def sim_one(O, H, L, C, day, s, d, sc, sh, sl, atr, tfm, em, ek, sm, sx, T, clk, pm, pr):
    m = -1; px = 0.0
    if em == 0 or em == 3:                            # limit at the signal close (5 min) or k ATR better (30 min)
        lim = sc if em == 0 else sc - d * ek * atr
        w = 5 if em == 0 else 30
        for t in range(s, min(s + w, 390)):
            if d > 0 and L[day, t] <= lim - 0.01:
                m = t; px = min(lim, O[day, t]); break
            if d < 0 and H[day, t] >= lim + 0.01:
                m = t; px = max(lim, O[day, t]); break
    elif em == 1:                                     # next open, market
        m = s; px = O[day, s] + d * SLIP
    else:                                             # confirmation: a signal-timeframe close beyond the signal bar within 3 bars
        if tfm > 60:
            return False, 0, 0, 0.0
        for k in range(1, 4):
            be = s - 1 + k * tfm
            if be >= 389:
                break
            if be < 0:
                continue
            if (d > 0 and C[day, be] > sh) or (d < 0 and C[day, be] < sl):
                m = be + 1; px = O[day, m] + d * SLIP; break
    if m < 0:
        return False, 0, 0, 0.0
    st = (sl - sx * atr if d > 0 else sh + sx * atr) if sm == 0 else px - d * sx * atr
    R = d * (px - st)
    if R <= 0:
        return False, 0, 0, 0.0
    end = 389 if T >= 390 else min(m + T, 389)
    pos = 1.0; real = 0.0; half = False; ex = end
    tgt = px + d * (pr if pm == 1 else 1.0) * R
    for t in range(m + 1, end + 1):
        if (d > 0 and L[day, t] <= st) or (d < 0 and H[day, t] >= st):
            xp = (min(st, O[day, t]) - SLIP) if d > 0 else (max(st, O[day, t]) + SLIP)
            real += pos * d * (xp - px); pos = 0.0; ex = t; break
        if pm > 0 and not half and ((d > 0 and H[day, t] >= tgt + 0.01) or (d < 0 and L[day, t] <= tgt - 0.01)):
            xp = max(tgt, O[day, t]) if d > 0 else min(tgt, O[day, t])
            if pm == 1:
                real += pos * d * (xp - px); pos = 0.0; ex = t; break
            real += 0.5 * d * (xp - px); pos = 0.5; half = True; st = px
        if clk == 1 and t == m + 10 and d * (C[day, t] - px) <= 0:
            xp = C[day, t] - d * SLIP; real += pos * d * (xp - px); pos = 0.0; ex = t; break
    if pos > 0:
        xp = C[day, ex] - d * SLIP; real += pos * d * (xp - px)
    return True, day * 390 + m, day * 390 + ex, (real - COMM) / px * 1e4


@njit
def run_cfg(O, H, L, C, tday, s, d, sc, sh, sl, atr, tfm, htf, sig, em, ek, sm, sx, T, clk, pm, pr, hf):
    """governor: one position at a time, <= 2 trades a day, none after a loss that day. Returns per-event (taken, bp)."""
    n = len(tday); took = np.zeros(n, np.bool_); bp = np.zeros(n); busy = -1; cur = -1; cnt = 0; lost = False
    for i in range(n):
        if (hf == 1 and htf[i] != d[i]) or (hf == 2 and htf[i] != -d[i]) or sig[i] < busy:
            continue
        if tday[i] != cur:
            cur = tday[i]; cnt = 0; lost = False
        if cnt >= 2 or lost:
            continue
        ok, a, b, x = sim_one(O, H, L, C, tday[i], s[i], d[i], sc[i], sh[i], sl[i], atr[i], tfm[i], em, ek, sm, sx, T, clk, pm, pr)
        if not ok:
            continue
        busy = b; cnt += 1; took[i] = True; bp[i] = x
        if x < 0:
            lost = True
    return took, bp


@njit(parallel=True)
def eval_grid(O, H, L, C, tday, s, d, sc, sh, sl, atr, tfm, htf, sig, G, ndays):
    """G rows: em, ek, sm, sx, T, clk, pm, pr, hf. Out: trades, mean bp, day-clustered t, per-day Sharpe (all period days), total."""
    nc = G.shape[0]; out = np.zeros((nc, 5))
    for ci in prange(nc):
        g = G[ci]
        took, bp = run_cfg(O, H, L, C, tday, s, d, sc, sh, sl, atr, tfm, htf, sig, int(g[0]), g[1], int(g[2]), g[3], int(g[4]), int(g[5]), int(g[6]), g[7], int(g[8]))
        S1 = 0.0; S2 = 0.0; nd = 0; ntr = 0; cur = -1; ds = 0.0
        for i in range(len(tday)):
            if not took[i]:
                continue
            if tday[i] != cur:
                if cur >= 0:
                    S1 += ds; S2 += ds * ds; nd += 1
                cur = tday[i]; ds = 0.0
            ds += bp[i]; ntr += 1
        if cur >= 0:
            S1 += ds; S2 += ds * ds; nd += 1
        t = 0.0; sr = 0.0
        if nd > 2:
            md = S1 / nd; vd = (S2 / nd - md * md) * nd / (nd - 1)
            t = md / math.sqrt(vd) * math.sqrt(nd) if vd > 0 else 0.0
            ma = S1 / ndays; va = S2 / ndays - ma * ma
            sr = ma / math.sqrt(va) if va > 0 else 0.0
        out[ci, 0] = ntr; out[ci, 1] = S1 / ntr if ntr else 0.0; out[ci, 2] = t; out[ci, 3] = sr; out[ci, 4] = S1
    return out


def arrs(X):
    return (X.tday.values.astype(np.int64), X.s.values.astype(np.int64), X.dir.values.astype(np.int64), X.c.values.astype(np.float64),
            X.h.values.astype(np.float64), X.l.values.astype(np.float64), X.atr.values.astype(np.float64), X.tfm.values.astype(np.int64),
            X.htf.values.astype(np.int64), X.sig.values.astype(np.int64))


E_L = [(0, 0.0), (1, 0.0), (2, 0.0), (3, 0.25), (3, 0.5), (3, 0.75), (3, 1.0)]
S_L = [(0, 0.0), (0, 0.25), (0, 0.5), (0, 0.75), (0, 1.0), (0, 1.5), (1, 1.0), (1, 1.5), (1, 2.0), (1, 3.0), (1, 4.0)]
T_L = [(30, 0), (60, 0), (90, 0), (120, 0), (999, 0), (30, 1), (60, 1), (90, 1), (120, 1), (999, 1)]
P_L = [(0, 0.0), (1, 1.0), (1, 1.5), (1, 2.0), (1, 3.0), (2, 1.0)]
F_L = [0, 1, 2]
if SMOKE:
    E_L, S_L, T_L, P_L, F_L = E_L[:2], S_L[4:7], T_L[1:3], P_L[:2], F_L[:1]
DIMS = (len(E_L), len(S_L), len(T_L), len(P_L), len(F_L))
IDX = np.array(np.unravel_index(np.arange(np.prod(DIMS)), DIMS)).T
G = np.array([[E_L[a][0], E_L[a][1], S_L[b][0], S_L[b][1], T_L[c][0], T_L[c][1], P_L[e][0], P_L[e][1], F_L[f]] for a, b, c, e, f in IDX], float)
NB = np.full((len(G), 10), -1)
for ci, ix in enumerate(IDX):
    k = 0
    for dim in range(5):
        for step in (-1, 1):
            j = ix.copy(); j[dim] += step
            if 0 <= j[dim] < DIMS[dim]:
                NB[ci, k] = np.ravel_multi_index(tuple(j), DIMS); k += 1


def describe(ci):
    g = G[ci]
    ent = {0: "limit at signal close", 1: "next open", 2: "after confirmation", 3: f"limit {g[1]:.2f} ATR better"}[int(g[0])]
    stp = f"signal extreme + {g[3]:.2f} ATR" if g[2] == 0 else f"entry -/+ {g[3]:.1f} ATR"
    tim = ("close" if g[4] >= 390 else f"{int(g[4])} min") + (" + 10-min clock" if g[5] else "")
    prf = {0: "no target", 1: f"target {g[7]:.1f} R", 2: "half at 1 R, rest to breakeven"}[int(g[6])]
    flt = {0: "any HTF state", 1: "with HTF state", 2: "against HTF state"}[int(g[8])]
    return f"{ent} | stop {stp} | exit {tim} | {prf} | {flt}"


def trades_of(X, ci):
    a = arrs(X); g = G[ci]
    took, bp = run_cfg(O, H, L, C, *a, int(g[0]), g[1], int(g[2]), g[3], int(g[4]), int(g[5]), int(g[6]), g[7], int(g[8]))
    return X[took].assign(bp=bp[took])


def daily(T, years, days=DAYS):
    dd = pd.Series(0.0, index=[d for d in days if d[:4] in years])
    if len(T):
        dd = dd.add(T.groupby(days[T.tday.values]).bp.sum(), fill_value=0.0)
    return dd


def stats(T, years, days=DAYS):
    T = T[T.year.isin(years)]; dd = daily(T, years, days); tdays = T.groupby("tday").bp.sum()
    t = tdays.mean() / tdays.std(ddof=1) * np.sqrt(len(tdays)) if len(tdays) > 2 and tdays.std(ddof=1) > 0 else 0.0
    yp = {y: T[T.year == y].bp.sum() for y in years}
    return dict(n=len(T), mean=T.bp.mean() if len(T) else 0.0, t=t, total=T.bp.sum(), sr_ann=dd.mean() / dd.std() * np.sqrt(252) if dd.std() > 0 else 0.0,
                per_day=len(T) / max(len(dd), 1), yrs_pos=sum(v > 0 for v in yp.values()), years=yp)


if SMOKE:                                             # simulator sanity: a long that only rises hits its target
    _o = np.full((1, 390), 100.0); _h = _o + np.linspace(0, 2, 390)[None]; _c = _h.copy(); _l = _o.copy()
    ok, a, b, x = sim_one(_o, _h, _l, _c, 0, 1, 1, 100.0, 100.0, 99.5, 0.5, 15, 1, 0.0, 0, 0.0, 999, 0, 1, 1.0)
    print("sanity long target:", ok, a, b, round(x, 2), "bp (expect about +50 bp, exit before the close)")

# %% [3] search on DESIGN 2016-2019 only (choice = plateau score), then deflated Sharpe
t0 = time.time(); RES = []; ALL_SR = []; OK_BY = {}
setups = list(SET.itertuples(index=False))
if SMOKE:
    setups = setups[:3]
for sp in setups:
    X = EV[(EV.setup == sp.setup) & (EV.tf == sp.tf) & EV.year.isin(DES)]
    if len(X) < 30:
        RES.append(dict(setup=sp.setup, tf=sp.tf, status="too few design signals")); continue
    out = eval_grid(O, H, L, C, *arrs(X), G, NDAYS["D"])
    ok = out[:, 0] >= 60; ALL_SR += list(out[ok, 3]); OK_BY[(sp.setup, sp.tf)] = np.where(ok)[0]
    if not ok.any():
        RES.append(dict(setup=sp.setup, tf=sp.tf, status="< 60 design trades in every configuration")); continue
    tt = np.where(ok, out[:, 2], np.nan); score = np.full(len(G), -np.inf)
    for ci in np.where(ok)[0]:
        nb = [j for j in NB[ci] if j >= 0 and ok[j]]
        score[ci] = np.nanmedian(np.r_[tt[ci], tt[nb]])
    ci = int(np.argmax(score))
    RES.append(dict(setup=sp.setup, tf=sp.tf, dir=sp.dir, ci=ci, config=describe(ci), d_n=int(out[ci, 0]), d_mean=out[ci, 1], d_t=out[ci, 2],
                    d_score=score[ci], d_sr=out[ci, 3], n_cfg_ok=int(ok.sum()), best_raw_t=float(np.nanmax(tt)),
                    status="chosen" if (out[ci, 2] > 0 and score[ci] > 0) else "no plateau with t > 0"))
    print(f"{sp.setup:18s} {sp.tf:5s} configs ok {ok.sum():6d} | choice t {out[ci, 2]:+.2f} score {score[ci]:+.2f} | {time.time() - t0:.0f}s", flush=True)
NTRIAL, VSR = len(ALL_SR), float(np.var(ALL_SR)) if ALL_SR else 0.0
emg = 0.5772156649
SR0 = math.sqrt(VSR) * ((1 - emg) * norm_ppf(1 - 1 / NTRIAL) + emg * norm_ppf(1 - 1 / (NTRIAL * math.e))) if NTRIAL > 1 else 0.0
for r in RES:
    if "ci" not in r:
        continue
    X = EV[(EV.setup == r["setup"]) & (EV.tf == r["tf"]) & EV.year.isin(DES)]
    dd = daily(trades_of(X, r["ci"]), DES); sr = dd.mean() / dd.std() if dd.std() > 0 else 0.0
    sk, ku = float(dd.skew()), float(dd.kurt() + 3)
    den = 1 - sk * sr + (ku - 1) / 4 * sr * sr
    r["dsr"] = 1 - norm_sf((sr - SR0) * math.sqrt(len(dd) - 1) / math.sqrt(den)) if den > 0 else float("nan")
print(f"design search done in {time.time() - t0:.0f}s: {NTRIAL} scored configurations, SR0 {SR0:.4f} per day")


# ---- ADDENDUM 1.1 (reported, not a gate): PBO by CSCV on the design period (2,000 sampled configurations + the chosen one)
@njit(parallel=True)
def day_matrix(O, H, L, C, tday, s, d, sc, sh, sl, atr, tfm, htf, sig, Gs, nd):
    M = np.zeros((nd, Gs.shape[0]))
    for j in prange(Gs.shape[0]):
        g = Gs[j]
        took, bp = run_cfg(O, H, L, C, tday, s, d, sc, sh, sl, atr, tfm, htf, sig, int(g[0]), g[1], int(g[2]), g[3], int(g[4]), int(g[5]), int(g[6]), g[7], int(g[8]))
        for i in range(len(tday)):
            if took[i] and tday[i] < nd:
                M[tday[i], j] += bp[i]
    return M


def cscv_pbo(M, S=16):
    """Bailey et al. CSCV: share of the C(S, S/2) splits where the in-sample best is at or below the out-of-sample median."""
    from itertools import combinations
    blocks = np.array_split(np.arange(M.shape[0]), S)
    s1 = np.array([M[b].sum(0) for b in blocks]); s2 = np.array([(M[b] ** 2).sum(0) for b in blocks]); nb_ = np.array([len(b) for b in blocks])
    K = M.shape[1]; lam = []

    def sharpe(msk):
        n_ = nb_[msk].sum(); mu = s1[msk].sum(0) / n_; var = s2[msk].sum(0) / n_ - mu ** 2
        return np.where(var > 0, mu / np.sqrt(np.maximum(var, 1e-300)), 0.0)
    for comb in combinations(range(S), S // 2):
        i_ = np.zeros(S, bool); i_[list(comb)] = True
        best = int(np.argmax(sharpe(i_))); oos = sharpe(~i_)
        w = (np.sum(oos < oos[best]) + 0.5 * np.sum(oos == oos[best]) + 0.5) / (K + 1)     # relative OOS rank of the IS best
        lam.append(math.log(w / (1 - w)))
    lam = np.array(lam); return float((lam <= 0).mean()), float(np.median(lam))


ND_DES = int(sum(1 for x in DAYS if x[:4] in DES)); rng_p = np.random.default_rng(11)
assert all(x[:4] in DES for x in DAYS[:ND_DES]), "design days must come first in DAYS"
for r in RES:
    if "ci" not in r:
        continue
    X = EV[(EV.setup == r["setup"]) & (EV.tf == r["tf"]) & EV.year.isin(DES)]
    pool = np.setdiff1d(OK_BY[(r["setup"], r["tf"])], [r["ci"]])
    pick = rng_p.choice(pool, size=min(2000, len(pool)), replace=False) if len(pool) else np.array([], np.int64)
    cols_ = np.r_[r["ci"], pick].astype(np.int64)
    if len(cols_) < 10:
        r["pbo"] = float("nan"); continue
    r["pbo"], r["pbo_lambda_med"] = cscv_pbo(day_matrix(O, H, L, C, *arrs(X), G[cols_], ND_DES))
print("PBO (CSCV, reported):", ", ".join(f"{r['setup']}/{r['tf']} {r['pbo']:.2f}" for r in RES if "pbo" in r))

# %% [4] CONFIRM 2020-2023 with the frozen choice, Holm across setups
for r in RES:
    if r.get("status") != "chosen":
        continue
    X = EV[(EV.setup == r["setup"]) & (EV.tf == r["tf"]) & EV.year.isin(CON)]
    Tc = trades_of(X, r["ci"]); st = stats(Tc, CON)
    r.update(c_n=st["n"], c_mean=st["mean"], c_t=st["t"], c_yrs_pos=st["yrs_pos"], c_sr=st["sr_ann"], c_p=norm_sf(st["t"]))
    # ADDENDUM 1.2 / 1.3 (reported): concentration (AFML 14) and Carver cost speed, on confirm and on 2016-23
    Ta = trades_of(EV[(EV.setup == r["setup"]) & (EV.tf == r["tf"]) & EV.year.isin(DES + CON)], r["ci"])
    for tag, T_, yrs in (("c", Tc, CON), ("all", Ta, DES + CON)):
        dd = daily(T_, yrs).values; pos, neg = dd[dd > 0], -dd[dd < 0]

        def hhi(x):
            if len(x) < 2:
                return float("nan")
            w = x / x.sum(); return float(((w ** 2).sum() - 1 / len(x)) / (1 - 1 / len(x)))
        r[f"{tag}_hhi_pos"], r[f"{tag}_hhi_neg"] = hhi(pos), hhi(neg)
        r[f"{tag}_no2best"] = float(dd.sum() - np.sort(dd)[-2:].sum()) if len(dd) >= 2 else float("nan")
    g_ = G[r["ci"]]; legs = 1 + (1 if int(g_[0]) in (1, 2) else 0)            # exit counted as market; entry market for next open / confirmation
    px = float(Ta.c.mean()) if len(Ta) else float("nan"); cost_bp = (COMM + SLIP * legs) / px * 1e4
    dda = daily(Ta, DES + CON).values; yrs_n = len(DES + CON)
    r["cost_sr"] = float(len(Ta) / yrs_n * cost_bp / (dda.std() * math.sqrt(252))) if dda.std() > 0 else float("nan")
    r["cost_flag"] = bool(r["cost_sr"] > 0.13)
cand = sorted([r for r in RES if "c_p" in r], key=lambda r: r["c_p"]); m = len(cand); alive = True
for k, r in enumerate(cand):
    alive = alive and r["c_p"] <= 0.05 / (m - k)
    r["holm"] = alive
    r["gate1"] = bool(alive and r["c_n"] >= 30 and r["c_mean"] > 0 and r["c_yrs_pos"] >= 3)
    if SMOKE:                                         # smoke test only: push every setup through gates 2-3 to exercise the code
        r["gate1"] = True
print(f"confirm: {m} setups tested, {sum(r['gate1'] for r in cand)} pass gate 1")

# %% [5] gates 2 and 3: random-entry benchmark (2017-2023) and Monte Carlo
NMONK, NMC = (50, 100) if SMOKE else (8000, 2500)


@njit(parallel=True)
def monkey(O, H, L, C, pidx_by_year, counts, P_tday, P_s, P_sc, P_sh, P_sl, P_atr, P_tfm, P_htf, P_sig, dirv, g, nrun, seed):
    out = np.zeros(nrun)
    for r in prange(nrun):
        np.random.seed(seed + r)
        tot = 0
        for y in range(len(counts)):
            tot += counts[y]
        pick = np.empty(tot, np.int64); k = 0
        for y in range(len(counts)):
            pool = pidx_by_year[y]
            for _ in range(counts[y]):
                pick[k] = pool[np.random.randint(0, len(pool))]; k += 1
        pick = np.sort(pick)
        dd = np.full(tot, dirv, np.int64)
        took, bp = run_cfg(O, H, L, C, P_tday[pick], P_s[pick], dd, P_sc[pick], P_sh[pick], P_sl[pick], P_atr[pick], P_tfm[pick], P_htf[pick],
                           P_sig[pick], int(g[0]), g[1], int(g[2]), g[3], int(g[4]), int(g[5]), int(g[6]), g[7], int(g[8]))
        out[r] = bp.sum()
    return out


MY = [str(y) for y in range(2017, 2024)]
for r in RES:
    if not r.get("gate1"):
        continue
    Xall = EV[(EV.setup == r["setup"]) & (EV.tf == r["tf"]) & EV.year.isin(MY)]
    real = trades_of(Xall, r["ci"]).bp.sum()
    Pt = POOL[(POOL.tf == r["tf"]) & POOL.year.isin(MY)].reset_index(drop=True)
    by = [np.where(Pt.year.values == y)[0].astype(np.int64) for y in MY]
    cnt = np.array([int((Xall.year == y).sum()) for y in MY], np.int64)
    pa = arrs(Pt)
    try:
        from numba.typed import List
        byl = List(by)
    except ImportError:
        byl = by
    sims = monkey(O, H, L, C, byl, cnt, pa[0], pa[1], pa[3], pa[4], pa[5], pa[6], pa[7], pa[8], pa[9], int(r["dir"]), G[r["ci"]], NMONK, 22)
    r["monkey_pct"] = float((sims < real).mean()); r["gate2"] = r["monkey_pct"] >= 0.90
    T = trades_of(EV[(EV.setup == r["setup"]) & (EV.tf == r["tf"]) & EV.year.isin(DES + CON)], r["ci"])
    dd = daily(T, DES + CON).values; rng = np.random.default_rng(7)
    boot = rng.choice(dd, size=(NMC, len(dd)), replace=True); eq = boot.cumsum(1)
    mdd = (np.maximum.accumulate(eq, 1) - eq).max(1)
    r["mc_p_neg"] = float((eq[:, -1] < 0).mean()); r["mc_dd95_bp"] = float(np.percentile(mdd, 95)); r["gate3"] = r["mc_p_neg"] < 0.05
    st = stats(T, DES + CON); r.update(all_n=st["n"], all_mean=st["mean"], all_sr=st["sr_ann"], trades_per_day=st["per_day"],
                                       exp_x_opp_bp_day=st["mean"] * st["per_day"])
FIN = [r for r in RES if r.get("gate1") and r.get("gate2") and r.get("gate3")]
if SMOKE:                                             # smoke test only: exercise the book / lockbox code
    FIN = [r for r in RES if "monkey_pct" in r]
print(f"finalists: {len(FIN)}")

# %% [6] book (all finalists, one governor) and frozen report - saved BEFORE the lockbox
def book_trades(EVx, fin, years):
    cand = []
    for r in fin:
        X = EVx[(EVx.setup == r["setup"]) & (EVx.tf == r["tf"]) & EVx.year.isin(years)]
        a = arrs(X); g = G[r["ci"]]
        for i in range(len(X)):
            if (g[8] == 1 and a[8][i] != a[2][i]) or (g[8] == 2 and a[8][i] != -a[2][i]):
                continue
            ok, en, ex, bp = sim_one(O_, H_, L_, C_, a[0][i], a[1][i], a[2][i], a[3][i], a[4][i], a[5][i], a[6][i], a[7][i],
                                     int(g[0]), g[1], int(g[2]), g[3], int(g[4]), int(g[5]), int(g[6]), g[7])
            if ok:
                cand.append((a[9][i], a[0][i], ex, bp, r["setup"] + "/" + r["tf"], X.year.values[i]))
    cand.sort(); took = []; busy = -1; cur = -1; cnt = 0; lost = False
    for sig, tday, ex, bp, name, yr in cand:
        if sig < busy:
            continue
        if tday != cur:
            cur, cnt, lost = tday, 0, False
        if cnt >= 2 or lost:
            continue
        took.append((tday, bp, name, yr)); busy = ex; cnt += 1; lost = bp < 0
    return pd.DataFrame(took, columns=["tday", "bp", "setup", "year"])


O_, H_, L_, C_ = O, H, L, C
BOOK = book_trades(EV, FIN, DES + CON) if FIN else pd.DataFrame(columns=["tday", "bp", "setup", "year"])
lines = ["A100 SEARCH v1 - REPORT (PREREG_2026-11-22_a100-search-v1.md)" + ("  [SMOKE TEST - NOT A RESULT]" if SMOKE else ""), "",
         f"grid {len(G)} configurations per setup; {NTRIAL} scored configurations in all; SR0 (expected best by luck) {SR0:.4f} per day", ""]
cols = ["setup", "tf", "status", "config", "d_n", "d_mean", "d_t", "d_score", "dsr", "c_n", "c_mean", "c_t", "c_yrs_pos", "holm", "gate1",
        "monkey_pct", "gate2", "mc_p_neg", "mc_dd95_bp", "gate3", "all_mean", "all_sr", "trades_per_day", "exp_x_opp_bp_day",
        "pbo", "pbo_lambda_med", "c_hhi_pos", "c_hhi_neg", "c_no2best", "all_hhi_pos", "all_hhi_neg", "all_no2best", "cost_sr", "cost_flag"]
R = pd.DataFrame(RES).reindex(columns=cols); R.to_csv(os.path.join(OUTD, "a100_setups.csv"), index=False)
for r in RES:
    if "ci" not in r:
        lines.append(f"{r['setup']:18s} {r['tf']:5s} {r['status']}"); continue
    s_ = (f"{r['setup']:18s} {r['tf']:5s} design n {r['d_n']} mean {r['d_mean']:+.2f} bp t {r['d_t']:+.2f} (score {r['d_score']:+.2f}, DSR {r.get('dsr', float('nan')):.2f})")
    if "c_n" in r:
        s_ += f" | confirm n {r['c_n']} mean {r['c_mean']:+.2f} bp t {r['c_t']:+.2f} yrs+ {r['c_yrs_pos']}/4 holm {r['holm']}"
    if "monkey_pct" in r:
        s_ += f" | beats {100 * r['monkey_pct']:.1f}% of random | MC P(<0) {r['mc_p_neg']:.3f} dd95 {r['mc_dd95_bp']:.0f} bp"
    s_ += " -> FINALIST" if r in FIN else ""
    lines.append(s_); lines.append(f"{'':24s}{r['config']}")
    if "pbo" in r or "cost_sr" in r:                  # addendum 1: reported only, never a gate
        lines.append(f"{'':24s}[reported] PBO {r.get('pbo', float('nan')):.2f}"
                     + (f" | confirm HHI+ {r['c_hhi_pos']:.3f} HHI- {r['c_hhi_neg']:.3f} total w/o 2 best days {r['c_no2best']:+.0f} bp"
                        f" | 2016-23 w/o 2 best {r['all_no2best']:+.0f} bp | cost speed {r['cost_sr']:.3f} SR/yr{' (> 0.13)' if r['cost_flag'] else ''}"
                        if "cost_sr" in r else ""))
lines.append(""); lines.append(f"FINALISTS: {len(FIN)}")
for r in FIN:
    lines.append(f"  {r['setup']}/{r['tf']}: {r['config']} | 2016-23 mean {r['all_mean']:+.2f} bp, Sharpe {r['all_sr']:.2f}, "
                 f"{r['trades_per_day']:.2f} trades/day, expectancy x opportunity {r['exp_x_opp_bp_day']:+.3f} bp/day")
if len(BOOK):
    for per, yrs in (("design 2016-19", DES), ("confirm 2020-23", CON)):
        st = stats(BOOK.assign(year=BOOK.year), yrs)
        lines.append(f"BOOK {per}: n {st['n']} mean {st['mean']:+.2f} bp t {st['t']:+.2f} Sharpe {st['sr_ann']:.2f} total {st['total']:+.0f} bp")
txt = "\n".join(lines); print(txt)
open(os.path.join(OUTD, "a100_report.txt"), "w", encoding="utf-8").write(txt)
json.dump([{k: (v if not isinstance(v, (np.floating, np.integer, np.bool_)) else v.item()) for k, v in r.items() if k != "years"} for r in FIN],
          open(os.path.join(OUTD, "a100_finalists_frozen.json"), "w"), indent=1, default=str)
print("Frozen finalists saved. Download a100_out before opening the lockbox.")

# %% [7] STAGE 2 - strict ML filter: multi-timeframe inputs, fitted on 2016-19 only, one-shot confirm 2020-23
try:
    import lightgbm as lgb
    HAVE_LGB = True
except ImportError:
    HAVE_LGB = False
    assert SMOKE, "lightgbm is required for the real run (pip install lightgbm)"
FCOLS = [c_ for c_ in EV.columns if c_.startswith("f_")]
SCODE = {(s_.setup, s_.tf): k for k, s_ in enumerate(SET.itertuples(index=False))}
CANDS = [r for r in RES if "ci" in r]                  # RULES-ALL: every setup with a stage-1 setting


def candidates(EVx, arrsO):
    """every signal of the RULES-ALL setups traded with its stage-1 setting, no governor (label = net bp)."""
    Ox, Hx, Lx, Cx = arrsO; parts = []
    for r in CANDS:
        X = EVx[(EVx.setup == r["setup"]) & (EVx.tf == r["tf"])]
        if not len(X):
            continue
        a = arrs(X); g = G[r["ci"]]; ok = np.zeros(len(X), bool); ex = np.zeros(len(X), np.int64); bp = np.zeros(len(X))
        for i in range(len(X)):
            if (g[8] == 1 and a[8][i] != a[2][i]) or (g[8] == 2 and a[8][i] != -a[2][i]):
                continue
            ok[i], _, ex[i], bp[i] = sim_one(Ox, Hx, Lx, Cx, a[0][i], a[1][i], a[2][i], a[3][i], a[4][i], a[5][i], a[6][i], a[7][i],
                                             int(g[0]), g[1], int(g[2]), g[3], int(g[4]), int(g[5]), int(g[6]), g[7])
        parts.append(X.assign(ok=ok, ex=ex, bp=bp, g_setup=SCODE[(r["setup"], r["tf"])])[["sig", "tday", "year", "ok", "ex", "bp", "g_setup"] + FCOLS])
    return pd.concat(parts).sort_values("sig", kind="stable").reset_index(drop=True)


def governed(CD, keep):
    """one governor over the kept, tradable signals (one position, <= 2 a day, none after a loss)."""
    sig, td, ex, bp, yr = CD.sig.values, CD.tday.values, CD.ex.values, CD.bp.values, CD.year.values
    out = []; busy = -1; cur = -1; cnt = 0; lost = False
    for i in np.where(keep & CD.ok.values)[0]:
        if sig[i] < busy:
            continue
        if td[i] != cur:
            cur, cnt, lost = td[i], 0, False
        if cnt >= 2 or lost:
            continue
        out.append((td[i], bp[i], yr[i])); busy = ex[i]; cnt += 1; lost = bp[i] < 0
    return pd.DataFrame(out, columns=["tday", "bp", "year"])


def Xmat(CD):
    X = CD[["g_setup"] + FCOLS].copy(); X["g_setup"] = X["g_setup"].astype("category")
    return X


def fit(CDt, setting):
    nl, ml, rounds = setting; y = CDt.bp.values; lo, hi = np.percentile(y, [1, 99]); y = np.clip(y, lo, hi)
    if HAVE_LGB:
        prm = dict(objective="regression", learning_rate=0.03, num_leaves=nl, min_data_in_leaf=ml, feature_fraction=0.8,
                   bagging_fraction=0.8, bagging_freq=1, seed=7, verbose=-1, num_threads=0)
        return lgb.train(prm, lgb.Dataset(Xmat(CDt), y, categorical_feature=["g_setup"]), rounds)
    Z = np.nan_to_num(CDt[FCOLS].values.astype(float)); mu, sd = Z.mean(0), Z.std(0) + 1e-9   # smoke-test stand-in (ridge)
    Z = (Z - mu) / sd; w = np.linalg.solve(Z.T @ Z + 100 * np.eye(Z.shape[1]), Z.T @ (y - y.mean()))
    return ("ridge", mu, sd, w, y.mean())


def predict(m, CDx):
    if HAVE_LGB:
        return m.predict(Xmat(CDx))
    _, mu, sd, w, b = m; return ((np.nan_to_num(CDx[FCOLS].values.astype(float)) - mu) / sd) @ w + b


def day_t(T):
    s_ = T.groupby("tday").bp.sum()
    return s_.mean() / s_.std(ddof=1) * np.sqrt(len(s_)) if len(s_) > 2 and s_.std(ddof=1) > 0 else -9.0


SETTINGS = [(nl, ml, rd) for nl in (7, 15) for ml in (100, 300) for rd in (150, 400)]
TAUS = [-1.0, 0.0, 1.0, 2.0, 3.0, 5.0, 8.0]
if SMOKE:
    SETTINGS, TAUS = SETTINGS[:2], TAUS[:3]
t0 = time.time(); CD = candidates(EV, (O, H, L, C)); DY = ["2017", "2018", "2019"]
print(f"stage 2: {len(CANDS)} RULES-ALL setups, {len(CD)} signals, {int(CD.ok.sum())} tradable, {len(FCOLS)} multi-timeframe inputs")
oof = {}
for st_ in SETTINGS:
    p = np.full(len(CD), np.nan)
    for vy in DY:
        tr = CD.ok.values & (CD.year.values < vy); te = CD.year.values == vy
        p[te] = predict(fit(CD[tr], st_), CD[te])
    oof[st_] = p
OOFM = CD.year.isin(DY).values; best = None; TRIALS2 = []
for st_ in SETTINGS:
    for tau in TAUS:
        T = governed(CD[OOFM], oof[st_][OOFM] > tau); tt = day_t(T); TRIALS2.append((st_, tau, len(T), tt))
        if len(T) >= 100 and (best is None or tt > best[3]):
            best = (st_, tau, len(T), tt)
lines2 = ["STAGE 2 - STRICT ML FILTER (PREREG stage 2)" + ("  [SMOKE TEST - NOT A RESULT]" if SMOKE else ""), "",
          f"{len(CANDS)} RULES-ALL setups, {len(CD)} signals, {len(FCOLS)} inputs over 5m / 15m / 1h / 4h / daily + forming bars + session",
          f"design walk-forward 2017-19: {len(TRIALS2)} (setting, threshold) pairs tried"]
if "f_cf_share" in CD:                                # [info] confluence: share of the 72 indicator votes that agree with the trade
    lines2.append("[info] confluence vs result, every tradable RULES-ALL signal, no governor (agree share of 72 indicator votes):")
    edges = [0, 0.3, 0.4, 0.5, 0.6, 0.7, 1.01]
    for per, yrs in (("2016-19", DES), ("2020-23", CON)):
        Z = CD[CD.ok.values & CD.year.isin(yrs).values]; b = pd.cut(Z.f_cf_share, edges, right=False)
        g_ = Z.groupby(b, observed=False).bp.agg(["size", "mean"])
        lines2.append(f"  {per}: " + " | ".join(f"{iv.left:.0%}-{min(iv.right, 1):.0%}: n {int(r_['size'])} {r_['mean']:+.2f} bp" for iv, r_ in g_.iterrows()))
ML_PASS, MODEL, TAU = False, None, None
if best is None:
    lines2.append("no setting reached 100 trades on 2017-19 out-of-year predictions -> stage 2 FAILS")
else:
    BEST_SET, TAU = best[0], best[1]
    lines2.append(f"chosen: leaves {BEST_SET[0]}, min leaf {BEST_SET[1]}, {BEST_SET[2]} rounds, take if predicted > {TAU:+.1f} bp "
                  f"(2017-19 out-of-year: n {best[2]}, day t {best[3]:+.2f})")
    MODEL = fit(CD[CD.ok.values & CD.year.isin(DES).values], BEST_SET)
    CC = CD[CD.year.isin(CON)].reset_index(drop=True); pc = predict(MODEL, CC); keep = pc > TAU
    TM, TR = governed(CC, keep), governed(CC, np.ones(len(CC), bool))
    sm_, sr_ = stats(TM, CON), stats(TR, CON)
    dm, dr = daily(TM, CON), daily(TR, CON); diff = (dm - dr).values
    pt = diff.mean() / diff.std(ddof=1) * np.sqrt(len(diff)) if diff.std(ddof=1) > 0 else 0.0; pp = norm_sf(pt)
    no2 = dm.sum() - dm.sort_values().iloc[-2:].sum()
    q = keep[CC.ok.values].mean() if CC.ok.any() else 0.0; rng2 = np.random.default_rng(11); NR = 100 if SMOKE else 2000
    rnd = np.array([governed(CC, rng2.random(len(CC)) < q).bp.sum() for _ in range(NR)]); rpct = float((rnd < TM.bp.sum()).mean())
    g = dict(confirm=sm_["mean"] > 0 and sm_["t"] >= 2, beats_rules=pp < 0.05, without_2_best=no2 > 0, beats_random=rpct >= 0.90)
    ML_PASS = all(g.values())
    lines2 += [f"CONFIRM 2020-23 RULES-ALL: n {sr_['n']} mean {sr_['mean']:+.2f} bp t {sr_['t']:+.2f} Sharpe {sr_['sr_ann']:.2f} total {sr_['total']:+.0f} bp",
               f"CONFIRM 2020-23 ML book : n {sm_['n']} mean {sm_['mean']:+.2f} bp t {sm_['t']:+.2f} Sharpe {sm_['sr_ann']:.2f} total {sm_['total']:+.0f} bp "
               f"(keeps {100 * q:.0f}% of signals)",
               f"paired daily ML - RULES-ALL: t {pt:+.2f}, one-sided p {pp:.4f} | total without 2 best days {no2:+.0f} bp | beats {100 * rpct:.1f}% of "
               f"{NR} random filters", "gates: " + ", ".join(f"{k} {'PASS' if v else 'FAIL'}" for k, v in g.items()),
               f"STAGE 2 -> {'PASS' if ML_PASS else 'FAIL (stage 1 stands alone)'}"]
    if SMOKE:                                         # smoke test only: exercise the lockbox ML path (after the verdict is written)
        ML_PASS = True
    info = []                                         # info only: expanding refit each confirm year
    for y in CON:
        trm = CD.ok.values & (CD.year.values < y); te = CD.year.values == y
        info.append(governed(CD[te], predict(fit(CD[trm], BEST_SET), CD[te]) > TAU))
    TI = pd.concat(info); si = stats(TI, CON)
    lines2.append(f"[info] yearly expanding refit 2020-23: n {si['n']} mean {si['mean']:+.2f} bp t {si['t']:+.2f} total {si['total']:+.0f} bp")
    if HAVE_LGB:
        MODEL.save_model(os.path.join(OUTD, "a100_stage2_model.txt"))
        imp = pd.Series(MODEL.feature_importance("gain"), index=["g_setup"] + FCOLS).sort_values(ascending=False)
        imp.to_csv(os.path.join(OUTD, "a100_stage2_importance.csv")); lines2.append("top inputs by gain: " + ", ".join(imp.index[:12]))
json.dump(dict(pass_=ML_PASS, setting=list(best[0]) if best else None, tau=TAU, features=FCOLS, trials=[[list(a), b, c, d] for a, b, c, d in TRIALS2]),
          open(os.path.join(OUTD, "a100_stage2_frozen.json"), "w"), indent=1, default=str)
txt2 = "\n".join(lines2); print(txt2); open(os.path.join(OUTD, "a100_stage2_report.txt"), "w", encoding="utf-8").write(txt2)
print(f"stage 2 done in {time.time() - t0:.0f}s")

# %% [8] LOCKBOX 2024-25 - run ONCE, only after the reports above are saved
OPEN_LOCKBOX = False      # set to True and run this cell ONLY after the results have been downloaded (cell 9)
OPEN_LOCKBOX = OPEN_LOCKBOX or os.environ.get("A100_OPEN_LOCKBOX") == "1"
LOCKF = os.path.join(OUTD, "a100_lockbox_result.txt")
if not OPEN_LOCKBOX and not os.path.exists(LOCKF):
    print("Lockbox still closed. Download the results (cell 9), then set OPEN_LOCKBOX = True here and run this cell, then cell 9 again.")
elif os.path.exists(LOCKF):
    print("Lockbox already opened - showing the saved result, nothing is recomputed:"); print(open(LOCKF, encoding="utf-8").read())
elif not FIN and not ML_PASS:
    open(LOCKF, "w").write("No finalists and stage 2 failed: the lockbox was not needed and stays closed.")
    print("No finalists and stage 2 failed: lockbox stays closed.")
else:
    LK = os.environ.get("A100_LOCK", "lockbox")
    if not os.path.exists(os.path.join(LK, "events_lockbox.parquet")):
        from google.colab import files
        up = files.upload(); zipfile.ZipFile(io.BytesIO(up[next(iter(up))])).extractall(LK)
    if SMOKE:                                         # smoke test: load the files but score on 2023 (main data), never the lockbox
        print("smoke: lockbox files load ->", len(pd.read_parquet(os.path.join(LK, "events_lockbox.parquet"))), "events (not scored)")
        LDAYS, (O_, H_, L_, C_) = DAYS, (O, H, L, C); LEV = EV[EV.year == "2023"].copy()
    else:
        lpx = pd.read_parquet(os.path.join(LK, "spy_1m_lockbox.parquet")); LDAYS, (O_, H_, L_, C_) = load_px(lpx)
        LEV = prep(pd.read_parquet(os.path.join(LK, "events_lockbox.parquet")), LDAYS)
    LY = sorted(set(LEV.year)); out = [("[SMOKE: 2023 STAND-IN] " if SMOKE else "") + f"LOCKBOX {LDAYS[0]} .. {LDAYS[-1]} (frozen; pass = mean net > 0)", ""]
    for r in FIN:
        T = book_trades(LEV, [r], LY); st = stats(T, LY, LDAYS)
        out.append(f"{r['setup']}/{r['tf']}: n {st['n']} mean {st['mean']:+.2f} bp t {st['t']:+.2f} total {st['total']:+.0f} bp -> "
                   f"{'PASS' if st['n'] and st['mean'] > 0 else 'FAIL'}")
    if FIN:
        T = book_trades(LEV, FIN, LY); st = stats(T, LY, LDAYS)
        out.append(f"BOOK: n {st['n']} mean {st['mean']:+.2f} bp t {st['t']:+.2f} Sharpe {st['sr_ann']:.2f} total {st['total']:+.0f} bp -> "
                   f"{'PASS' if st['n'] and st['mean'] > 0 else 'FAIL'}")
    if ML_PASS:
        _D = DAYS; DAYS = LDAYS                       # trades index the lockbox days from here on
        LC = candidates(LEV, (O_, H_, L_, C_)); TM = governed(LC, predict(MODEL, LC) > TAU); TR = governed(LC, np.ones(len(LC), bool))
        for nm, T in (("ML book (stage 2)", TM), ("RULES-ALL (reference)", TR)):
            st = stats(T, LY, LDAYS)
            out.append(f"{nm}: n {st['n']} mean {st['mean']:+.2f} bp t {st['t']:+.2f} Sharpe {st['sr_ann']:.2f} total {st['total']:+.0f} bp"
                       + (f" -> {'PASS' if st['n'] and st['mean'] > 0 else 'FAIL'}" if nm.startswith("ML") else ""))
        DAYS = _D
    txt = "\n".join(out); print(txt); open(LOCKF, "w", encoding="utf-8").write(txt)

# %% [9] download everything
zp = "a100_results.zip"
with zipfile.ZipFile(zp, "w") as z:
    for f in os.listdir(OUTD):
        z.write(os.path.join(OUTD, f), f)
try:
    from google.colab import files
    files.download(zp)
except ImportError:
    print("saved", os.path.abspath(zp))
