"""Iteration 3: hold to the end of the day. A sold spread that is nearly worthless at 15:50 is left to expire (no exit cost);
otherwise it is closed at 15:50. Entries 10:00-14:30. Train Jan 2022 - Jun 2023, validate Jul - Dec 2023. 2024 locked."""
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
df = df[(df["T"] <= 870)].dropna(subset=["xe"]).reset_index(drop=True)
sg = np.where(df.right == "C", 1.0, -1.0)
# buyer of the ATM option, held to 15:50 (or to expiry if nearly worthless)
df["ror_eod"] = np.where(df.xe <= 0.02, -100.0, ((df.xe - 0.01) * 100 - FEE - df.cost) / df.cost * 100)
for w in (1, 2, 3):
    cr = (df.c_in - 0.01) - (df[f"in_w{w}"] + 0.01)
    intr_s = np.maximum(0, (df.spot_close - df.strike) * sg); intr_l = np.maximum(0, (df.spot_close - (df.strike + sg * w)) * sg)
    expire = (df.xe <= 0.02)                                               # short leg nearly worthless at 15:50: let both legs expire
    pnl_exp = (cr - (intr_s - intr_l)) * 100 - 2 * FEE                      # settled on the 15:59 close, no exit commission
    deb = (df.xe + 0.01) - (df[f"xe_w{w}"] - 0.01).clip(lower=0)
    pnl_cls = (cr - deb.clip(upper=w + 0.02)) * 100 - 4 * FEE
    df[f"sp{w}"] = np.where(cr >= 0.05, np.where(expire, pnl_exp, pnl_cls), np.nan)
    df[f"risk{w}"] = (w - cr) * 100 + 2 * FEE
tr, va = df[df.night < "2023-07-01"].copy(), df[df.night >= "2023-07-01"].copy()
print(f"train rows {len(tr)} / {tr.night.nunique()} days; validation rows {len(va)} / {va.night.nunique()} days; stale end-of-day prices {df.stale_e.mean() * 100:.1f}%; left to expire {float((df.xe <= 0.02).mean()) * 100:.1f}%")
print("blind, validation: buyer to end of day", round(float(va.ror_eod.mean()), 2), "% | sold spreads $:", {w: round(float(va[f'sp{w}'].mean()), 2) for w in (1, 2, 3)}, "| train:", {w: round(float(tr[f'sp{w}'].mean()), 2) for w in (1, 2, 3)})


def fit(a, b, target):
    y = np.clip(a[target].to_numpy(float), -100, 200)
    m1 = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.03, max_iter=300, min_samples_leaf=200, l2_regularization=20.0, random_state=7).fit(a[F], y)
    m2 = xgb.XGBRegressor(max_depth=4, learning_rate=0.03, n_estimators=300, min_child_weight=200, subsample=0.7, colsample_bytree=0.6, reg_lambda=20.0, random_state=7, n_jobs=4).fit(a[F], y)
    return (m1.predict(b[F]) + m2.predict(b[F])) / 2


oof = np.zeros(len(tr))
for i, j in GroupKFold(5).split(tr, groups=tr.night):
    oof[j] = fit(tr.iloc[i], tr.iloc[j], "ror_eod")
tr["score"] = oof; va["score"] = fit(tr, va, "ror_eod")
for name, d in (("TRAIN out-of-fold", tr), ("VALIDATION", va)):
    rho = d[["score", "ror_eod"]].corr(method="spearman").iloc[0, 1]
    print(f"\n===== {name}: rank correlation of score with the buyer's end-of-day return {rho:+.4f} =====")
    for q in (0.20, 0.10, 0.05, 0.02):
        thr = float(np.quantile(oof, q)); sel = d[d.score <= thr]
        print(f" lowest {int(q * 100)}%: rows {len(sel)} on {sel.night.nunique()} of {d.night.nunique()} days; buyer's return there {sel.ror_eod.mean():+.1f}%")
        for w in (1, 2, 3):
            s2 = sel.dropna(subset=[f"sp{w}"])
            if len(s2) < 20:
                continue
            one = s2.sort_values(["night", "T", "score"]).groupby("night").first(); x = one[f"sp{w}"].to_numpy()
            eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()); nm = s2.groupby("night")[f"sp{w}"].mean()
            print(f"   width ${w}: all rows ${s2[f'sp{w}'].mean():+.2f} (night-mean t {nm.mean() / (nm.std() / math.sqrt(len(nm))):+.2f}) | one a day: n {len(x)}, mean ${x.mean():+.2f}, t {x.mean() / (x.std(ddof=1) / math.sqrt(len(x))):+.2f}, win {(x > 0).mean() * 100:.0f}%, total ${x.sum():+.0f}, worst ${x.min():+.0f}, max drawdown ${dd:.0f}, avg risk ${one[f'risk{w}'].mean():.0f}, calls {int((one.right == 'C').sum())}/{len(one)}")
