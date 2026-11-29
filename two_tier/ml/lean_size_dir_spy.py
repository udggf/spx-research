"""Lean 14-Feature Rolling Two-Head SPY Model (Move Size x Direction) — PREREG_2026-11-19_lean-size-dir-spy.md.

2018-2023 only (2024+ locked). Zero 0DTE/option-smile `extra` columns.
Rolling 2-year window retrained every quarter (2020-Q1 .. 2023-Q4) to adapt across regime shifts.
Reports train_IC vs OOF_IC vs val_IC directly to measure overfitting vs generalization.
"""
from __future__ import annotations

import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor

DATA_PATH = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).parent / "ens_dir_2018_2023.parquet"
OUT_LOG = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(__file__).parent / "lean_size_dir_spy.log"
SEEDS = (7, 23, 41)

BASE_FEATS = [
    "td_vs_ylow", "b_qqq_open", "b_dix", "b_tod",
    "ta15_ema50_dist", "ta15_stoch_k", "ta60_rsi6",
    "b_vix", "b_rv5", "b_rv22", "b_gex", "pd_range", "b_rv30", "abs_r60m",
]
SIZE_FEATS = ["b_vix", "b_rv5", "b_rv22", "b_gex", "pd_range", "b_rv30", "abs_r60m", "b_tod"]


def spearman_fast(a: np.ndarray, b: np.ndarray) -> float:
    m = np.isfinite(a) & np.isfinite(b)
    if m.sum() < 10:
        return np.nan
    ra = pd.Series(a[m]).rank().to_numpy(dtype=float, copy=True)
    rb = pd.Series(b[m]).rank().to_numpy(dtype=float, copy=True)
    ra = ra - ra.mean()
    rb = rb - rb.mean()
    den = math.sqrt(float(np.sum(ra ** 2) * np.sum(rb ** 2)))
    return float(np.sum(ra * rb) / den) if den > 0 else np.nan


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
    se = math.sqrt(float(np.sum(sums ** 2)) * (G / (G - 1.0)) / (n ** 2))
    return mu, (mu / se if se > 0 else np.nan)


def fit_two_head(tr: pd.DataFrame, te: pd.DataFrame):
    Xa_d, Xb_d = tr[BASE_FEATS], te[BASE_FEATS]
    Xa_s, Xb_s = tr[SIZE_FEATS], te[SIZE_FEATS]
    y_bin = (tr["y"].to_numpy(float) > 0.0).astype(int)
    y_sz = np.log1p(np.abs(tr["y"].to_numpy(float)))

    p_tr_d = np.zeros(len(tr))
    p_te_d = np.zeros(len(te))
    p_tr_s = np.zeros(len(tr))
    p_te_s = np.zeros(len(te))
    imp_d = np.zeros(len(BASE_FEATS))
    imp_s = np.zeros(len(SIZE_FEATS))

    for sd in SEEDS:
        md1 = xgb.XGBClassifier(
            max_depth=2, learning_rate=0.03, n_estimators=250, min_child_weight=100,
            subsample=0.7, colsample_bytree=0.8, reg_lambda=20.0, random_state=sd,
            eval_metric="logloss", n_jobs=8,
        ).fit(Xa_d, y_bin)
        md2 = HistGradientBoostingClassifier(
            max_depth=2, learning_rate=0.03, max_iter=250, min_samples_leaf=100,
            l2_regularization=20.0, max_features=0.8, random_state=sd,
        ).fit(Xa_d, y_bin)
        p_tr_d += (md1.predict_proba(Xa_d)[:, 1] + md2.predict_proba(Xa_d)[:, 1]) / 2.0 - 0.5
        p_te_d += (md1.predict_proba(Xb_d)[:, 1] + md2.predict_proba(Xb_d)[:, 1]) / 2.0 - 0.5
        imp_d += md1.feature_importances_

        ms1 = xgb.XGBRegressor(
            max_depth=2, learning_rate=0.03, n_estimators=250, min_child_weight=100,
            subsample=0.7, colsample_bytree=0.8, reg_lambda=20.0, random_state=sd, n_jobs=8,
        ).fit(Xa_s, y_sz)
        ms2 = HistGradientBoostingRegressor(
            max_depth=2, learning_rate=0.03, max_iter=250, min_samples_leaf=100,
            l2_regularization=20.0, max_features=0.8, random_state=sd,
        ).fit(Xa_s, y_sz)
        p_tr_s += (ms1.predict(Xa_s) + ms2.predict(Xa_s)) / 2.0
        p_te_s += (ms1.predict(Xb_s) + ms2.predict(Xb_s)) / 2.0
        imp_s += ms1.feature_importances_

    n_s = len(SEEDS)
    return (
        p_tr_d / n_s, p_te_d / n_s,
        np.expm1(np.maximum(p_tr_s / n_s, 0.0)), np.expm1(np.maximum(p_te_s / n_s, 0.0)),
        pd.Series(imp_d / n_s, index=BASE_FEATS),
        pd.Series(imp_s / n_s, index=SIZE_FEATS),
    )


def non_overlapping(df: pd.DataFrame, h_min: int) -> pd.DataFrame:
    sub = df.sort_values(["night", "T"]).copy()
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


def main() -> None:
    t0 = time.time()
    A = pd.read_parquet(DATA_PATH)
    assert A["night"].max() < "2024-01-01", "Locked 2024+ leaked!"
    A["abs_r60m"] = A["b_r60m"].abs()
    A["qtr"] = pd.to_datetime(A["night"]).dt.to_period("Q").astype(str)

    quarters = sorted(A["qtr"].unique())
    test_qtrs = [q for q in quarters if q >= "2020Q1"]

    lines = [
        f"Lean 14-Feature Rolling Two-Head SPY Model (Size x Direction) | 2018-2023 only (2024+ locked).",
        "Rolling 8-quarter (2-yr) train window retrained every quarter (2020Q1..2023Q4). Development/diagnostic run.",
        "",
    ]

    for target in ("15m", "60m"):
        h_min = int(target[:-1])
        G = A[A["target"] == target].sort_values(["night", "T"]).reset_index(drop=True)
        q_idx = {q: i for i, q in enumerate(quarters)}

        tr_ic_d_list, tr_ic_s_list = [], []
        parts = []
        imp_d_sum = pd.Series(0.0, index=BASE_FEATS)
        imp_s_sum = pd.Series(0.0, index=SIZE_FEATS)

        for q in test_qtrs:
            qi = q_idx[q]
            tr_qs = set(quarters[max(0, qi - 8):qi])
            tr = G[G["qtr"].isin(tr_qs)]
            te = G[G["qtr"] == q]
            if len(tr) < 500 or len(te) == 0:
                continue
            ptrd, pted, ptrs, ptes, id_, is_ = fit_two_head(tr, te)
            tr_ic_d_list.append(spearman_fast(ptrd, tr["y"].to_numpy(float)))
            tr_ic_s_list.append(spearman_fast(ptrs, np.abs(tr["y"].to_numpy(float))))
            imp_d_sum += id_
            imp_s_sum += is_
            parts.append(te[["night", "T", "yr", "qtr", "y"]].assign(p_dir=pted, p_size=ptes, score=(2.0 * pted) * ptes))

        O = pd.concat(parts, ignore_index=True)
        # Causal rolling threshold for each test quarter: 80th percentile of |score| over previous 4 quarters
        thr_map = {}
        for q in test_qtrs:
            qi = q_idx[q]
            prev_qs = set(quarters[max(0, qi - 4):qi])
            prev_s = O[O["qtr"].isin(prev_qs)]["score"].abs()
            thr_map[q] = float(np.quantile(prev_s, 0.80)) if len(prev_s) >= 200 else np.nan
        O["thr"] = O["qtr"].map(thr_map)

        disc = O[O["yr"].isin((2020, 2021))]
        val = O[O["yr"].isin((2022, 2023))]

        tr_ic_d = float(np.mean(tr_ic_d_list))
        tr_ic_s = float(np.mean(tr_ic_s_list))
        disc_ic_d = spearman_fast(disc["p_dir"].to_numpy(), disc["y"].to_numpy())
        val_ic_d = spearman_fast(val["p_dir"].to_numpy(), val["y"].to_numpy())
        disc_ic_s = spearman_fast(disc["p_size"].to_numpy(), np.abs(disc["y"].to_numpy()))
        val_ic_s = spearman_fast(val["p_size"].to_numpy(), np.abs(val["y"].to_numpy()))
        val_ic_comb = spearman_fast(val["score"].to_numpy(), val["y"].to_numpy())

        # Trade evaluation on Validation 2022-2023 (using causal rolling q80 threshold)
        v_all_ret = np.sign(val["score"].to_numpy()) * val["y"].to_numpy()
        e_all, t_all = clustered_mean_t(v_all_ret, val["night"].to_numpy())

        v_conf = val[val["score"].abs() >= val["thr"]].copy()
        v_conf_ret = np.sign(v_conf["score"].to_numpy()) * v_conf["y"].to_numpy()
        e_conf, t_conf = clustered_mean_t(v_conf_ret, v_conf["night"].to_numpy())
        al_conf = float(v_conf["y"].mean()) if len(v_conf) else np.nan

        nov = non_overlapping(v_conf, h_min)
        nov_ret = np.sign(nov["score"].to_numpy()) * nov["y"].to_numpy()
        nov_m, nov_t = clustered_mean_t(nov_ret, nov["night"].to_numpy())
        y22 = nov_ret[nov["yr"].to_numpy() == 2022]
        y23 = nov_ret[nov["yr"].to_numpy() == 2023]
        lg = nov_ret[nov["score"].to_numpy() > 0]
        sh = nov_ret[nov["score"].to_numpy() < 0]

        id_n = (imp_d_sum / imp_d_sum.sum()).sort_values(ascending=False).round(3).to_dict()
        is_n = (imp_s_sum / imp_s_sum.sum()).sort_values(ascending=False).round(3).to_dict()

        lines += [
            f"================ TARGET: {target} (Rolling 2-yr Quarterly Retrain, 14 lean features) ================",
            f"  OVERFIT CHECK — DIRECTION IC : train_IC={tr_ic_d:+.4f} | disc_OOF(20-21)={disc_ic_d:+.4f} | val(22-23)={val_ic_d:+.4f}",
            f"  OVERFIT CHECK — MOVE SIZE IC : train_IC={tr_ic_s:+.4f} | disc_OOF(20-21)={disc_ic_s:+.4f} | val(22-23)={val_ic_s:+.4f}",
            f"  COMBINED (Dir x Size) VAL IC : pooled_IC={val_ic_comb:+.4f} | edge_all={e_all:+.2f}bp (t={t_all:+.2f}, always_long={val['y'].mean():+.2f}bp)",
            f"  CONFIDENT (rolling q80)      : n={len(v_conf)}/{len(val)} ({len(v_conf)/len(val)*100:.1f}%) | edge={e_conf:+.2f}bp (t={t_conf:+.2f}, always_long={al_conf:+.2f}bp)",
            f"  NON-OVLP CONF (2022-23)      : n={len(nov)} | gross={nov_m:+.2f}bp (t={nov_t:+.2f}) | win={(nov_ret>0).mean()*100:.1f}% | net_MES={nov_m-2.0:+.2f}bp | net_SPY={nov_m-0.5:+.2f}bp",
            f"  BY YEAR / SIDE (non-ovlp)    : 2022={y22.mean() if len(y22) else np.nan:+.2f}bp (n={len(y22)}), 2023={y23.mean() if len(y23) else np.nan:+.2f}bp (n={len(y23)}) | long={lg.mean() if len(lg) else np.nan:+.2f}bp (n={len(lg)}), short={sh.mean() if len(sh) else np.nan:+.2f}bp (n={len(sh)})",
            f"  $2,000 SPY CASH (0.5bp cost) : avg=${2000*(nov_m-0.5)/1e4:+.2f}/trd, total=${2000*(nov_m-0.5)/1e4*len(nov):+.1f} over 2 yrs",
            f"  DIR FEATURE GAIN             : {id_n}",
            f"  SIZE FEATURE GAIN            : {is_n}",
            "",
        ]

    lines.append(f"Total runtime: {time.time()-t0:.1f}s")
    txt = "\n".join(lines)
    print(txt)
    OUT_LOG.write_text(txt + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
