"""Diagnostic (19 Nov 2026): can our pipeline FIND a direction signal of the size we hope for?

Owner: "hard to believe our model IC is so low with all that information".
Not a test of a trading rule: no new information about real SPY direction is produced.
Same dataset (ens_dir_2018_2023.parquet), same split (train 2018-2021, score 2022-2023), one XGBoost
regressor with the ensemble's m0 settings. Targets:
  A  real direction y (known result, ~0.03)        B  real size |y| (known result, ~0.4)
  C  y + planted LINEAR signal on one feature (true IC ~0.03 / ~0.05 / ~0.10)
  D  y + planted INTERACTION sign(f1) * f2 (true IC ~0.05)
If the model recovers C/D close to the planted "oracle" IC, the pipeline can see signals of that size,
so the low real IC means the signal is not in the data, not that the model missed it.
"""
import numpy as np
import pandas as pd
from scipy.stats import norm, rankdata, spearmanr
from xgboost import XGBRegressor

DATA = r"D:\0dte\two_tier\ml\ens_dir_2018_2023.parquet"
META = ("night", "T", "target", "y", "y_volscale", "yr")


def gauss_rank(x):
    x = pd.Series(x).astype(float)
    r = x.rank(pct=True, na_option="keep")
    z = norm.ppf(r.clip(1e-4, 1 - 1e-4))
    return np.nan_to_num(z, nan=0.0)


def fit_ic(X, y, tr, te):
    lo, hi = np.nanquantile(y[tr], [0.01, 0.99])
    m = XGBRegressor(max_depth=2, learning_rate=0.03, n_estimators=400, subsample=0.8,
                     colsample_bytree=0.4, reg_lambda=20.0, min_child_weight=50,
                     tree_method="hist", n_jobs=8, random_state=7)
    m.fit(X[tr], np.clip(y[tr], lo, hi))
    p = m.predict(X[te])
    return spearmanr(p, y[te]).statistic


def main():
    d = pd.read_parquet(DATA)
    feats = [c for c in d.columns if c not in META]
    rng = np.random.default_rng(11)
    f_lin = "ta15_stoch_k" if "ta15_stoch_k" in feats else feats[10]
    f1 = "b_rv5" if "b_rv5" in feats else feats[20]
    f2 = "td_vs_yclose" if "td_vs_yclose" in feats else feats[30]
    print(f"features={len(feats)}  planted on: linear={f_lin}  interaction=sign({f1}) x {f2}")
    for h in ("15m", "60m"):
        g = d[d["target"] == h].reset_index(drop=True)
        X = g[feats].to_numpy(np.float32)
        y = g["y"].to_numpy(float)
        tr = (g["yr"] <= 2021).to_numpy()
        te = (g["yr"] >= 2022).to_numpy()
        sd = np.nanstd(y[tr])
        print(f"\n=== {h}: train {tr.sum()} rows (2018-21), score {te.sum()} rows (2022-23), sd {sd:.1f} bp ===")
        print(f"  A real direction            model IC {fit_ic(X, y, tr, te):+.3f}")
        print(f"  B real size |y|             model IC {fit_ic(X, np.abs(y), tr, te):+.3f}")
        zl = gauss_rank(g[f_lin])
        zi = np.sign(gauss_rank(g[f1])) * gauss_rank(g[f2])
        zi = (zi - zi.mean()) / zi.std()
        for name, z, c in (("C linear", zl, 0.03), ("C linear", zl, 0.05), ("C linear", zl, 0.10),
                           ("D interaction", zi, 0.05)):
            yp = y + c * sd * z
            oracle = spearmanr(z[te], yp[te]).statistic
            ic = fit_ic(X, yp, tr, te)
            print(f"  {name:<13} c={c:.2f}  oracle IC {oracle:+.3f}  model IC {ic:+.3f}"
                  f"  recovered {ic / oracle:5.0%}")


if __name__ == "__main__":
    main()
