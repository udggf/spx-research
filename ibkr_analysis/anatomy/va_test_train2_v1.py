#!/usr/bin/env python3
"""PREREG_2026-12-05_v3-stepA-level-break-models_v1.md: four models (intraday / daily x hold / break), walk-forward, real levels and their twins.
Modes: noise (outcomes shuffled within year), planted (noise + hold label set to 1 with probability 0.6 when touches >= 2), real (needs va_out/VA_RUN_ALLOWED and both rehearsals from this code).
Writes va_out/va_<mode>.json and, in real mode, the out-of-sample answers va_out/va_scores.parquet for step C."""
import hashlib, json, os, sys
import numpy as np, pandas as pd, lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "va_out"); MODE = sys.argv[1]; assert MODE in ("noise", "planted", "real"); SEED = 20261208
X_INTRA = ["ltype", "dist", "age", "last_near", "touches", "rej", "trend", "approach", "ewick", "ebody", "vol", "volr", "tod"]          # as in va_build_train2_v1.py
X_DAILY = ["ltype", "dist", "age", "last_near", "touches", "rej", "trend5", "trend20", "approach", "ewick", "ebody", "vol", "vix", "vix5"]
SHA = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("va_test_train2_v1.py", "va_build_train2_v1.py", os.path.join("va_out", "va_intra.parquet"), os.path.join("va_out", "va_daily.parquet"))}
if MODE == "real":
    assert os.path.exists(os.path.join(OUT, "VA_RUN_ALLOWED")) and not os.path.exists(os.path.join(OUT, "va_real.json")), "one real run only"
    jn, jp = (json.load(open(os.path.join(OUT, f"va_{k}.json"))) for k in ("noise", "planted")); assert jn["sha"] == SHA and jp["sha"] == SHA, "rehearsal is from other code or data"
    assert all(not jn[m]["A1"] and not jn[m]["A2"] for m in ("intra_touch", "intra_break", "daily_touch", "daily_break")) and jp["intra_touch"]["A1"] and jp["daily_touch"]["A1"], "a rehearsal misbehaved"
FOLDS = {"intra": [((0, 20230101), (20230101, 20240101)), ((0, 20240101), (20240101, 20250101)), ((0, 20250101), (20250101, 20251120))],
         "daily": [((0, 20080101), (20080101, 20150101)), ((0, 20150101), (20150101, 20210101)), ((0, 20220101), (20220101, 20251120))]}
rng = np.random.default_rng(SEED)


def prep(F):
    F = F.sort_values(["di"] + (["m"] if "m" in F else [])).reset_index(drop=True); F["yr"] = F["di"] // 10000
    if MODE != "real":
        y0 = F["y"].to_numpy().copy()
        for _, ix in F.groupby(["set", "kind", "yr"]).groups.items():                           # whole days' outcomes moved between days of the same year
            ix = np.asarray(ix); bd = [np.asarray(g) for _, g in F.loc[ix].groupby("di").groups.items()]; src = np.concatenate([bd[j] for j in rng.permutation(len(bd))]); F.loc[np.concatenate(bd), "y"] = y0[src]
        if MODE == "planted": h = (F["kind"] == "touch") & (F["touches"] >= 2); F.loc[h & (rng.random(len(F)) < 0.6), "y"] = 1
    return F


def block_map(di):                                                                              # 5-session blocks inside each year, shared by real and twin
    u = np.unique(di); return {d: (d // 10000) * 1000 + i // 5 for y in np.unique(u // 10000) for i, d in enumerate(u[u // 10000 == y])}


def fit_score(F, X, scale):
    s = np.full(len(F), np.nan); fold = np.full(len(F), -1)
    for f, ((a0, a1), (b0, b1)) in enumerate(FOLDS[scale]):
        tr = np.flatnonzero((F["di"] >= a0) & (F["di"] < a1)); ud = np.unique(F["di"].to_numpy()[tr]); tr = tr[F["di"].to_numpy()[tr] < ud[-5]] if len(ud) > 5 else tr
        te = np.flatnonzero((F["di"] >= b0) & (F["di"] < b1))
        if len(tr) < 200 or len(te) < 30: continue
        P = dict(objective="binary", max_depth=3, num_leaves=8, min_data_in_leaf=max(20, int(0.02 * len(tr))), learning_rate=0.03, feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, deterministic=True, force_row_wise=True, num_threads=6, verbose=-1)
        p = np.zeros(len(te))
        for sd in range(5): m = lgb.train(dict(P, seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(F[X].to_numpy(float)[tr], F["y"].to_numpy(float)[tr]), num_boost_round=400); p += m.predict(F[X].to_numpy(float)[te]) / 5
        s[te] = p; fold[te] = f
    return s, fold


def auc_w(y, s, W):                                                                              # weighted AUC for many weight vectors at once (rows of W); ties count one half
    o = np.argsort(s, kind="mergesort"); so, yo, Wo = s[o], y[o], W[:, o]; neg, pos = Wo * (1 - yo), Wo * yo; c0 = np.pad(np.cumsum(neg, 1), ((0, 0), (1, 0)))
    lt, le = np.searchsorted(so, so, side="left"), np.searchsorted(so, so, side="right"); num = (pos * 0.5 * (c0[:, lt] + c0[:, le])).sum(1); den = pos.sum(1) * neg.sum(1)
    return np.where(den > 0, num / np.where(den > 0, den, 1.0), np.nan)


def auc(y, s): return float(auc_w(y.astype(float), s, np.ones((1, len(y))))[0])


res = {"mode": MODE, "sha": SHA}; keep = []
for scale, fn, X in (("intra", "va_intra.parquet", X_INTRA), ("daily", "va_daily.parquet", X_DAILY)):
    A = prep(pd.read_parquet(os.path.join(OUT, fn))); bmap = block_map(A["di"].to_numpy())
    for kind in ("touch", "break"):
        out = {}
        for st in ("real", "twin"):
            F = A[(A["kind"] == kind) & (A["set"] == st)].reset_index(drop=True); s, fold = fit_score(F, X, scale); ok = np.isfinite(s); F = F[ok].reset_index(drop=True); s = s[ok]; fold = fold[ok]
            out[st] = (F, s, fold)
            if st == "real": keep.append(F.assign(score=s, scale=scale, q=kind)[["di"] + (["m"] if "m" in F else []) + ["s", "lv", "kind", "scale", "q", "score"]])
        (F, s, fold), (G, t, gf) = out["real"], out["twin"]; y, z = F["y"].to_numpy(float), G["y"].to_numpy(float)
        r = {"n_real": int(len(F)), "n_twin": int(len(G)), "auc_real": auc(y, s), "auc_twin": auc(z, t) if len(G) > 30 else None,
             "auc_real_by_block": [auc(y[fold == f], s[fold == f]) for f in range(3) if (fold == f).sum() > 30], "base_rate_real": float(y.mean())}
        bF, bG = np.array([bmap[q] for q in F["di"].to_numpy()]), np.array([bmap[q] for q in G["di"].to_numpy()]); ub = np.unique(np.r_[bF, bG]); iF, iG = np.searchsorted(ub, bF), np.searchsorted(ub, bG); g = np.random.default_rng(SEED); d = []
        for _ in range(100):                                                                     # 100 x 200 = 20,000 paired block draws
            cnt = g.multinomial(len(ub), np.full(len(ub), 1 / len(ub)), size=200).astype(float); d.append(auc_w(y, s, cnt[:, iF]) - (auc_w(z, t, cnt[:, iG]) if len(G) > 30 else 0.5))
        d = np.concatenate(d); d = d[np.isfinite(d)]; r["diff"] = r["auc_real"] - (r["auc_twin"] if r["auc_twin"] is not None else 0.5); r["p_diff"] = float((1 + (d <= 0).sum()) / (len(d) + 1))
        r["A1"] = bool(r["auc_real"] >= 0.60 and len(r["auc_real_by_block"]) == 3 and min(r["auc_real_by_block"]) >= 0.57); r["A2"] = bool(r["diff"] >= 0.02 and r["p_diff"] < 0.05)
        res[f"{scale}_{kind}"] = r; print(scale, kind, json.dumps(r), flush=True)
if MODE == "real":
    os.remove(os.path.join(OUT, "VA_RUN_ALLOWED")); pd.concat(keep).to_parquet(os.path.join(OUT, "va_scores.parquet"), index=False)
json.dump(res, open(os.path.join(OUT, f"va_{MODE}.json"), "w"), indent=1); print("VA_TEST_END")
