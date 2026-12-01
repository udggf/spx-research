"""Cycle 14: order flow with a small model. 32 standard order-flow measures per minute, ridge + small boosted model, refitted every month.
Rules fixed in CYCLE_LOG_0dte_v1.md (1 Dec 12:50 AEST) before this ran. Scores ONLY Mar - Apr 2026; May - Oct forecasts are written, never scored here.
Usage: python cycle14_flow_small_v1.py cycle8_data.npz"""
import sys, numpy as np, pandas as pd, lightgbm as lgb
from sklearn.linear_model import Ridge
Z = np.load(sys.argv[1], allow_pickle=False); dates = np.array([str(x) for x in Z["dates"]])
bid = np.cumsum(Z["dbid"].astype(np.int64), 1) / 100.0; spr = Z["sprc"].astype(np.float64) / 100.0; bs = np.maximum(Z["bs"].astype(np.float64), 1); az = np.maximum(Z["az"].astype(np.float64), 1)
D, S = bid.shape; WINS = (10, 60, 300, 600, 1800); GRID = np.arange(900, 20700 + 1, 60); H = 900
rows = []
for d in range(D):
    b, sp, B, A = bid[d].copy(), spr[d].copy(), bs[d], az[d]; bad = (sp > 0.20) | (sp < 0)
    if bad.any():                                                                              # stub quotes: carry the last good quote forward
        idx = np.where(~bad, np.arange(S), 0); np.maximum.accumulate(idx, out=idx); b, sp = b[idx], sp[idx]
    a = b + sp; mid = (b + a) / 2; r1 = np.clip(np.diff(mid, prepend=mid[:1]), -0.5, 0.5)
    imb = (B - A) / (B + A); mdev = np.clip(((a * B + b * A) / (B + A) - mid) / np.maximum(sp, 0.01), -1, 1); chg = (r1 != 0).astype(float)
    db, da = np.diff(b, prepend=b[:1]), np.diff(a, prepend=a[:1]); Bp, Ap = np.r_[B[:1], B[:-1]], np.r_[A[:1], A[:-1]]
    ofi = (db >= 0) * B - (db <= 0) * Bp - (da <= 0) * A + (da >= 0) * Ap; ofi[0] = 0; dep = (B + A) / 2
    cs = lambda x: np.r_[0.0, np.cumsum(x)]                                                    # cs[k] = sum of x[0..k-1]
    C = {k: cs(v) for k, v in dict(imb=imb, mdev=mdev, sp=sp * 100, chg=chg, ofi=ofi, dep=dep, r=r1, r2=r1 ** 2).items()}
    lo300 = np.maximum(np.arange(S + 1) - 300, 0); n300 = np.maximum(np.arange(S + 1) - lo300, 1)
    m1 = (C["r"] - C["r"][lo300]) / n300; m2 = (C["r2"] - C["r2"][lo300]) / n300; sig = np.maximum(np.sqrt(np.maximum(m2 - m1 ** 2, 0)), 0.004)   # sig[k]: seconds k-300..k-1
    sig0 = max(np.sqrt(C["r2"][900] / 900), 0.004)
    for s in GRID:                                                                             # decision at second s uses seconds up to s-1 only
        f = [(s / 60.0), sig[s] / sig0]
        for w in WINS:
            lo = max(s - w, 0); n = s - lo
            f += [(C["imb"][s] - C["imb"][lo]) / n, (C["mdev"][s] - C["mdev"][lo]) / n, (mid[s - 1] - mid[max(s - 1 - w, 0)]) / (sig[s] * w ** 0.5),
                  (C["sp"][s] - C["sp"][lo]) / n, (C["chg"][s] - C["chg"][lo]) / n, (C["ofi"][s] - C["ofi"][lo]) / ((C["dep"][s] - C["dep"][lo]) / n + 1)]
        rows.append([d, 570 + s // 60, np.clip((mid[s + H] - mid[s]) / (sig[s] * H ** 0.5), -6, 6), (mid[s + H] / mid[s] - 1) * 100] + f)
NAMES = ["tod", "volratio"] + [f"{k}_{w}" for w in WINS for k in ("imb", "mdev", "mv", "spr", "chg", "ofi")]
X = pd.DataFrame(rows, columns=["d", "e", "y", "mv15"] + NAMES); X["date"] = dates[X.d.values.astype(int)]; X["month"] = X.date.str[:7]
X[NAMES] = X[NAMES].clip(X[NAMES].quantile(0.001), X[NAMES].quantile(0.999), axis=1) if False else X[NAMES]   # no global clipping: it would look ahead
out = []
for M in sorted(m for m in X.month.unique() if m >= "2026-03"):
    tr, te = X[X.month < M], X[X.month == M]; mu, sd = tr[NAMES].mean(), tr[NAMES].std().replace(0, 1)
    ztr, zte = ((tr[NAMES] - mu) / sd).clip(-6, 6), ((te[NAMES] - mu) / sd).clip(-6, 6)
    rg = Ridge(alpha=10.0).fit(ztr, tr.y)
    gb = lgb.LGBMRegressor(n_estimators=200, learning_rate=0.03, max_depth=3, num_leaves=8, min_child_samples=200, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, random_state=7, verbose=-1).fit(ztr, tr.y)
    pr_tr, pg_tr = rg.predict(ztr), gb.predict(ztr); pr, pg = rg.predict(zte) / pr_tr.std(), gb.predict(zte) / pg_tr.std(); bl_tr = (pr_tr / pr_tr.std() + pg_tr / pg_tr.std()) / 2
    o = te[["date", "e", "month"]].copy(); o["f_ridge"], o["f_gbm"], o["f_blend"] = pr, pg, (pr + pg) / 2
    for k, v in (("ridge", pr_tr / pr_tr.std()), ("gbm", pg_tr / pg_tr.std()), ("blend", bl_tr)): o[f"cut_{k}"] = np.quantile(np.abs(v), 0.8)
    o["mv15"] = te.mv15.values; out.append(o); print("fitted for", M, "on", tr.date.nunique(), "days", flush=True)
O = pd.concat(out); O[["date", "e", "f_ridge", "f_gbm", "f_blend"]].round(5).to_csv("cycle14_preds.csv", index=False)


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu, mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2)


C = O[O.month.isin(["2026-03", "2026-04"])]                                                    # the ONLY months scored here
print(f"\nCHOICE MONTHS Mar - Apr 2026: {len(C)} minutes, {C.date.nunique()} days. Signed SPY move over 15 minutes, % of the index; t is day-clustered.")
for k in ("blend", "ridge", "gbm"):
    sg = np.sign(C[f"f_{k}"]) * C.mv15; a, ta = clt(sg, C.date); top = np.abs(C[f"f_{k}"]) >= C[f"cut_{k}"]; b, tb = clt(sg[top], C.date[top]) if top.sum() > 50 else (np.nan, np.nan)
    pm = " ".join(f"{m} all {sg[C.month == m].mean():+.4f}% strong {sg[top & (C.month == m)].mean():+.4f}%" for m in ("2026-03", "2026-04"))
    print(f"  {k:5s} | all minutes {a:+.4f}% (t {ta:+.2f}) | strongest (train cut-off, {top.mean() * 100:.0f}% of minutes, n {int(top.sum())}) {b:+.4f}% (t {tb:+.2f}) | by month: {pm} | corr with the move {np.corrcoef(C[f'f_{k}'], C.mv15)[0, 1]:+.3f}")
print("  gate: (a) all minutes >= +0.008% with t >= 2.5, or (b) strongest >= +0.015% with t >= 2.5; positive in March and in April. Rule model = blend.")
