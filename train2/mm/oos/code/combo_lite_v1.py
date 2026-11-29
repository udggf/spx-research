"""PREREG_2026-11-26_combo-lean-rules_v1.md: build LITE inputs for every decision 2016-2025 (combo_lib_v1), fit / read the LITE model,
then refit on everything and freeze it for the forward record.
train2: nice -n 10 ~/mm/venv/bin/python -I -W ignore combo_lite_v1.py ~/mm/in/lockbox_build ~/fwdB/data/VIX_History.csv <overnight features parquet> <out dir>"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[_v] = "1"
import json, pickle, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from combo_lib_v1 import FEATS, daily_context, lite_features  # noqa: E402
from ta_time_rules_lib import rsi14, ema_stack  # noqa: E402
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

BD, VXF, ONF, OUT = sys.argv[1:5]; os.makedirs(OUT, exist_ok=True)
YEARS = [str(y) for y in range(2016, 2027)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24"}
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_high", "B_low", "B_ffill"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int)
days = sorted(b.date.unique()); dord = {d: i for i, d in enumerate(days)}; ND = len(days)
M = {}
inn = (b.minute >= 570) & (b.minute <= 959); di = b.date.map(dord).values
for c in ("B_close", "B_high", "B_low"):
    g = np.full((ND, 390), np.nan); g[di[inn], b.minute.values[inn] - 570] = b[c].values[inn]; M[c] = pd.DataFrame(g.T).ffill().bfill().values.T
C, H, L = M["B_close"], M["B_high"], M["B_low"]
V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vx = V.set_index("date").CLOSE
vday = np.array([vx.get(d, np.nan) for d in days]); vday = pd.Series(vday).ffill().values         # VIX close on each SPY day
ctxf = daily_context(C[:, 389], H.max(1), L.min(1), vday)
ONX = pd.read_parquet(ONF).set_index("date")
E15, E5 = np.arange(14, 390, 15), np.arange(4, 390, 5)
S15, R15, S5 = ema_stack(C[:, E15].ravel()), rsi14(C[:, E15].ravel()), ema_stack(C[:, E5].ravel())
wd = pd.to_datetime(pd.Series(days)).dt.weekday.values
rows = []
for i, d in enumerate(days):
    if d in EARLY or d < "2016-07-01":
        continue
    ctx = ctxf(i); on = ONX.ON.get(d, np.nan) if d in ONX.index else np.nan; pre = ONX.PRE.get(d, np.nan) if d in ONX.index else np.nan
    for m in range(600, 901):
        if (m - 599 - i % 5) % 5 != 0:
            continue
        j = m - 570; k15 = i * 26 + int(np.searchsorted(E15, j, side="right")) - 1; k5 = i * 78 + int(np.searchsorted(E5, j, side="right")) - 1
        f = lite_features(j, C[i], H[i], L[i], ctx, S15[k15], S5[k5], R15[k15], wd[i] == 4, on, pre)
        if f is None:
            continue
        f.update(date=d, minute=m, y_15m=(C[i, j + 15] / C[i, j] - 1) if j + 15 <= 385 else np.nan, y_60m=(C[i, j + 60] / C[i, j] - 1) if j + 60 <= 385 else np.nan,
                 y_close=C[i, 385] / C[i, j] - 1)
        rows.append(f)
D = pd.DataFrame(rows); D.to_parquet(os.path.join(OUT, "combo_lite_features.parquet"))
print("decisions", len(D), "days", D.date.nunique(), "| R flags non-zero share:", {r: round(float((D[r] != 0).mean()), 3) for r in ("R1", "R2", "R3", "R4")}, flush=True)
yrs = D.date.str[:4].values; dinv = np.unique(D.date.values, return_inverse=True)[1]; rng = np.random.default_rng(26)


def fit(Xf, yf):
    med = np.nanmedian(Xf, 0); iqr = np.nanpercentile(Xf, 75, 0) - np.nanpercentile(Xf, 25, 0)
    med = np.where(np.isfinite(med), med, 0); iqr = np.where(np.isfinite(iqr) & (iqr > 1e-12), iqr, 1)
    Z = np.clip(np.nan_to_num((Xf - med) / iqr, nan=0.0), -10, 10); w = np.where(yf == 1, 0.5 / yf.mean(), 0.5 / (1 - yf.mean()))
    lr = LogisticRegression(C=0.005, max_iter=2000).fit(Z, yf, sample_weight=w)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=150, n_estimators=100, learning_rate=0.03, subsample=0.8, subsample_freq=1,
                            colsample_bytree=0.8, reg_lambda=25.0, random_state=7, verbose=-1, n_jobs=8).fit(Z, yf, sample_weight=w)
    return dict(med=med, iqr=iqr, lr=lr, gb=gb)


def predict(mdl, X):
    Z = np.clip(np.nan_to_num((X - mdl["med"]) / mdl["iqr"], nan=0.0), -10, 10)
    return 0.5 * (mdl["lr"].predict_proba(Z)[:, 1] + mdl["gb"].predict_proba(Z)[:, 1])


X = D[FEATS].values.astype(float); OUTJ = dict(feats=FEATS, check={}, holdout={})
for k in ("15m", "60m", "close"):
    y = D["y_" + k].values; fin = np.isfinite(y) & (y != 0); yy = (y > 0).astype(int)
    for nm, fm, rm in (("check", yrs <= "2019", (yrs >= "2020") & (yrs <= "2023")), ("holdout", yrs <= "2023", yrs >= "2024")):
        mdl = fit(X[fm & fin], yy[fm & fin]); p = predict(mdl, X); m = rm & fin
        dd = dinv[m]; ud = np.unique(dd); pos = {x: np.where(dd == x)[0] for x in ud}; bs = []
        for _ in range(300):
            pk = np.concatenate([pos[x] for x in rng.choice(ud, len(ud))]); bs.append(roc_auc_score(yy[m][pk], p[m][pk]))
        r = dict(auc=round(float(roc_auc_score(yy[m], p[m])), 4), ci=[round(float(v), 4) for v in np.percentile(bs, [2.5, 97.5])],
                 by_year={yy_: round(float(roc_auc_score(yy[m & (yrs == yy_)], p[m & (yrs == yy_)])), 4) for yy_ in sorted(set(yrs[m]))})
        g_ = mdl["gb"].booster_.feature_importance("gain"); r["top"] = dict(sorted(zip(FEATS, (g_ / max(g_.sum(), 1e-9)).round(3).tolist()), key=lambda z: -z[1])[:6])
        if nm == "holdout":
            r["passes"] = bool(r["auc"] >= 0.60 and r["ci"][0] > 0.5 and all(v > 0.5 for v in r["by_year"].values()))
        OUTJ[nm][k] = r
        print(f"LITE {nm:7s} {k:5s}: AUC {r['auc']:.4f} {r['ci']} by year {r['by_year']} | top {r['top']}", flush=True)
# freeze: refit on everything
FROZ = {}
for k in ("15m", "60m", "close"):
    y = D["y_" + k].values; fin = np.isfinite(y) & (y != 0); FROZ[k] = fit(X[fin], (y[fin] > 0).astype(int))
pickle.dump(dict(feats=FEATS, models=FROZ, fitted_on=f"{D.date.min()}..{D.date.max()}", note="PREREG_2026-11-26_combo-lean-rules_v1.md, frozen 26 Nov 2026"),
            open(os.path.join(OUT, "combo_lite_frozen_v1.pkl"), "wb"))
json.dump(OUTJ, open(os.path.join(OUT, "combo_lite_v1.json"), "w"), indent=1); print("frozen model saved; done")
