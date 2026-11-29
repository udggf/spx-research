"""Importable model, HMM, calibration, and ReplayPolicy classes for Stage 2 v2 Bulkowski Swing.

Standing reproducibility rule from the Stage 2 v1 forensic audit (Item 7):
  ALL pickled classes live in this importable module — NEVER in __main__ — so
  `pickle.load(open('FROZEN_stage2_v2_swing_v1.pkl', 'rb'))` works directly in any fresh
  Python process without a custom class-mapping unpickler.

Anti-overfitting architecture (PREREG_STAGE2_V2_BULKOWSKI_SWING_DRAFT.md):
  - Fixed 32 stationary daily features + 4 per-split CausalStickyHMM features = 36 total.
  - ZERO outcome-based feature selection.
  - Strictly regularized shallow ensemble ONLY (NO ResMLP):
      1) L2 LogisticRegression(C=0.05)
      2) Shallow LightGBM(max_depth=2, num_leaves=4, min_child_samples=120,
         reg_alpha=2.0, reg_lambda=15.0) with inner purged early stopping (<= 150 trees).
  - Strict inner-fold standardization (median imputation + mu/sd fit ONLY on inner train fold).
  - Disjoint inner folds for early-stopping vs Platt calibration + threshold selection.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
import pandas as pd

from antigravity_replay.bulkowski_daily import STAGE2_V2_FEATURE_COLS, STAGE2_V2_HMM_COLS
from antigravity_replay.engine import OrderIntent, Position, ReplayPolicy
from antigravity_replay.market_data import MarketWorld

STAGE2_V2_HORIZON_DAYS = 8
STAGE2_V2_K_SL = 1.5
STAGE2_V2_K_TP = 2.0
STAGE2_V2_EMBARGO_DAYS = 5
STAGE2_V2_DIR_MARGIN = 0.04
STAGE2_V2_THR_GRID: Tuple[float, ...] = (0.52, 0.55, 0.58, 0.62)


def compute_daily_uniqueness_weights(
    t0: np.ndarray,
    t1: np.ndarray,
    abs_ret: np.ndarray,
) -> Tuple[np.ndarray, float]:
    """AFML Ch. 4 daily average uniqueness weights over [t0, t1] holding intervals."""
    n = len(t0)
    if n == 0:
        return np.array([], dtype=float), 1.0
    t_min = int(np.min(t0))
    t_max = int(np.max(t1)) + 2
    diff = np.zeros(t_max - t_min + 2, dtype=np.int32)
    np.add.at(diff, t0.astype(int) - t_min, 1)
    np.add.at(diff, t1.astype(int) - t_min + 1, -1)
    conc = np.cumsum(diff[:-1]).astype(float)
    inv_c = np.where(conc > 0, 1.0 / conc, 0.0)
    csum = np.concatenate([[0.0], np.cumsum(inv_c)])
    s_idx = t0.astype(int) - t_min
    e_idx = t1.astype(int) - t_min + 1
    avg_u = (csum[e_idx] - csum[s_idx]) / np.maximum(e_idx - s_idx, 1)
    w = avg_u * (0.5 + np.clip(np.abs(abs_ret), 0.0, 0.10) * 10.0)
    w = np.where(np.isfinite(w) & (w > 0), w, 1e-4)
    w = w * (n / np.sum(w))
    return w, float(np.mean(avg_u))


class CausalStickyHMM:
    """Strictly causal 3-state Gaussian Sticky HMM (Baum-Welch on training years only, forward filter)."""

    def __init__(self, n_states: int = 3, sticky_kappa: float = 10.0, n_iter: int = 25, seed: int = 42):
        self.n_states = n_states
        self.sticky_kappa = sticky_kappa
        self.n_iter = n_iter
        self.seed = seed
        self.mu_: Optional[np.ndarray] = None
        self.sd_: Optional[np.ndarray] = None
        self.means_: Optional[np.ndarray] = None
        self.vars_: Optional[np.ndarray] = None
        self.A_: Optional[np.ndarray] = None
        self.pi_: Optional[np.ndarray] = None

    def _norm(self, X: np.ndarray, fit: bool = False) -> np.ndarray:
        if fit:
            self.mu_ = np.nanmean(X, axis=0)
            self.sd_ = np.nanstd(X, axis=0)
            self.sd_ = np.where(self.sd_ > 1e-8, self.sd_, 1.0)
        return np.nan_to_num((X - self.mu_) / self.sd_, nan=0.0, posinf=4.0, neginf=-4.0)

    def _log_emit(self, X: np.ndarray) -> np.ndarray:
        T, D = X.shape
        out = np.empty((T, self.n_states), dtype=float)
        for k in range(self.n_states):
            v = np.maximum(self.vars_[k], 1e-3)
            out[:, k] = -0.5 * (np.sum(np.log(2.0 * math.pi * v)) + np.sum(((X - self.means_[k]) ** 2) / v, axis=1))
        return out

    def fit(self, X_raw: np.ndarray) -> "CausalStickyHMM":
        X = self._norm(X_raw, fit=True)
        T, D = X.shape
        K = self.n_states
        q = np.quantile(X[:, 0], np.linspace(0.15, 0.85, K))
        self.means_ = np.zeros((K, D), dtype=float)
        self.vars_ = np.ones((K, D), dtype=float)
        for k in range(K):
            dist = np.abs(X[:, 0] - q[k])
            idx = np.argsort(dist)[: max(15, T // K)]
            self.means_[k] = np.mean(X[idx], axis=0)
            self.vars_[k] = np.maximum(np.var(X[idx], axis=0), 0.1)
        self.A_ = np.full((K, K), 0.05 / max(K - 1, 1), dtype=float)
        np.fill_diagonal(self.A_, 0.95)
        self.pi_ = np.full(K, 1.0 / K, dtype=float)

        for _ in range(self.n_iter):
            le = self._log_emit(X)
            le = le - np.max(le, axis=1, keepdims=True)
            B = np.exp(le)
            alpha = np.zeros((T, K), dtype=float)
            c = np.ones(T, dtype=float)
            alpha[0] = self.pi_ * B[0]
            c[0] = max(float(alpha[0].sum()), 1e-300)
            alpha[0] /= c[0]
            for t in range(1, T):
                alpha[t] = (alpha[t - 1] @ self.A_) * B[t]
                c[t] = max(float(alpha[t].sum()), 1e-300)
                alpha[t] /= c[t]
            beta = np.ones((T, K), dtype=float)
            for t in range(T - 2, -1, -1):
                beta[t] = self.A_ @ (B[t + 1] * beta[t + 1])
                s = float(beta[t].sum())
                if s > 0:
                    beta[t] /= s
            gamma = alpha * beta
            gamma /= np.maximum(gamma.sum(axis=1, keepdims=True), 1e-300)
            xi_sum = np.zeros((K, K), dtype=float)
            for t in range(T - 1):
                m = np.outer(alpha[t], B[t + 1] * beta[t + 1]) * self.A_
                sm = float(m.sum())
                if sm > 0:
                    xi_sum += m / sm
            self.pi_ = np.maximum(gamma[0], 1e-4)
            self.pi_ /= self.pi_.sum()
            A_num = xi_sum + 1.0 + self.sticky_kappa * np.eye(K)
            self.A_ = A_num / A_num.sum(axis=1, keepdims=True)
            for k in range(K):
                gk = gamma[:, k]
                sw = max(float(gk.sum()), 1e-6)
                self.means_[k] = (gk[:, None] * X).sum(axis=0) / sw
                diff = X - self.means_[k]
                self.vars_[k] = np.maximum((gk[:, None] * (diff ** 2)).sum(axis=0) / sw, 0.05)

        order = np.argsort(self.means_[:, 0])
        self.means_ = self.means_[order]
        self.vars_ = self.vars_[order]
        self.pi_ = self.pi_[order]
        self.A_ = self.A_[np.ix_(order, order)]
        return self

    def filter_causal(self, X_raw: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        X = self._norm(X_raw, fit=False)
        T = len(X)
        K = self.n_states
        le = self._log_emit(X)
        le = le - np.max(le, axis=1, keepdims=True)
        B = np.exp(le)
        alpha = np.zeros((T, K), dtype=float)
        alpha[0] = self.pi_ * B[0]
        alpha[0] /= max(float(alpha[0].sum()), 1e-300)
        for t in range(1, T):
            alpha[t] = (alpha[t - 1] @ self.A_) * B[t]
            alpha[t] /= max(float(alpha[t].sum()), 1e-300)
        ent = -np.sum(alpha * np.log(np.maximum(alpha, 1e-12)), axis=1) / math.log(K)
        return alpha, ent


class _NumpyL2LogReg:
    """Weighted L2 logistic regression (used for Platt calibration and laptop synthetic verify)."""

    def __init__(self, l2: float = 1.0, lr: float = 0.25, steps: int = 250):
        self.l2 = l2
        self.lr = lr
        self.steps = steps
        self.w_: Optional[np.ndarray] = None
        self.b_: float = 0.0

    def fit(self, X: np.ndarray, y: np.ndarray, sample_weight: Optional[np.ndarray] = None) -> "_NumpyL2LogReg":
        n, d = X.shape
        w_s = np.ones(n, dtype=float) if sample_weight is None else np.asarray(sample_weight, dtype=float)
        w_s = w_s / max(float(np.sum(w_s)), 1e-12)
        self.w_ = np.zeros(d, dtype=float)
        p0 = float(np.clip(np.sum(w_s * y), 1e-4, 1.0 - 1e-4))
        self.b_ = math.log(p0 / (1.0 - p0))
        reg = self.l2 / max(n, 1)
        for _ in range(self.steps):
            z = np.clip(X @ self.w_ + self.b_, -30.0, 30.0)
            p = 1.0 / (1.0 + np.exp(-z))
            err = (p - y) * w_s
            gw = X.T @ err + reg * self.w_
            gb = float(np.sum(err))
            self.w_ -= self.lr * gw
            self.b_ -= self.lr * gb
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        z = np.clip(X @ self.w_ + self.b_, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        return np.column_stack([1.0 - p, p])


class _MedianStdScaler:
    """Strictly training-fold median imputation + z-score standardization (clip +/-5)."""

    def __init__(self) -> None:
        self.med_: Optional[np.ndarray] = None
        self.mu_: Optional[np.ndarray] = None
        self.sd_: Optional[np.ndarray] = None

    def fit_transform(self, X: np.ndarray) -> np.ndarray:
        X64 = np.asarray(X, dtype=np.float64)
        med = np.nanmedian(X64, axis=0)
        med = np.where(np.isfinite(med), med, 0.0)
        self.med_ = med
        Xi = np.where(np.isfinite(X64), X64, med[None, :])
        self.mu_ = np.mean(Xi, axis=0)
        sd = np.std(Xi, axis=0)
        self.sd_ = np.where(sd > 1e-8, sd, 1.0)
        return np.clip((Xi - self.mu_) / self.sd_, -5.0, 5.0)

    def transform(self, X: np.ndarray) -> np.ndarray:
        assert self.med_ is not None and self.mu_ is not None and self.sd_ is not None
        X64 = np.asarray(X, dtype=np.float64)
        Xi = np.where(np.isfinite(X64), X64, self.med_[None, :])
        return np.clip((Xi - self.mu_) / self.sd_, -5.0, 5.0)


def _purged_inner_year_splits(
    yrs: np.ndarray,
    t0: np.ndarray,
    t1: np.ndarray,
    embargo_days: int = STAGE2_V2_EMBARGO_DAYS,
) -> List[Tuple[np.ndarray, np.ndarray]]:
    """Build purged + embargoed leave-one-year-out inner splits strictly inside training data."""
    uniq = sorted(set(yrs))
    splits: List[Tuple[np.ndarray, np.ndarray]] = []
    for uy in uniq:
        va_i = np.where(yrs == uy)[0]
        tr_raw = np.where(yrs != uy)[0]
        if len(va_i) == 0 or len(tr_raw) == 0:
            continue
        vs, ve = int(t0[va_i].min()), int(t1[va_i].max())
        # Purge any training label window [t0, t1] overlapping [vs, ve], plus embargo after ve
        before_ok = t1[tr_raw] < vs
        after_ok = t0[tr_raw] > (ve + embargo_days)
        tr_i = tr_raw[before_ok | after_ok]
        if len(tr_i) >= 40:
            splits.append((tr_i, va_i))
    return splits


class Stage2V2DualHeadBase:
    """Single directional head (Long or Short) with strict anti-overfitting controls:
      - Fixed 36 features (NO outcome-based feature selection!)
      - Strictly per-inner-fold median imputation & standardization
      - L2 LogisticRegression(C=0.05) + shallow LightGBM(max_depth=2, num_leaves=4,
        min_child_samples=120, reg_alpha=2.0, reg_lambda=15.0) with inner early stopping
      - Disjoint inner folds for early-stopping vs Platt calibration + inverse-logloss weights
    """

    def __init__(
        self,
        seed: int = 42,
        embargo_days: int = STAGE2_V2_EMBARGO_DAYS,
        allow_numpy_fallback: bool = False,
        min_child_samples: int = 120,
    ):
        self.seed = seed
        self.embargo_days = embargo_days
        self.allow_numpy_fallback = allow_numpy_fallback
        self.min_child_samples = min_child_samples
        self.scaler_: Optional[_MedianStdScaler] = None
        self.best_lgbm_iter_: int = 60
        self.models_: List[Tuple[str, Any, float]] = []
        self.cal_: Optional[_NumpyL2LogReg] = None
        self.inner_member_ll_: Dict[str, float] = {}

    def _make_logreg(self) -> Tuple[str, Any]:
        try:
            from sklearn.linear_model import LogisticRegression
            return ("l2_logreg", LogisticRegression(C=0.05, max_iter=1000, random_state=self.seed))
        except Exception:
            if not self.allow_numpy_fallback:
                raise RuntimeError("HARD STOP: scikit-learn unavailable (allow_numpy_fallback=False).")
            return ("numpy_l2", _NumpyL2LogReg(l2=20.0, steps=250))

    def _make_lgbm(self, n_estimators: int, n_train: int) -> Optional[Tuple[str, Any]]:
        try:
            import lightgbm as lgb  # type: ignore
            mcs = min(self.min_child_samples, max(20, int(0.15 * n_train)))
            return (
                "lgbm_d2",
                lgb.LGBMClassifier(
                    n_estimators=int(n_estimators),
                    max_depth=2,
                    num_leaves=4,
                    learning_rate=0.03,
                    min_child_samples=mcs,
                    subsample=0.75,
                    subsample_freq=1,
                    colsample_bytree=0.75,
                    reg_alpha=2.0,
                    reg_lambda=15.0,
                    random_state=self.seed,
                    n_jobs=-1,
                    verbose=-1,
                ),
            )
        except Exception:
            if not self.allow_numpy_fallback:
                raise RuntimeError("HARD STOP: lightgbm unavailable (allow_numpy_fallback=False).")
            return None

    def fit(
        self,
        X_tr: np.ndarray,
        y_tr: np.ndarray,
        w_tr: np.ndarray,
        yrs_tr: np.ndarray,
        t0_tr: np.ndarray,
        t1_tr: np.ndarray,
    ) -> Tuple["Stage2V2DualHeadBase", np.ndarray]:
        n_tr = len(X_tr)
        inner_splits = _purged_inner_year_splits(yrs_tr, t0_tr, t1_tr, self.embargo_days)
        valid_splits = [(ti, vi) for ti, vi in inner_splits if len(np.unique(y_tr[ti])) >= 2 and len(np.unique(y_tr[vi])) >= 2]
        mid = max(1, len(valid_splits) // 2)
        es_splits = valid_splits[:mid]
        cal_splits = valid_splits[mid:] if len(valid_splits) >= 2 else valid_splits

        # 1. Inner early stopping for shallow LightGBM strictly on es_splits
        best_iters: List[int] = []
        for ti, vi in es_splits:
            sc_in = _MedianStdScaler()
            Xti = sc_in.fit_transform(X_tr[ti])
            Xvi = sc_in.transform(X_tr[vi])
            lgb_pair = self._make_lgbm(n_estimators=150, n_train=len(ti))
            if lgb_pair is not None:
                import lightgbm as lgb  # type: ignore
                _, clf = lgb_pair
                clf.fit(
                    Xti,
                    y_tr[ti],
                    sample_weight=w_tr[ti],
                    eval_set=[(Xvi, y_tr[vi])],
                    eval_sample_weight=[w_tr[vi]],
                    callbacks=[lgb.early_stopping(stopping_rounds=15, verbose=False)],
                )
                bi = int(getattr(clf, "best_iteration_", 0) or 60)
                best_iters.append(bi)
        self.best_lgbm_iter_ = int(np.clip(int(np.median(best_iters)) if best_iters else 60, 10, 150))

        # 2. Disjoint inner OOF evaluation & Platt calibration strictly on cal_splits
        oof_p = np.full(n_tr, np.nan, dtype=float)
        model_lls: Dict[str, List[float]] = {}
        for ti, vi in cal_splits:
            sc_in = _MedianStdScaler()
            Xti = sc_in.fit_transform(X_tr[ti])
            Xvi = sc_in.transform(X_tr[vi])
            fold_preds = []
            nm_lr, clf_lr = self._make_logreg()
            clf_lr.fit(Xti, y_tr[ti], sample_weight=w_tr[ti])
            p_lr = np.clip(clf_lr.predict_proba(Xvi)[:, 1], 1e-6, 1.0 - 1e-6)
            ll_lr = float(-np.average(y_tr[vi] * np.log(p_lr) + (1 - y_tr[vi]) * np.log(1 - p_lr), weights=w_tr[vi]))
            model_lls.setdefault(nm_lr, []).append(ll_lr)
            fold_preds.append(p_lr)

            lgb_pair = self._make_lgbm(n_estimators=self.best_lgbm_iter_, n_train=len(ti))
            if lgb_pair is not None:
                nm_g, clf_g = lgb_pair
                clf_g.fit(Xti, y_tr[ti], sample_weight=w_tr[ti])
                p_g = np.clip(clf_g.predict_proba(Xvi)[:, 1], 1e-6, 1.0 - 1e-6)
                ll_g = float(-np.average(y_tr[vi] * np.log(p_g) + (1 - y_tr[vi]) * np.log(1 - p_g), weights=w_tr[vi]))
                model_lls.setdefault(nm_g, []).append(ll_g)
                fold_preds.append(p_g)

            oof_p[vi] = np.mean(fold_preds, axis=0)

        self.inner_member_ll_ = {nm: float(np.mean(vs)) for nm, vs in model_lls.items()}

        # 3. Fit final models on full training split
        self.scaler_ = _MedianStdScaler()
        Xs = self.scaler_.fit_transform(X_tr)
        self.models_ = []

        nm_lr, clf_lr = self._make_logreg()
        clf_lr.fit(Xs, y_tr, sample_weight=w_tr)
        wt_lr = 1.0 / max(self.inner_member_ll_.get(nm_lr, 0.7), 1e-3)
        self.models_.append((nm_lr, clf_lr, wt_lr))

        lgb_pair = self._make_lgbm(n_estimators=self.best_lgbm_iter_, n_train=n_tr)
        if lgb_pair is not None:
            nm_g, clf_g = lgb_pair
            clf_g.fit(Xs, y_tr, sample_weight=w_tr)
            wt_g = 1.0 / max(self.inner_member_ll_.get(nm_g, 0.7), 1e-3)
            self.models_.append((nm_g, clf_g, wt_g))

        tot_w = sum(wt for _, _, wt in self.models_)
        self.models_ = [(nm, m, wt / tot_w) for nm, m, wt in self.models_]

        # 4. Platt calibration strictly on disjoint cal_splits OOF logits
        ok_oof = np.isfinite(oof_p)
        if ok_oof.sum() >= 30 and len(np.unique(y_tr[ok_oof])) >= 2:
            pc = np.clip(oof_p[ok_oof], 1e-5, 1.0 - 1e-5)
            logits = np.log(pc / (1.0 - pc))
            self.cal_ = _NumpyL2LogReg(l2=1.0, steps=250).fit(logits[:, None], y_tr[ok_oof], w_tr[ok_oof])
            oof_p[ok_oof] = self.cal_.predict_proba(logits[:, None])[:, 1]
        return self, oof_p

    def predict_member_probas(self, X_raw: np.ndarray) -> Dict[str, np.ndarray]:
        assert self.scaler_ is not None
        Xs = self.scaler_.transform(X_raw)
        return {nm: m.predict_proba(Xs)[:, 1] for nm, m, _ in self.models_}

    def predict_proba(self, X_raw: np.ndarray) -> np.ndarray:
        assert self.scaler_ is not None
        Xs = self.scaler_.transform(X_raw)
        p = np.zeros(len(Xs), dtype=float)
        for _, m, wt in self.models_:
            p += wt * m.predict_proba(Xs)[:, 1]
        if self.cal_ is None:
            return p
        pc = np.clip(p, 1e-5, 1.0 - 1e-5)
        logits = np.log(pc / (1.0 - pc))
        return self.cal_.predict_proba(logits[:, None])[:, 1]


class NestedStage2V2SwingModel:
    """Nested dual-head (Long + Short vs CASH) Bulkowski daily-swing learner."""

    def __init__(
        self,
        seed: int = 42,
        embargo_days: int = STAGE2_V2_EMBARGO_DAYS,
        allow_numpy_fallback: bool = False,
        min_child_samples: int = 120,
    ):
        self.seed = seed
        self.embargo_days = embargo_days
        self.allow_numpy_fallback = allow_numpy_fallback
        self.min_child_samples = min_child_samples
        self.feature_cols_: List[str] = list(STAGE2_V2_FEATURE_COLS)
        self.hmm_cols_: List[str] = list(STAGE2_V2_HMM_COLS)
        self.hmm_: Optional[CausalStickyHMM] = None
        self.head_long_: Optional[Stage2V2DualHeadBase] = None
        self.head_short_: Optional[Stage2V2DualHeadBase] = None
        self.best_thr_: float = 0.55

    def _hmm_features(
        self,
        daily_df: pd.DataFrame,
        day_indices: np.ndarray,
        fit_years: Optional[Set[str]] = None,
    ) -> np.ndarray:
        X_all_h = daily_df[self.hmm_cols_].values.astype(float)
        if fit_years is not None:
            m_tr = np.isin(daily_df["year"].values, list(fit_years))
            self.hmm_ = CausalStickyHMM(n_states=3, sticky_kappa=10.0, n_iter=25, seed=self.seed).fit(X_all_h[m_tr])
        assert self.hmm_ is not None
        p_all, ent_all = self.hmm_.filter_causal(X_all_h)
        h_mat = np.column_stack([p_all, ent_all])
        return h_mat[day_indices.astype(int)]

    def fit_nested(
        self,
        daily_df: pd.DataFrame,
        ev_tr: pd.DataFrame,
        thr_grid: Tuple[float, ...] = STAGE2_V2_THR_GRID,
    ) -> "NestedStage2V2SwingModel":
        d_idx = ev_tr["day_idx"].values.astype(int)
        yrs_tr = ev_tr["year"].values
        hmm_tr = self._hmm_features(daily_df, d_idx, fit_years=set(yrs_tr))
        X_tr = np.hstack([daily_df.iloc[d_idx][self.feature_cols_].values.astype(float), hmm_tr])

        w_l, _ = compute_daily_uniqueness_weights(
            ev_tr["day_idx"].values, ev_tr["long_exit_idx"].values, ev_tr["long_net_ret"].values
        )
        w_s, _ = compute_daily_uniqueness_weights(
            ev_tr["day_idx"].values, ev_tr["short_exit_idx"].values, ev_tr["short_net_ret"].values
        )

        self.head_long_, oof_l = Stage2V2DualHeadBase(
            seed=self.seed,
            embargo_days=self.embargo_days,
            allow_numpy_fallback=self.allow_numpy_fallback,
            min_child_samples=self.min_child_samples,
        ).fit(X_tr, ev_tr["y_long"].values.astype(int), w_l, yrs_tr, ev_tr["day_idx"].values, ev_tr["long_exit_idx"].values)

        self.head_short_, oof_s = Stage2V2DualHeadBase(
            seed=self.seed + 101,
            embargo_days=self.embargo_days,
            allow_numpy_fallback=self.allow_numpy_fallback,
            min_child_samples=self.min_child_samples,
        ).fit(X_tr, ev_tr["y_short"].values.astype(int), w_s, yrs_tr, ev_tr["day_idx"].values, ev_tr["short_exit_idx"].values)

        # Inner threshold selection strictly on disjoint cal_splits OOF predictions
        rl = ev_tr["long_net_ret"].values
        rs = ev_tr["short_net_ret"].values
        best_thr, best_score = thr_grid[0], -1e9
        for thr in thr_grid:
            ok = np.isfinite(oof_l) & np.isfinite(oof_s)
            p_best = np.maximum(oof_l, oof_s)
            margin = np.abs(oof_l - oof_s)
            take = ok & (p_best >= thr) & (margin >= STAGE2_V2_DIR_MARGIN)
            if int(take.sum()) < 15:
                continue
            go_long = oof_l >= oof_s
            rets = np.where(go_long[take], rl[take], rs[take])
            sd = float(np.std(rets))
            sr = float(np.mean(rets)) / max(sd, 1e-6) * math.sqrt(len(rets))
            if sr > best_score:
                best_score = sr
                best_thr = float(thr)
        self.best_thr_ = best_thr
        return self

    def predict_actions(self, daily_df: pd.DataFrame, day_indices: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        assert self.head_long_ is not None and self.head_short_ is not None
        d_idx = np.asarray(day_indices, dtype=int)
        hmm_x = self._hmm_features(daily_df, d_idx, fit_years=None)
        X = np.hstack([daily_df.iloc[d_idx][self.feature_cols_].values.astype(float), hmm_x])
        return self.head_long_.predict_proba(X), self.head_short_.predict_proba(X)

    def predict_member_probas(
        self, daily_df: pd.DataFrame, day_indices: np.ndarray
    ) -> Tuple[Dict[str, np.ndarray], Dict[str, np.ndarray]]:
        assert self.head_long_ is not None and self.head_short_ is not None
        d_idx = np.asarray(day_indices, dtype=int)
        hmm_x = self._hmm_features(daily_df, d_idx, fit_years=None)
        X = np.hstack([daily_df.iloc[d_idx][self.feature_cols_].values.astype(float), hmm_x])
        return self.head_long_.predict_member_probas(X), self.head_short_.predict_member_probas(X)


class Stage2V2SwingPolicy(ReplayPolicy):
    """Daily-swing ReplayPolicy plugging precomputed OOS probabilities into MinuteReplayEngine.

    Execution mirrors calibrated PlaybookBPolicy:
      - MOC entry at official close (`c_official[t]`, $0 slippage, $0.0045/sh comm).
      - Hard intraday stop `stop_adj = ac[t] - side * k_sl * atr14_adj[t]` enforced every 1m bar
        (plus overnight gap-through at 09:30 MOO and half-day bars) by MinuteReplayEngine.
      - MOC take-profit (`side * (ac[d] - entry_ac) >= k_tp * entry_atr_adj`) or vertical time
        stop (`d - entry_day_idx >= horizon_days`).
      - Real SSGA dividends and 0.30%/yr calendar-night short borrow handled automatically.
    """

    def __init__(
        self,
        signals_by_day: Dict[int, Tuple[float, float, float]],
        horizon_days: int = STAGE2_V2_HORIZON_DAYS,
        k_sl: float = STAGE2_V2_K_SL,
        k_tp: float = STAGE2_V2_K_TP,
        dir_margin: float = STAGE2_V2_DIR_MARGIN,
        name: str = "Stage2_V2_BulkowskiSwing",
    ):
        self.name = name
        self.signals_by_day = signals_by_day
        self.horizon_days = horizon_days
        self.k_sl = k_sl
        self.k_tp = k_tp
        self.dir_margin = dir_margin
        self.needs_intraday_bars = False
        self.allow_reentry_same_day = False
        self.excess_benchmark = "daily"
        self.deduct_entry_comm_at_close = True

    def decide_moc(
        self,
        day_idx: int,
        world: MarketWorld,
        snap: Dict[str, Any],
        pos: Optional[Position],
        exited_today: bool,
    ) -> OrderIntent:
        if pos is not None:
            entry_ac = float(pos.meta.get("entry_ac", world.ac[pos.entry_day_idx]))
            entry_atr_adj = float(pos.meta.get("entry_atr_adj", world.atr14_adj[pos.entry_day_idx]))
            if pos.side * (world.ac[day_idx] - entry_ac) >= self.k_tp * entry_atr_adj:
                return OrderIntent(action="EXIT", order_type="MOC", reason_code="target_moc")
            if (day_idx - pos.entry_day_idx) >= self.horizon_days:
                return OrderIntent(action="EXIT", order_type="MOC", reason_code="time_moc")
            return OrderIntent(action="HOLD", reason_code="HOLD_SWING")

        if exited_today:
            return OrderIntent(action="NOTHING", reason_code="NO_REENTRY_EXIT_DAY")

        sig = self.signals_by_day.get(day_idx)
        if sig is None:
            return OrderIntent(action="NOTHING", reason_code="NO_SIGNAL")

        p_l, p_s, thr = sig
        p_best = max(p_l, p_s)
        margin = abs(p_l - p_s)
        if not (np.isfinite(p_l) and np.isfinite(p_s) and p_best >= thr and margin >= self.dir_margin):
            return OrderIntent(action="NOTHING", reason_code="CASH_BELOW_THR")

        atr_adj = float(world.atr14_adj[day_idx])
        if not (np.isfinite(atr_adj) and atr_adj > 0.0):
            return OrderIntent(action="NOTHING", reason_code="NAN_ATR")

        side = 1 if p_l >= p_s else -1
        stop_adj = float(world.ac[day_idx] - side * self.k_sl * atr_adj)
        stop_px_init = stop_adj / float(world.fac[day_idx])
        return OrderIntent(
            action="ENTER",
            side=side,
            order_type="MOC",
            stop_adj=stop_adj,
            stop_px_initial=stop_px_init,
            reason_code=f"S2V2_{'LONG' if side > 0 else 'SHORT'}|p={p_best:.3f}|thr={thr:.2f}",
            meta=dict(
                model_prob=round(float(p_best), 4),
                p_long=round(float(p_l), 4),
                p_short=round(float(p_s), 4),
                thr=round(float(thr), 3),
                entry_ac=float(world.ac[day_idx]),
                entry_atr_adj=atr_adj,
                bk_patterns=str(snap.get("L4_setup", "")),
            ),
        )
