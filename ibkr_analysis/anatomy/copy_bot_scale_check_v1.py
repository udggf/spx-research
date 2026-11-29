"""Check: the fast scaled-up inputs give the same bot output as the original copy-model code on 8 random marks."""
import numpy as np, pandas as pd
src = open("owner_copy_model_v1.py", encoding="utf8").read()
exec(src.split("rows, ys, ids = []")[0])                     # A, K, X, bars, feats, sma_cn from the original
F120 = pd.read_csv("owner_copy_model_v1_features.csv"); names = [c for c in F120.columns if c not in ("y", "id")]
exec(open("copy_bot_scale_v1.py", encoding="utf8").read().split("CORE = ")[0].split("F120 = ")[1].split("\n", 1)[1])   # fit_logit
CORE = fit_logit(F120[names].values, F120.y.values, 0.2)
M = pd.read_parquet("copy_bot_scale_v1_marks.parquet").sample(8, random_state=3)
for r in M.itertuples():
    Fd = {}
    for w, nd, fm, tag in ((1, 1, False, "1m"), (5, 3, False, "5m"), (15, 8, False, "15m"), (60, 30, False, "1h"), (240, 60, True, "4h"), (390, 200, True, "D")):
        Fd.update(feats(bars(r.date, r.t, w, nd, fm), tag))
    prevc = BY[days[di[r.date] - 1]].c.iloc[-1]; Fd["gap"] = (BY[r.date].o.iloc[0] / prevc - 1) * 100; Fd["tod"] = r.t - 570
    x = np.array([[Fd[n] if np.isfinite(Fd[n]) else 0.0 for n in names]]); mu, sdv, W, b = CORE
    p = np.exp(((x - mu) / sdv) @ W + b); p /= p.sum()
    print(r.date, r.t, "fast lean", round(r.lean, 4), "| original", round(p[0, 0] - p[0, 2], 4))
