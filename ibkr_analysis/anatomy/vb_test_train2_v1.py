#!/usr/bin/env python3
"""PREREG_2026-12-05_v3-stepB-move-vs-price_v1.md: walk-forward regression of y = log(realised / implied move). Modes noise / planted / real (real needs vb_out/VB_RUN_ALLOWED and both rehearsals from this code and data).
The bar is read on 2024 and 2025; a 2023 fold (fit 2022) only provides out-of-sample answers for step C's warm-up (Amendment 1)."""
import hashlib, json, os, sys
import numpy as np, pandas as pd, lightgbm as lgb
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "vb_out"); MODE = sys.argv[1] if len(sys.argv) > 1 else ""; assert MODE in ("noise", "planted", "real"); SEED = 20261209
X = ["rv_sofar", "dsemi60", "quart60", "breakout", "iv_vs_rv5", "gap", "fh_range", "yday_range", "vol60", "vix", "vix5", "fomc", "min_to_14", "nfp", "friday", "tleft", "h"]
SHA = {f: hashlib.sha256(open(os.path.join(HERE, f), "rb").read()).hexdigest()[:16] for f in ("vb_test_train2_v1.py", "vb_build_train2_v1.py", os.path.join("vb_out", "vb_rows.parquet"))}
if MODE == "real":
    assert os.path.exists(os.path.join(OUT, "VB_RUN_ALLOWED")) and not os.path.exists(os.path.join(OUT, "vb_real.json")), "one real run only"
    jn, jp = (json.load(open(os.path.join(OUT, f"vb_{k}.json"))) for k in ("noise", "planted")); assert jn["sha"] == SHA and jp["sha"] == SHA, "rehearsal from other code or data"
    assert not jn["bar"] and jp["bar"], "a rehearsal misbehaved"
F = pd.read_parquet(os.path.join(OUT, "vb_rows.parquet")).sort_values(["di", "m", "hold_kind"]).reset_index(drop=True); F["yr"] = F["di"] // 10000; rng = np.random.default_rng(SEED)
if MODE != "real":
    y0 = F["y"].to_numpy().copy()
    for _, ix in F.groupby("yr").groups.items():                                                # whole days' outcomes moved between days of the same year (matched by minute and hold)
        ix = np.asarray(ix); sub = F.loc[ix]; dd = np.unique(sub["di"]); pm = rng.permutation(len(dd))
        while (pm == np.arange(len(dd))).any(): pm = rng.permutation(len(dd))                    # no day keeps its own outcomes
        mp = dict(zip(dd, dd[pm])); key = dict(zip(zip(sub["di"], sub["m"], sub["hold_kind"]), y0[ix]))
        F.loc[ix, "y"] = [key.get((mp[d], m, h), np.nan) for d, m, h in zip(sub["di"], sub["m"], sub["hold_kind"])]
    print("rehearsal rows dropped (donor day lacks that minute):", int(F["y"].isna().sum())); F = F[F["y"].notna()].reset_index(drop=True)
    if MODE == "planted": F.loc[F["rv_sofar"] >= F["rv_sofar"].quantile(0.7), "y"] += 1.0          # Amendment 3: +0.4 cannot reach AUC 0.60 by arithmetic
FOLDS = [((0, 20230101), (20230101, 20240101)), ((0, 20240101), (20240101, 20250101)), ((0, 20250101), (20250101, 20251120))]
P = dict(objective="regression", max_depth=3, num_leaves=8, learning_rate=0.03, feature_fraction=0.8, bagging_fraction=0.8, bagging_freq=1, deterministic=True, force_row_wise=True, num_threads=6, verbose=-1)
s = np.full(len(F), np.nan); di = F["di"].to_numpy()
for (a0, a1), (b0, b1) in FOLDS:
    tr = np.flatnonzero((di >= a0) & (di < a1)); ud = np.unique(di[tr]); tr = tr[di[tr] < ud[-5]]; te = np.flatnonzero((di >= b0) & (di < b1)); p = np.zeros(len(te))
    for sd in range(5): m = lgb.train(dict(P, min_data_in_leaf=int(0.02 * len(tr)), seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(F[X].to_numpy(float)[tr], F["y"].to_numpy(float)[tr]), num_boost_round=400); p += m.predict(F[X].to_numpy(float)[te]) / 5
    s[te] = p


def auc(y, sc):
    o = np.argsort(sc, kind="mergesort"); so, yo = sc[o], y[o]; neg = 1 - yo; c0 = np.r_[0, np.cumsum(neg)]; lt, le = np.searchsorted(so, so, "left"), np.searchsorted(so, so, "right")
    return float((yo * 0.5 * (c0[lt] + c0[le])).sum() / max(yo.sum() * neg.sum(), 1))


res = {"mode": MODE, "sha": SHA, "rows": int(len(F))}; ok = True
for yr in (2023, 2024, 2025):
    t = (F["yr"].to_numpy() == yr) & np.isfinite(s); y = F["y"].to_numpy()[t]; sc = s[t]; top = sc >= np.quantile(sc, 0.9)
    r = {"n": int(t.sum()), "auc_cheap": auc((y > 0).astype(float), sc), "top10_mean_ratio": float(np.exp(y[top]).mean()), "all_mean_ratio": float(np.exp(y).mean()), "share_cheap_all": float((y > 0).mean()), "share_cheap_top10": float((y[top] > 0).mean()),
         "top10_by_hold": {hk: float(np.exp(y[top & (F["hold_kind"].to_numpy()[t] == hk)]).mean()) for hk in ("60", "120", "240", "close")}}
    res[str(yr)] = r; print(yr, json.dumps(r), flush=True)
    if yr >= 2024: ok = ok and r["auc_cheap"] >= 0.60 and r["top10_mean_ratio"] >= 1.15
res["bar"] = bool(ok)
if MODE == "real": os.remove(os.path.join(OUT, "VB_RUN_ALLOWED")); F.loc[np.isfinite(s), ["di", "m", "h", "hold_kind", "IM"]].assign(b_pred=s[np.isfinite(s)]).to_parquet(os.path.join(OUT, "vb_scores.parquet"), index=False)
json.dump(res, open(os.path.join(OUT, f"vb_{MODE}.json"), "w"), indent=1); print("bar", res["bar"]); print("VB_TEST_END")
