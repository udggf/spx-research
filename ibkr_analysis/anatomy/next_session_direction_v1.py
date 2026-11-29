"""Route 3: SPY's next session (open -> close) from what is known at 09:30 (PREREG_2026-11-26_next-session-direction_v1.md).
train2:  ~/mm/venv/bin/python -I next_session_direction_v1.py <stitched_daily_now.csv> <VIX_History.csv> <hist dir> <out json>"""
import json, sys
import numpy as np, pandas as pd
import lightgbm as lgb
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
import warnings
warnings.filterwarnings("ignore")

PX, VXF, HD, OUTJ = sys.argv[1:5]; P = lambda *a: print(*a, flush=True)  # noqa: E731
S = pd.read_csv(PX); S["date"] = S.date.astype(str).str[:10]; S = S[S.date >= "1993-02-01"].reset_index(drop=True)
V = pd.read_csv(VXF); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); vix = S.date.map(V.set_index("date").CLOSE).astype(float).values
c, o = S.close.values.astype(float), S.open.values.astype(float); n = len(S)
sh = lambda x, k: np.r_[np.full(k, np.nan), x[:-k]]  # noqa: E731


def rsi(x, p=2):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


r2 = rsi(c); cum = r2 + sh(r2, 1); sma200 = pd.Series(c).rolling(200).mean().values; sma5 = pd.Series(c).rolling(5).mean().values
vr = pd.Series(vix).rolling(252, min_periods=200).apply(lambda w: (w[-1] >= w).mean(), raw=True).values
X = pd.DataFrame(dict(gap=o / sh(c, 1) - 1, ret1=sh(c, 1) / sh(c, 2) - 1, ret5=sh(c, 1) / sh(c, 6) - 1, rsi2sum=sh(cum, 1), d200=sh(c / sma200 - 1, 1), d5=sh(c / sma5 - 1, 1),
                      vix=sh(vix, 1), dvix=sh(vix, 1) / sh(vix, 2) - 1, vixrank=sh(vr, 1)))
for k in ("N225", "HSI", "AXJO"):
    r = json.load(open(f"{HD}/{k}.json"))["chart"]["result"][0]; tz = r["meta"].get("exchangeTimezoneName")
    q = pd.DataFrame(dict(date=pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(tz).strftime("%Y-%m-%d"), close=r["indicators"]["quote"][0]["close"])).dropna()
    q = q.drop_duplicates("date", keep="last").sort_values("date"); q["ret"] = q.close / q.close.shift(1) - 1
    m = S.date.map(q.set_index("date").ret).astype(float)
    X[f"{k}_ret"] = m.fillna(0.0).values; X[f"{k}_shut"] = m.isna().astype(float).values
dt = pd.to_datetime(S.date); X["mon"] = (dt.dt.dayofweek == 0).astype(float); X["fri"] = (dt.dt.dayofweek == 4).astype(float)
mo = dt.dt.month.values; X["month_edge"] = ((np.r_[mo[1:] != mo[:-1], True]) | (np.r_[True, mo[1:] != mo[:-1]])).astype(float)
y = (c / o - 1 > 0).astype(int); oc = (c / o - 1) * 1e4; yr = S.date.str[:4].values
ok = np.isfinite(X.values).all(1) & (S.date.values >= "1994-01-01")
fit = ok & (S.date.values <= "2013-12-31"); red = ok & (S.date.values >= "2014-01-01")
F = X.columns.tolist(); P(f"inputs {len(F)}: {F}\nfit days {fit.sum()}, read days {red.sum()} ({S.date[red].min()} .. {S.date[red].max()})")
mu, sd = X[fit].mean(), X[fit].std().replace(0, 1); Z = ((X - mu) / sd).clip(-6, 6).fillna(0).values
lr = LogisticRegression(C=0.1, max_iter=2000).fit(Z[fit], y[fit])
gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=50, n_estimators=200, learning_rate=0.03, subsample=0.8, subsample_freq=1, colsample_bytree=0.8,
                        reg_lambda=10.0, random_state=7, verbose=-1).fit(Z[fit], y[fit])
PR = {"logistic": lr.predict_proba(Z)[:, 1], "trees": gb.predict_proba(Z)[:, 1]}; PR["average (primary)"] = 0.5 * (PR["logistic"] + PR["trees"])
rng = np.random.default_rng(26); RES = {}
for nm, p in PR.items():
    yy, pp, ocr = y[red], p[red], oc[red]; idx = rng.integers(0, len(yy), (5000, len(yy)))
    bs = [roc_auc_score(yy[i], pp[i]) for i in idx[:2000]]
    per = {y_: round(float(roc_auc_score(yy[yr[red] == y_], pp[yr[red] == y_])), 3) for y_ in sorted(set(yr[red]))}
    hi, lo = pp >= np.quantile(pp, 0.9), pp <= np.quantile(pp, 0.1)
    RES[nm] = dict(auc=round(float(roc_auc_score(yy, pp)), 4), ci=[round(float(v), 4) for v in np.percentile(bs, [2.5, 97.5])], by_year=per, years_above=int(sum(v > 0.5 for v in per.values())),
                   fit_auc=round(float(roc_auc_score(y[fit], p[fit])), 4), top10_up=round(float(yy[hi].mean()), 4), top10_bp=round(float(ocr[hi].mean()), 2),
                   bottom10_down=round(float(1 - yy[lo].mean()), 4), bottom10_bp=round(float(ocr[lo].mean()), 2), base_up=round(float(yy.mean()), 4))
    r = RES[nm]
    P(f"{nm:18s} read 2014-26 AUC {r['auc']:.4f} {r['ci']} (fit years {r['fit_auc']:.4f}) | years above 0.5: {r['years_above']}/{len(per)} | top 10% days up {100 * r['top10_up']:.1f}% "
      f"({r['top10_bp']:+.1f} bp), bottom 10% down {100 * r['bottom10_down']:.1f}% ({r['bottom10_bp']:+.1f} bp), base up {100 * r['base_up']:.1f}%")
    P(f"                   by year {per}")
w = dict(sorted(zip(F, lr.coef_[0].round(3)), key=lambda z: -abs(z[1]))); P(f"logistic weights (standardised): {w}")
imp = gb.booster_.feature_importance("gain"); P("tree weights: " + str(dict(sorted(zip(F, (imp / imp.sum()).round(3)), key=lambda z: -z[1])[:8])))
uni = {f: round(float(roc_auc_score(y[red], X[f].values[red])), 4) for f in F}; P(f"each input alone on 2014-26 (0.5 = nothing; below 0.5 = higher means down): {uni}")
p = RES["average (primary)"]; RES["PASS"] = bool(p["auc"] >= 0.60 and p["ci"][0] > 0.5 and p["years_above"] >= 9); RES["single_inputs"] = uni
P(f"\nPRIMARY PASSES: {RES['PASS']}"); json.dump(RES, open(OUTJ, "w"), indent=1)
