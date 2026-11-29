"""Pure-Python inference engine for the 4-Model Stacked SPY Options Meta-Ensemble (core/decision/ensemble.py).

Evaluates the 4-model ensemble (`L2 Logistic + Ridge + HistGBM/LightGBM + XGBoost`) exported to
`agent/ensemble_spy.json` with zero external ML dependencies required at runtime.

Audit Repairs (2026-11-18 — Audit Items F.1 & F.4):
- Fail-closed on NaN / None / inf: `score_vector` rejects any feature vector containing `None`, `bool`, `NaN`,
  `+inf`, or `-inf` (returning `None` before scaling or clamping, preventing `max(-30, min(30, NaN))` from
  turning `NaN` into `+30.0` -> `~0.72`). Also honours the HistGBM node `"m"` (`missing_go_to_left`) flag.
- Removed all hard-coded feature fallbacks (`rv_30m = 0.15`, `atm_iv = 0.18`, `term_ratio_0_to_1dte = 0.55`):
  if required bars or option quotes are missing or stale (`age_seconds > 120`), `extract_features` returns `None`
  so the rule stands aside.
- ATM IV calculation matches `tools/factor_lab.py`: averages the 2 options (`C` and `P`) at the single strike
  nearest SPY spot (rather than averaging 6 options across `+/- $1`).
"""
from __future__ import annotations

import json
import math
from datetime import datetime, time
from pathlib import Path
from typing import Any

from core import greeks
from core.config import ConfigError

MODEL_PATH = Path(__file__).resolve().parent.parent.parent / "agent" / "ensemble_spy.json"
MAX_QUOTE_AGE_SECONDS = 120.0


def load_model(path: Path = MODEL_PATH) -> dict[str, Any]:
    path = Path(path)
    try:
        data = json.loads(path.read_text("utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeDecodeError) as exc:
        raise ConfigError(f"{path}: cannot read ensemble model: {exc}") from None
    required = {
        "features", "scaler_center", "scaler_scale",
        "log_coef", "log_intercept", "ridge_coef", "ridge_intercept",
        "hgb_baseline", "hgb_trees", "xgb_base_margin", "xgb_trees",
    }
    missing = required - set(data)
    if missing:
        raise ConfigError(f"{path}: missing ensemble keys: {', '.join(sorted(missing))}")
    return data


def _is_finite_number(val: Any) -> bool:
    if val is None or isinstance(val, bool) or not isinstance(val, (int, float)):
        return False
    return math.isfinite(float(val))


def _clamp_logit(z: float) -> float | None:
    if not math.isfinite(z):
        return None
    if z < -30.0:
        return -30.0
    if z > 30.0:
        return 30.0
    return z


def score_vector(x_vec: list[float], model: dict[str, Any]) -> float | None:
    """Evaluate the 4-model stacked ensemble score in (0, 1) for `x_vec`, or return `None` if any input is invalid/NaN/inf."""
    feats = model.get("features") or []
    if not isinstance(x_vec, (list, tuple)) or len(x_vec) != len(feats):
        return None
    for v in x_vec:
        if not _is_finite_number(v):
            return None

    center = model["scaler_center"]
    scale = model["scaler_scale"]
    if len(center) != len(x_vec) or len(scale) != len(x_vec):
        return None

    xs: list[float] = []
    for i, raw_v in enumerate(x_vec):
        c_i = float(center[i])
        s_i = float(scale[i])
        if not math.isfinite(c_i) or not math.isfinite(s_i) or s_i == 0.0:
            return None
        scaled = (float(raw_v) - c_i) / s_i
        if not math.isfinite(scaled):
            return None
        xs.append(scaled)

    # 1. L2 Logistic Regression
    z_log = _clamp_logit(float(model["log_intercept"]) + sum(float(c) * v for c, v in zip(model["log_coef"], xs)))
    if z_log is None:
        return None
    p_log = 1.0 / (1.0 + math.exp(-z_log))

    # 2. L2 Ridge Regression mapped to [0, 1] via sigmoid(pred / 15.0)
    raw_ridge = float(model["ridge_intercept"]) + sum(float(c) * v for c, v in zip(model["ridge_coef"], xs))
    z_ridge = _clamp_logit(raw_ridge / 15.0)
    if z_ridge is None:
        return None
    p_ridge = 1.0 / (1.0 + math.exp(-z_ridge))

    # 3. HistGradientBoosting / LightGBM trees (honours missing_go_to_left 'm' flag)
    raw_hgb = float(model["hgb_baseline"])
    for nodes in model["hgb_trees"]:
        idx = 0
        while not nodes[idx]["leaf"]:
            f_idx = int(nodes[idx]["f"])
            val = float(x_vec[f_idx])
            if math.isnan(val):
                idx = int(nodes[idx]["l"]) if nodes[idx].get("m") else int(nodes[idx]["r"])
            else:
                idx = int(nodes[idx]["l"]) if val <= float(nodes[idx]["t"]) else int(nodes[idx]["r"])
        raw_hgb += float(nodes[idx]["v"])
    z_hgb = _clamp_logit(raw_hgb)
    if z_hgb is None:
        return None
    p_hgb = 1.0 / (1.0 + math.exp(-z_hgb))

    # 4. XGBoost trees
    raw_xgb = float(model["xgb_base_margin"])
    for tree in model["xgb_trees"]:
        node = tree
        while "leaf" not in node:
            f_idx = int(node["split"][1:])
            val = float(x_vec[f_idx])
            if math.isnan(val):
                target_id = node.get("missing", node["no"])
            else:
                target_id = node["yes"] if val < float(node["split_condition"]) else node["no"]
            for ch in node["children"]:
                if ch["nodeid"] == target_id:
                    node = ch
                    break
        raw_xgb += float(node["leaf"])
    z_xgb = _clamp_logit(raw_xgb)
    if z_xgb is None:
        return None
    p_xgb = 1.0 / (1.0 + math.exp(-z_xgb))

    out = 0.30 * p_log + 0.25 * p_hgb + 0.20 * p_xgb + 0.25 * p_ridge
    return out if math.isfinite(out) else None


def _quote_is_fresh(item: dict[str, Any]) -> bool:
    age = item.get("age_seconds")
    if age is None:
        return True
    if not _is_finite_number(age):
        return False
    return 0.0 <= float(age) <= MAX_QUOTE_AGE_SECONDS


def _valid_options_by_right(opts: list[dict[str, Any]]) -> dict[str, dict[float, tuple[float, float]]]:
    out: dict[str, dict[float, tuple[float, float]]] = {"C": {}, "P": {}}
    for o in opts:
        if not isinstance(o, dict) or not _quote_is_fresh(o):
            continue
        r = str(o.get("right") or "")
        if r not in ("C", "P"):
            continue
        k, bid, ask = o.get("strike"), o.get("bid"), o.get("ask")
        if not (_is_finite_number(k) and _is_finite_number(bid) and _is_finite_number(ask)):
            continue
        bf, af = float(bid), float(ask)
        if bf < 0.0 or af <= 0.0 or af < bf:
            continue
        out[r][float(k)] = (bf, af)
    return out


def compute_two_option_atm_iv(
    by_right: dict[str, dict[float, tuple[float, float]]],
    s_now: float,
    years: float,
) -> float | None:
    """Compute ATM IV as the average of the Call and Put at the single strike nearest `s_now`
    (matching `tools/factor_lab.py:_implied` lines 98-101). Returns `None` if no valid IV exists.
    """
    calls = sorted(by_right["C"].keys())
    puts = by_right["P"]
    if not calls or not puts or s_now <= 0.0 or years <= 0.0:
        return None
    atm_strike = min(calls, key=lambda k: abs(k - s_now))

    def _iv_one(right: str, strike: float | None) -> float | None:
        if strike is None:
            return None
        q = by_right[right].get(strike)
        if q is None:
            return None
        mid_px = 0.5 * (q[0] + q[1])
        if mid_px <= 0.0:
            return None
        return greeks.implied_vol(right, s_now, strike, years, mid_px)

    both = [v for v in (_iv_one("C", atm_strike), _iv_one("P", atm_strike if atm_strike in puts else None)) if v is not None and math.isfinite(v) and v > 0.0]
    if not both:
        return None
    return round(sum(both) / len(both), 4)


def extract_features(
    state,
    snapshot: dict[str, Any],
    now: datetime,
    right: str,
    is_rev: int,
    is_mom: int,
    session_closes: list[float] | None = None,
) -> dict[str, float] | None:
    """Compute the feature dictionary at `now` from `FactorState` and `snapshot`.
    Returns `None` (fail closed / stand aside) if any required history, factor, or option quote is missing or stale.
    """
    if not isinstance(snapshot, dict) or not _quote_is_fresh(snapshot):
        return None
    u = snapshot.get("underlying") or {}
    if not isinstance(u, dict) or not _quote_is_fresh(u):
        return None

    closes = [float(c) for c in (session_closes if session_closes is not None else state.closes)]
    if len(closes) < 31:
        return None
    for c in closes[-31:]:
        if not math.isfinite(c) or c <= 0.0:
            return None

    s_now = closes[-1]
    sign = 1.0 if right == "C" else -1.0
    ret_5m = (s_now / closes[-6] - 1.0) * 100.0
    ret_15m = (s_now / closes[-16] - 1.0) * 100.0
    ret_30m = (s_now / closes[-31] - 1.0) * 100.0

    # Realized 15m and 30m annualized volatility (population std matching np.std in build_spy_opra_events.py)
    log_rets_15 = [math.log(closes[k] / closes[k - 1]) for k in range(len(closes) - 15, len(closes))]
    log_rets_30 = [math.log(closes[k] / closes[k - 1]) for k in range(len(closes) - 30, len(closes))]
    if len(log_rets_15) < 15 or len(log_rets_30) < 30:
        return None
    mean_15 = sum(log_rets_15) / len(log_rets_15)
    var_15 = sum((x - mean_15) ** 2 for x in log_rets_15) / len(log_rets_15)
    mean_30 = sum(log_rets_30) / len(log_rets_30)
    var_30 = sum((x - mean_30) ** 2 for x in log_rets_30) / len(log_rets_30)
    if not (math.isfinite(var_15) and math.isfinite(var_30)) or var_30 <= 0.0:
        return None
    rv_15m = math.sqrt(max(0.0, var_15)) * math.sqrt(252.0 * 390.0)
    rv_30m = math.sqrt(var_30) * math.sqrt(252.0 * 390.0)
    if rv_30m <= 0.0:
        return None

    # Option quotes & 2-option ATM IV (no fallback to 0.18)
    opts = snapshot.get("options") or []
    by_right = _valid_options_by_right(opts)
    close_dt = datetime.combine(now.date(), time(16, 0), tzinfo=now.tzinfo)
    rem_sec = (close_dt - now).total_seconds()
    if rem_sec <= 0.0:
        return None
    years = greeks.years_to(rem_sec)
    atm_iv = compute_two_option_atm_iv(by_right, s_now, years)
    if atm_iv is None or not math.isfinite(atm_iv) or atm_iv <= 0.0:
        return None
    iv_rv_ratio = atm_iv / max(0.05, rv_30m)

    # Check that required FactorState boolean indicators are warmed up (not None)
    vals = state.current
    for req_factor in (
        "ma_fast_above_slow", "ma_fast_below_slow",
        "macd_above_signal", "macd_below_signal",
        "adx_strong", "vol_rising",
    ):
        if vals.get(req_factor) is None:
            return None

    ma_align = 1.0 if ((vals.get("ma_fast_above_slow") is True and sign > 0) or (vals.get("ma_fast_below_slow") is True and sign < 0)) else 0.0
    macd_align = 1.0 if ((vals.get("macd_above_signal") is True and sign > 0) or (vals.get("macd_below_signal") is True and sign < 0)) else 0.0
    t15_align = 1.0 if ((vals.get("trend_15m_up") is True and sign > 0) or (vals.get("trend_15m_down") is True and sign < 0)) else 0.0
    t1h_align = 1.0 if ((vals.get("trend_1h_up") is True and sign > 0) or (vals.get("trend_1h_down") is True and sign < 0)) else 0.0

    fmap: dict[str, float] = {
        "min_open": float((now.hour - 9) * 60 + (now.minute - 30)),
        "is_rev": float(is_rev),
        "is_mom": float(is_mom),
        "sign": sign,
        "signed_ret_5m": ret_5m * sign,
        "signed_ret_15m": ret_15m * sign,
        "signed_ret_30m": ret_30m * sign,
        "rv_15m": rv_15m,
        "rv_30m": rv_30m,
        "atm_iv": atm_iv,
        "iv_rv_ratio": iv_rv_ratio,
        "ma_align": ma_align,
        "macd_align": macd_align,
        "t15_align": t15_align,
        "t1h_align": t1h_align,
        "adx_strong": 1.0 if vals.get("adx_strong") is True else 0.0,
        "vol_rising": 1.0 if vals.get("vol_rising") is True else 0.0,
    }

    # Optional 0DTE/1DTE term ratio: computed ONLY if fresh 0DTE and 1DTE ATM straddle quotes are provided (no 0.55 fallback)
    k_round = float(round(s_now))
    qc0 = by_right["C"].get(k_round)
    qp0 = by_right["P"].get(k_round)
    if qc0 is not None and qp0 is not None:
        strad0_pct = (qc0[1] + qp0[1]) / s_now * 100.0
        fmap["straddle_pct"] = strad0_pct
        q_side0 = qc0 if right == "C" else qp0
        if q_side0[1] > 0:
            fmap["opt_spread_pct"] = (q_side0[1] - q_side0[0]) / q_side0[1] * 100.0
        opts_1dte = snapshot.get("options_1dte")
        if isinstance(opts_1dte, list) and opts_1dte:
            by_right_1 = _valid_options_by_right(opts_1dte)
            qc1 = by_right_1["C"].get(k_round)
            qp1 = by_right_1["P"].get(k_round)
            if qc1 is not None and qp1 is not None:
                strad1_pct = (qc1[1] + qp1[1]) / s_now * 100.0
                if strad1_pct > 0.0:
                    fmap["term_ratio_0_to_1dte"] = strad0_pct / max(0.05, strad1_pct)

    return fmap
