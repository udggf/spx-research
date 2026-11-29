"""Does classic TA work better in some market states? (PREREG_2026-11-26_ta-by-state_v1.md). Select on 2016-19, hold in 2020-23 AND 2024-25, placebo.
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore ta_by_state_v1.py ~/mm/in/lockbox_build ~/fwdB/data/VIX_History.csv <out json>"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from scipy.stats import rankdata

BD, VXF, OUTJ = sys.argv[1:4]
P = lambda *a: print(*a, flush=True)  # noqa: E731
YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_high", "B_low", "B_ffill"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int)
days = sorted(b.date.unique()); dord = {d: i for i, d in enumerate(days)}; ND = len(days)
M = {}
inn = (b.minute >= 570) & (b.minute <= 959); di = b.date.map(dord).values
for c in ("B_close", "B_high", "B_low"):
    g = np.full((ND, 390), np.nan); g[di[inn], b.minute.values[inn] - 570] = b[c].values[inn]; M[c] = pd.DataFrame(g.T).ffill().bfill().values.T
C, H, L = M["B_close"], M["B_high"], M["B_low"]
ok = ((~b.date.isin(EARLY)) & (b.minute >= 600) & (b.minute <= 900) & (b.B_ffill != 1) & ((b.minute - 599 - b.date.map(dord) % 5) % 5 == 0)).values
R = b[ok][["date", "minute"]].reset_index(drop=True); d_i = R.date.map(dord).values; j_i = R.minute.values - 570; N = len(R)
cl = C[d_i, j_i]
Y = {"15m": np.where(j_i + 15 <= 385, C[d_i, np.minimum(j_i + 15, 385)] / cl - 1, np.nan),
     "60m": np.where(j_i + 60 <= 385, C[d_i, np.minimum(j_i + 60, 385)] / cl - 1, np.nan), "close": C[d_i, 385] / cl - 1}


def ind_set(c, h, l):
    s = pd.Series(c); out = {}
    for n in (14, 2):
        dlt = s.diff(); up = dlt.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-dlt.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
        out[f"RSI{n}"] = 100 - 100 / (1 + up / dn.replace(0, np.nan))
    e = {k: s.ewm(span=k, adjust=False).mean() for k in (8, 12, 20, 26, 60, 120, 250)}
    mac = e[12] - e[26]; out["MACD hist"] = (mac - mac.ewm(span=9, adjust=False).mean()) / s * 1e4
    lo, hi = pd.Series(l).rolling(14).min(), pd.Series(h).rolling(14).max(); out["Stoch %K"] = (s - lo) / (hi - lo).replace(0, np.nan)
    mu, sd = s.rolling(20).mean(), s.rolling(20).std(ddof=0); out["Bollinger %B"] = (s - mu) / (2 * sd); out["Bollinger width"] = 4 * sd / mu
    tp = (pd.Series(h) + pd.Series(l) + s) / 3; out["CCI"] = (tp - tp.rolling(20).mean()) / (0.015 * tp.rolling(20).std(ddof=0))
    out["ROC10"] = s / s.shift(10) - 1
    for k in (8, 20, 60, 120, 250):
        out[f"EMA{k} distance"] = (s / e[k] - 1) * 1e4
    out["EMA stack"] = sum(np.sign(e[a] - e[b_]) for a, b_ in ((8, 20), (20, 60), (60, 120), (120, 250)))
    return {k: v.values for k, v in out.items()}


IND = {}
for tf, Lm in (("5m", 5), ("15m", 15), ("1h", 60)):
    ends = list(range(Lm - 1, 390, Lm)); ends = ends + ([389] if ends[-1] != 389 else []); E = np.array(ends)
    starts = np.concatenate([[0], E[:-1] + 1])
    bc = C[:, E].ravel(); bh = np.stack([H[:, s_:e_ + 1].max(1) for s_, e_ in zip(starts, E)], 1).ravel(); bl = np.stack([L[:, s_:e_ + 1].min(1) for s_, e_ in zip(starts, E)], 1).ravel()
    F = ind_set(bc, bh, bl); nb = len(E)
    cnt = np.searchsorted(E, j_i, side="right")                     # completed bars today at the decision minute
    flat = d_i * nb + cnt - 1                                        # cnt == 0 -> previous day's last bar
    for k, v in F.items():
        IND[f"{k} @{tf}"] = v[flat]
dc = C[:, 389]; Fd = ind_set(dc, H.max(1), L.min(1)); prev = d_i - 1
for k in ("RSI14", "RSI2", "Bollinger %B", "ROC10"):
    IND[f"{k} @daily"] = np.where(prev >= 0, Fd[k][np.maximum(prev, 0)], np.nan)
sd_ = pd.Series(dc)
for k in (20, 50, 200):
    em = sd_.ewm(span=k, adjust=False).mean().values; IND[f"EMA{k} distance @daily"] = np.where(prev >= 0, (cl / em[np.maximum(prev, 0)] - 1) * 1e4, np.nan)
NAMES = sorted(IND); XI = np.stack([IND[k] for k in NAMES], 1).astype(np.float64); del IND
P("decisions", N, "indicators", len(NAMES))
# conditions
V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vix = V.set_index("date").CLOSE
vprev = np.array([vix.get(days[i - 1], np.nan) if i else np.nan for i in range(ND)])[d_i]
dc = C[:, 389]; dh = H.max(1); dlo = L.min(1); rng_d = dh - dlo
ema200 = pd.Series(dc).ewm(span=200, adjust=False).mean().values; ema50 = pd.Series(dc).ewm(span=50, adjust=False).mean().values
avg20 = pd.Series(rng_d).rolling(20).mean().values                     # day i: average of days i-19..i
pv_ = np.maximum(d_i - 1, 0); ok1 = d_i >= 1
up200 = ok1 & (dc[pv_] > ema200[pv_]); dn200 = ok1 & (dc[pv_] < ema200[pv_]); up50 = ok1 & (dc[pv_] > ema50[pv_]); dn50 = ok1 & (dc[pv_] < ema50[pv_])
pr = np.where(ok1 & (d_i >= 2), rng_d[pv_] / avg20[np.maximum(d_i - 2, 0)], np.nan)
gap = np.where(ok1, C[d_i, 0] / dc[pv_] - 1, np.nan)
hi_sofar = np.maximum.accumulate(H, 1); lo_sofar = np.minimum.accumulate(L, 1)
rs = (hi_sofar[d_i, j_i] - lo_sofar[d_i, j_i]) / avg20[pv_]
vser = np.array([vix.get(days[i], np.nan) for i in range(ND)]); v5 = np.full(ND, np.nan); v5[6:] = vser[5:-1] / vser[:-6] - 1   # day i: VIX(i-1) / VIX(i-6) - 1
v5 = v5[d_i]; pret = np.full(ND, np.nan); pret[2:] = dc[1:-1] / dc[:-2] - 1; pret = pret[d_i]
COND = {"all moments": np.ones(N, bool), "above 200-day EMA": up200, "below 200-day EMA": dn200, "above 50-day EMA": up50, "below 50-day EMA": dn50,
        "yesterday narrow range": pr < 0.7, "yesterday normal range": (pr >= 0.7) & (pr <= 1.3), "yesterday wide range": pr > 1.3,
        "gap up > 0.3%": gap > 0.003, "gap down < -0.3%": gap < -0.003, "flat open": np.abs(gap) <= 0.003,
        "range so far small": rs < 0.5, "range so far medium": (rs >= 0.5) & (rs <= 1.0), "range so far large": rs > 1.0,
        "VIX rising 5d": v5 > 0.10, "VIX falling 5d": v5 < -0.10, "VIX flat 5d": np.abs(v5) <= 0.10,
        "yesterday up > 0.5%": pret > 0.005, "yesterday down < -0.5%": pret < -0.005, "yesterday flat": np.abs(pret) <= 0.005}
yr = R.date.str[:4].values; per = np.where(yr <= "2019", 0, np.where(yr <= "2023", 1, 2))
dayper = np.zeros(ND, int); dayper[d_i] = per
MASK = {}
for cn, cm in COND.items():
    for k, y in Y.items():
        for p in range(3):
            m = cm & (per == p) & np.isfinite(y) & (y != 0)
            MASK[(cn, k, p)] = (np.where(m)[0], (y[m] > 0), len(np.unique(d_i[m])))


def auc(lbl, x):
    f = np.isfinite(x); lbl, x = lbl[f], x[f]; n1 = lbl.sum(); n0 = len(lbl) - n1
    if n1 == 0 or n0 == 0:
        return np.nan
    r = rankdata(x); return (r[lbl].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)


def evaluate(X):
    A = {}
    for (cn, k, p), (ix, lbl, nd) in MASK.items():
        sub = X[ix]
        for i in range(len(NAMES)):
            A[(i, cn, k, p)] = auc(lbl, sub[:, i])
    sel, chk, hold = [], [], []
    for i in range(len(NAMES)):
        for cn in COND:
            for k in Y:
                if MASK[(cn, k, 0)][2] < 30:
                    continue
                a0 = A[(i, cn, k, 0)]
                if not np.isfinite(a0) or abs(a0 - 0.5) < 0.02:
                    continue
                sel.append((i, cn, k))
                if MASK[(cn, k, 1)][2] >= 30 and MASK[(cn, k, 2)][2] >= 30:
                    chk.append((i, cn, k)); sg = np.sign(a0 - 0.5)
                    if all(np.isfinite(A[(i, cn, k, p)]) and sg * (A[(i, cn, k, p)] - 0.5) >= 0.01 for p in (1, 2)):
                        hold.append((i, cn, k))
    return A, sel, chk, hold


def share(chk, hold, allm):
    c = [x for x in chk if (x[1] == "all moments") == allm]; h = [x for x in hold if (x[1] == "all moments") == allm]
    return len(c), len(h), 100 * len(h) / max(len(c), 1)


slot = R.groupby("date").cumcount().values
KEY = pd.Series(np.arange(N), index=pd.MultiIndex.from_arrays([d_i, slot]))


def placebo(seed):
    rng = np.random.default_rng(seed); tgt = np.full(N, -1)
    for p in range(3):
        pm = per == p; dd = np.unique(d_i[pm]); n = len(dd); j = int(rng.integers(1, n)); pos = {d: i for i, d in enumerate(dd)}
        sd = np.array([dd[(pos[d] + j) % n] for d in d_i[pm]])
        look = KEY.reindex(pd.MultiIndex.from_arrays([sd, slot[pm]])).values
        tgt[np.where(pm)[0]] = np.where(np.isnan(look), -1, look).astype(int)
    Xs = np.where((tgt >= 0)[:, None], XI[np.clip(tgt, 0, None)], np.nan)
    _, s, c, h = evaluate(Xs); return share(c, h, False), share(c, h, True)


if __name__ == "__main__":
    A, sel, chk, hold = evaluate(XI)
    rc, ra = share(chk, hold, False), share(chk, hold, True)
    P(f"real: conditioned cells checkable {rc[0]}, held {rc[1]} ({rc[2]:.1f}%) | all-moments cells checkable {ra[0]}, held {ra[1]} ({ra[2]:.1f}%)")
    with ProcessPoolExecutor(4) as ex:
        PL = list(ex.map(placebo, range(100, 130)))
    pc = [x[0][2] for x in PL]; pa = [x[1][2] for x in PL]
    P(f"placebo conditioned held share mean {np.mean(pc):.1f}%, 95th {np.percentile(pc, 95):.1f}% | all-moments mean {np.mean(pa):.1f}%, 95th {np.percentile(pa, 95):.1f}%")
    byc = {}
    for cn in COND:
        c = [x for x in chk if x[1] == cn]; h = [x for x in hold if x[1] == cn]; byc[cn] = (len(c), len(h))
    P("by condition (checkable, held):", byc)
    rows = [dict(ind=NAMES[i], cond=cn, hz=k, auc=[round(float(A[(i, cn, k, p)]), 4) for p in range(3)], days=[MASK[(cn, k, p)][2] for p in range(3)]) for (i, cn, k) in hold]
    rows.sort(key=lambda r: -min(abs(a - 0.5) for a in r["auc"]))
    for r in rows[:20]:
        P("  ", r["ind"], "|", r["cond"], "|", r["hz"], r["auc"], r["days"])
    json.dump(dict(indicators=NAMES, conditions=list(COND), real_conditioned=rc, real_all=ra, placebo_conditioned=pc, placebo_all=pa, by_condition=byc, holds=rows,
                   checked=[dict(ind=NAMES[i], cond=cn, hz=k, auc=[round(float(A[(i, cn, k, p)]), 4) for p in range(3)]) for (i, cn, k) in chk]), open(OUTJ, "w"))
    P("done")
