"""Iteration 2: use the buyer-return model to pick options to SELL, as a defined-risk credit spread (short ATM, long w strikes out).
Train Jan 2022 - Jun 2023, validate Jul - Dec 2023. 2024 locked. One contract; each leg 1 cent against us in and out; $0.65/leg each way."""
import math
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.model_selection import GroupKFold

HERE = Path(__file__).parent
FEE = 0.65
df = pd.read_parquet(HERE / "ml_2022_2023.parquet")
assert df.night.max() <= "2023-12-31"
F = [c for c in df.columns if c.startswith("f_")]
df = df.dropna(subset=["ror45"]).reset_index(drop=True)
for w in (1, 2, 3):
    for h in (45, 60):
        cr = (df.c_in - 0.01) - (df[f"in_w{w}"] + 0.01)
        deb = (df[f"x{h}"] + 0.01) - (df[f"x{h}_w{w}"] - 0.01).clip(lower=0)
        df[f"sp{w}_{h}"] = np.where(cr >= 0.05, (cr - deb) * 100 - 4 * FEE, np.nan)       # dollars, one spread
        df[f"risk{w}"] = (w - cr) * 100 + 2 * FEE
tr, va = df[df.night < "2023-07-01"].copy(), df[df.night >= "2023-07-01"].copy()


def fit(a, b):
    y = np.clip(a["ror45"].to_numpy(float), -100, 150)
    m1 = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.03, max_iter=300, min_samples_leaf=200, l2_regularization=20.0, random_state=7).fit(a[F], y)
    m2 = xgb.XGBRegressor(max_depth=4, learning_rate=0.03, n_estimators=300, min_child_weight=200, subsample=0.7, colsample_bytree=0.6, reg_lambda=20.0, random_state=7, n_jobs=4).fit(a[F], y)
    return (m1.predict(b[F]) + m2.predict(b[F])) / 2


oof = np.zeros(len(tr))
for i, j in GroupKFold(5).split(tr, groups=tr.night):
    oof[j] = fit(tr.iloc[i], tr.iloc[j])
tr["score"] = oof; va["score"] = fit(tr, va)
print("blind credit spreads (every row), dollars per spread:")
for name, d in (("train", tr), ("validation", va)):
    print(f"  {name}:", {f"w{w}_{h}m": round(float(d[f'sp{w}_{h}'].mean()), 2) for w in (1, 2, 3) for h in (45, 60)}, "| priced share w2_45:", round(float(d.sp2_45.notna().mean()), 3))

for name, d in (("TRAIN out-of-fold", tr), ("VALIDATION", va)):
    print(f"\n===== {name}: sell the options the model scores LOWEST (cuts from train out-of-fold) =====")
    for q in (0.10, 0.05, 0.02):
        thr = float(np.quantile(oof, q)); sel = d[d.score <= thr]
        print(f" lowest {int(q * 100)}% (score <= {thr:+.2f}): rows {len(sel)} on {sel.night.nunique()} of {d.night.nunique()} days; buyer's return there {sel.ror45.mean():+.2f}%")
        for w in (1, 2, 3):
            for h in (45, 60):
                col = f"sp{w}_{h}"; s2 = sel.dropna(subset=[col])
                if len(s2) < 20:
                    continue
                one = s2.sort_values(["night", "T", "score"]).groupby("night").first()          # first qualifying minute of the day
                x = one[col].to_numpy(); eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
                nm = s2.groupby("night")[col].mean()
                print(f"   width ${w}, hold {h}m: all rows ${s2[col].mean():+.2f} (night-mean t {nm.mean() / (nm.std() / math.sqrt(len(nm))):+.2f}) | one a day: n {len(x)}, mean ${x.mean():+.2f}, t {x.mean() / (x.std(ddof=1) / math.sqrt(len(x))):+.2f}, win {(x > 0).mean() * 100:.0f}%, total ${x.sum():+.0f}, worst ${x.min():+.0f}, max drawdown ${dd:.0f}, avg risk ${one[f'risk{w}'].mean():.0f}, calls {int((one.right == 'C').sum())}/{len(one)}")
