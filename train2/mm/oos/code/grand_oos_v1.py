"""Final replay (PREREG_2026-11-26_toolkit-prune_v1.md, "Final replay"): frozen v1 / v2 books on the out-of-sample span, US$5,000.
Sleeve code = grand_book_v1.py's, fed the extended build; stand-ins for ES after 2025-11-03 as the plan. Daily rebalanced, no leverage.
usage (train2): python -I grand_oos_v1.py <variant main|sens>"""
import os, sys, json
import numpy as np, pandas as pd

V_ = sys.argv[1]; HOME = os.path.expanduser("~"); OOS = f"{HOME}/mm/oos"; O = f"{OOS}/out_{V_}"; BD = f"{OOS}/build_{V_}"
COST = 1.0; START = "2025-11-03"; CASH0 = 5000.0
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24"}
FOMC_OOS = ["2025-12-10", "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17", "2026-07-29", "2026-09-16", "2026-10-28"]  # federalreserve.gov, read 27 Nov 2026
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_open", "B_close"]) for y in range(2016, 2027)], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int); b = b[(b.minute >= 570) & (b.minute <= 959)]
alld = sorted(b.date.unique()); aord = {d: i for i, d in enumerate(alld)}
C = np.full((len(alld), 390), np.nan); C[b.date.map(aord).values, b.minute.values - 570] = b.B_close.values; C = pd.DataFrame(C.T).ffill().bfill().values.T
OPN = b[b.minute == 570].set_index("date").B_open
lastm = b.groupby("date").minute.max(); CEND = {d: C[aord[d], m - 570] for d, m in lastm.items()}
days = [d for d in alld if "2016-07-01" <= d <= "2026-11-25" and d not in EARLY]; di = {d: k for k, d in enumerate(days)}; ND = len(days)
S, SIDE = {}, {}


def sleeve(name):
    S[name] = np.full(ND, np.nan); SIDE[name] = np.zeros(ND); return S[name]


# ---- DIP: forward tracker's signal code, SPY daily closes (long only)
sys.path.insert(0, f"{HOME}/fwdV")
from fwd_v20_tracker_v1 import signals  # noqa: E402
px = pd.read_csv(f"{HOME}/fwdD/data/SPY_daily_current.csv"); dv = pd.read_csv(f"{HOME}/fwdD/data/SPY_div_current.csv")
VX = pd.read_csv(f"{OOS}/VIX_History_ext.csv"); VX["date"] = pd.to_datetime(VX.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vxm = VX.set_index("date").CLOSE
G = signals(px, dv, np.array([vxm.get(x, np.nan) for x in px.date.astype(str).str[:10]])); gd, ac, ex5 = G["d"], G["ac"], G["ex5"]
dip = sleeve("DIP"); pos = None; last_exit = -1
for t in range(1, G["n"]):
    if pos is not None:
        if gd[t] in di:
            dip[di[gd[t]]] = np.nan_to_num(dip[di[gd[t]]]) + (ac[t] / ac[t - 1] - 1) * 1e4; SIDE["DIP"][di[gd[t]]] = 1
        held = t - pos[0]; out = held >= 5 if pos[1] == "A" else (bool(ex5[t]) or held >= 10)
        if out:
            if gd[t] in di:
                dip[di[gd[t]]] -= COST
            pos = None; last_exit = t; continue
    if pos is None and t > last_exit:
        for tg in ("A", "B", "C"):
            if G[tg][t]:
                pos = (t, tg); break
# ---- R1, R2, R3 (trades with side), R4 (PRE stand-in after 2025-11-03)
h1 = pd.read_csv(f"{O}/hist_v1_trades.csv"); h3 = pd.read_csv(f"{O}/hist_r3_v1_trades.csv")
for nm, df in (("R1", h1[h1.rule == "R1"]), ("R2", h1[h1.rule == "R2"]), ("R3", h3[h3.rule == "R3 stress days"])):
    s_ = sleeve(nm); g = (df.bp - COST).groupby(df.date).mean(); sd = df.groupby("date").side.mean()
    for d, v in g.items():
        if d in di:
            s_[di[d]] = v; SIDE[nm][di[d]] = np.sign(sd[d])
ONX = pd.read_parquet(f"{OOS}/overnight_ext_v1.parquet").set_index("date"); r4 = sleeve("R4")
for d in days:
    pre = ONX.PRE.get(d, np.nan) if d in ONX.index else np.nan
    if np.isfinite(pre) and abs(pre) >= 10:
        i = aord[d]; r4[di[d]] = np.sign(pre) * (C[i, 385] / C[i, 1] - 1) * 1e4 - COST; SIDE["R4"][di[d]] = np.sign(pre)
# ---- LITE: grand book's fit on 2016-23 applied to every later day (cut-offs from the fit years, checked vs frozen)
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
sys.path.insert(0, f"{OOS}/code")
from combo_lib_v1 import FEATS  # noqa: E402
F = pd.read_parquet(f"{O}/combo/combo_lite_features.parquet")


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


fy = F.date.str[:4].values; X = F[FEATS].values.astype(float); y = F.y_close.values; okf = np.isfinite(y) & (y != 0); lite = sleeve("LITE"); CUTS = {}
for tag, fmask, rmask in (("fit16-19", fy <= "2019", (fy >= "2020") & (fy <= "2023")), ("fit16-23", fy <= "2023", fy >= "2024")):
    m = fit(X[fmask & okf], (y[fmask & okf] > 0).astype(int)); pin = pred(m, X[fmask & okf]); lo, hi = np.quantile(pin, [0.1, 0.9]); CUTS[tag] = (round(float(lo), 4), round(float(hi), 4))
    R = F[rmask].copy(); R["p"] = pred(m, X[rmask]); R = R[R.minute >= 720].sort_values(["date", "minute"]).groupby("date").head(1)
    for d, p_, yc in zip(R.date, R.p, R.y_close):
        if d in di and np.isfinite(yc) and (p_ >= hi or p_ <= lo):
            lite[di[d]] = (1 if p_ >= hi else -1) * yc * 1e4 - COST; SIDE["LITE"][di[d]] = 1 if p_ >= hi else -1
print("LITE cut-offs", CUTS, "(frozen 2016-23: 0.4566 / 0.5449)")
# ---- round-2 setups (net of cost; side not stored; GR3 long only)
r2 = pd.read_csv(f"{O}/book_r2/r2_trades.csv")
for nm, key in (("CR1", "CR1 contraction ORB 0.3%"), ("TK2", "TK2 VWAP reclaim 10:00-11:30"), ("GR2", "GR2 fade close outside Keltner"), ("GR3", "GR3 3 down closes, buy close")):
    s_ = sleeve(nm); g = r2[r2.setup == key].groupby("date").pnl_bp.mean()
    for d, v in g.items():
        if d in di:
            s_[di[d]] = v; SIDE[nm][di[d]] = 1 if nm == "GR3" else np.nan
# ---- NIGHT: ES 20:15 -> 09:15 in history; SPY official close -> next 09:30 open from 2025-11-03 (long)
es = pd.read_parquet(f"{HOME}/mm/in/es/es_futures_1m_pre20251103.parquet", columns=["ts", "close"]).sort_values("ts")
t64 = pd.to_datetime(es.ts, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None).values.astype("datetime64[m]").astype(np.int64); ecl = es.close.values
ONH = pd.read_parquet(f"{HOME}/mm/route4/out/overnight_es_features_v1.parquet").set_index("date")
nite = sleeve("NIGHT")
for d in days:
    if d < START:
        if d not in ONH.index:
            continue
        D0 = np.datetime64(d, "m").astype(np.int64); a_, z_ = D0 - 360 + 135, D0 + 555
        ia, iz = np.searchsorted(t64, a_, side="right") - 1, np.searchsorted(t64, z_, side="right") - 1
        if ia >= 0 and iz >= 0 and a_ - t64[ia] <= 30 and z_ - t64[iz] <= 30:
            nite[di[d]] = (ecl[iz] / ecl[ia] - 1) * 1e4 - COST; SIDE["NIGHT"][di[d]] = 1
    else:
        pdv = alld[aord[d] - 1]; nite[di[d]] = (OPN[d] / CEND[pdv] - 1) * 1e4 - COST; SIDE["NIGHT"][di[d]] = 1
# ---- FOMC: history = round-3 PAPER-ON-20a (ES, booked on the entry day); OOS = SPY 13:45 the day before -> 13:45 statement day (long)
T3 = pd.read_csv(f"{HOME}/mm/r3/out/r3_trades.csv"); f20 = T3[T3.setup.str.startswith("PAPER-ON-20a")]
fomc = sleeve("FOMC"); FSD = f20[f20.date <= "2019-12-31"].pnl_bp.std(ddof=1)
for d, v in f20.groupby("date").pnl_bp.sum().items():
    if d in di and d < START:
        fomc[di[d]] = v; SIDE["FOMC"][di[d]] = 1
for sd_ in FOMC_OOS:
    k = aord[sd_]; ent = alld[k - 1]
    if ent in di:
        fomc[di[ent]] = (C[k, 254] / C[k - 1, 254] - 1) * 1e4 - COST; SIDE["FOMC"][di[ent]] = 1
# ---- check: history sleeves must equal the grand book's daily file
GB = pd.read_csv(f"{HOME}/fwdTT/grand/grand_book_sleeves_daily.csv", index_col=0); GB.index = GB.index.astype(str)
chk = {}
for nm in GB.columns:
    a = pd.Series(S[nm], index=days).reindex(GB.index); g = GB[nm]; both = a.notna() & g.notna()
    chk[nm] = dict(days_match=int((a.notna() == g.notna()).sum()), of=len(GB), max_abs_diff=round(float((a[both] - g[both]).abs().max()), 6) if both.any() else None)
print("HISTORY CHECK vs grand book (2016-07 .. 2025-10):", chk)
# ---- books and the $5,000 ledger
SC = json.load(open(f"{HOME}/fwdTT/grand/grand_scales_v1.json"))["scale"]; SC["FOMC"] = 1.0 / FSD
V2 = ["DIP", "R1", "R2", "R3", "R4", "LITE", "CR1", "TK2", "GR2", "GR3", "NIGHT", "FOMC"]; V1 = V2[:-1]
A = pd.DataFrame({k: S[k] for k in V2}, index=days); SD = pd.DataFrame({k: SIDE[k] for k in V2}, index=days)
oos = A.index >= START; out = dict(history_check=chk, lite_cuts=CUTS, start=START, end=days[-1], oos_days=int(oos.sum()), books={})


def run_book(cols, long_only=False):
    sc = np.array([SC[c] for c in cols]); w = sc / sc.sum(); X = A.loc[oos, cols].fillna(0.0).values.copy()
    if long_only:
        sd = SD.loc[oos, cols].values; X[~(sd > 0)] = 0.0   # short or unknown-side trades skipped (capital idle)
    r = X @ w / 1e4; eq = CASH0 * np.cumprod(1 + r); prev = np.r_[CASH0, eq[:-1]]
    contrib = {c: round(float((prev * w[k] * X[:, k] / 1e4).sum()), 2) for k, c in enumerate(cols)}
    ntr = {c: int((X[:, k] != 0).sum()) for k, c in enumerate(cols)}
    rng = np.random.default_rng(7); bs = [rng.choice(r, len(r)).mean() for _ in range(5000)]
    dd = eq / np.maximum.accumulate(np.r_[CASH0, eq])[1:] - 1; ddd = eq - np.maximum.accumulate(np.r_[CASH0, eq])[1:]
    mon = pd.Series(r, index=A.index[oos]).groupby(A.index[oos].str[:7]).apply(lambda v: (1 + v).prod() - 1)
    return dict(end_equity=round(float(eq[-1]), 2), ret_pct=round(float((eq[-1] / CASH0 - 1) * 100), 2), mean_bp_day=round(float(r.mean() * 1e4), 3),
                lo90_bp_day=round(float(np.percentile(bs, 5) * 1e4), 3), sharpe=round(float(r.mean() / r.std() * np.sqrt(252)), 2) if r.std() > 0 else 0.0,
                max_dd_pct=round(float(dd.min() * 100), 2), max_dd_usd=round(float(ddd.min()), 2), weights={c: round(float(x), 4) for c, x in zip(cols, w)},
                sleeve_usd=contrib, sleeve_active_days=ntr, monthly_pct={k: round(float(v * 100), 2) for k, v in mon.items()}), eq


for nm, cols, lo in (("v2 (12 sleeves)", V2, False), ("v1 (11 sleeves)", V1, False), ("v2 long only", V2, True), ("v2 without DIP", [c for c in V2 if c != "DIP"], False)):
    res, eq = run_book(cols, lo); out["books"][nm] = res
    print(f"{nm}: end ${res['end_equity']} ({res['ret_pct']:+}%), {res['mean_bp_day']:+} bp/day (90% lo {res['lo90_bp_day']:+}), Sharpe {res['sharpe']}, max DD {res['max_dd_pct']}% (${res['max_dd_usd']})")
    if nm.startswith("v2 (12"):
        pd.DataFrame(dict(date=A.index[oos], equity=eq)).to_csv(f"{O}/equity_v2.csv", index=False)
b2, b1 = out["books"]["v2 (12 sleeves)"], out["books"]["v1 (11 sleeves)"]
out["PASS"] = bool(b2["mean_bp_day"] > 0 and b2["lo90_bp_day"] > 0 and b2["max_dd_pct"] >= b1["max_dd_pct"])
print("sleeve $ (v2):", b2["sleeve_usd"]); print("active days (v2):", b2["sleeve_active_days"]); print("PASS:", out["PASS"])
A.loc[oos].to_csv(f"{O}/oos_sleeves_daily.csv"); A.to_csv(f"{O}/all_sleeves_daily.csv"); SD.to_csv(f"{O}/all_sleeves_side.csv"); json.dump(out, open(f"{O}/grand_oos_v1.json", "w"), indent=1)
