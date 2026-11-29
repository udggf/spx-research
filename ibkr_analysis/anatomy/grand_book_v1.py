"""Grand book (PREREG_2026-11-26_grand-book_v1.md): all kit sleeves in one portfolio, 2016-07 .. 2025-10.
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore grand_book_v1.py <out dir>"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json, sys
import numpy as np, pandas as pd

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); HOME = os.path.expanduser("~")
P = lambda *a: print(*a, flush=True)  # noqa: E731
COST = 1.0; BD = f"{HOME}/mm/in/lockbox_build"
YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int)
alld = sorted(b.date.unique()); aord = {d: i for i, d in enumerate(alld)}
C = np.full((len(alld), 390), np.nan); inn = (b.minute >= 570) & (b.minute <= 959)
C[b.date.map(aord).values[inn], b.minute.values[inn] - 570] = b.B_close.values[inn]; C = pd.DataFrame(C.T).ffill().bfill().values.T
days = [d for d in alld if "2016-07-01" <= d <= "2025-10-31" and d not in EARLY]; di = {d: k for k, d in enumerate(days)}; ND = len(days)
yr = np.array([d[:4] for d in days]); PER = {"2016-19": yr <= "2019", "2020-23": (yr >= "2020") & (yr <= "2023"), "2024-25": yr >= "2024"}
S = {}


def sleeve(name):
    S[name] = np.full(ND, np.nan); return S[name]


# ---- DIP (same signal code as the forward tracker), SPY shares, marked to market daily
sys.path.insert(0, f"{HOME}/fwdV")
from fwd_v20_tracker_v1 import signals  # noqa: E402
px = pd.read_csv(f"{HOME}/fwdD/data/SPY_daily_current.csv"); dv = pd.read_csv(f"{HOME}/fwdD/data/SPY_div_current.csv")
V = pd.read_csv(f"{HOME}/fwdB/data/VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vxm = V.set_index("date").CLOSE
vixarr = np.array([vxm.get(x, np.nan) for x in px.date.astype(str).str[:10]])
G = signals(px, dv, vixarr); gd, ac, ex5 = G["d"], G["ac"], G["ex5"]
dip = sleeve("DIP"); pos = None; last_exit = -1; ndip = {"A": 0, "B": 0, "C": 0}
for t in range(1, G["n"]):
    if pos is not None:
        if gd[t] in di:
            dip[di[gd[t]]] = np.nan_to_num(dip[di[gd[t]]]) + (ac[t] / ac[t - 1] - 1) * 1e4
        held = t - pos[0]; out = held >= 5 if pos[1] == "A" else (bool(ex5[t]) or held >= 10)
        if out:
            if gd[t] in di:
                dip[di[gd[t]]] -= COST
            pos = None; last_exit = t; continue
    if pos is None and t > last_exit:
        for tg in ("A", "B", "C"):
            if G[tg][t]:
                pos = (t, tg); ndip[tg] += 1; break
P("DIP entries", ndip)
# ---- R1, R2, R3 (history trades), R4 (recomputed)
h1 = pd.read_csv(f"{HOME}/fwdTT/hist_v1_trades.csv"); h3 = pd.read_csv(f"{HOME}/fwdTT/hist_r3_v1_trades.csv")
for nm, df in (("R1", h1[h1.rule == "R1"]), ("R2", h1[h1.rule == "R2"]), ("R3", h3[h3.rule == "R3 stress days"])):
    s_ = sleeve(nm); g = (df.bp - COST).groupby(df.date).mean()
    for d, v in g.items():
        if d in di:
            s_[di[d]] = v
ONX = pd.read_parquet(f"{HOME}/mm/route4/out/overnight_es_features_v1.parquet").set_index("date"); r4 = sleeve("R4")
for d in days:
    pre = ONX.PRE.get(d, np.nan) if d in ONX.index else np.nan
    if np.isfinite(pre) and abs(pre) >= 10:
        i = aord[d]; r4[di[d]] = np.sign(pre) * (C[i, 385] / C[i, 1] - 1) * 1e4 - COST
# ---- LITE, out of sample only
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
F = pd.read_parquet(f"{HOME}/fwdTT/combo/combo_lite_features.parquet"); sys.path.insert(0, f"{HOME}/fwdTT")
from combo_lib_v1 import FEATS  # noqa: E402


def fit(Xf, yf):
    med = np.nanmedian(Xf, 0); iqr = np.nanpercentile(Xf, 75, 0) - np.nanpercentile(Xf, 25, 0)
    med = np.where(np.isfinite(med), med, 0); iqr = np.where(np.isfinite(iqr) & (iqr > 1e-12), iqr, 1)
    Z = np.clip(np.nan_to_num((Xf - med) / iqr, nan=0.0), -10, 10); w = np.where(yf == 1, 0.5 / yf.mean(), 0.5 / (1 - yf.mean()))
    lr = LogisticRegression(C=0.005, max_iter=2000).fit(Z, yf, sample_weight=w)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=150, n_estimators=100, learning_rate=0.03, subsample=0.8, subsample_freq=1,
                            colsample_bytree=0.8, reg_lambda=25.0, random_state=7, verbose=-1, n_jobs=8).fit(Z, yf, sample_weight=w)
    return dict(med=med, iqr=iqr, lr=lr, gb=gb)


def pred(m, X):
    Z = np.clip(np.nan_to_num((X - m["med"]) / m["iqr"], nan=0.0), -10, 10); return 0.5 * (m["lr"].predict_proba(Z)[:, 1] + m["gb"].predict_proba(Z)[:, 1])


fy = F.date.str[:4].values; X = F[FEATS].values.astype(float); y = F.y_close.values; okf = np.isfinite(y) & (y != 0); lite = sleeve("LITE")
for fmask, rmask in ((fy <= "2019", (fy >= "2020") & (fy <= "2023")), (fy <= "2023", fy >= "2024")):
    m = fit(X[fmask & okf], (y[fmask & okf] > 0).astype(int)); pin = pred(m, X[fmask & okf]); lo, hi = np.quantile(pin, [0.1, 0.9])
    R = F[rmask].copy(); R["p"] = pred(m, X[rmask]); R = R[R.minute >= 720].sort_values(["date", "minute"]).groupby("date").head(1)
    for d, p_, yc in zip(R.date, R.p, R.y_close):
        if d in di and np.isfinite(yc) and (p_ >= hi or p_ <= lo):
            lite[di[d]] = (1 if p_ >= hi else -1) * yc * 1e4 - COST
# ---- round-2 setups (net of cost already)
r2 = pd.read_csv(f"{HOME}/fwdTT/book_r2/r2_trades.csv")
for nm, key in (("CR1", "CR1 contraction ORB 0.3%"), ("TK2", "TK2 VWAP reclaim 10:00-11:30"), ("GR2", "GR2 fade close outside Keltner"), ("GR3", "GR3 3 down closes, buy close")):
    s_ = sleeve(nm); g = r2[r2.setup == key].groupby("date").pnl_bp.mean()
    for d, v in g.items():
        if d in di:
            s_[di[d]] = v
# ---- NIGHT: long ES 20:15 -> 09:15
es = pd.read_parquet(f"{HOME}/mm/in/es/es_futures_1m_pre20251103.parquet", columns=["ts", "close"]).sort_values("ts")
t64 = pd.to_datetime(es.ts, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).values.astype("datetime64[m]").astype(np.int64); ecl = es.close.values
nite = sleeve("NIGHT")
for d in days:
    if d not in ONX.index:
        continue
    D0 = np.datetime64(d, "m").astype(np.int64); a_, z_ = D0 - 360 + 135, D0 + 555
    ia, iz = np.searchsorted(t64, a_, side="right") - 1, np.searchsorted(t64, z_, side="right") - 1
    if ia >= 0 and iz >= 0 and a_ - t64[ia] <= 30 and z_ - t64[iz] <= 30:
        nite[di[d]] = (ecl[iz] / ecl[ia] - 1) * 1e4 - COST
# ---- size filter inputs
GX = pd.read_csv(f"{HOME}/mm/in/squeezemetrics_dix_gex.csv"); GX["date"] = GX.date.astype(str).str[:10]; GX = GX.sort_values("date")
gxd, gxv = GX.date.values, GX.gex.values; vxd = np.array(sorted(vxm.index))
big = np.zeros(ND, bool)
for k, d in enumerate(days):
    j = np.searchsorted(gxd, d) - 1; jv = np.searchsorted(vxd, d) - 1
    big[k] = (j >= 0 and gxv[j] < 0) or (jv >= 0 and vxm[vxd[jv]] >= 25)
INTRA = {"R1", "R2", "R3", "R4", "LITE", "CR1", "TK2"}
# ---- report
names = list(S); A = np.vstack([S[n] for n in names]); OUTJ = dict(sleeves={}, books={}, big_share=round(float(big.mean()), 3))


def sh(v):
    return round(float(v.mean() / v.std() * np.sqrt(252)), 2) if v.std() > 0 else 0.0


for q, n in enumerate(names):
    r = {}
    for p, m in PER.items():
        v = A[q][m]; act = v[np.isfinite(v)]
        r[p] = dict(days=int(len(act)), mean_active=round(float(act.mean()), 2) if len(act) else None, per_day=round(float(np.nan_to_num(v).mean()), 3), sharpe=sh(np.nan_to_num(v)))
    OUTJ["sleeves"][n] = r
    P(f"{n:6s} " + " | ".join(f"{p}: {r[p]['days']:4d} days, {r[p]['mean_active'] if r[p]['mean_active'] is not None else float('nan'):+6.2f} bp when on, Sharpe {r[p]['sharpe']:+.2f}" for p in PER))
first = {n: ("2020-23" if n == "LITE" else "2016-19") for n in names}
scale = np.array([1.0 / np.nanstd(A[q][PER[first[n]]]) if np.isfinite(A[q][PER[first[n]]]).sum() > 20 else 0.0 for q, n in enumerate(names)])
Z0 = np.nan_to_num(A)
sizef = np.where(big, 1.5, 1.0)


def book(use, risk, sized):
    W = Z0[[names.index(u) for u in use]].copy()
    if sized:
        for k, u in enumerate(use):
            if u in INTRA:
                W[k] *= sizef
    if risk:
        W = W * scale[[names.index(u) for u in use]][:, None]
    return W.mean(0)


rng = np.random.default_rng(3)
allv = names; nonight = [n for n in names if n != "NIGHT"]
for label, use, risk, sized in (("risk-equal, all", allv, True, False), ("risk-equal, all, size filter", allv, True, True), ("capital-equal bp, all", allv, False, False),
                                ("risk-equal, no NIGHT", nonight, True, False), ("capital-equal bp, no NIGHT", nonight, False, False)):
    v = book(use, risk, sized); rr = {}
    for p, m in list(PER.items()) + [("2024", yr == "2024"), ("2025", yr == "2025")]:
        x = v[m]; cum = np.cumsum(x); bs = [rng.choice(x, len(x)).mean() for _ in range(2000)]
        rr[p] = dict(mean=round(float(x.mean()), 4), lo90=round(float(np.percentile(bs, 5)), 4), sharpe=sh(x), max_dd=round(float((cum - np.maximum.accumulate(cum)).min()), 2),
                     active=round(float((x != 0).mean()), 3))
    OUTJ["books"][label] = rr
    P(f"BOOK {label:30s} " + " | ".join(f"{p}: mean {rr[p]['mean']:+.3f} Sharpe {rr[p]['sharpe']:+.2f} DD {rr[p]['max_dd']:.1f}" for p in ("2016-19", "2020-23", "2024-25")))
best = {p: max((OUTJ["sleeves"][n][p]["sharpe"], n) for n in names) for p in PER}
P("best single sleeve Sharpe:", best)
m23 = PER["2016-19"] | PER["2020-23"]; Cm = np.corrcoef(Z0[:, m23]); OUTJ["corr_2016_23"] = {names[i]: {names[j]: round(float(Cm[i, j]), 2) for j in range(len(names))} for i in range(len(names))}
offd = Cm[np.triu_indices(len(names), 1)]; P(f"sleeve correlation 2016-23: mean {np.nanmean(offd):+.3f}, max {np.nanmax(offd):+.2f}")
rk = OUTJ["books"]["risk-equal, all"]
OUTJ["verdict"] = "worth a forward record" if (rk["2024-25"]["sharpe"] >= 0.5 and all(rk[p]["mean"] > 0 for p in PER)) else "not worth a forward record as built"
P("VERDICT:", OUTJ["verdict"])
json.dump(OUTJ, open(os.path.join(OUT, "grand_book_v1.json"), "w"), indent=1)
pd.DataFrame(A.T, index=days, columns=names).to_csv(os.path.join(OUT, "grand_book_sleeves_daily.csv")); P("done")
