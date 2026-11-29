"""Importable Stage 3 model, HMM, explanation, snapshot-provider, and ReplayPolicy classes (C1, C2, C2f).

Matches:
  - PREREG_STAGE3_DRAFT_v1.md + owner approval (23 Nov 2026)
  - PREREG_STAGE3_C2F_fulltest_v1.md (C2f = C2 + 12 L3f order-flow inputs)
  - AUDIT_2026-11-23_stage3-full-engine-draft_v1.md (fixes M1, M4, M6, M8/Part B)
  - PROMPT_ANTIGRAVITY_2026-11-23_stage3-engine-fixes-and-logging_v2.md (Part B explanation logging)
  - PROMPT_ANTIGRAVITY_2026-11-23_C2f-addendum_v3.md

Standing reproducibility rules:
  - ALL pickled model / wrapper / HMM classes live in this importable module (NEVER in __main__),
    so plain `pickle.load()` works directly in any fresh Python process.
  - Imports ONLY audited Stage 1/2 modules (NEVER run_stage2_v2_swing.py).
  - Every candidate decision minute is recorded in policy.decision_records for full journaling.
  - Snapshot provider preserves exact real matrix column names (M6 — never relabels).
"""
from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

import numpy as np
import pandas as pd

from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES, parquet_safe
from antigravity_replay.a100_run_wave1 import HMM_BASE_COLS
from antigravity_replay.a100_topdown_trainer import CausalStickyHMM, compute_uniqueness_weights
from antigravity_replay.engine import OrderIntent, Position, ReplayPolicy
from antigravity_replay.input_interface import MinuteInputProvider
from antigravity_replay.market_data import MarketWorld

# Exact 41 fixed columns from PREREG_STAGE3_DRAFT_v1.md Section 3 & G
STAGE3_FIXED_COLS: Tuple[str, ...] = tuple(
    ["t", "B_minutes_to_close"]
    + [f"L1_ruleA_{tf}" for tf in ("1m", "15m", "1h", "4h", "daily")]
    + [f"L1_state_{tf}" for tf in ("15m", "1h", "daily")]
    + [f"L1_dH_bp_{tf}" for tf in ("15m", "1h", "daily")]
    + [f"L1_dL_bp_{tf}" for tf in ("15m", "1h", "daily")]
    + ["L1_rv60_bp", "L1_atr_bp_daily", "L4_vix_prev", "L4_vix_pct252_prev"]
    + [f"L2_{x}_d_bp" for x in ("PDH", "PDL", "PDC", "ORH", "ORL", "POC", "VAH", "VAL")]
    + ["L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp", "L2_swdaily_up1_d_bp", "L2_swdaily_dn1_d_bp"]
    + ["L3a_rvol_15m", "L3a_rvol_1h", "L3a_rvol_daily", "L3a_xform_ratio_15m", "B_gap_bp"]
    + ["L4_B_cumrsi2_prev", "L4_B_above200_prev", "L4_dow", "L4_tdom"]
)
assert len(STAGE3_FIXED_COLS) == 41

# Exact 12 L3f order-flow columns in STAGE3_INPUT_FAMILIES_v1.csv (C2f_long / C2f_short) order
STAGE3_FLOW_COLS: Tuple[str, ...] = (
    "F_spy_nf_15m",
    "F_spy_nf_60m",
    "F_spy_nf_sess",
    "F_spy_np_15m",
    "F_spy_np_60m",
    "F_spy_np_sess",
    "F_spy_pc_sess",
    "F_spy_act_15m",
    "F_qqq_np_15m",
    "F_qqq_np_sess",
    "F_iwm_np_15m",
    "F_iwm_np_sess",
)
assert len(STAGE3_FLOW_COLS) == 12

STAGE3_HMM_OUTPUT_COLS: Tuple[str, ...] = ("HMM_P0", "HMM_P1", "HMM_P2", "HMM_H")

STAGE3_DAY_LEVELS: Tuple[str, ...] = (
    "PDH", "PDL", "PDC", "ORH", "ORL", "PWH", "PWL", "PMH", "PML",
    "POC", "VAH", "VAL", "wPOC", "wVAH", "wVAL",
)
STAGE3_TOUCH_COLS: Tuple[str, ...] = tuple(
    [f"L2_{x}_touch" for x in STAGE3_DAY_LEVELS]
    + [f"L2_sw{tf}_touch" for tf in ("15m", "1h", "4h", "daily")]
)
STAGE3_FAMILIES: Tuple[str, ...] = (
    "NISON", "SEQ", "BULKH", "BULKC", "GRIMES", "CARVER", "CRABEL",
    "THARP", "AVWAP", "OWN", "DAILY", "L2DAY", "L2SW",
)
# Exact 12 original families in STAGE3_INPUT_FAMILIES_v1.csv + order_flow (Addendum v3 #5)
STAGE3_ALL_EXPLAIN_FAMILIES: Tuple[str, ...] = (
    "candles",
    "contraction",
    "daily",
    "flow",
    "location",
    "momentum",
    "order_flow",
    "participation",
    "time",
    "trend",
    "trigger",
    "volatility_regime",
    "volume_sequences",
)

STAGE3_C2_ROWS: Tuple[int, ...] = (599, 689, 779, 869)
STAGE3_C2_EARLY_ROWS: Tuple[int, ...] = (599, 689)
STAGE3_THR_GRID: Tuple[float, ...] = (0.52, 0.55, 0.58, 0.62)
STAGE3_DIR_MARGIN: float = 0.04
STAGE3_MIN_INNER_TAKES: int = 30  # M1: Stage 2 threshold rule (>= 30 inner OOF takes)
STAGE3_FLOW_SHA256_PREFIX: str = "e0f8db64851daffb"


def roc_auc_exact(y_true: np.ndarray, y_score: np.ndarray) -> float:
    """Tie-aware exact rank-sum ROC AUC (zero external dependency, M4)."""
    y = np.asarray(y_true, dtype=np.int8)
    s = np.asarray(y_score, dtype=np.float64)
    ok = np.isfinite(s)
    y, s = y[ok], s[ok]
    n_pos = int(np.sum(y == 1))
    n_neg = int(np.sum(y == 0))
    if n_pos == 0 or n_neg == 0:
        return float("nan")
    ranks = pd.Series(s).rank(method="average").values
    return (float(np.sum(ranks[y == 1])) - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def _logit(p: np.ndarray) -> np.ndarray:
    pc = np.clip(np.asarray(p, dtype=np.float64), 1e-12, 1.0 - 1e-12)
    return np.log(pc / (1.0 - pc))


def stage3_setup_family(setup: str) -> str:
    """Map an L4s setup name to its exact PREREG_STAGE3_DRAFT_v1.md family flag."""
    for pre, fam in (
        ("NISON", "NISON"), ("SEQ", "SEQ"), ("GRIMES", "GRIMES"), ("CARVER", "CARVER"),
        ("CRABEL", "CRABEL"), ("THARP", "THARP"), ("AVWAP", "AVWAP"), ("OWN_rev", "OWN"),
        ("CONNORS", "DAILY"), ("DAVEY", "DAILY"), ("GIOT", "DAILY"),
    ):
        if setup.startswith(pre):
            return fam
    if setup.startswith(("BULK_flag", "BULK_HTflag", "BULK_Vtop")):
        return "BULKC"
    if setup.startswith("BULK_"):
        return "BULKH"
    raise ValueError(f"Unknown Stage 3 setup family for '{setup}'")


def build_stage3_input_family_spec(
    cand: str,
    families_csv: Optional[str] = None,
) -> Tuple[List[str], Dict[str, str]]:
    """Return exact ordered (input_names, input->family map) matching STAGE3_INPUT_FAMILIES_v1.csv."""
    key_map = {"C1": "C1", "C2": "C2_long", "C2f": "C2f_long"}
    csv_key = key_map[cand]
    if families_csv:
        df = pd.read_csv(families_csv)
        sub = df[df["candidate"] == csv_key].sort_values("position")
        if len(sub) > 0:
            inputs = sub["input"].astype(str).tolist()
            fmap = dict(zip(inputs, sub["family"].astype(str).tolist()))
            return inputs, fmap

    # Exact canonical fallback matching STAGE3_INPUT_FAMILIES_v1.csv byte-for-byte
    base_fmap: Dict[str, str] = {
        "t": "time",
        "B_minutes_to_close": "time",
        "L4_dow": "time",
        "L4_tdom": "time",
        "L1_rv60_bp": "volatility_regime",
        "L1_atr_bp_daily": "volatility_regime",
        "L4_vix_prev": "volatility_regime",
        "L4_vix_pct252_prev": "volatility_regime",
        "B_gap_bp": "daily",
        "L4_B_cumrsi2_prev": "daily",
        "L4_B_above200_prev": "daily",
        "L3a_rvol_15m": "participation",
        "L3a_rvol_1h": "participation",
        "L3a_rvol_daily": "participation",
        "L3a_xform_ratio_15m": "participation",
        "HMM_P0": "volatility_regime",
        "HMM_P1": "volatility_regime",
        "HMM_P2": "volatility_regime",
        "HMM_H": "volatility_regime",
    }
    for c in STAGE3_FIXED_COLS:
        if c in base_fmap:
            continue
        if c.startswith("L1_"):
            base_fmap[c] = "trend"
        elif c.startswith("L2_"):
            base_fmap[c] = "location"
    if cand == "C1":
        inputs = list(STAGE3_FIXED_COLS) + ["dir"] + [f"FAM_{f}" for f in STAGE3_FAMILIES] + list(STAGE3_HMM_OUTPUT_COLS)
        fmap = dict(base_fmap)
        fmap["dir"] = "trigger"
        for f in STAGE3_FAMILIES:
            fmap[f"FAM_{f}"] = "trigger"
        return inputs, fmap
    if cand == "C2":
        inputs = list(STAGE3_FIXED_COLS) + list(STAGE3_HMM_OUTPUT_COLS)
        return inputs, {k: base_fmap[k] for k in inputs}
    if cand == "C2f":
        inputs = list(STAGE3_FIXED_COLS) + list(STAGE3_FLOW_COLS) + list(STAGE3_HMM_OUTPUT_COLS)
        fmap = dict(base_fmap)
        for c in STAGE3_FLOW_COLS:
            fmap[c] = "order_flow"
        return inputs, {k: fmap[k] for k in inputs}
    raise ValueError(f"Unsupported candidate '{cand}'")


class _Stage3NumpyL2LogReg:
    """Fallback weighted L2 logistic regression (ONLY when allow_numpy_fallback=True in laptop synthetic checks)."""

    def __init__(self, l2: float = 10.0, lr: float = 0.2, steps: int = 180):
        self.l2 = l2
        self.lr = lr
        self.steps = steps
        self.w_: Optional[np.ndarray] = None
        self.b_: float = 0.0

    def fit(self, X: np.ndarray, y: np.ndarray, sample_weight: Optional[np.ndarray] = None) -> "_Stage3NumpyL2LogReg":
        n, d = X.shape
        ws = np.ones(n, dtype=float) if sample_weight is None else np.asarray(sample_weight, dtype=float)
        ws = ws / max(float(np.sum(ws)), 1e-12)
        self.w_ = np.zeros(d, dtype=float)
        p0 = float(np.clip(np.sum(ws * y), 1e-4, 1.0 - 1e-4))
        self.b_ = math.log(p0 / (1.0 - p0))
        reg = self.l2 / max(n, 1)
        for _ in range(self.steps):
            z = np.clip(X @ self.w_ + self.b_, -30.0, 30.0)
            p = 1.0 / (1.0 + np.exp(-z))
            err = (p - y) * ws
            self.w_ -= self.lr * (X.T @ err + reg * self.w_)
            self.b_ -= self.lr * float(np.sum(err))
        return self

    def predict_proba(self, X: np.ndarray) -> np.ndarray:
        z = np.clip(X @ self.w_ + self.b_, -30.0, 30.0)
        p = 1.0 / (1.0 + np.exp(-z))
        return np.column_stack([1.0 - p, p])


class Stage3BinaryEnsemble:
    """Exact PREREG_STAGE3_DRAFT_v1.md Section D ensemble + Part B explanation decomposition:
      - Training-only median imputation + standardization (sd <= 1e-12 -> 1.0)
      - L2 LogisticRegression(C=0.1, max_iter=2000)
      - LightGBM(max_depth=2, num_leaves=4, min_child_samples=1000, n_estimators=200,
        learning_rate=0.05, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, reg_lambda=10.0)
      - Prediction = exact 0.5 * (p_lr + p_gb)
    """

    def __init__(self, seed: int = 42, allow_numpy_fallback: bool = False):
        self.seed = int(seed)
        self.allow_numpy_fallback = bool(allow_numpy_fallback)
        self.med_: Optional[np.ndarray] = None
        self.mu_: Optional[np.ndarray] = None
        self.sd_: Optional[np.ndarray] = None
        self.lr_: Any = None
        self.gb_: Any = None
        self.member_names_: List[str] = []

    def _fit_prep(self, Xtr: np.ndarray) -> np.ndarray:
        X = np.asarray(Xtr, dtype=np.float64)
        med = np.nanmedian(X, axis=0)
        med = np.where(np.isfinite(med), med, 0.0)
        self.med_ = med
        a = np.where(np.isnan(X), med[None, :], X)
        a = np.where(np.isfinite(a), a, med[None, :])
        self.mu_ = np.mean(a, axis=0)
        sd = np.std(a, axis=0)
        self.sd_ = np.where(sd > 1e-12, sd, 1.0)
        return (a - self.mu_) / self.sd_

    def _transform_prep(self, Xte: np.ndarray) -> np.ndarray:
        assert self.med_ is not None and self.mu_ is not None and self.sd_ is not None
        X = np.asarray(Xte, dtype=np.float64)
        b = np.where(np.isnan(X), self.med_[None, :], X)
        b = np.where(np.isfinite(b), b, self.med_[None, :])
        return (b - self.mu_) / self.sd_

    def fit(self, Xtr: np.ndarray, ytr: np.ndarray, wtr: np.ndarray) -> "Stage3BinaryEnsemble":
        Ztr = self._fit_prep(Xtr)
        self.member_names_ = []
        try:
            from sklearn.linear_model import LogisticRegression
            self.lr_ = LogisticRegression(C=0.1, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
            self.member_names_.append("l2_logreg")
        except Exception:
            if not self.allow_numpy_fallback:
                raise RuntimeError("HARD STOP: scikit-learn unavailable for Stage 3 full run.")
            self.lr_ = _Stage3NumpyL2LogReg(l2=10.0, steps=180).fit(Ztr, ytr, sample_weight=wtr)
            self.member_names_.append("numpy_l2")

        try:
            import lightgbm as lgb  # type: ignore
            self.gb_ = lgb.LGBMClassifier(
                max_depth=2,
                num_leaves=4,
                min_child_samples=1000,
                n_estimators=200,
                learning_rate=0.05,
                subsample=0.8,
                subsample_freq=1,
                colsample_bytree=0.8,
                reg_lambda=10.0,
                random_state=self.seed,
                verbose=-1,
            ).fit(Ztr, ytr, sample_weight=wtr)
            self.member_names_.append("lgbm_d2")
        except Exception:
            if not self.allow_numpy_fallback:
                raise RuntimeError("HARD STOP: lightgbm unavailable for Stage 3 full run.")
            self.gb_ = None
        return self

    def lr_coef_intercept(self) -> Tuple[np.ndarray, float]:
        if hasattr(self.lr_, "coef_"):
            return np.asarray(self.lr_.coef_, dtype=np.float64).ravel(), float(np.asarray(self.lr_.intercept_).ravel()[0])
        return np.asarray(self.lr_.w_, dtype=np.float64).ravel(), float(self.lr_.b_)

    def lgbm_gain(self, n_features: int) -> np.ndarray:
        if self.gb_ is None:
            return np.zeros(n_features, dtype=np.float64)
        return np.asarray(self.gb_.booster_.feature_importance(importance_type="gain"), dtype=np.float64)

    def weights_df(self, input_names: Sequence[str], family_map: Dict[str, str], head: Optional[str] = None) -> pd.DataFrame:
        coef, _ = self.lr_coef_intercept()
        gain = self.lgbm_gain(len(input_names))
        assert len(coef) == len(input_names) == len(gain), (len(coef), len(input_names), len(gain))
        data: Dict[str, Any] = dict(
            input=list(input_names),
            family=[family_map[c] for c in input_names],
            lr_coef=coef.astype(np.float64),
            lgbm_gain=gain.astype(np.float64),
        )
        if head is not None:
            data = {"head": [head] * len(input_names), **data}
        return pd.DataFrame(data)

    def predict_members(self, Xte: np.ndarray) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
        Zte = self._transform_prep(Xte)
        p_lr = np.asarray(self.lr_.predict_proba(Zte)[:, 1], dtype=np.float64)
        if self.gb_ is None:
            p_gb = np.full(len(Zte), 0.5, dtype=np.float64)
            return p_lr, p_gb, p_lr
        p_gb = np.asarray(self.gb_.predict_proba(Zte)[:, 1], dtype=np.float64)
        return p_lr, p_gb, 0.5 * (p_lr + p_gb)

    def predict_proba_1(self, Xte: np.ndarray) -> np.ndarray:
        _, _, p_ens = self.predict_members(Xte)
        return p_ens

    def explain_batch(self, Xte: np.ndarray, verify_tol: float = 1e-4) -> Dict[str, np.ndarray]:
        """Compute exact per-input log-odds contributions for lr & gb and assert Part B.4 on EVERY row."""
        Zte = self._transform_prep(Xte)
        n, d = Zte.shape
        coef, base_lr_s = self.lr_coef_intercept()
        lr_contribs = Zte * coef[None, :]
        base_lr = np.full(n, base_lr_s, dtype=np.float64)
        p_lr = np.asarray(self.lr_.predict_proba(Zte)[:, 1], dtype=np.float64)

        lr_err = float(np.max(np.abs((lr_contribs.sum(axis=1) + base_lr) - _logit(p_lr)))) if n > 0 else 0.0
        assert lr_err <= verify_tol, f"Part B.4 LR contribution sum mismatch: max_err={lr_err:.3e} > {verify_tol}"

        if self.gb_ is None:
            gb_contribs = np.zeros((n, d), dtype=np.float64)
            base_gb = np.zeros(n, dtype=np.float64)
            p_gb = np.full(n, 0.5, dtype=np.float64)
            p_ens = p_lr
            gb_err = 0.0
        else:
            p_gb = np.asarray(self.gb_.predict_proba(Zte)[:, 1], dtype=np.float64)
            raw_gb = np.asarray(self.gb_.booster_.predict(Zte, raw_score=True), dtype=np.float64)
            contrib_full = np.asarray(self.gb_.booster_.predict(Zte, pred_contrib=True), dtype=np.float64)
            gb_contribs = contrib_full[:, :-1]
            base_gb = contrib_full[:, -1]
            gb_err_raw = float(np.max(np.abs((gb_contribs.sum(axis=1) + base_gb) - raw_gb))) if n > 0 else 0.0
            gb_err_log = float(np.max(np.abs((gb_contribs.sum(axis=1) + base_gb) - _logit(p_gb)))) if n > 0 else 0.0
            gb_err = max(gb_err_raw, gb_err_log)
            assert gb_err <= verify_tol, f"Part B.4 GB contribution sum mismatch: raw={gb_err_raw:.3e}, logit={gb_err_log:.3e} > {verify_tol}"
            p_ens = 0.5 * (p_lr + p_gb)

        return dict(
            p_lr=p_lr,
            p_gb=p_gb,
            p_ens=p_ens,
            lr_contribs=lr_contribs,
            base_lr=base_lr,
            gb_contribs=gb_contribs,
            base_gb=base_gb,
            lr_max_err=np.array([lr_err], dtype=np.float64),
            gb_max_err=np.array([gb_err], dtype=np.float64),
        )


def _fit_and_filter_hmm(
    day569: pd.DataFrame,
    dates_ev: np.ndarray,
    fit_years: Sequence[str],
    seed: int,
) -> Tuple[CausalStickyHMM, np.ndarray, np.ndarray]:
    """Exact HMM fit & causal forward-filter matching stage3_fastgate_v1.py & stage3_L3F_fastgate_v1.py."""
    yrs = np.array([str(d)[:4] for d in day569.index])
    X = day569[list(HMM_BASE_COLS)].values.astype(float)
    ok = np.isin(yrs, list(fit_years)) & np.isfinite(X).all(1)
    hmm = CausalStickyHMM(n_states=3, sticky_kappa=10.0, n_iter=25, seed=seed).fit(X[ok])
    med = np.nanmedian(X[ok], axis=0)
    med = np.where(np.isfinite(med), med, 0.0)
    Xf = np.where(np.isfinite(X), X, med[None, :])
    p, ent = hmm.filter_causal(Xf)
    tab = pd.DataFrame(np.column_stack([p, ent]), index=day569.index)
    return hmm, med, tab.reindex(dates_ev).values


def _filter_hmm_with_fitted(
    hmm: CausalStickyHMM,
    hmm_med: np.ndarray,
    day569: pd.DataFrame,
    dates_ev: np.ndarray,
) -> np.ndarray:
    X = day569[list(HMM_BASE_COLS)].values.astype(float)
    Xf = np.where(np.isfinite(X), X, hmm_med[None, :])
    p, ent = hmm.filter_causal(Xf)
    tab = pd.DataFrame(np.column_stack([p, ent]), index=day569.index)
    return tab.reindex(dates_ev).values


def _inner_purged_year_folds(
    yrs: np.ndarray,
    day_idx: np.ndarray,
    embargo_sessions: int = 1,
) -> List[Tuple[np.ndarray, np.ndarray]]:
    uniq = sorted(set(yrs))
    out: List[Tuple[np.ndarray, np.ndarray]] = []
    for uy in uniq:
        va = np.where(yrs == uy)[0]
        tr_raw = np.where(yrs != uy)[0]
        if len(va) == 0 or len(tr_raw) == 0:
            continue
        ys, ye = int(day_idx[va].min()), int(day_idx[va].max())
        ok = (day_idx[tr_raw] > ye + embargo_sessions) | (day_idx[tr_raw] < ys)
        tr = tr_raw[ok]
        if len(tr) >= 50:
            out.append((tr, va))
    return out


class NestedStage3C1Model:
    """Importable Stage 3 C1 model (single take/skip head + per-split CausalStickyHMM + Stage-2 M1 threshold rule)."""

    def __init__(self, seed: int = 42, allow_numpy_fallback: bool = False):
        self.seed = int(seed)
        self.allow_numpy_fallback = bool(allow_numpy_fallback)
        self.candidate_: str = "C1"
        self.hmm_: Optional[CausalStickyHMM] = None
        self.hmm_med_: Optional[np.ndarray] = None
        self.head_: Optional[Stage3BinaryEnsemble] = None
        self.best_thr_: float = float(STAGE3_THR_GRID[0])
        self.feature_cols_: List[str] = (
            list(STAGE3_FIXED_COLS) + ["dir"] + [f"FAM_{f}" for f in STAGE3_FAMILIES] + list(STAGE3_HMM_OUTPUT_COLS)
        )
        self.hmm_cols_: List[str] = list(HMM_BASE_COLS)

    def fit_nested(
        self,
        X_tr: np.ndarray,
        y_tr: np.ndarray,
        net_ret_tr: np.ndarray,
        dates_tr: np.ndarray,
        day_idx_tr: np.ndarray,
        g0_tr: np.ndarray,
        g1_tr: np.ndarray,
        day569: pd.DataFrame,
        thr_grid: Tuple[float, ...] = STAGE3_THR_GRID,
        skip_inner_thr: bool = False,
    ) -> "NestedStage3C1Model":
        yrs_tr = np.array([str(d)[:4] for d in dates_tr])
        fit_years = sorted(set(yrs_tr))
        self.hmm_, self.hmm_med_, H_tr = _fit_and_filter_hmm(day569, dates_tr, fit_years, self.seed)
        Xa = np.column_stack([X_tr, H_tr])
        w_full, _ = compute_uniqueness_weights(g0_tr, g1_tr, np.ones(len(y_tr), dtype=float))
        self.head_ = Stage3BinaryEnsemble(seed=self.seed, allow_numpy_fallback=self.allow_numpy_fallback).fit(Xa, y_tr, w_full)

        if skip_inner_thr:
            self.best_thr_ = float(thr_grid[0])
            return self

        # M1: Exact Stage 2 threshold rule — maximize MEAN NET RETURN of inner OOF takes, >= 30 takes
        inner_folds = _inner_purged_year_folds(yrs_tr, day_idx_tr, embargo_sessions=1)
        oof_p = np.full(len(y_tr), np.nan, dtype=float)
        for fi, (ti, vi) in enumerate(inner_folds):
            if len(np.unique(y_tr[ti])) < 2:
                continue
            _, _, H_in = _fit_and_filter_hmm(day569, dates_tr, sorted(set(yrs_tr[ti])), self.seed + 1000 + fi)
            Xa_in = np.column_stack([X_tr, H_in])
            w_in, _ = compute_uniqueness_weights(g0_tr[ti], g1_tr[ti], np.ones(len(ti), dtype=float))
            m_in = Stage3BinaryEnsemble(seed=self.seed + 1000 + fi, allow_numpy_fallback=self.allow_numpy_fallback).fit(
                Xa_in[ti], y_tr[ti], w_in
            )
            oof_p[vi] = m_in.predict_proba_1(Xa_in[vi])

        best_thr = float(thr_grid[0])
        ok = np.isfinite(oof_p)
        if int(ok.sum()) >= 50:
            best_sc = -np.inf
            for thr in thr_grid:
                take = ok & (oof_p >= thr)
                if int(take.sum()) >= STAGE3_MIN_INNER_TAKES:
                    sc = float(np.mean(net_ret_tr[take]))
                    if sc > best_sc:
                        best_sc = sc
                        best_thr = float(thr)
        self.best_thr_ = best_thr
        return self

    def predict_proba(self, X_te: np.ndarray, dates_te: np.ndarray, day569: pd.DataFrame) -> np.ndarray:
        assert self.hmm_ is not None and self.hmm_med_ is not None and self.head_ is not None
        H_te = _filter_hmm_with_fitted(self.hmm_, self.hmm_med_, day569, dates_te)
        return self.head_.predict_proba_1(np.column_stack([X_te, H_te]))

    def explain(self, X_te: np.ndarray, dates_te: np.ndarray, day569: pd.DataFrame) -> Dict[str, np.ndarray]:
        assert self.hmm_ is not None and self.hmm_med_ is not None and self.head_ is not None
        H_te = _filter_hmm_with_fitted(self.hmm_, self.hmm_med_, day569, dates_te)
        return self.head_.explain_batch(np.column_stack([X_te, H_te]))


class NestedStage3C2Model:
    """Importable Stage 3 C2 / C2f dual-head model (long + short heads + per-split HMM + Stage-2 M1 threshold rule)."""

    def __init__(self, seed: int = 42, allow_numpy_fallback: bool = False, candidate: str = "C2"):
        self.seed = int(seed)
        self.allow_numpy_fallback = bool(allow_numpy_fallback)
        self.candidate_: str = str(candidate)
        self.hmm_: Optional[CausalStickyHMM] = None
        self.hmm_med_: Optional[np.ndarray] = None
        self.head_long_: Optional[Stage3BinaryEnsemble] = None
        self.head_short_: Optional[Stage3BinaryEnsemble] = None
        self.best_thr_: float = float(STAGE3_THR_GRID[0])
        if self.candidate_ == "C2f":
            self.feature_cols_: List[str] = list(STAGE3_FIXED_COLS) + list(STAGE3_FLOW_COLS) + list(STAGE3_HMM_OUTPUT_COLS)
        else:
            self.feature_cols_ = list(STAGE3_FIXED_COLS) + list(STAGE3_HMM_OUTPUT_COLS)
        self.hmm_cols_: List[str] = list(HMM_BASE_COLS)

    def fit_nested(
        self,
        X_tr: np.ndarray,
        y_long_tr: np.ndarray,
        y_short_tr: np.ndarray,
        ret_long_tr: np.ndarray,
        ret_short_tr: np.ndarray,
        dates_tr: np.ndarray,
        day_idx_tr: np.ndarray,
        g0_tr: np.ndarray,
        g1_tr: np.ndarray,
        day569: pd.DataFrame,
        thr_grid: Tuple[float, ...] = STAGE3_THR_GRID,
        dir_margin: float = STAGE3_DIR_MARGIN,
        skip_inner_thr: bool = False,
    ) -> "NestedStage3C2Model":
        yrs_tr = np.array([str(d)[:4] for d in dates_tr])
        fit_years = sorted(set(yrs_tr))
        self.hmm_, self.hmm_med_, H_tr = _fit_and_filter_hmm(day569, dates_tr, fit_years, self.seed)
        Xa = np.column_stack([X_tr, H_tr])
        w_full, _ = compute_uniqueness_weights(g0_tr, g1_tr, np.ones(len(y_long_tr), dtype=float))
        self.head_long_ = Stage3BinaryEnsemble(seed=self.seed, allow_numpy_fallback=self.allow_numpy_fallback).fit(Xa, y_long_tr, w_full)
        self.head_short_ = Stage3BinaryEnsemble(seed=self.seed, allow_numpy_fallback=self.allow_numpy_fallback).fit(Xa, y_short_tr, w_full)

        if skip_inner_thr:
            self.best_thr_ = float(thr_grid[0])
            return self

        # M1: Exact Stage 2 threshold rule — maximize MEAN NET RETURN of inner OOF takes, >= 30 takes
        inner_folds = _inner_purged_year_folds(yrs_tr, day_idx_tr, embargo_sessions=1)
        oof_l = np.full(len(y_long_tr), np.nan, dtype=float)
        oof_s = np.full(len(y_short_tr), np.nan, dtype=float)
        for fi, (ti, vi) in enumerate(inner_folds):
            if len(np.unique(y_long_tr[ti])) < 2 or len(np.unique(y_short_tr[ti])) < 2:
                continue
            _, _, H_in = _fit_and_filter_hmm(day569, dates_tr, sorted(set(yrs_tr[ti])), self.seed + 1000 + fi)
            Xa_in = np.column_stack([X_tr, H_in])
            w_in, _ = compute_uniqueness_weights(g0_tr[ti], g1_tr[ti], np.ones(len(ti), dtype=float))
            ml = Stage3BinaryEnsemble(seed=self.seed + 1000 + fi, allow_numpy_fallback=self.allow_numpy_fallback).fit(
                Xa_in[ti], y_long_tr[ti], w_in
            )
            ms = Stage3BinaryEnsemble(seed=self.seed + 1000 + fi, allow_numpy_fallback=self.allow_numpy_fallback).fit(
                Xa_in[ti], y_short_tr[ti], w_in
            )
            oof_l[vi] = ml.predict_proba_1(Xa_in[vi])
            oof_s[vi] = ms.predict_proba_1(Xa_in[vi])

        best_thr = float(thr_grid[0])
        ok = np.isfinite(oof_l) & np.isfinite(oof_s)
        if int(ok.sum()) >= 50:
            p_l, p_s = oof_l[ok], oof_s[ok]
            r_l, r_s = ret_long_tr[ok], ret_short_tr[ok]
            p_best = np.maximum(p_l, p_s)
            p_diff = np.abs(p_l - p_s)
            is_long = p_l >= p_s
            best_sc = -np.inf
            for thr in thr_grid:
                act = (p_best >= thr) & (p_diff >= dir_margin)
                if int(act.sum()) >= STAGE3_MIN_INNER_TAKES:
                    rets = np.where(is_long[act], r_l[act], r_s[act])
                    sc = float(np.mean(rets))
                    if sc > best_sc:
                        best_sc = sc
                        best_thr = float(thr)
        self.best_thr_ = best_thr
        return self

    def predict_actions(self, X_te: np.ndarray, dates_te: np.ndarray, day569: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        assert self.hmm_ is not None and self.hmm_med_ is not None and self.head_long_ is not None and self.head_short_ is not None
        H_te = _filter_hmm_with_fitted(self.hmm_, self.hmm_med_, day569, dates_te)
        Xa = np.column_stack([X_te, H_te])
        return self.head_long_.predict_proba_1(Xa), self.head_short_.predict_proba_1(Xa)

    def explain(self, X_te: np.ndarray, dates_te: np.ndarray, day569: pd.DataFrame) -> Tuple[Dict[str, np.ndarray], Dict[str, np.ndarray]]:
        assert self.hmm_ is not None and self.hmm_med_ is not None and self.head_long_ is not None and self.head_short_ is not None
        H_te = _filter_hmm_with_fitted(self.hmm_, self.hmm_med_, day569, dates_te)
        Xa = np.column_stack([X_te, H_te])
        return self.head_long_.explain_batch(Xa), self.head_short_.explain_batch(Xa)


class Stage3C1Policy(ReplayPolicy):
    """Exact Stage 3 C1 ReplayPolicy (PREREG_STAGE3_DRAFT_v1.md + owner approval)."""

    def __init__(
        self,
        name: str,
        candidates_by_dm: Dict[Tuple[str, int], List[Tuple[int, float, float, str]]],
        horizon_min: int = 60,
        k_sl: float = 1.0,
        k_tp: float = 1.0,
    ):
        self.name = name
        self.candidates_by_dm = candidates_by_dm
        self.horizon_min = int(horizon_min)
        self.k_sl = float(k_sl)
        self.k_tp = float(k_tp)
        self.scale_mult = math.sqrt(self.horizon_min / 390.0)
        self.needs_intraday_bars = True
        self.allow_reentry_same_day = True
        self.excess_benchmark = "daily"
        self.deduct_entry_comm_at_close = True
        self.decision_records: Dict[Tuple[str, int, int], Tuple[str, str]] = {}

    def decide_bar(
        self,
        day_idx: int,
        minute: int,
        bar_o: float,
        bar_h: float,
        bar_l: float,
        bar_c: float,
        bar_v: float,
        world: MarketWorld,
        snap: Dict[str, Any],
        pos: Optional[Position],
    ) -> OrderIntent:
        d_str = str(world.dates[day_idx])
        flat_m = 777 if d_str in NYSE_EARLY_CLOSES else 957
        cands = self.candidates_by_dm.get((d_str, minute))

        if pos is not None:
            ent_min = int(pos.entry_ts[-5:-3]) * 60 + int(pos.entry_ts[-2:])
            end_m = min(ent_min + self.horizon_min, flat_m)
            if pos.target_px is not None:
                if (pos.side > 0 and bar_c >= pos.target_px) or (pos.side < 0 and bar_c <= pos.target_px):
                    if cands:
                        for sd, _, _, _ in cands:
                            self.decision_records[(d_str, minute, sd)] = ("EXIT_ACTIVE", "TARGET_EXIT_WHILE_SIGNAL")
                    return OrderIntent(action="EXIT", order_type="MARKET", reason_code="target")
            if minute >= end_m:
                if cands:
                    for sd, _, _, _ in cands:
                        self.decision_records[(d_str, minute, sd)] = ("EXIT_ACTIVE", "TIME_EXIT_WHILE_SIGNAL")
                return OrderIntent(action="EXIT", order_type="MARKET", reason_code="time_or_eod")
            if cands:
                for sd, _, _, _ in cands:
                    self.decision_records[(d_str, minute, sd)] = ("HOLD", "IN_POSITION_HOLD")
            return OrderIntent(action="HOLD", reason_code="HOLD_INTRADAY")

        if not cands:
            return OrderIntent(action="NOTHING", reason_code="NO_C1_EVENT")

        if minute > flat_m - 10 or day_idx == 0 or not np.isfinite(world.atr14_adj[day_idx - 1]):
            for sd, _, _, _ in cands:
                self.decision_records[(d_str, minute, sd)] = ("CASH", "LATE_OR_WARMUP")
            return OrderIntent(action="NOTHING", reason_code="LATE_OR_WARMUP")

        prev_atr_act = float(world.atr14_adj[day_idx - 1] / world.fac[day_idx - 1])
        h_atr = prev_atr_act * self.scale_mult
        if h_atr <= 1e-4:
            for sd, _, _, _ in cands:
                self.decision_records[(d_str, minute, sd)] = ("CASH", "ZERO_ATR")
            return OrderIntent(action="NOTHING", reason_code="ZERO_ATR")

        eligible = [c for c in cands if np.isfinite(c[1]) and c[1] >= c[2]]
        if not eligible:
            for sd, _, _, _ in cands:
                self.decision_records[(d_str, minute, sd)] = ("CASH", "BELOW_THR")
            return OrderIntent(action="NOTHING", reason_code="C1_CASH|BELOW_THR")

        # S3: deterministic tie rule when both +1 and -1 clear thr on the same minute (higher probability wins)
        eligible.sort(key=lambda c: (c[1], c[0]), reverse=True)
        side, prob, thr, fams = eligible[0]
        side_lbl = "LONG" if side > 0 else "SHORT"
        for sd, _, _, _ in cands:
            if sd == side:
                self.decision_records[(d_str, minute, sd)] = (f"ENTER_{side_lbl}", f"STAGE3_C1_{side_lbl}")
            else:
                self.decision_records[(d_str, minute, sd)] = ("CASH", "OPPOSITE_SIDE_HIGHER_PROB")

        return OrderIntent(
            action="ENTER",
            side=side,
            order_type="MARKET",
            stop_dist=self.k_sl * h_atr,
            target_dist=self.k_tp * h_atr,
            reason_code=f"STAGE3_C1_{side_lbl}(p={prob:.3f},thr={thr:.2f})",
            meta=dict(model_prob=round(float(prob), 4), decision_minute=minute, families=fams, target_dist=round(self.k_tp * h_atr, 6)),
        )


class Stage3C2Policy(ReplayPolicy):
    """Exact Stage 3 C2 / C2f ReplayPolicy (fixed rows 599/689/779/869, exit at flat open 958/778, no stop/target)."""

    def __init__(
        self,
        name: str,
        pred_by_dm: Dict[Tuple[str, int], Tuple[float, float, float]],
        dir_margin: float = STAGE3_DIR_MARGIN,
    ):
        self.name = name
        self.pred_by_dm = pred_by_dm
        self.dir_margin = float(dir_margin)
        self.needs_intraday_bars = True
        self.allow_reentry_same_day = False
        self.excess_benchmark = "daily"
        self.deduct_entry_comm_at_close = True
        self.decision_records: Dict[Tuple[str, int], Tuple[str, str]] = {}

    def decide_bar(
        self,
        day_idx: int,
        minute: int,
        bar_o: float,
        bar_h: float,
        bar_l: float,
        bar_c: float,
        bar_v: float,
        world: MarketWorld,
        snap: Dict[str, Any],
        pos: Optional[Position],
    ) -> OrderIntent:
        d_str = str(world.dates[day_idx])
        flat_m = 777 if d_str in NYSE_EARLY_CLOSES else 957
        key = (d_str, minute)
        pred = self.pred_by_dm.get(key)

        if pos is not None:
            if minute >= flat_m:
                if pred is not None:
                    self.decision_records[key] = ("EXIT", "flat_eod")
                return OrderIntent(action="EXIT", order_type="MARKET", reason_code="flat_eod")
            if pred is not None:
                self.decision_records[key] = ("HOLD", "IN_POSITION_HOLD")
            return OrderIntent(action="HOLD", reason_code="HOLD_TO_FLAT")

        if pred is None:
            return OrderIntent(action="NOTHING", reason_code="NOT_C2_ROW")

        p_l, p_s, thr = pred
        p_best = max(p_l, p_s)
        margin = abs(p_l - p_s)
        if not (np.isfinite(p_l) and np.isfinite(p_s)):
            self.decision_records[key] = ("CASH", "NAN_PROB")
            return OrderIntent(action="NOTHING", reason_code="C2_CASH|NAN_PROB")
        if p_best < thr:
            self.decision_records[key] = ("CASH", "BELOW_THR")
            return OrderIntent(action="NOTHING", reason_code="C2_CASH|BELOW_THR")
        if margin < self.dir_margin:
            self.decision_records[key] = ("CASH", "BELOW_DIR_MARGIN")
            return OrderIntent(action="NOTHING", reason_code="C2_CASH|BELOW_DIR_MARGIN")

        side = 1 if p_l >= p_s else -1
        side_lbl = "LONG" if side > 0 else "SHORT"
        self.decision_records[key] = (f"ENTER_{side_lbl}", f"STAGE3_C2_{side_lbl}")
        return OrderIntent(
            action="ENTER",
            side=side,
            order_type="MARKET",
            stop_dist=None,
            target_dist=None,
            stop_adj=None,
            target_px=None,
            reason_code=f"STAGE3_C2_{side_lbl}(p={p_best:.3f},thr={thr:.2f})",
            meta=dict(model_prob=round(float(p_best), 4), decision_minute=minute),
        )


class Stage3MatrixSnapshotProvider(MinuteInputProvider):
    """Causal snapshot provider preserving EXACT real matrix column names (M6 — never relabels)."""

    _REAL_COLS: Tuple[str, ...] = (
        "L1_ruleA_daily", "L1_state_15m", "L1_rv60_bp", "L1_atr_bp_daily",
        "L2_PDH_d_bp", "L2_PDL_d_bp", "L2_ORH_d_bp", "L2_ORL_d_bp",
        "L3a_rvol_15m", "L3a_rvol_1h", "L4_vix_prev", "L4_B_cumrsi2_prev",
    ) + STAGE3_FLOW_COLS

    def __init__(self, snap_df: pd.DataFrame, world: MarketWorld):
        self.W = world
        self._map: Dict[Tuple[str, int], Dict[str, Any]] = {}
        keep = [c for c in self._REAL_COLS if c in snap_df.columns]
        if not snap_df.empty and keep:
            dates = snap_df["date"].astype(str).values
            mins = snap_df["minute"].astype(int).values
            vals = snap_df[keep].to_dict(orient="records")
            for d, m, rec in zip(dates, mins, vals):
                self._map[(d, m)] = rec

    def get_snapshot(self, day_idx: int, minute: int, phase: str) -> Dict[str, Any]:
        d_str = str(self.W.dates[day_idx])
        raw = self._map.get((d_str, int(minute)))
        if raw is None:
            raw = self._map.get((d_str, 569), {})
        snap: Dict[str, Any] = dict(raw)
        if "L4_vix_prev" not in snap:
            snap["L4_vix_prev"] = float(self.W.vix_prev[day_idx]) if np.isfinite(self.W.vix_prev[day_idx]) else np.nan
        return snap


__all__ = [
    "STAGE3_FIXED_COLS",
    "STAGE3_FLOW_COLS",
    "STAGE3_HMM_OUTPUT_COLS",
    "STAGE3_DAY_LEVELS",
    "STAGE3_TOUCH_COLS",
    "STAGE3_FAMILIES",
    "STAGE3_ALL_EXPLAIN_FAMILIES",
    "STAGE3_C2_ROWS",
    "STAGE3_C2_EARLY_ROWS",
    "STAGE3_THR_GRID",
    "STAGE3_DIR_MARGIN",
    "STAGE3_MIN_INNER_TAKES",
    "STAGE3_FLOW_SHA256_PREFIX",
    "roc_auc_exact",
    "stage3_setup_family",
    "build_stage3_input_family_spec",
    "Stage3BinaryEnsemble",
    "NestedStage3C1Model",
    "NestedStage3C2Model",
    "Stage3C1Policy",
    "Stage3C2Policy",
    "Stage3MatrixSnapshotProvider",
    "parquet_safe",
]
