"""Iron fly model (laptop or server). Tree ensemble (XGBoost + HistGB + ExtraTrees, 3 seeds) predicts the fly's return on risk from
what is known at entry; forward periods 2021H2..2023H2; cut-offs from a calibration slice inside training. Rule: each day take the
FIRST entry whose score clears the cut-off (one trade a day, one contract set). Judged after 16 May 2022. 2018-2023 only; 2024 locked."""
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from joblib import Parallel, delayed
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor

HERE = Path(__file__).parent; NJ = int(sys.argv[1]) if len(sys.argv) > 1 else 6
FOLDS = [("2021-07-01", "2022-01-01"), ("2022-01-01", "2022-07-01"), ("2022-07-01", "2023-01-01"), ("2023-01-01", "2023-07-01"), ("2023-07-01", "2024-01-01")]
MODELS = {"m0": dict(depth=2, lr=0.03, n=300, leaf=100), "m1": dict(depth=3, lr=0.03, n=300, leaf=60)}
QS = (0.5, 0.3, 0.2, 0.1)
F = pd.read_parquet(HERE / "fly_2018_2023.parquet"); ta = pd.read_parquet(HERE / "ta_2018_2023.parquet"); vx = pd.read_parquet(HERE / "vix_feat_2018_2023.parquet")
ex = pd.read_parquet(HERE / "clean" / "extra_2018_2023.parquet") if (HERE / "clean").exists() else pd.read_parquet(HERE / "extra_2018_2023.parquet"); cx = pd.read_parquet(HERE / "context_2018_2023.parquet")
assert max(F.night.max(), ta.night.max(), vx.night.max(), ex.night.max(), cx.night.max()) <= "2023-12-31" and "vi_1d_open_gap" not in ex.columns
TA = [c for c in ta.columns if c not in ("night", "T")]; VX = [c for c in vx.columns if c != "night"]; EX = [c for c in ex.columns if c not in ("night", "T")]; CX = [c for c in cx.columns if c not in ("night", "T")]
YF = [c for c in F.columns if c.startswith("y_")]
D = F.merge(cx, on=["night", "T"], how="left").merge(vx, on="night", how="left").merge(ex, on=["night", "T"], how="left").merge(ta, on=["night", "T"], how="left")
D["t_ror"] = D.ror.clip(-100, 100); D["t_win"] = (D.usd > 0).astype(float) * 100; D["t_calm"] = -D.absmove.clip(0, 3) * 100
FS = {"all": YF + CX + VX + EX + TA, "no_ta": YF + CX + VX + EX, "base": YF + CX + VX}


def fit_predict(a, b, Fc, target, cfg):
    nun = a[Fc].nunique(dropna=True); F2 = [c for c in Fc if nun[c] >= 2]; Xa = a[F2]; y = a[target].to_numpy(float); med = Xa.median(); Xb = b[F2]; out = np.zeros(len(b))
    for seed in (7, 17, 27):
        m1 = xgb.XGBRegressor(max_depth=cfg["depth"], learning_rate=cfg["lr"], n_estimators=cfg["n"], min_child_weight=cfg["leaf"], subsample=0.7, colsample_bytree=0.4, reg_lambda=20.0, random_state=seed, n_jobs=1).fit(Xa, y)
        m2 = HistGradientBoostingRegressor(max_depth=cfg["depth"], learning_rate=cfg["lr"], max_iter=cfg["n"], min_samples_leaf=cfg["leaf"], l2_regularization=20.0, max_features=0.5, random_state=seed).fit(Xa, y)
        m3 = ExtraTreesRegressor(n_estimators=100, min_samples_leaf=cfg["leaf"], max_features=0.2, random_state=seed, n_jobs=1).fit(Xa.fillna(med).fillna(0), y)
        out += (m1.predict(Xb) + m2.predict(Xb) + m3.predict(Xb.fillna(med).fillna(0))) / 9
    return out


def task(target, fs, mn, fi):
    lo, hi = FOLDS[fi]; tr = D[D.night < lo]; te = D[(D.night >= lo) & (D.night < hi)]; nights = sorted(tr.night.unique()); cut = nights[int(len(nights) * 0.8)]; cal = tr[tr.night >= cut]
    cs = fit_predict(tr[tr.night < cut], cal, FS[fs], target, MODELS[mn]); sc = fit_predict(tr, te, FS[fs], target, MODELS[mn])
    o = te[["night", "T", "w", "usd", "risk", "absmove"]].copy(); o["score"] = sc; o["target"] = target; o["fs"] = fs; o["model"] = mn; o["fold"] = fi
    for q in QS:
        o[f"thr{q}"] = float(np.quantile(cs, 1 - q))
    return o


if __name__ == "__main__":
    tasks = [(t, fs, mn, fi) for t in ("t_ror", "t_win", "t_calm") for fs in FS for mn in MODELS for fi in range(5)]
    print("rows", len(D), "tasks", len(tasks), flush=True)
    P_ = pd.concat(Parallel(n_jobs=NJ, verbose=5)(delayed(task)(*t) for t in tasks), ignore_index=True); P_.to_parquet(HERE / "fly_preds.parquet", index=False)
    rows = []
    for (target, fs, mn), g in P_.groupby(["target", "fs", "model"]):
        rho = g.groupby("fold").apply(lambda x: x.score.corr(x.usd, method="spearman")).mean()
        for wsel in ("3", "5", "any"):
            gg = g if wsel == "any" else g[g.w == float(wsel)]
            for q in QS:
                t = gg[gg.score >= gg[f"thr{q}"]].sort_values(["night", "T", "score"], ascending=[True, True, False]).groupby("night").head(1)
                for lab, x in (("all", t), ("after May 2022", t[t.night >= "2022-05-16"])):
                    v = x.usd.to_numpy(); n = len(v)
                    if n < 15:
                        continue
                    eq = np.cumsum(v); half = x.groupby(x.night.str[:4] + np.where(x.night.str[5:7] < "07", "H1", "H2")).usd.mean()
                    rows.append(dict(target=target[2:], fs=fs, model=mn, wings=wsel, top=f"{int(q * 100)}%", period=lab, rho=round(rho, 3), n=n, mean=round(v.mean(), 1), t=round(v.mean() / (v.std(ddof=1) / math.sqrt(n)), 2), total=round(v.sum()),
                                     win=round((v > 0).mean(), 2), worst=round(v.min()), max_dd=round(float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())), avg_risk=round(x.risk.mean()), halves_pos=f"{int((half > 0).sum())}/{len(half)}"))
    R = pd.DataFrame(rows); R.to_csv(HERE / "fly_model_results.csv", index=False); pd.set_option("display.width", 230); pd.set_option("display.max_rows", 200)
    A = R[R.period == "after May 2022"]; al = R[R.period == "all"]
    with open(HERE / "fly_model_results.txt", "w", encoding="utf-8") as fh:
        def P(*a):
            print(*a); print(*a, file=fh)
        b = D[D.night >= "2021-07-01"]; P(f"IRON FLY MODEL: {len(R)} rule results. Blind fly, every entry, test period: ${b.usd.mean():.1f}; after May 2022: ${b[b.night >= '2022-05-16'].usd.mean():.1f}")
        P(f"after May 2022: results {len(A)}, positive {float((A['mean'] > 0).mean()) * 100:.0f}%, t>=2: {int((A.t >= 2).sum())} (chance ~{len(A) * 0.023:.0f}), t>=3: {int((A.t >= 3).sum())}, pass (t>=3, dd<500, n>=40): {int(((A.t >= 3) & (A.max_dd < 500) & (A.n >= 40)).sum())}")
        P("\nranking skill (rank correlation of score with the fly's result):\n" + R.groupby(["target", "fs", "model"]).rho.first().unstack().to_string())
        for lab, d in (("whole test period 2021H2-2023", al), ("after May 2022", A)):
            P(f"\n{lab}: average $ per trade by target and selectivity (over models, wings)\n" + d.groupby(["target", "top"])["mean"].mean().round(1).unstack().to_string())
            P(f"{lab}: average t\n" + d.groupby(["target", "top"])["t"].mean().round(2).unstack().to_string())
            P(f"{lab}: average max drawdown\n" + d.groupby(["target", "top"])["max_dd"].mean().round(0).unstack().to_string())
        P("\nTOP 20 by t after May 2022:\n" + A.sort_values("t", ascending=False).head(20).drop(columns=["period"]).to_string(index=False))
        P("\nTOP 10 by t, whole test period:\n" + al.sort_values("t", ascending=False).head(10).drop(columns=["period"]).to_string(index=False))
