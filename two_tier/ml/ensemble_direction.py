"""Pre-registered Ensemble Boost SPY Direction Model (PREREG_2026-11-19_ensemble-direction.md).

Runs on train2 (8 cores) or local workstation with scikit-learn + xgboost.
Models: 5-seed 3-model m0 ensemble (XGBoost + HistGradientBoosting + ExtraTrees):
  - Ens_Cls   : Classifier ensemble predicting P(y > 0) - 0.5
  - Ens_VolReg: Vol-normalized regressor ensemble predicting y / rv_local
Horizons: 15m, 60m, D1 (2018-2023 only; 2019-21 expanding OOF discovery -> 2022-23 validation).
"""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.ensemble import (
    ExtraTreesClassifier,
    ExtraTreesRegressor,
    HistGradientBoostingClassifier,
    HistGradientBoostingRegressor,
)

DATA_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "ens_dir_2018_2023.parquet"
OUT_LOG = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "ensemble_direction.log"
SEEDS = (7, 11, 23, 41, 59)


def spearman_fast(a: np.ndarray, b: np.ndarray) -> float:
    if len(a) < 3 or np.unique(a).size <= 1 or np.unique(b).size <= 1:
        return np.nan
    ra = pd.Series(a).rank().to_numpy(dtype=float, copy=True)
    rb = pd.Series(b).rank().to_numpy(dtype=float, copy=True)
    ra = ra - ra.mean()
    rb = rb - rb.mean()
    den = math.sqrt(float(np.sum(ra ** 2) * np.sum(rb ** 2)))
    return float(np.sum(ra * rb) / den) if den > 0 else np.nan


def ic_and_t(g: pd.DataFrame, daily: bool) -> tuple[float, float]:
    cl = g["night"].str[:7] if daily else g["night"]
    ics = []
    for _, z in g.groupby(cl, sort=False):
        if len(z) >= 5 and z["p"].nunique() > 1:
            r = spearman_fast(z["p"].to_numpy(float), z["y"].to_numpy(float))
            if r == r:
                ics.append(r)
    ics_a = np.asarray(ics, float)
    t_val = float(ics_a.mean() / (ics_a.std(ddof=1) / math.sqrt(len(ics_a)))) if len(ics_a) >= 2 and ics_a.std(ddof=1) > 0 else np.nan
    if daily:
        return spearman_fast(g["p"].to_numpy(float), g["y"].to_numpy(float)), t_val
    return float(ics_a.mean()) if len(ics_a) else np.nan, t_val


def clustered_mean_t(vals: np.ndarray, clusters: np.ndarray) -> tuple[float, float]:
    n = len(vals)
    if n < 3:
        return (float(np.mean(vals)) if n else np.nan), np.nan
    mu = float(np.mean(vals))
    e = vals - mu
    _, inv = np.unique(clusters, return_inverse=True)
    G = int(inv.max()) + 1
    if G < 2:
        sd = float(np.std(vals, ddof=1))
        return mu, (mu / (sd / math.sqrt(n)) if sd > 0 else np.nan)
    sums = np.bincount(inv, weights=e, minlength=G)
    var_mu = float(np.sum(sums ** 2)) * (G / (G - 1.0)) / (n ** 2)
    se = math.sqrt(var_mu)
    return mu, (mu / se if se > 0 else np.nan)


def fit_predict_ensemble(tr: pd.DataFrame, te: pd.DataFrame, feats: list[str], method: str) -> tuple[np.ndarray, pd.Series]:
    nun = tr[feats].nunique(dropna=True)
    F2 = [c for c in feats if nun[c] >= 2]
    Xa = tr[F2]
    Xb = te[F2]
    med = Xa.median().fillna(0.0)
    Xa_et = Xa.fillna(med).fillna(0.0).to_numpy(np.float32)
    Xb_et = Xb.fillna(med).fillna(0.0).to_numpy(np.float32)

    leaf = max(20, int(300 * min(1.0, len(tr) / 60000.0)))
    et_leaf = max(10, leaf // 2)

    if method == "Ens_Cls":
        y_tr = (tr["y"].to_numpy(float) > 0.0).astype(int)
    else:
        raw_norm = (tr["y"] / tr["y_volscale"]).to_numpy(float)
        lo, hi = np.nanquantile(raw_norm, [0.01, 0.99])
        y_tr = np.clip(raw_norm, lo, hi)

    preds = np.zeros(len(te), dtype=float)
    gain = np.zeros(len(F2), dtype=float)

    for sd in SEEDS:
        if method == "Ens_Cls":
            m1 = xgb.XGBClassifier(
                max_depth=2, learning_rate=0.03, n_estimators=400, min_child_weight=leaf,
                subsample=0.7, colsample_bytree=0.4, reg_lambda=20.0, random_state=sd,
                eval_metric="logloss", n_jobs=8,
            ).fit(Xa, y_tr)
            m2 = HistGradientBoostingClassifier(
                max_depth=2, learning_rate=0.03, max_iter=400, min_samples_leaf=leaf,
                l2_regularization=20.0, max_features=0.5, random_state=sd,
            ).fit(Xa, y_tr)
            m3 = ExtraTreesClassifier(
                n_estimators=200, min_samples_leaf=et_leaf, max_features=0.3,
                random_state=sd, n_jobs=8,
            ).fit(Xa_et, y_tr)
            p_sd = (m1.predict_proba(Xb)[:, 1] + m2.predict_proba(Xb)[:, 1] + m3.predict_proba(Xb_et)[:, 1]) / 3.0 - 0.5
        else:
            m1 = xgb.XGBRegressor(
                max_depth=2, learning_rate=0.03, n_estimators=400, min_child_weight=leaf,
                subsample=0.7, colsample_bytree=0.4, reg_lambda=20.0, random_state=sd, n_jobs=8,
            ).fit(Xa, y_tr)
            m2 = HistGradientBoostingRegressor(
                max_depth=2, learning_rate=0.03, max_iter=400, min_samples_leaf=leaf,
                l2_regularization=20.0, max_features=0.5, random_state=sd,
            ).fit(Xa, y_tr)
            m3 = ExtraTreesRegressor(
                n_estimators=200, min_samples_leaf=et_leaf, max_features=0.3,
                random_state=sd, n_jobs=8,
            ).fit(Xa_et, y_tr)
            p_sd = (m1.predict(Xb) + m2.predict(Xb) + m3.predict(Xb_et)) / 3.0
        preds += p_sd
        gain += m1.feature_importances_

    preds /= len(SEEDS)
    gain /= len(SEEDS)
    return preds, pd.Series(gain, index=F2)


def non_overlapping_conf(vv: pd.DataFrame, thr: float, h_min: int, daily: bool) -> pd.DataFrame:
    sub = vv[vv["p"].abs() >= thr].sort_values(["night", "T"]).copy()
    if daily or len(sub) == 0:
        return sub
    kept = []
    cur_d = ""
    busy_t = -1
    for r in sub.itertuples():
        if r.night != cur_d:
            cur_d = r.night
            busy_t = -1
        if r.T >= busy_t:
            kept.append(r.Index)
            busy_t = r.T + h_min
    return sub.loc[kept]


def feat_group(name: str) -> str:
    if name.startswith("b_"):
        return "base"
    if name.startswith(("ta_", "ta15_", "ta60_")):
        return "ta"
    if name.startswith(("pd_", "td_", "ix_", "d_")):
        return "context"
    if name.startswith("v_"):
        return "vix"
    return "extra"


def main() -> None:
    t0 = time.time()
    A = pd.read_parquet(DATA_PATH)
    assert A["night"].max() < "2024-01-01", "Locked 2024+ leaked!"
    assert "vi_1d_open_gap" not in A.columns, "Leaky vi_1d_open_gap found!"

    all_feats = [c for c in A.columns if c not in ("night", "T", "target", "y", "y_volscale", "yr")]
    lines = [
        f"Loaded {DATA_PATH.name}: rows={len(A):,}, max_night={A['night'].max()}, total_candidate_feats={len(all_feats)}",
        "Ensemble Boost (5 seeds x XGBoost+HGB+ExtraTrees, m0 depth=2), Walk-Forward: OOF 2019-21 -> Val 2022-23.",
        "",
    ]
    passed = []

    for target in ("15m", "60m", "D1"):
        G = A[A["target"] == target].sort_values(["night", "T"]).reset_index(drop=True)
        daily = (target == "D1")
        h_min = 0 if daily else int(target[:-1])
        # Exclude features completely NaN in training for this target
        tr21 = G[G["yr"] <= 2021]
        feats = [c for c in all_feats if tr21[c].nunique(dropna=True) >= 2]
        lines.append(f"================ TARGET: {target} (rows={len(G):,}, active_feats={len(feats)}) ================")

        for method in ("Ens_Cls", "Ens_VolReg"):
            t1 = time.time()
            oof_parts = []
            for ty in (2019, 2020, 2021):
                tr_f, te_f = G[G["yr"] < ty], G[G["yr"] == ty]
                p_f, _ = fit_predict_ensemble(tr_f, te_f, feats, method)
                oof_parts.append(te_f[["night", "T", "yr", "y"]].assign(p=p_f))
            O = pd.concat(oof_parts, ignore_index=True)
            ic_d, t_ic_d = ic_and_t(O, daily)
            ic_pool_d = spearman_fast(O["p"].to_numpy(float), O["y"].to_numpy(float))
            thr_oof = float(np.quantile(np.abs(O["p"]), 0.80))

            tr_full, te_val = G[G["yr"] <= 2021], G[G["yr"] >= 2022]
            p_v, imp = fit_predict_ensemble(tr_full, te_val, feats, method)
            Vv = te_val[["night", "T", "yr", "y"]].assign(p=p_v).reset_index(drop=True)
            ic_v, t_ic_v = ic_and_t(Vv, daily)
            ic_pool_v = spearman_fast(Vv["p"].to_numpy(float), Vv["y"].to_numpy(float))

            cl_v = Vv["night"].str[:7].to_numpy() if daily else Vv["night"].to_numpy()
            sgn_v = np.where(Vv["p"].to_numpy(float) > 0, 1.0, np.where(Vv["p"].to_numpy(float) < 0, -1.0, 0.0))
            trd_all = sgn_v * Vv["y"].to_numpy(float)
            e_all, t_all = clustered_mean_t(trd_all, cl_v)

            conf_m = np.abs(Vv["p"].to_numpy(float)) >= thr_oof
            n_conf = int(conf_m.sum())
            e_conf, t_conf = clustered_mean_t(trd_all[conf_m], cl_v[conf_m])
            always_long_all = float(Vv["y"].mean())
            always_long_conf = float(Vv["y"].to_numpy(float)[conf_m].mean()) if n_conf else np.nan

            # Pooled in-sample top-20% beside (in case causal OOF-q80 selects slightly != 20% due to drift)
            thr_in = float(np.quantile(np.abs(Vv["p"]), 0.80))
            m_in20 = np.abs(Vv["p"].to_numpy(float)) >= thr_in
            e_in20, t_in20 = clustered_mean_t(trd_all[m_in20], cl_v[m_in20])

            y22 = trd_all[conf_m & (Vv["yr"].to_numpy() == 2022)]
            y23 = trd_all[conf_m & (Vv["yr"].to_numpy() == 2023)]
            m22 = float(y22.mean()) if len(y22) else np.nan
            m23 = float(y23.mean()) if len(y23) else np.nan

            # Long vs short on confident calls
            lg_m = conf_m & (sgn_v > 0)
            sh_m = conf_m & (sgn_v < 0)
            mlg = float(trd_all[lg_m].mean()) if lg_m.any() else np.nan
            msh = float(trd_all[sh_m].mean()) if sh_m.any() else np.nan

            # Non-overlapping realistic trade simulation on causal confident signals
            nov = non_overlapping_conf(Vv, thr_oof, h_min, daily)
            nov_ret = (np.sign(nov["p"].to_numpy(float)) * nov["y"].to_numpy(float)) if len(nov) else np.array([])
            nov_cl = (nov["night"].str[:7] if daily else nov["night"]).to_numpy()
            nov_m, nov_t = clustered_mean_t(nov_ret, nov_cl) if len(nov) else (np.nan, np.nan)

            # Pass rules from PREREG
            p1 = bool(ic_d > 0 and ic_v > 0 and t_ic_v >= 2.50)
            p2 = bool(n_conf >= 20 and e_conf >= 2.0 and t_conf >= 2.00)
            p3 = bool(e_conf > always_long_conf) if np.isfinite(always_long_conf) else False
            p4 = bool(m22 > 0 and m23 > 0)
            ok = p1 and p2 and p3 and p4
            if ok:
                passed.append(f"{target}_{method}")

            # Importance breakdown
            imp_n = imp / imp.sum() if imp.sum() > 0 else imp
            grp_share = pd.Series({k: 0.0 for k in ("base", "ta", "context", "vix", "extra")})
            for k, v in imp_n.items():
                grp_share[feat_group(k)] += float(v)
            top8 = {k: round(float(v), 4) for k, v in imp_n.sort_values(ascending=False).head(8).items()}

            block = [
                f"  -- {method} ({time.time()-t1:.1f}s) -> {'PASS' if ok else 'FAIL'} --",
                f"     DISC OOF 19-21: IC={ic_d:+.4f} (t={t_ic_d:+.2f}, pooled_IC={ic_pool_d:+.4f}) | OOF q80 |p| thr={thr_oof:.5f}",
                f"     VAL  2022-23  : IC={ic_v:+.4f} (t={t_ic_v:+.2f}, pooled_IC={ic_pool_v:+.4f}) | edge_all={e_all:+.2f}bp (t={t_all:+.2f}, always_long={always_long_all:+.2f}bp)",
                f"     CONF (OOF q80): n={n_conf}/{len(Vv)} ({n_conf/len(Vv)*100:.1f}%) | edge={e_conf:+.2f}bp (t={t_conf:+.2f}, always_long={always_long_conf:+.2f}bp) | 2022={m22:+.2f}bp (n={len(y22)}), 2023={m23:+.2f}bp (n={len(y23)})",
                f"     CONF long/short: long n={int(lg_m.sum())} {mlg:+.2f}bp | short n={int(sh_m.sum())} {msh:+.2f}bp | in-val top20% n={int(m_in20.sum())} {e_in20:+.2f}bp (t={t_in20:+.2f})",
                f"     NON-OVLP CONF  : n={len(nov)} | gross={nov_m:+.2f}bp (t={nov_t:+.2f}) | net_MES={nov_m-2.0:+.2f}bp | net_SPY={nov_m-0.5:+.2f}bp | win={(nov_ret>0).mean()*100 if len(nov_ret) else 0:.1f}%",
                f"     CHECKS [IC: {p1}, edge>=2&t>=2: {p2}, beats_SPY: {p3}, 22&23>0: {p4}]",
                f"     IMP SHARE: " + ", ".join(f"{k}={v:.3f}" for k, v in grp_share.items()) + f" | top8={top8}",
            ]
            lines += block
            print(f"[done] {target} {method} ({time.time()-t1:.1f}s) -> {'PASS' if ok else 'FAIL'}", flush=True)

    lines += ["", f"OVERALL PASSED: {passed if passed else 'none (0 of 6)'}", f"Total runtime: {time.time()-t0:.1f}s"]
    txt = "\n".join(lines)
    print(txt)
    OUT_LOG.write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
