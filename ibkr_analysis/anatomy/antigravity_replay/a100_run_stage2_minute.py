"""Stage 2 Minute-by-Minute L1-L9 Learner (`PREREG_STAGE2_DRAFT_v1.md`).

Implements the owner's target minute-by-minute AI trader under the frozen Purged CPCV 2016-23 split
(`PREREG_2026-11-22_a100-minute-learner-validation_v1.md`):
  - Decision cadence: frozen `--stride 5` (m = 574, 579, ..., stopping >= 10m before session flat;
    skips B_ffill == 1 halt minutes at m and m+1).
  - Exact Dual Triple-Barrier net-of-cost labels (Long +1 & Short -1) entering strictly on bar m+1 open:
    * Stop/target distances (`k_sl * h_atr`, `k_tp * h_atr`) anchored at the ACTUAL fill price (`open[m+1]`)
      in BOTH the labeler and `MinuteReplayEngine` (`OrderIntent.stop_dist / target_dist`).
    * Conservative entry-bar stop check (`j >= m+1`): after the open fill on bar `m+1`, if the entry bar's
      low (long) or high (short) reaches the stop, assume stop hit at stop price + slippage ($0.01/sh).
    * Session-aware early-close flat time (m=777 -> 12:58 open on NYSE early closes; m=957 -> 15:58 full).
    * Exact costs: $0.009/sh RT commission + $0.02/sh RT market/stop slippage.
  - Exact 926 learner columns (`1,000` audited features minus `LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv`).
  - N = 8 calendar years (2016..2023), k = 2 -> 28 nested splits -> 7 complete disjoint 2016-23 OOS paths.
  - Strictly nested per split: >40%-NaN/zero-var drop -> CausalStickyHMM on row 569 -> minute-resolution
    AFML uniqueness weights (avgU) -> inner purged+embargoed folds -> disjoint LightGBM gain feature
    selection vs Platt calibration & threshold selection -> explicit pre-registered hardware ensemble:
      * `--hardware a100_gpu`: L2 LogReg + LightGBM + PyTorch CUDA ResMLP (HARD STOP if CUDA unavailable)
      * `--hardware train2_cpu`: L2 LogReg + LightGBM (CPU only, NO MLP)
  - Joint Holm-Bonferroni family m = 3 (`{Stage-1 B, Stage-1 E, Stage-2}`) reading exact Stage-1 p-values
    from `--stage1-summary` (`stage1_filter_summary_v1.json`).
  - Full decision journaling (owner rule):
      * Every decision minute across all 7 paths -> `stage2_all7paths_decisions_v1.parquet`
      * Full L1-L9 engine journal for Path 0 -> `stage2_path0_journal_L1_L9_v1.parquet`

STRICT GUARD: `--verify-stage2` runs synthetic/mechanical verification only (scores ZERO real 2016-23
strategy outcomes). Launch `--run` ONLY after Claude re-audits AND the owner approves PREREG_STAGE2,
chooses hardware (`a100_gpu` vs `train2_cpu`), and gives the launch word.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import pickle
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Set, Tuple

import numpy as np
import pandas as pd

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ANATOMY_DIR = os.path.dirname(_THIS_DIR)
if _ANATOMY_DIR not in sys.path:
    sys.path.insert(0, _ANATOMY_DIR)

from antigravity_replay.a100_run_wave1 import (  # noqa: E402
    ALL_YEARS,
    HMM_BASE_COLS,
    MAX_NAN_SHARE_FIT,
    NYSE_EARLY_CLOSES,
    STRICT_LEDGER_BASE,
    bootstrap_daily_pnl_prob_neg,
    build_k8_paths,
    calendar_year_cpcv_masks,
    carver_cost_speed,
    day_clustered_one_sided_p,
    hhi_and_concentration,
    holm_bonferroni,
    resolve_market_paths,
    save_frozen_model,
)
from antigravity_replay.a100_topdown_trainer import (  # noqa: E402
    CausalStickyHMM,
    _NumpyL2LogReg,
    compute_uniqueness_weights,
    cscv_pbo,
    deflated_sharpe_ratio,
)
from antigravity_replay.engine import (  # noqa: E402
    CAP0,
    COMM_LEG,
    COMM_RT,
    SLIP_MKT_STOP,
    MinuteReplayEngine,
    OrderIntent,
    Position,
    ReplayPolicy,
)
from antigravity_replay.input_interface import (  # noqa: E402
    CalibrationFeatureProvider,
    MinuteInputProvider,
)
from antigravity_replay.market_data import MarketWorld, load_market_world  # noqa: E402

# Frozen design constants (fixed before any Stage-2 result; any later search adds ledger trials)
STAGE2_THR_GRID = (0.52, 0.55, 0.58, 0.62)
DIR_MARGIN = 0.04

# Curated core L1-L4 snapshot columns for Path-0 full L1-L9 engine journal (compact & complete)
JOURNAL_L1_L4_COLS = (
    "B_ffill",
    "B_half_day",
    "B_minutes_to_close",
    "L1_state_1m",
    "L1_ruleA_1m",
    "L1_ruleA_15m",
    "L1_ruleA_1h",
    "L1_ruleA_daily",
    "L2_PDH_px",
    "L2_PDL_px",
    "L2_PDC_px",
    "L2_ORH_px",
    "L2_ORL_px",
    "L3a_rvol_1m",
    "L3a_cls_1m",
    "L3a_surge_1m",
    "L3a_rvol_15m",
    "L3a_cls_15m",
    "L4_vix_prev",
    "L4_vix_pct252_prev",
    "L4_dow",
    "L4_tdom",
    "AFML_rv_ratio_daily_prev",
    "AFML_kaufman_er_daily_prev",
)


# =============================================================================
# 0. EXPLICIT HARDWARE GUARD & STAGE-1 HOLM LOADER
# =============================================================================
MLP_HARDWARE = ("a100_gpu", "train2_cpu_mlp")  # PATCH2: modes whose ensemble includes the ResMLP

_RESMLP_CLASS = None


def _resmlp_class():
    """PATCH3: the pre-registered Residual MLP (48 -> 128 LayerNorm/SiLU/Dropout 0.35, one residual block, head), built once
    per process at module level. Layers and their creation order are exactly as before PATCH3."""
    global _RESMLP_CLASS
    if _RESMLP_CLASS is None:
        import torch.nn as nn  # type: ignore

        class _ResMLP(nn.Module):
            def __init__(self, d_in: int):
                super().__init__()
                self.in_proj = nn.Sequential(nn.Linear(d_in, 128), nn.LayerNorm(128), nn.SiLU(), nn.Dropout(0.35))
                self.block = nn.Sequential(
                    nn.Linear(128, 128), nn.LayerNorm(128), nn.SiLU(), nn.Dropout(0.35), nn.Linear(128, 128)
                )
                self.head = nn.Sequential(nn.LayerNorm(128), nn.SiLU(), nn.Linear(128, 1))

            def forward(self, x):
                h = self.in_proj(x)
                return self.head(h + self.block(h)).squeeze(-1)

        _RESMLP_CLASS = _ResMLP
    return _RESMLP_CLASS


class _TorchMLPWrapper:
    """PATCH3: picklable wrapper around the trained ResMLP. While the run is live it predicts with the live network on its own
    device (exactly as before). When pickled it stores only the input width and the trained weights as numpy arrays, and it
    rebuilds the network on the CPU the first time it predicts after loading."""

    def __init__(self, net: Any, device: Any, d_in: int):
        self.d_in = int(d_in)
        self.dev = str(device)
        self._net = net
        self._state: Optional[Dict[str, np.ndarray]] = None

    def __getstate__(self) -> Dict[str, Any]:
        state = self._state
        if self._net is not None:
            state = {k: v.detach().cpu().numpy().copy() for k, v in self._net.state_dict().items()}
        return dict(d_in=self.d_in, state=state)

    def __setstate__(self, s: Dict[str, Any]) -> None:
        self.d_in, self._state, self.dev, self._net = s["d_in"], s["state"], "cpu", None

    def _ensure_net(self) -> Any:
        if self._net is None:
            import torch  # type: ignore
            net = _resmlp_class()(self.d_in)
            net.load_state_dict({k: torch.tensor(v) for k, v in self._state.items()})
            net.eval()
            self._net = net.to(self.dev)
        return self._net

    def predict_proba(self, X_in: np.ndarray) -> np.ndarray:
        import torch  # type: ignore
        net = self._ensure_net()
        out = np.empty(len(X_in), dtype=float)
        with torch.no_grad():
            for s in range(0, len(X_in), 8192):
                xb = torch.tensor(X_in[s:s + 8192], dtype=torch.float32, device=self.dev)
                out[s:s + 8192] = torch.sigmoid(net(xb)).cpu().numpy()
        return np.column_stack([1.0 - out, out])


def validate_hardware_mode(hardware: str, strict_run: bool = True) -> None:
    """Enforce explicit pre-registered hardware/model ensemble (zero silent fallback)."""
    if hardware not in ("a100_gpu", "train2_cpu", "train2_cpu_mlp"):
        raise ValueError(f"Invalid --hardware '{hardware}'. Must be 'a100_gpu', 'train2_cpu' or 'train2_cpu_mlp'.")
    if hardware == "train2_cpu_mlp":
        # PATCH2 (Claude, owner 22 Nov 2026 "CPU with network"): the SAME ResMLP as a100_gpu, trained on the CPU.
        try:
            import torch  # type: ignore  # noqa: F401
        except Exception as exc:
            raise RuntimeError(
                "HARD STOP: --hardware train2_cpu_mlp requires PyTorch (CPU build is enough), but it is not installed."
            ) from exc
    if hardware == "a100_gpu":
        try:
            import torch  # type: ignore
        except Exception as exc:
            raise RuntimeError(
                "HARD STOP: --hardware a100_gpu requires PyTorch + CUDA GPU, but PyTorch is not installed. "
                "Run on an A100 CUDA host or obtain owner approval to use --hardware train2_cpu."
            ) from exc
        if not torch.cuda.is_available():
            raise RuntimeError(
                "HARD STOP: --hardware a100_gpu requires CUDA GPU, but torch.cuda.is_available() is False. "
                "Run on an A100 CUDA host or obtain owner approval to use --hardware train2_cpu."
            )
    if strict_run:
        try:
            import lightgbm  # type: ignore  # noqa: F401
            import sklearn.linear_model  # type: ignore  # noqa: F401
        except Exception as exc:
            raise RuntimeError(
                f"HARD STOP: --run requires scikit-learn and lightgbm installed ({exc})."
            ) from exc


def load_stage1_holm_pvalues(summary_path: str) -> Tuple[float, float, int]:
    """Load exact Stage-1 one-sided pooled day-clustered p-values (B, E) and Stage-1 trial count."""
    p = os.path.expanduser(summary_path)
    if not os.path.exists(p):
        raise FileNotFoundError(
            f"Missing --stage1-summary file '{p}'. Required for joint Holm-Bonferroni family m=3 {{Stage-1 B, Stage-1 E, Stage-2}}."
        )
    with open(p, "r", encoding="utf-8") as f:
        data = json.load(f)
    sleeves = {s["sleeve"]: s for s in data.get("sleeves", [])}
    if "B" not in sleeves or "E" not in sleeves:
        raise ValueError(f"Stage-1 summary '{p}' must contain both sleeves 'B' and 'E'.")
    p_b = float(sleeves["B"]["pooled_day_clustered_p"])
    p_e = float(sleeves["E"]["pooled_day_clustered_p"])
    if not (np.isfinite(p_b) and np.isfinite(p_e) and 0.0 <= p_b <= 1.0 and 0.0 <= p_e <= 1.0):
        raise ValueError(f"Invalid Stage-1 p-values in '{p}': p_B={p_b}, p_E={p_e}")
    s1_trials = int(data.get("ledger", {}).get("new_configs_added", 8))
    return p_b, p_e, s1_trials


class StridedMatrixSnapshotProvider(MinuteInputProvider):
    """Provides real L1-L4 matrix snapshots at strided decision minutes + row 569 for Path-0 L1-L9 journal."""

    def __init__(
        self,
        world: MarketWorld,
        row569: pd.DataFrame,
        feat_strided: pd.DataFrame,
        fallback: MinuteInputProvider,
    ):
        self.W = world
        self.fallback = fallback
        self._lookup: Dict[Tuple[int, int], Dict[str, Any]] = {}
        day_map = world.date_to_idx

        cols_569 = [c for c in JOURNAL_L1_L4_COLS if c in row569.columns]
        for d_str, r in row569[cols_569].iterrows():
            di = day_map.get(str(d_str))
            if di is not None:
                self._lookup[(di, 569)] = {
                    c: (round(float(v), 5) if isinstance(v, (int, float, np.number)) and np.isfinite(v) else v)
                    for c, v in zip(cols_569, r.values)
                }

        cols_s = [c for c in JOURNAL_L1_L4_COLS if c in feat_strided.columns]
        if cols_s:
            dates_v = feat_strided["date"].astype(str).values
            mins_v = feat_strided["minute"].astype(int).values
            mat_v = feat_strided[cols_s].values
            for i in range(len(dates_v)):
                di = day_map.get(dates_v[i])
                if di is not None:
                    row_vals = mat_v[i]
                    self._lookup[(di, int(mins_v[i]))] = {
                        c: (round(float(v), 5) if isinstance(v, (int, float, np.number)) and np.isfinite(v) else v)
                        for c, v in zip(cols_s, row_vals)
                    }

    def get_snapshot(self, day_idx: int, minute: int, phase: str) -> Dict[str, Any]:
        lookup_m = 569 if phase == "MOO" else minute
        snap = self._lookup.get((day_idx, lookup_m))
        if snap is not None:
            return snap
        return self.fallback.get_snapshot(day_idx, minute, phase)


# =============================================================================
# 1. VECTORIZED CAUSAL DUAL TRIPLE-BARRIER LABELER (BAR m -> ENTRY BAR m+1 OPEN)
# =============================================================================
def build_stage2_triple_barrier_events(
    W: MarketWorld,
    base_df: pd.DataFrame,
    stride: int = 5,
    horizon_min: int = 60,
    k_sl: float = 1.0,
    k_tp: float = 1.5,
) -> pd.DataFrame:
    """Build exact net-of-cost Long (+1) and Short (-1) Triple-Barrier labels across 2016-2023.

    Causality & engine-parity guarantees (1-to-1 match with Stage2MinutePolicy inside MinuteReplayEngine):
    - Candidate decision minute m in {574, 574+stride, ...} with B_ffill == 0 at m AND m+1, and m <= flat_m - 10.
    - Entry fills strictly at bar m+1 OPEN (`entry_px = open[m+1]`).
    - Barrier scale `h_atr = prev_atr14 * sqrt(horizon_min / 390)` (strictly from day <= t-1!).
    - Stop & Target anchored at the ACTUAL fill price (`entry_px = open[m+1]`).
    - On each bar j >= m+1 (INCLUDING the entry bar j = m+1!) up to `end_m = min(m + 1 + horizon_min, flat_m)`:
      * Stop checked FIRST on bar j low/high (`bar_l <= stop` long, `bar_h >= stop` short), fills at
        `min(bar_o, stop)` (long) / `max(bar_o, stop)` (short) + $0.01/sh stop slippage.
        On the entry bar j = m+1, since entry is at open[m+1] and stop_dist > 0, `min(open, stop) == stop`
        (long) / `max(open, stop) == stop` (short), conservatively assuming stop was hit after the open fill!
      * Target checked at bar j CLOSE (`bar_c >= target` long, `bar_c <= target` short) -> queues
        MARKET exit that fills strictly on bar `j + 1` OPEN!
      * Vertical time / session-flat exit triggered at `j == end_m` close -> fills strictly on
        bar `end_m + 1` OPEN (`12:58` on early closes, `15:58` on full sessions)!
    - Net return subtracts $0.009/sh commission + $0.02/sh round-trip market/stop slippage.
    """
    ffill_set: Set[Tuple[str, int]] = set()
    if "B_ffill" in base_df.columns:
        ff_rows = base_df[base_df["B_ffill"] == 1]
        ffill_set = set(zip(ff_rows["date"].astype(str).values, ff_rows["minute"].astype(int).values))

    scale_mult = math.sqrt(horizon_min / 390.0)
    records: List[Dict[str, Any]] = []

    for t in range(W.start_idx, W.n):
        d_str = str(W.dates[t])
        if not W.is_full_day[t]:
            continue
        if t == 0 or not np.isfinite(W.atr14_adj[t - 1]):
            continue

        is_early = d_str in NYSE_EARLY_CLOSES
        flat_m = 777 if is_early else 957  # Decision at flat_m -> fills at flat_m + 1 open (12:58 or 15:58)
        max_bar_k = (779 - 570) if is_early else 389

        pi = int(W.panel_idx[t])
        o_arr = W.m_open[pi]
        h_arr = W.m_high[pi]
        l_arr = W.m_low[pi]
        c_arr = W.m_close[pi]

        prev_atr_act = float(W.atr14_adj[t - 1] / W.fac[t - 1])
        h_atr = prev_atr_act * scale_mult
        if h_atr <= 1e-4:
            continue

        for m in range(574, flat_m - 9, stride):
            if (d_str, m) in ffill_set:
                continue
            k_ent = (m + 1) - 570
            if k_ent >= max_bar_k:
                continue
            if (d_str, m + 1) in ffill_set:
                continue

            ent_px = float(o_arr[k_ent])
            end_k = min(k_ent + horizon_min, flat_m - 570)
            end_k = min(end_k, max_bar_k - 1)

            res_side = {}
            for side in (1, -1):
                stop_px = ent_px - side * k_sl * h_atr
                tgt_px = ent_px + side * k_tp * h_atr
                ex_k = end_k + 1
                ex_px = float(o_arr[ex_k])
                ex_reason = "time_or_eod"

                # Conservative barrier check starting on entry bar j = k_ent (m+1) through end_k inclusive!
                for j in range(k_ent, end_k + 1):
                    bo, bh, bl, bc = float(o_arr[j]), float(h_arr[j]), float(l_arr[j]), float(c_arr[j])
                    # 1. Conservative stop check FIRST on bar j (including entry bar j == k_ent!)
                    if (side > 0 and bl <= stop_px) or (side < 0 and bh >= stop_px):
                        ex_k = j
                        ex_px = min(bo, stop_px) if side > 0 else max(bo, stop_px)
                        ex_reason = "stop"
                        break
                    # 2. Target check at bar j close -> fills at bar j+1 open
                    if (side > 0 and bc >= tgt_px) or (side < 0 and bc <= tgt_px):
                        ex_k = min(j + 1, max_bar_k)
                        ex_px = float(o_arr[ex_k])
                        ex_reason = "target"
                        break

                cps = COMM_RT + 2.0 * SLIP_MKT_STOP  # $0.009 comm + $0.02 RT slippage
                net_ret = (side * (ex_px - ent_px) - cps) / ent_px
                res_side[side] = (ex_k + 570, ex_px, net_ret, ex_reason, stop_px, tgt_px)

            records.append(
                dict(
                    date=d_str,
                    day_idx=t,
                    minute=m,
                    entry_min=m + 1,
                    entry_px=ent_px,
                    h_atr=h_atr,
                    long_exit_min=res_side[1][0],
                    long_exit_px=res_side[1][1],
                    long_net_ret=res_side[1][2],
                    long_reason=res_side[1][3],
                    long_stop_px=res_side[1][4],
                    long_tgt_px=res_side[1][5],
                    y_long=1 if res_side[1][2] > 0.0 else 0,
                    short_exit_min=res_side[-1][0],
                    short_exit_px=res_side[-1][1],
                    short_net_ret=res_side[-1][2],
                    short_reason=res_side[-1][3],
                    short_stop_px=res_side[-1][4],
                    short_tgt_px=res_side[-1][5],
                    y_short=1 if res_side[-1][2] > 0.0 else 0,
                    g_t0=t * 1000 + (m + 1),
                    g_t1=t * 1000 + max(res_side[1][0], res_side[-1][0]),
                )
            )
    return pd.DataFrame(records)


# =============================================================================
# 2. STAGE 2 MINUTE POLICY (FILL-ANCHORED DISTANCES + FULL DECISION LOGGING)
# =============================================================================
class Stage2MinutePolicy(ReplayPolicy):
    """Minute-by-minute L1-L9 policy executing Stage 2 signals inside our audited MinuteReplayEngine.

    - Entry decided at row m -> queued MARKET order with `stop_dist = k_sl * h_atr`, `target_dist = k_tp * h_atr`
      -> fills strictly at bar m+1 OPEN, where the engine anchors stop/target off the ACTUAL fill price!
    - Stop checked conservatively on every 1m bar j >= m+1 (INCLUDING entry bar m+1!).
    - Target checked at bar j close -> fills at bar j+1 OPEN.
    - Vertical time barrier = min(entry_min + horizon_min, session_flat_min) -> fills at next bar OPEN.
    - Session-aware early close: flat_m = 777 on NYSE early closes, 957 on full sessions.
    """

    def __init__(
        self,
        name: str,
        action_by_dm: Dict[Tuple[str, int], Tuple[int, float]],  # (date, m) -> (side, prob)
        horizon_min: int = 60,
        k_sl: float = 1.0,
        k_tp: float = 1.5,
        pred_by_dm: Optional[Dict[Tuple[str, int], Tuple[float, float, float]]] = None,
    ):
        self.name = name
        self.action_by_dm = action_by_dm
        self.pred_by_dm = pred_by_dm
        self.horizon_min = horizon_min
        self.k_sl = k_sl
        self.k_tp = k_tp
        self.scale_mult = math.sqrt(horizon_min / 390.0)
        self.needs_intraday_bars = True
        self.allow_reentry_same_day = True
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
        is_early = d_str in NYSE_EARLY_CLOSES
        flat_m = 777 if is_early else 957
        key = (d_str, minute)
        pred = self.pred_by_dm.get(key) if self.pred_by_dm is not None else None

        if pos is not None:
            ent_min = int(pos.entry_ts[-5:-3]) * 60 + int(pos.entry_ts[-2:])
            end_m = min(ent_min + self.horizon_min, flat_m)
            # 1. Target check at bar close -> fills at bar m+1 open
            if pos.target_px is not None:
                if (pos.side > 0 and bar_c >= pos.target_px) or (pos.side < 0 and bar_c <= pos.target_px):
                    if pred is not None:
                        self.decision_records[key] = ("EXIT", "target")
                    return OrderIntent(action="EXIT", order_type="MARKET", reason_code="target")
            # 2. Vertical time barrier / session-aware EOD flat
            if minute >= end_m:
                if pred is not None:
                    self.decision_records[key] = ("EXIT", "time_or_eod")
                return OrderIntent(action="EXIT", order_type="MARKET", reason_code="time_or_eod")
            if pred is not None:
                self.decision_records[key] = ("HOLD", "IN_POSITION_HOLD")
            return OrderIntent(action="HOLD", reason_code="HOLD_INTRADAY")

        if minute > flat_m - 10 or day_idx == 0 or not np.isfinite(world.atr14_adj[day_idx - 1]):
            if pred is not None:
                self.decision_records[key] = ("CASH", "LATE_OR_WARMUP")
            return OrderIntent(action="NOTHING", reason_code="LATE_OR_WARMUP")

        act = self.action_by_dm.get(key)
        if act is None or act[0] == 0:
            if pred is not None:
                p_l, p_s, thr = pred
                p_best = max(p_l, p_s)
                rsn = "BELOW_THR" if p_best < thr else "BELOW_DIR_MARGIN"
                self.decision_records[key] = ("CASH", rsn)
                return OrderIntent(action="NOTHING", reason_code=f"MODEL_CASH|{rsn}")
            return OrderIntent(action="NOTHING", reason_code="MODEL_CASH")

        side, prob = act
        prev_atr_act = float(world.atr14_adj[day_idx - 1] / world.fac[day_idx - 1])
        h_atr = prev_atr_act * self.scale_mult
        if h_atr <= 1e-4:
            if pred is not None:
                self.decision_records[key] = ("CASH", "ZERO_ATR")
            return OrderIntent(action="NOTHING", reason_code="ZERO_ATR")

        # Pass causal DISTANCES (not prices) so engine anchors stop/target at ACTUAL fill open[m+1]!
        stop_dist = self.k_sl * h_atr
        target_dist = self.k_tp * h_atr
        side_lbl = "LONG" if side > 0 else "SHORT"
        if pred is not None:
            self.decision_records[key] = (f"ENTER_{side_lbl}", f"STAGE2_{side_lbl}")
        return OrderIntent(
            action="ENTER",
            side=side,
            order_type="MARKET",  # Queued at bar m close -> fills strictly at bar m+1 OPEN!
            stop_dist=stop_dist,
            target_dist=target_dist,
            reason_code=f"STAGE2_{side_lbl}(p={prob:.3f})",
            meta=dict(model_prob=round(prob, 4), decision_minute=minute),
        )


def parquet_safe(df: pd.DataFrame) -> pd.DataFrame:
    """PATCH1 (Claude, 22 Nov 2026): make every object column one type (text) before a parquet write, so a column
    mixing numbers and labels can never break the save again. None / NaN -> "". Numeric columns are untouched."""
    out = df.copy()
    for c in out.columns:
        if out[c].dtype == object or pd.api.types.is_string_dtype(out[c].dtype):
            out[c] = [("" if (v is None or (isinstance(v, float) and not np.isfinite(v))) else str(v)) for v in out[c].tolist()]
    return out


def assemble_path_decision_log(
    path_id: int,
    pred_by_dm: Dict[Tuple[str, int], Tuple[float, float, float]],
    pol: Stage2MinutePolicy,
    eng_journal: pd.DataFrame,
) -> pd.DataFrame:
    """Assemble complete per-decision-minute log for one path reconciling L6 skips & stop-bar exits."""
    # Map (date, m_decided = m_fill - 1) -> L6 skip rule from engine journal
    skip_map: Dict[Tuple[str, int], str] = {}
    if len(eng_journal):
        sk = eng_journal[eng_journal["L9_decision"] == "SKIP"]
        for _, r in sk.iterrows():
            skip_map[(str(r["date"]), int(r["minute"]) - 1)] = str(r["L6_rule"])

    rows = []
    for (d_str, m_val), (p_l, p_s, thr) in sorted(pred_by_dm.items()):
        rec = pol.decision_records.get((d_str, m_val))
        if rec is None:
            # Step 2b stopped out an open position on this exact bar m_val (so Step 2c was skipped)
            action, reason = "STOP_EXIT_BAR", "STOP_HIT_ON_DECISION_BAR"
        else:
            action, reason = rec
            if action.startswith("ENTER_") and (d_str, m_val) in skip_map:
                action = "SKIP"
                reason = skip_map[(d_str, m_val)]
        rows.append(
            dict(
                path_id=path_id,
                date=d_str,
                minute=int(m_val),
                p_long=round(float(p_l), 5),
                p_short=round(float(p_s), 5),
                thr=round(float(thr), 4),
                action=action,
                reason=reason,
            )
        )
    return pd.DataFrame(rows)


# =============================================================================
# 3. FAST EXACT STAGE-2 RANDOM ENTRY-MINUTE BENCHMARK (MATCHES MINUTE ENGINE!)
# =============================================================================
def _fast_stage2_replay_pnl(
    chosen_events: List[Tuple[int, int, int, int, float, float, float]],
    W: MarketWorld,
) -> float:
    """Fast single-position + $100k Layer 6 rail replay for 8,000 matched random entry-minute runs.

    `chosen_events`: sorted list of (day_idx, entry_min, exit_min, side, entry_px, exit_px, h_atr_stop_dist).
    All trades are intraday (exit same day -> flat at close), matching Stage2MinutePolicy!
    """
    cash = CAP0
    peak = CAP0
    cutting = False
    prev_eq = CAP0
    by_day: Dict[int, List[Tuple[int, int, int, float, float, float]]] = {}
    for d_i, em, xm, sd, epx, xpx, sdist in chosen_events:
        by_day.setdefault(d_i, []).append((em, xm, sd, epx, xpx, sdist))

    cps = COMM_RT + 2.0 * SLIP_MKT_STOP
    for t in range(W.start_idx, W.n):
        day_evs = by_day.get(t)
        if day_evs:
            day_evs.sort(key=lambda x: x[0])
            busy_until = -1
            for em, xm, sd, epx, xpx, sdist in day_evs:
                if em <= busy_until:
                    continue
                eq_now = cash
                if (eq_now - prev_eq) / prev_eq <= -0.02:
                    continue
                w = min(1.0, 0.10 / float(W.vol_a[t])) * (0.5 if cutting else 1.0)
                sh = math.floor(w * eq_now / epx)
                if sh <= 0 or (sh * sdist / eq_now > 0.06):
                    continue
                pnl = sh * (sd * (xpx - epx) - cps)
                cash += pnl
                busy_until = xm
        eq_close = cash
        peak = max(peak, eq_close)
        dd = 1.0 - eq_close / peak
        if dd >= 0.15:
            cutting = True
        elif dd <= 0.10:
            cutting = False
        prev_eq = eq_close
    return cash - CAP0


def matched_random_minute_benchmark(
    ev_df: pd.DataFrame,
    counts_by_year_side: Dict[Tuple[str, int], int],
    real_mean_path_pnl: float,
    W: MarketWorld,
    k_sl: float = 1.0,
    n_runs: int = 8000,
    seed: int = 2026,
) -> float:
    """Gate 2 (PREREG Section 2): 8,000 random entry-minute runs matching exact count per year
    and exact long/short direction mix, replayed through exact single-position + $100k L6 rail logic."""
    rng = np.random.default_rng(seed)
    pool_by_yr: Dict[str, np.ndarray] = {}
    for yr in ALL_YEARS:
        idxs = np.where(ev_df["date"].str[:4].values == yr)[0]
        pool_by_yr[yr] = idxs

    d_idx = ev_df["day_idx"].values.astype(int)
    e_min = ev_df["entry_min"].values.astype(int)
    e_px = ev_df["entry_px"].values.astype(float)
    s_dist = ev_df["h_atr"].values.astype(float) * k_sl
    lx_min, lx_px = ev_df["long_exit_min"].values.astype(int), ev_df["long_exit_px"].values.astype(float)
    sx_min, sx_px = ev_df["short_exit_min"].values.astype(int), ev_df["short_exit_px"].values.astype(float)

    wins = 0
    for _ in range(n_runs):
        chosen: List[Tuple[int, int, int, int, float, float, float]] = []
        for yr in ALL_YEARS:
            pool = pool_by_yr[yr]
            n_l = counts_by_year_side.get((yr, 1), 0)
            n_s = counts_by_year_side.get((yr, -1), 0)
            n_tot = min(n_l + n_s, len(pool))
            if n_tot <= 0:
                continue
            pick = rng.choice(pool, size=n_tot, replace=False)
            for idx in pick[:min(n_l, n_tot)]:
                chosen.append((d_idx[idx], e_min[idx], lx_min[idx], 1, e_px[idx], lx_px[idx], s_dist[idx]))
            for idx in pick[min(n_l, n_tot):]:
                chosen.append((d_idx[idx], e_min[idx], sx_min[idx], -1, e_px[idx], sx_px[idx], s_dist[idx]))
        sim_pnl = _fast_stage2_replay_pnl(chosen, W)
        if sim_pnl < real_mean_path_pnl:
            wins += 1
    return float(wins / n_runs)


# =============================================================================
# 4. DUAL-HEAD NESTED FITTER (EXPLICIT HARDWARE MODE — ZERO SILENT MLP DROP!)
# =============================================================================
class Stage2DualHeadBase:
    """Single directional head (Long or Short) trained strictly inside a split's 6 training years.

    Hardware modes (pre-registered, zero silent fallback):
      - `a100_gpu`: L2 Logistic Regression + LightGBM + PyTorch CUDA ResMLP (HARD STOP without CUDA!)
      - `train2_cpu`: L2 Logistic Regression + LightGBM (CPU ensemble, NO MLP)
    Feature ranking: LightGBM split-gain importance on inner `feat_splits` (L2 coef magnitude fallback
    only in synthetic laptop verification when LightGBM is absent).
    Calibration & threshold selection run strictly on disjoint inner `cal_splits`!
    """

    def __init__(
        self,
        top_k: int = 48,
        seed: int = 42,
        hardware: str = "train2_cpu",
        allow_numpy_fallback: bool = False,
    ):
        self.top_k = top_k
        self.seed = seed
        self.hardware = hardware
        self.allow_numpy_fallback = allow_numpy_fallback
        self.sel_idx_: List[int] = []
        self.mu_: Optional[np.ndarray] = None
        self.sd_: Optional[np.ndarray] = None
        self.models_: List[Tuple[str, Any, float]] = []
        self.cal_: Optional[_NumpyL2LogReg] = None

    def _std(self, X: np.ndarray, fit: bool = False) -> np.ndarray:
        if fit:
            self.mu_ = np.nanmean(X, axis=0)
            self.sd_ = np.nanstd(X, axis=0)
            self.sd_ = np.where(self.sd_ > 1e-8, self.sd_, 1.0)
        return np.nan_to_num((X - self.mu_) / self.sd_, nan=0.0, posinf=5.0, neginf=-5.0)

    def _mlp_name(self) -> str:
        """PATCH2: ensemble member name records where the ResMLP was trained."""
        return "a100_cuda_resmlp" if self.hardware == "a100_gpu" else "cpu_resmlp"

    def _fit_torch_mlp(self, Xs: np.ndarray, y: np.ndarray, w: np.ndarray) -> Any:
        """Fit the Residual MLP. NEVER returns None when hardware is in MLP_HARDWARE.
        a100_gpu -> CUDA (hard stop without it); train2_cpu_mlp (PATCH2) -> the identical network and training on the CPU."""
        if self.hardware not in MLP_HARDWARE:
            return None
        import torch  # type: ignore
        import torch.nn as nn  # type: ignore

        if self.hardware == "a100_gpu":
            if not torch.cuda.is_available():
                raise RuntimeError("HARD STOP: CUDA unavailable inside _fit_torch_mlp under --hardware a100_gpu.")
            device = torch.device("cuda")
        else:
            device = torch.device("cpu")
            torch.set_num_threads(max(1, os.cpu_count() or 1))
        torch.manual_seed(self.seed)

        # PATCH3 (Claude, after Antigravity's review): the network class is built by the module-level _resmlp_class()
        # (same layers, same creation order, so the same seeded initial weights) and returned inside the module-level,
        # picklable _TorchMLPWrapper, so save_frozen_model() can pickle the frozen model.
        net = _resmlp_class()(Xs.shape[1]).to(device)
        opt = torch.optim.AdamW(net.parameters(), lr=1e-3, weight_decay=3e-2)
        loss_fn = nn.BCEWithLogitsLoss(reduction="none")
        xt = torch.tensor(Xs, dtype=torch.float32, device=device)
        yt = torch.tensor(y, dtype=torch.float32, device=device)
        wt = torch.tensor(w / np.mean(w), dtype=torch.float32, device=device)
        bs = 2048
        n = len(y)
        net.train()
        for _ in range(18):
            perm = torch.randperm(n, device=device)
            for s in range(0, n, bs):
                bi = perm[s:s + bs]
                opt.zero_grad()
                loss = (loss_fn(net(xt[bi]), yt[bi]) * wt[bi]).mean()
                loss.backward()
                opt.step()
        net.eval()
        return _TorchMLPWrapper(net, device, int(Xs.shape[1]))

    def fit(
        self,
        X_tr: np.ndarray,
        y_tr: np.ndarray,
        w_tr: np.ndarray,
        yrs_tr: np.ndarray,
        day_idx_tr: np.ndarray,
    ) -> Tuple["Stage2DualHeadBase", np.ndarray]:
        """Fit strictly inside training split; returns (self, inner_cal_oof_probs)."""
        n_tr, n_feat = X_tr.shape
        # 1. Mechanical >40% NaN / zero-var drop strictly on training split
        valid_cols = [
            j for j in range(n_feat)
            if np.mean(np.isnan(X_tr[:, j])) <= MAX_NAN_SHARE_FIT and np.nanstd(X_tr[:, j]) > 1e-8
        ]
        if not valid_cols:
            valid_cols = list(range(min(10, n_feat)))

        # 2. Inner purged + embargoed year-folds (E_inner = 1 session)
        uniq_yrs = sorted(set(yrs_tr))
        inner_splits = []
        for uy in uniq_yrs:
            te_i = np.where(yrs_tr == uy)[0]
            tr_raw = np.where(yrs_tr != uy)[0]
            if len(te_i) == 0 or len(tr_raw) == 0:
                continue
            ys, ye = int(day_idx_tr[te_i].min()), int(day_idx_tr[te_i].max())
            ok = (day_idx_tr[tr_raw] > ye + 1) | (day_idx_tr[tr_raw] < ys)
            tr_i = tr_raw[ok]
            if len(tr_i) >= 50 and len(np.unique(y_tr[tr_i])) >= 2:
                inner_splits.append((tr_i, te_i))

        # Disjoint feature-ranking folds vs Platt/threshold calibration folds
        mid = max(1, len(inner_splits) // 2)
        feat_splits = inner_splits[:mid]
        cal_splits = inner_splits[mid:] if len(inner_splits) >= 2 else inner_splits

        # 3. Inner feature selection on feat_splits (LightGBM split-gain importance; L2 coef magnitude fallback)
        if len(valid_cols) > self.top_k and feat_splits:
            try:
                import lightgbm as lgb  # type: ignore

                imp = np.zeros(len(valid_cols), dtype=float)
                for tr_i, _ in feat_splits:
                    gbm = lgb.LGBMClassifier(
                        n_estimators=120, max_depth=4, num_leaves=15, learning_rate=0.05,
                        min_child_samples=max(50, int(0.005 * len(tr_i))), subsample=0.8,
                        colsample_bytree=0.5, reg_alpha=2.0, reg_lambda=10.0,
                        random_state=self.seed, n_jobs=-1, verbose=-1,
                    )
                    gbm.fit(X_tr[tr_i][:, valid_cols], y_tr[tr_i], sample_weight=w_tr[tr_i])
                    imp += gbm.booster_.feature_importance(importance_type="gain")
                self.sel_idx_ = [valid_cols[i] for i in np.argsort(-imp)[:self.top_k]]
            except Exception:
                if not self.allow_numpy_fallback:
                    raise
                Xsub = self._std(X_tr[:, valid_cols], fit=True)
                imp = np.zeros(len(valid_cols), dtype=float)
                for tr_i, _ in feat_splits:
                    clf = _NumpyL2LogReg(l2=10.0, steps=100).fit(Xsub[tr_i], y_tr[tr_i], w_tr[tr_i])
                    imp += np.abs(clf.w_)
                self.sel_idx_ = [valid_cols[i] for i in np.argsort(-imp)[:self.top_k]]
        else:
            self.sel_idx_ = valid_cols[:self.top_k]

        # 4. Fit ensemble models + inner OOF Platt calibration strictly on cal_splits
        Xs = self._std(X_tr[:, self.sel_idx_], fit=True)
        oof_p = np.full(n_tr, np.nan, dtype=float)

        def _make_base_models():
            ms = []
            try:
                from sklearn.linear_model import LogisticRegression
                ms.append(("l2_logreg", LogisticRegression(C=0.1, max_iter=500, random_state=self.seed)))
            except Exception:
                if not self.allow_numpy_fallback:
                    raise
                ms.append(("numpy_l2", _NumpyL2LogReg(l2=10.0, steps=150)))
            try:
                import lightgbm as lgb  # type: ignore
                ms.append(("lgbm", lgb.LGBMClassifier(
                    n_estimators=250, max_depth=4, num_leaves=15, learning_rate=0.03,
                    min_child_samples=max(80, int(0.005 * n_tr)), subsample=0.8,
                    colsample_bytree=0.6, reg_alpha=2.0, reg_lambda=10.0,
                    random_state=self.seed, n_jobs=-1, verbose=-1,
                )))
            except Exception:
                if not self.allow_numpy_fallback:
                    raise
            return ms

        model_lls: Dict[str, List[float]] = {}
        for tr_i, te_i in cal_splits:
            fold_preds = []
            for nm, clf in _make_base_models():
                clf.fit(Xs[tr_i], y_tr[tr_i], sample_weight=w_tr[tr_i])
                p = np.clip(clf.predict_proba(Xs[te_i])[:, 1], 1e-6, 1.0 - 1e-6)
                ll = float(-np.average(y_tr[te_i] * np.log(p) + (1 - y_tr[te_i]) * np.log(1 - p), weights=w_tr[te_i]))
                model_lls.setdefault(nm, []).append(ll)
                fold_preds.append(p)
            if self.hardware in MLP_HARDWARE:
                mlp_f = self._fit_torch_mlp(Xs[tr_i], y_tr[tr_i], w_tr[tr_i])
                p_m = np.clip(mlp_f.predict_proba(Xs[te_i])[:, 1], 1e-6, 1.0 - 1e-6)
                ll_m = float(-np.average(y_tr[te_i] * np.log(p_m) + (1 - y_tr[te_i]) * np.log(1 - p_m), weights=w_tr[te_i]))
                model_lls.setdefault(self._mlp_name(), []).append(ll_m)
                fold_preds.append(p_m)
            if fold_preds:
                oof_p[te_i] = np.mean(fold_preds, axis=0)

        # Fit final models on full training split
        self.models_ = []
        for nm, clf in _make_base_models():
            clf.fit(Xs, y_tr, sample_weight=w_tr)
            wt = 1.0 / max(float(np.mean(model_lls.get(nm, [0.7]))), 1e-3)
            self.models_.append((nm, clf, wt))

        if self.hardware in MLP_HARDWARE:
            mlp = self._fit_torch_mlp(Xs, y_tr, w_tr)
            wt_m = 1.0 / max(float(np.mean(model_lls.get(self._mlp_name(), [0.7]))), 1e-3)
            self.models_.append((self._mlp_name(), mlp, wt_m))

        tot_w = sum(wt for _, _, wt in self.models_)
        self.models_ = [(nm, m, wt / tot_w) for nm, m, wt in self.models_]

        # Platt calibration strictly on cal_splits OOF predictions
        ok_oof = np.isfinite(oof_p)
        if ok_oof.sum() >= 30 and len(np.unique(y_tr[ok_oof])) >= 2:
            pc = np.clip(oof_p[ok_oof], 1e-5, 1.0 - 1e-5)
            logits = np.log(pc / (1.0 - pc))
            self.cal_ = _NumpyL2LogReg(l2=1.0, steps=200).fit(logits[:, None], y_tr[ok_oof], w_tr[ok_oof])
            oof_p[ok_oof] = self.cal_.predict_proba(logits[:, None])[:, 1]
        return self, oof_p

    def predict_proba(self, X_raw: np.ndarray) -> np.ndarray:
        Xs = self._std(X_raw[:, self.sel_idx_], fit=False)
        p = np.zeros(len(Xs), dtype=float)
        for _, m, wt in self.models_:
            p += wt * m.predict_proba(Xs)[:, 1]
        if self.cal_ is None:
            return p
        pc = np.clip(p, 1e-5, 1.0 - 1e-5)
        logits = np.log(pc / (1.0 - pc))
        return self.cal_.predict_proba(logits[:, None])[:, 1]


class NestedStage2DualModel:
    """Nested dual-head (Long + Short vs CASH) Stage-2 model with per-split CausalStickyHMM."""

    def __init__(
        self,
        top_k: int = 48,
        seed: int = 42,
        hardware: str = "train2_cpu",
        allow_numpy_fallback: bool = False,
    ):
        self.top_k = top_k
        self.seed = seed
        self.hardware = hardware
        self.allow_numpy_fallback = allow_numpy_fallback
        self.hmm_: Optional[CausalStickyHMM] = None
        self.hmm_cols_: List[str] = []
        self.head_long_: Optional[Stage2DualHeadBase] = None
        self.head_short_: Optional[Stage2DualHeadBase] = None
        self.best_thr_: float = 0.55

    def _hmm_features(self, day569: pd.DataFrame, ev_dates: np.ndarray, fit_years: Optional[Set[str]] = None) -> np.ndarray:
        cols = [c for c in HMM_BASE_COLS if c in day569.columns]
        if fit_years is not None:
            self.hmm_cols_ = cols
            X_d = day569[cols].values.astype(float)
            m_tr = np.isin(np.array([str(d)[:4] for d in day569.index]), list(fit_years))
            self.hmm_ = CausalStickyHMM(n_states=3, sticky_kappa=10.0, n_iter=25, seed=self.seed).fit(X_d[m_tr])
        assert self.hmm_ is not None
        p_d, ent_d = self.hmm_.filter_causal(day569[self.hmm_cols_].values.astype(float))
        tbl = pd.DataFrame(dict(P0=p_d[:, 0], P1=p_d[:, 1], P2=p_d[:, 2], H=ent_d), index=day569.index)
        return tbl.reindex(ev_dates).values.astype(float)

    def fit_nested(
        self,
        X_tr_raw: np.ndarray,
        ev_tr: pd.DataFrame,
        day569: pd.DataFrame,
        thr_grid: Tuple[float, ...] = STAGE2_THR_GRID,
    ) -> "NestedStage2DualModel":
        yrs_tr = ev_tr["date"].str[:4].values
        tr_years_set = set(yrs_tr)
        hmm_tr = self._hmm_features(day569, ev_tr["date"].values, fit_years=tr_years_set)
        X_tr = np.hstack([X_tr_raw, hmm_tr])

        # Minute-resolution AFML uniqueness weights strictly on training split
        w_l, _ = compute_uniqueness_weights(ev_tr["g_t0"].values, ev_tr["g_t1"].values, ev_tr["long_net_ret"].values)
        w_s, _ = compute_uniqueness_weights(ev_tr["g_t0"].values, ev_tr["g_t1"].values, ev_tr["short_net_ret"].values)
        d_idx_tr = ev_tr["day_idx"].values.astype(int)

        self.head_long_, oof_l = Stage2DualHeadBase(
            self.top_k, self.seed, self.hardware, self.allow_numpy_fallback
        ).fit(X_tr, ev_tr["y_long"].values, w_l, yrs_tr, d_idx_tr)
        self.head_short_, oof_s = Stage2DualHeadBase(
            self.top_k, self.seed + 100, self.hardware, self.allow_numpy_fallback
        ).fit(X_tr, ev_tr["y_short"].values, w_s, yrs_tr, d_idx_tr)

        # Pick probability threshold strictly on inner OOF calibration predictions inside training years
        valid = np.isfinite(oof_l) & np.isfinite(oof_s)
        if valid.sum() >= 50:
            p_l, p_s = oof_l[valid], oof_s[valid]
            r_l, r_s = ev_tr["long_net_ret"].values[valid], ev_tr["short_net_ret"].values[valid]
            p_best = np.maximum(p_l, p_s)
            p_diff = np.abs(p_l - p_s)
            is_long = p_l >= p_s
            best_sc = -np.inf
            for thr in thr_grid:
                act = (p_best >= thr) & (p_diff >= DIR_MARGIN)
                if act.sum() >= 30:
                    rets = np.where(is_long[act], r_l[act], r_s[act])
                    sc = float(np.mean(rets))
                    if sc > best_sc:
                        best_sc = sc
                        self.best_thr_ = thr
        return self

    def predict_actions(self, X_raw: np.ndarray, ev_dates: np.ndarray, day569: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
        hmm_f = self._hmm_features(day569, ev_dates, fit_years=None)
        X = np.hstack([X_raw, hmm_f])
        p_l = self.head_long_.predict_proba(X)
        p_s = self.head_short_.predict_proba(X)
        return p_l, p_s


# =============================================================================
# 5. FAST STRIDED MATRIX LOADER (READS ONLY DECISION MINUTES + ROW 569)
# =============================================================================
def load_stage2_strided_matrix(
    wave1a_root: str,
    wave1b_dir: str,
    wave1b_extra_dir: str,
    exclude_csv: str,
    stride: int = 5,
    cut: str = "2023-12-31",
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, List[str]]:
    """Load row 569 + strided decision minutes across all 1,000 features; return (row569, base_all, feat_strided, cols_926)."""
    if cut > "2023-12-31":
        raise ValueError(f"SEAL VIOLATION: cut={cut} > 2023-12-31")
    target_mins = {569} | set(range(574, 955, stride))
    years = [str(y) for y in range(2016, 2024) if f"{y}-01-01" <= cut]

    base_parts = [
        pd.read_parquet(os.path.join(wave1a_root, "base", f"{y}.parquet"))
        for y in years
        if os.path.exists(os.path.join(wave1a_root, "base", f"{y}.parquet"))
    ]
    base_all = pd.concat(base_parts, ignore_index=True)
    base_all["date"] = base_all["date"].astype(str).str[:10]
    base_all["minute"] = base_all["minute"].astype(np.int16)
    if base_all["date"].max() > "2023-12-31":
        raise ValueError("SEAL VIOLATION in base block")
    base_all = base_all[base_all["date"] <= cut].reset_index(drop=True)

    blocks = ("base", "L1", "L2", "L3a", "L4", "L3b", "L3c", "L4s")
    merged = None
    for b in blocks:
        bdir = os.path.join(wave1a_root, b)
        if not os.path.isdir(bdir):
            continue
        parts = []
        for y in years:
            p = os.path.join(bdir, f"{y}.parquet")
            if not os.path.exists(p):
                continue
            d = pd.read_parquet(p)
            d["date"] = d["date"].astype(str).str[:10]
            d["minute"] = d["minute"].astype(np.int16)
            parts.append(d[(d["date"] <= cut) & (d["minute"].isin(target_mins))])
        dfb = pd.concat(parts, ignore_index=True)
        if merged is None:
            merged = dfb
        else:
            drop_k = [c for c in ("date", "minute", "t", "asof") if c in dfb.columns]
            merged = pd.concat([merged, dfb.drop(columns=drop_k)], axis=1)

    for extra_dir in (wave1b_dir, wave1b_extra_dir):
        if not extra_dir or not os.path.isdir(extra_dir):
            continue
        parts = []
        for y in years:
            p = os.path.join(extra_dir, f"{y}.parquet")
            if not os.path.exists(p):
                continue
            d = pd.read_parquet(p)
            d["date"] = d["date"].astype(str).str[:10]
            d["minute"] = d["minute"].astype(np.int16)
            parts.append(d[(d["date"] <= cut) & (d["minute"].isin(target_mins))])
        dx = pd.concat(parts, ignore_index=True)
        overlap = [c for c in dx.columns if c in merged.columns and c not in ("date", "minute")]
        if overlap:
            dx = dx.drop(columns=overlap)
        assert (
            len(merged) == len(dx)
            and (merged["date"].values == dx["date"].values).all()
            and (merged["minute"].values == dx["minute"].values).all()
        )
        merged = pd.concat([merged, dx.drop(columns=["date", "minute"])], axis=1)

    excl_set = set(pd.read_csv(exclude_csv)["column"].astype(str).str.strip())
    bad_toks = ("target_", "o30", "o60", "fwd_", "future_", "next_", "outcome")
    all_1000 = [
        c for c in merged.columns
        if c not in ("date", "minute", "t", "asof")
        and not any(tok in c.lower() for tok in bad_toks)
        and np.issubdtype(merged[c].dtype, np.number)
    ]
    learner_cols = [c for c in all_1000 if c not in excl_set]
    row569 = merged[merged["minute"] == 569].set_index("date").sort_index()
    feat_strided = merged[merged["minute"] >= 574].reset_index(drop=True)
    return row569, base_all, feat_strided, learner_cols


# =============================================================================
# 6. END-TO-END STAGE 2 RUNNER (28 SPLITS -> 7 PATHS -> REPLAY -> GATES -> FREEZE)
# =============================================================================
def run_stage2_driver(args) -> None:
    t0 = time.time()
    # Hard pre-flight guards BEFORE loading or scoring anything!
    if args.hardware is None:
        raise ValueError(
            "HARD STOP: --hardware must be explicitly specified ('a100_gpu', 'train2_cpu' or 'train2_cpu_mlp') per owner choice."
        )
    validate_hardware_mode(args.hardware, strict_run=True)
    if not args.stage1_summary:
        raise ValueError(
            "HARD STOP: --stage1-summary (path to stage1_filter_summary_v1.json) is required for joint Holm family m=3."
        )
    p_s1_b, p_s1_e, s1_trials = load_stage1_holm_pvalues(args.stage1_summary)

    panel_p, daily_p, vix_p, div_p = resolve_market_paths(args)
    out_dir = os.path.expanduser(args.out)
    os.makedirs(out_dir, exist_ok=True)

    ens_desc = {"a100_gpu": "L2 LogReg + LightGBM + PyTorch CUDA ResMLP",
                "train2_cpu_mlp": "L2 LogReg + LightGBM + PyTorch ResMLP on CPU (PATCH2)",
                "train2_cpu": "L2 LogReg + LightGBM (CPU)"}[args.hardware]
    print("=" * 112)
    print(f"STAGE 2 MINUTE-BY-MINUTE L1-L9 RUNNER | hardware={args.hardware} ({ens_desc})")
    print(f"Design (frozen): stride={args.stride}m, H={args.horizon}m, SL={args.k_sl}x, TP={args.k_tp}x, top_k={args.top_k}, margin={DIR_MARGIN}")
    print(f"Holm family (m=3): Stage-1 B (p={p_s1_b:.5f}), Stage-1 E (p={p_s1_e:.5f}), Stage-2 | 2024+ HOLDOUTS SEALED")
    print("=" * 112)

    W = load_market_world(cut="2023-12-31", panel_path=panel_p, daily_path=daily_p, vix_path=vix_p, div_path=div_p)
    cal_prov = CalibrationFeatureProvider(W)
    eng = MinuteReplayEngine(W, cal_prov)

    row569, base_all, feat_strided, learner_cols = load_stage2_strided_matrix(
        os.path.expanduser(args.wave1a),
        os.path.expanduser(args.wave1b),
        os.path.expanduser(args.wave1b_extra),
        os.path.expanduser(args.exclude_csv),
        stride=args.stride,
        cut="2023-12-31",
    )
    print(f"Loaded Stage 2 matrix: {len(feat_strided):,} strided rows x {len(learner_cols)} learner cols")

    # Path-0 engine with real L1-L4 matrix snapshots for complete L1->L9 journaling
    p0_prov = StridedMatrixSnapshotProvider(W, row569, feat_strided, cal_prov)
    eng_path0 = MinuteReplayEngine(W, p0_prov)

    ev_df = build_stage2_triple_barrier_events(
        W, base_all, stride=args.stride, horizon_min=args.horizon, k_sl=args.k_sl, k_tp=args.k_tp
    )
    feat_idx = feat_strided.set_index(["date", "minute"])
    ev_keys = list(zip(ev_df["date"].values, ev_df["minute"].values))
    X_ev = feat_idx.reindex(ev_keys)[learner_cols].values.astype(np.float32)
    print(f"Built Dual Triple-Barrier dataset: {len(ev_df):,} decision minutes | X shape={X_ev.shape}")

    # Look-ahead check on event construction (cut 2020-12-31 vs full <= 2020-12-23)
    W_cut = load_market_world(cut="2020-12-31", panel_path=panel_p, daily_path=daily_p, vix_path=vix_p, div_path=div_p)
    base_cut = base_all[base_all["date"] <= "2020-12-31"].reset_index(drop=True)
    ev_cut = build_stage2_triple_barrier_events(
        W_cut, base_cut, stride=args.stride, horizon_min=args.horizon, k_sl=args.k_sl, k_tp=args.k_tp
    )
    a_la = ev_df[ev_df["date"] <= "2020-12-23"][["date", "minute", "entry_px", "long_net_ret", "short_net_ret"]].reset_index(drop=True)
    b_la = ev_cut[ev_cut["date"] <= "2020-12-23"][["date", "minute", "entry_px", "long_net_ret", "short_net_ret"]].reset_index(drop=True)
    assert len(a_la) == len(b_la) and np.allclose(
        a_la[["entry_px", "long_net_ret", "short_net_ret"]].values,
        b_la[["entry_px", "long_net_ret", "short_net_ret"]].values,
        atol=1e-9,
    )
    print(f"Look-ahead check (cut 2020-12-31, {len(a_la):,} events <= 2020-12-23): PASS (0 diffs)")

    # Year bounds & 28 nested CPCV splits
    year_bounds: Dict[int, Tuple[int, int]] = {}
    for yi, y in enumerate(ALL_YEARS):
        idxs = np.where(W.yr == y)[0]
        if len(idxs):
            year_bounds[yi] = (int(idxs[0]), int(idxs[-1]))
    yrs_ev = ev_df["date"].str[:4].values
    t0_d = ev_df["day_idx"].values.astype(int)
    t1_d = t0_d.copy()  # Strictly intraday -> exit same day
    splits, k8_paths = build_k8_paths()

    # PATCH1 (Claude, 22 Nov 2026): crash-recovery checkpoint of the 28 split predictions. Written right after the
    # fits, before any replay or output file; read only by --resume-checkpoint (never summarised or inspected).
    ckpt_design = dict(stride=args.stride, horizon=args.horizon, k_sl=args.k_sl, k_tp=args.k_tp, top_k=args.top_k,
                       seed=args.seed, hardware=args.hardware, n_events=int(len(ev_df)),
                       event_keys_sha256=hashlib.sha256("|".join(f"{d}:{m}" for d, m in ev_keys).encode()).hexdigest(),
                       learner_cols_sha256=hashlib.sha256("|".join(learner_cols).encode()).hexdigest())  # PATCH3
    split_oos: Dict[Tuple[int, int], Tuple[np.ndarray, np.ndarray, np.ndarray, float]] = {}
    if args.resume_checkpoint:
        with open(os.path.expanduser(args.resume_checkpoint), "rb") as fh:
            ck = pickle.load(fh)
        if ck.get("design") != ckpt_design:
            raise ValueError(f"HARD STOP: checkpoint design {ck.get('design')} != this run {ckpt_design}")
        split_oos = ck["split_oos"]
        assert sorted(split_oos) == sorted(splits), "HARD STOP: checkpoint does not hold all 28 splits"
        print(f"  Resumed the 28 split predictions from {args.resume_checkpoint} (no refit; same design, same events)")
    else:
        for sp_idx, sp in enumerate(splits):
            tr_m, te_m, _ = calendar_year_cpcv_masks(yrs_ev, t0_d, t1_d, sp, year_bounds)
            mdl = NestedStage2DualModel(
                top_k=args.top_k, seed=args.seed + sp_idx, hardware=args.hardware, allow_numpy_fallback=False
            )
            mdl.fit_nested(X_ev[tr_m], ev_df.iloc[tr_m].reset_index(drop=True), row569, thr_grid=STAGE2_THR_GRID)
            p_l, p_s = mdl.predict_actions(X_ev[te_m], ev_df["date"].values[te_m], row569)
            split_oos[sp] = (np.where(te_m)[0], p_l, p_s, mdl.best_thr_)
            print(f"  Split {sp_idx+1:2d}/28 test=({ALL_YEARS[sp[0]]},{ALL_YEARS[sp[1]]}) done | thr={mdl.best_thr_:.2f}")
        ckpt_path = os.path.join(out_dir, "checkpoint_split_oos_v1.pkl")
        with open(ckpt_path, "wb") as fh:
            pickle.dump(dict(design=ckpt_design, split_oos=split_oos), fh)
        print(f"  Saved crash-recovery checkpoint of the 28 split predictions -> {ckpt_path}")

    # Replay all 7 complete disjoint 2016-23 OOS paths with FULL decision journaling!
    path_blotters, path_daily_pnl, path_daily_ret, path_mean_net, path_total_pnl = [], [], [], [], []
    all_path_decision_dfs: List[pd.DataFrame] = []
    dates_arr = ev_df["date"].values
    mins_arr = ev_df["minute"].values.astype(int)

    for p_idx, pairs in enumerate(k8_paths):
        act_map: Dict[Tuple[str, int], Tuple[int, float]] = {}
        pred_map: Dict[Tuple[str, int], Tuple[float, float, float]] = {}
        for sp in pairs:
            te_idx, p_l, p_s, thr = split_oos[sp]
            p_best = np.maximum(p_l, p_s)
            p_diff = np.abs(p_l - p_s)
            fire = (p_best >= thr) & (p_diff >= DIR_MARGIN)
            for k in range(len(te_idx)):
                g_i = te_idx[k]
                dm = (str(dates_arr[g_i]), int(mins_arr[g_i]))
                pred_map[dm] = (float(p_l[k]), float(p_s[k]), float(thr))
                if fire[k]:
                    side = 1 if p_l[k] >= p_s[k] else -1
                    act_map[dm] = (side, float(p_best[k]))

        pol = Stage2MinutePolicy(
            f"Stage2_PATH_{p_idx}",
            act_map,
            horizon_min=args.horizon,
            k_sl=args.k_sl,
            k_tp=args.k_tp,
            pred_by_dm=pred_map,
        )
        if p_idx == 0:
            # Path 0: full L1-L9 engine journal for EVERY decision minute + every ENTER/EXIT/SKIP/QUEUE!
            res = eng_path0.run(
                pol,
                account_mode=True,
                record_all_decisions=True,
                journal_decision_minutes=set(pred_map.keys()),
            )
            p0_journal_path = os.path.join(out_dir, "stage2_path0_journal_L1_L9_v1.parquet")
            parquet_safe(res.journal).to_parquet(p0_journal_path, index=False)
            print(f"Saved Path-0 full L1-L9 engine journal: {len(res.journal):,} rows -> {p0_journal_path}")
        else:
            res = eng.run(pol, account_mode=True, record_all_decisions=True)

        dec_df = assemble_path_decision_log(p_idx, pred_map, pol, res.journal)
        all_path_decision_dfs.append(dec_df)

        bl = res.blotter.copy()
        bl["path_id"] = p_idx
        path_blotters.append(bl)
        eq_s = pd.Series(res.daily_equity[W.start_idx:]).ffill().fillna(CAP0).values
        path_daily_pnl.append(np.r_[eq_s[0] - CAP0, np.diff(eq_s)])
        path_daily_ret.append(np.r_[(eq_s[0] - CAP0) / CAP0, np.diff(eq_s) / eq_s[:-1]])
        path_mean_net.append(float(bl["pnl_usd"].mean()) if len(bl) else 0.0)
        path_total_pnl.append(float(eq_s[-1] - CAP0))

    # Save every decision minute across ALL 7 paths (date, minute, p_long, p_short, thr, action, reason)
    all7_dec_df = pd.concat(all_path_decision_dfs, ignore_index=True)
    all7_dec_path = os.path.join(out_dir, "stage2_all7paths_decisions_v1.parquet")
    parquet_safe(all7_dec_df).to_parquet(all7_dec_path, index=False)
    print(f"Saved all-7-paths decision journal: {len(all7_dec_df):,} rows -> {all7_dec_path}")

    # Fixed-threshold Path-0 replays across STAGE2_THR_GRID for CSCV PBO & DSR V_sr
    cfg_daily_rets = []
    for thr in STAGE2_THR_GRID:
        amap: Dict[Tuple[str, int], Tuple[int, float]] = {}
        for sp in k8_paths[0]:
            te_idx, p_l, p_s, _ = split_oos[sp]
            p_best = np.maximum(p_l, p_s)
            fire = (p_best >= thr) & (np.abs(p_l - p_s) >= DIR_MARGIN)
            for k in np.where(fire)[0]:
                g_i = te_idx[k]
                amap[(str(dates_arr[g_i]), int(mins_arr[g_i]))] = (1 if p_l[k] >= p_s[k] else -1, float(p_best[k]))
        pol_t = Stage2MinutePolicy(f"Stage2_THR_{thr}", amap, horizon_min=args.horizon, k_sl=args.k_sl, k_tp=args.k_tp)
        res_t = eng.run(pol_t, account_mode=True, record_all_decisions=True)
        eq_t = pd.Series(res_t.daily_equity[W.start_idx:]).ffill().fillna(CAP0).values
        cfg_daily_rets.append(np.r_[(eq_t[0] - CAP0) / CAP0, np.diff(eq_t) / eq_t[:-1]])

    # Gates & Diagnostics
    pooled_bl = pd.concat(path_blotters, ignore_index=True) if any(len(b) for b in path_blotters) else pd.DataFrame()
    pooled_daily_pnl = np.mean(np.vstack(path_daily_pnl), axis=0)
    pooled_daily_ret = np.mean(np.vstack(path_daily_ret), axis=0)

    paths_pos = int(sum(m > 0.0 for m in path_mean_net))
    t_cl, p_cl, n_day_cl = (
        day_clustered_one_sided_p(
            pooled_bl["entry_date"].values,
            pooled_bl["pnl_usd"].values,
            path_ids=pooled_bl["path_id"].values,
        )
        if len(pooled_bl)
        else (float("nan"), 1.0, 0)
    )

    # Joint Holm-Bonferroni family m = 3: {Stage-1 B, Stage-1 E, Stage-2}
    holm_labels = ["Stage1_B", "Stage1_E", "Stage2_Minute"]
    holm_raw = [p_s1_b, p_s1_e, p_cl]
    holm_out = holm_bonferroni(holm_raw, alpha=0.05)
    hb_adj, hb_pass = holm_out[2]
    holm_table = [
        dict(model=lbl, raw_p=round(rp, 5), holm_adj_p=round(adj, 5), pass_5pct=bool(ok))
        for lbl, rp, (adj, ok) in zip(holm_labels, holm_raw, holm_out)
    ]

    # Gate 2: Matched 8,000-run random entry-minute benchmark (same annual count + long/short mix)
    counts_ys: Dict[Tuple[str, int], int] = {}
    for yr in ALL_YEARS:
        for sd in (1, -1):
            cnts = [int(((b["entry_date"].str[:4] == yr) & (b["side_num"] == sd)).sum()) if len(b) else 0 for b in path_blotters]
            counts_ys[(yr, sd)] = int(round(float(np.mean(cnts))))
    monkey_pct = matched_random_minute_benchmark(
        ev_df, counts_ys, float(np.mean(path_total_pnl)), W, k_sl=args.k_sl, n_runs=args.random_runs, seed=args.seed + 77
    )

    # Gate 3: Bootstrap
    boot_p_neg, boot_dd95 = bootstrap_daily_pnl_prob_neg(pooled_daily_pnl, n_boot=2500, seed=args.seed + 88)

    # Trial ledger & DSR (strict N = 428,546 + Stage-1 trials + Stage-2 threshold grid)
    prior_n = max(int(args.prior_trials), s1_trials)
    n_strict = STRICT_LEDGER_BASE + prior_n + len(STAGE2_THR_GRID)
    cfg_srs = [r.mean() / r.std() for r in cfg_daily_rets if r.std() > 0]
    var_sr = float(np.var(cfg_srs)) if len(cfg_srs) > 1 else 0.0
    psr, dsr_strict = deflated_sharpe_ratio(pooled_daily_ret, n_trials=n_strict, trial_sr_var=var_sr)
    pbo = cscv_pbo(np.column_stack(cfg_daily_rets), n_blocks=16)
    conc = hhi_and_concentration(pooled_daily_pnl)
    cost_spd = carver_cost_speed(path_blotters[0], path_daily_ret[0])

    # Freeze once on all 2016-23
    frozen_mdl = NestedStage2DualModel(
        top_k=args.top_k, seed=args.seed, hardware=args.hardware, allow_numpy_fallback=False
    ).fit_nested(X_ev, ev_df, row569, thr_grid=STAGE2_THR_GRID)
    ensemble_members = [nm for nm, _, _ in frozen_mdl.head_long_.models_]
    pkl_p, sha_h = save_frozen_model(
        dict(model=frozen_mdl, learner_cols=learner_cols),
        dict(
            stage=2,
            hardware=args.hardware,
            ensemble_members=ensemble_members,
            stride=args.stride,
            horizon=args.horizon,
            k_sl=args.k_sl,
            k_tp=args.k_tp,
            top_k=args.top_k,
            dir_margin=DIR_MARGIN,
            thr_grid=list(STAGE2_THR_GRID),
            frozen_thr=frozen_mdl.best_thr_,
            strict_N=n_strict,
        ),
        out_dir,
        "stage2_minute_L1_L9",
    )

    path_blotters[0].to_csv(os.path.join(out_dir, "stage2_path0_blotter_v1.csv"), index=False)
    pooled_bl.to_csv(os.path.join(out_dir, "stage2_all7paths_blotter_v1.csv"), index=False)

    g1 = (paths_pos >= 5) and hb_pass
    g2 = (100.0 * monkey_pct) >= 90.0
    g3 = boot_p_neg < 0.05
    summary = dict(
        elapsed_s=round(time.time() - t0, 1),
        hardware=args.hardware,
        ensemble_members=ensemble_members,
        paths_positive=paths_pos,
        path_total_pnl_usd=[round(x, 2) for x in path_total_pnl],
        pooled_day_clustered_t=round(t_cl, 3) if np.isfinite(t_cl) else None,
        pooled_day_clustered_p=round(p_cl, 5),
        holm_family_m=3,
        holm_family=holm_table,
        holm_adj_p=round(hb_adj, 5),
        holm_pass_5pct=bool(hb_pass),
        random_8k_beats_pct=round(100.0 * monkey_pct, 2),
        bootstrap_p_neg=round(boot_p_neg, 4),
        bootstrap_dd95_pct=round(boot_dd95, 2),
        OVERALL_PASS=bool(g1 and g2 and g3),
        pbo_cscv=round(pbo, 3) if np.isfinite(pbo) else None,
        psr=round(psr, 3) if np.isfinite(psr) else None,
        dsr_strict=round(dsr_strict, 3) if np.isfinite(dsr_strict) else None,
        strict_N=n_strict,
        hhi_pos=round(conc["hhi_pos"], 4) if np.isfinite(conc["hhi_pos"]) else None,
        hhi_neg=round(conc["hhi_neg"], 4) if np.isfinite(conc["hhi_neg"]) else None,
        total_pnl=round(conc["total_pnl"], 2),
        total_ex_2best=round(conc["total_ex_2best"], 2),
        carver_cost_speed=cost_spd,
        all7paths_decisions_file=all7_dec_path,
        all7paths_decisions_rows=int(len(all7_dec_df)),
        path0_journal_file=p0_journal_path,
        frozen_sha256=sha_h,
        frozen_bundle=pkl_p,
        first_10_trades_path0=path_blotters[0].head(10).to_dict(orient="records") if len(path_blotters[0]) else [],
    )
    with open(os.path.join(out_dir, "stage2_summary_v1.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, default=str)
    print(json.dumps(summary, indent=2, default=str))


# =============================================================================
# 7. SYNTHETIC & MECHANICAL STAGE-2 COMPLIANCE SELF-CHECK (ZERO REAL OUTCOMES!)
# =============================================================================
def verify_stage2_compliance(args) -> None:
    print("=" * 112)
    print("STAGE 2 COMPLIANCE & PARITY CHECK (ZERO REAL STRATEGY OUTCOMES SCORED)")
    print("=" * 112)
    panel_p, daily_p, vix_p, div_p = resolve_market_paths(args)
    W = load_market_world(cut="2023-12-31", panel_path=panel_p, daily_path=daily_p, vix_path=vix_p, div_path=div_p)
    prov = CalibrationFeatureProvider(W)
    eng = MinuteReplayEngine(W, prov)

    # 1. Load base 2016-23 & build Dual Triple-Barrier label table
    w1a = os.path.expanduser(args.wave1a)
    base_parts = [
        pd.read_parquet(os.path.join(w1a, "base", f"{y}.parquet"))
        for y in ALL_YEARS
        if os.path.exists(os.path.join(w1a, "base", f"{y}.parquet"))
    ]
    base_all = pd.concat(base_parts, ignore_index=True)
    base_all["date"] = base_all["date"].astype(str).str[:10]
    base_all["minute"] = base_all["minute"].astype(np.int16)

    ev_all = build_stage2_triple_barrier_events(
        W, base_all, stride=args.stride, horizon_min=args.horizon, k_sl=args.k_sl, k_tp=args.k_tp
    )

    # 1a. Causality check (cut 2020-12-31 vs full <= 2020-12-23, ZERO P&L printed!)
    W_cut = load_market_world(cut="2020-12-31", panel_path=panel_p, daily_path=daily_p, vix_path=vix_p, div_path=div_p)
    base_cut = base_all[base_all["date"] <= "2020-12-31"].reset_index(drop=True)
    ev_cut = build_stage2_triple_barrier_events(
        W_cut, base_cut, stride=args.stride, horizon_min=args.horizon, k_sl=args.k_sl, k_tp=args.k_tp
    )
    a = ev_all[ev_all["date"] <= "2020-12-23"].reset_index(drop=True)
    b = ev_cut[ev_cut["date"] <= "2020-12-23"].reset_index(drop=True)
    assert len(a) == len(b) and np.allclose(a["long_exit_px"].values, b["long_exit_px"].values, atol=1e-9)
    assert np.allclose(a["short_exit_px"].values, b["short_exit_px"].values, atol=1e-9)
    ec_ev = ev_all[ev_all["date"].isin(NYSE_EARLY_CLOSES)]
    assert (ec_ev["long_exit_min"] <= 778).all() and (ec_ev["short_exit_min"] <= 778).all()
    n_eb_long = int((ev_all["long_exit_min"] == ev_all["entry_min"]).sum())
    n_eb_short = int((ev_all["short_exit_min"] == ev_all["entry_min"]).sum())
    print(
        f"[PASS] 1. Labeler causality & entry-bar stop check: {len(ev_all):,} events (stride={args.stride}m), "
        f"0 cut-2020 diffs, all early-close exits <= 12:58, entry-bar stops detected (L={n_eb_long}, S={n_eb_short})."
    )

    # 2. AUDIT FIX #1 & #2: Label-vs-Engine Parity Test on >= 1,000 Random Label Events (BOTH SIDES!)
    rng_p = np.random.default_rng(20261122)
    # Sample 600 non-overlapping Long events + 600 non-overlapping Short events = 1,200 random events,
    # explicitly including entry-bar stop cases and early-close cases!
    def _sample_non_overlapping(df: pd.DataFrame, side: int, target_n: int) -> pd.DataFrame:
        ex_col = "long_exit_min" if side > 0 else "short_exit_min"
        # Prioritize including available entry-bar stops & early-close samples, then random fill to target_n
        eb_idx = np.where(df[ex_col].values == df["entry_min"].values)[0]
        ec_idx = np.where(df["date"].isin(NYSE_EARLY_CLOSES).values)[0]
        all_idx = np.arange(len(df))
        rng_p.shuffle(all_idx)
        cand_order = np.concatenate([eb_idx[:25], ec_idx[:25], all_idx])
        picked = []
        occupied: Dict[str, List[Tuple[int, int]]] = {}
        seen: Set[int] = set()
        for i in cand_order:
            ii = int(i)
            if ii in seen:
                continue
            seen.add(ii)
            d = str(df.iloc[ii]["date"])
            m_dec = int(df.iloc[ii]["minute"])
            ex_m = int(df.iloc[ii][ex_col])
            # Keep strict gap (>= 2 minutes) from any previously picked interval on same day
            clash = any(not (ex_m + 2 < s0 or m_dec - 2 > s1) for s0, s1 in occupied.get(d, []))
            if clash:
                continue
            occupied.setdefault(d, []).append((m_dec, ex_m))
            picked.append(ii)
            if len(picked) >= target_n:
                break
        return df.iloc[picked].sort_values(["day_idx", "minute"]).reset_index(drop=True)

    n_each = 600
    total_tested = 0
    max_px_diff = 0.0
    eb_verified = 0
    ec_verified = 0
    for side in (1, -1):
        sub = _sample_non_overlapping(ev_all, side, n_each)
        assert len(sub) >= 500, f"Expected >= 500 sampled events for side={side}, got {len(sub)}"
        act_map = {(str(r["date"]), int(r["minute"])): (side, 0.75) for _, r in sub.iterrows()}
        pol_p = Stage2MinutePolicy(
            f"Parity_{side}", act_map, horizon_min=args.horizon, k_sl=args.k_sl, k_tp=args.k_tp
        )
        res_p = eng.run(pol_p, account_mode=False, record_all_decisions=False)
        bl_p = res_p.blotter
        assert len(bl_p) == len(sub), f"Side {side}: expected {len(sub)} engine trades, got {len(bl_p)}"
        ex_min_col = "long_exit_min" if side > 0 else "short_exit_min"
        ex_px_col = "long_exit_px" if side > 0 else "short_exit_px"
        ex_rsn_col = "long_reason" if side > 0 else "short_reason"

        for k in range(len(sub)):
            r_lbl = sub.iloc[k]
            r_eng = bl_p.iloc[k]
            eng_ent_min = int(r_eng["entry_ts"][-5:-3]) * 60 + int(r_eng["entry_ts"][-2:])
            eng_ex_min = int(r_eng["exit_ts"][-5:-3]) * 60 + int(r_eng["exit_ts"][-2:])
            assert str(r_eng["entry_date"]) == str(r_lbl["date"]), f"Date mismatch at {k}"
            assert eng_ent_min == int(r_lbl["entry_min"]), f"Entry min mismatch: {eng_ent_min} vs {r_lbl['entry_min']}"
            assert eng_ex_min == int(r_lbl[ex_min_col]), (
                f"Exit min mismatch (side={side}, {r_lbl['date']} m={r_lbl['minute']}): "
                f"engine={eng_ex_min} ({r_eng['exit_reason']}) vs label={r_lbl[ex_min_col]} ({r_lbl[ex_rsn_col]})"
            )
            px_diff = abs(float(r_eng["exit_px"]) - float(r_lbl[ex_px_col]))
            assert px_diff <= 0.01, (
                f"Exit px diff > $0.01 (side={side}, {r_lbl['date']} m={r_lbl['minute']}): "
                f"engine={r_eng['exit_px']} vs label={r_lbl[ex_px_col]} (diff={px_diff:.4f})"
            )
            assert str(r_eng["exit_reason"]) == str(r_lbl[ex_rsn_col]), (
                f"Reason mismatch: {r_eng['exit_reason']} vs {r_lbl[ex_rsn_col]}"
            )
            max_px_diff = max(max_px_diff, px_diff)
            if eng_ex_min == eng_ent_min:
                eb_verified += 1
            if str(r_lbl["date"]) in NYSE_EARLY_CLOSES:
                ec_verified += 1
        total_tested += len(sub)

    assert total_tested >= 1000
    print(
        f"[PASS] 2. Label-vs-Engine Parity (>= 1,000 random events, both sides): {total_tested:,}/{total_tested:,} EXACT "
        f"(0 exit-min diffs, 0 reason diffs, max |exit_px diff| = ${max_px_diff:.5f} <= $0.01, "
        f"entry-bar stops matched={eb_verified}, early-close trades matched={ec_verified})."
    )

    # 3. Verify fast 8k random entry-minute engine parity + Path-0 L1-L9 journal & all-paths decision log
    syn_preds = {
        ("2016-01-06", 599): (0.72, 0.20, 0.55),  # Long fires -> fills 10:00
        ("2016-01-06", 604): (0.50, 0.48, 0.55),  # While in position -> HOLD
        ("2016-02-10", 629): (0.18, 0.68, 0.55),  # Short fires -> fills 10:30
        ("2016-02-10", 700): (0.45, 0.42, 0.55),  # Flat -> CASH (BELOW_THR)
        ("2016-11-25", 749): (0.70, 0.25, 0.55),  # NYSE early close -> fills 12:30, MUST flat <= 12:58!
    }
    syn_actions = {
        ("2016-01-06", 599): (1, 0.72),
        ("2016-02-10", 629): (-1, 0.68),
        ("2016-11-25", 749): (1, 0.70),
    }
    pol = Stage2MinutePolicy(
        "VerifyStage2", syn_actions, horizon_min=args.horizon, k_sl=args.k_sl, k_tp=args.k_tp, pred_by_dm=syn_preds
    )
    res = eng.run(
        pol, account_mode=True, record_all_decisions=True, journal_decision_minutes=set(syn_preds.keys())
    )
    bl = res.blotter
    assert len(bl) == 3 and bl.iloc[2]["exit_ts"] <= "2016-11-25 12:58"
    dec_df = assemble_path_decision_log(0, syn_preds, pol, res.journal)
    assert len(dec_df) == len(syn_preds)
    assert set(dec_df.columns) == {"path_id", "date", "minute", "p_long", "p_short", "thr", "action", "reason"}
    assert len(res.journal) >= len(syn_preds) + 3  # decision minutes + fills/exits
    ev_list = []
    for _, r in bl.iterrows():
        d_i = int(r["entry_idx"])
        em = int(r["entry_ts"][-5:-3]) * 60 + int(r["entry_ts"][-2:])
        xm = int(r["exit_ts"][-5:-3]) * 60 + int(r["exit_ts"][-2:])
        sdist = abs(float(r["entry_px"]) - float(r["stop_px"]))
        ev_list.append((d_i, em, xm, int(r["side_num"]), float(r["entry_px"]), float(r["exit_px"]), sdist))
    fast_pnl = _fast_stage2_replay_pnl(ev_list, W)
    eng_pnl = float(bl["equity_after"].iloc[-1] - CAP0)
    assert abs(fast_pnl - eng_pnl) <= 0.05, f"Fast vs engine diff: {fast_pnl} vs {eng_pnl}"
    print(
        f"[PASS] 3. Fast 8k engine parity (diff=${abs(fast_pnl - eng_pnl):.4f} <= $0.05) + "
        f"decision log ({len(dec_df)}/{len(syn_preds)} rows) + L1-L9 journal ({len(res.journal)} rows)."
    )

    # 4. AUDIT FIX #3: Verify Joint Holm-Bonferroni m = 3 loader & computation
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as tf:
        json.dump(
            dict(
                ledger=dict(new_configs_added=8),
                sleeves=[
                    dict(sleeve="B", pooled_day_clustered_p=0.01300),
                    dict(sleeve="E", pooled_day_clustered_p=0.05600),
                ],
            ),
            tf,
        )
        tmp_s1 = tf.name
    try:
        pb, pe, tr_s1 = load_stage1_holm_pvalues(tmp_s1)
        hb3 = holm_bonferroni([pb, pe, 0.010], alpha=0.05)
        assert len(hb3) == 3 and tr_s1 == 8
        # Smallest p=0.010 gets *3 = 0.030 (PASS); 0.013 gets *2 = 0.026 -> max(0.030, 0.026)=0.030 (PASS); 0.056 gets *1 = 0.056 (FAIL)
        assert abs(hb3[2][0] - 0.030) < 1e-6 and hb3[2][1] is True
        assert hb3[1][1] is False
    finally:
        os.remove(tmp_s1)
    print(f"[PASS] 4. Joint Holm-Bonferroni family m=3 ({{Stage-1 B, Stage-1 E, Stage-2}}) loader & step-down exact.")

    # 5. AUDIT FIX #4: Verify HARD STOP when --hardware a100_gpu is requested without CUDA
    cuda_present = False
    try:
        import torch  # type: ignore
        cuda_present = bool(torch.cuda.is_available())
    except Exception:
        cuda_present = False
    if not cuda_present:
        raised = False
        try:
            validate_hardware_mode("a100_gpu", strict_run=False)
        except RuntimeError:
            raised = True
        assert raised, "validate_hardware_mode('a100_gpu') MUST raise RuntimeError when CUDA is unavailable!"
        print("[PASS] 5. Hardware guard: --hardware a100_gpu correctly HARD-STOPS without CUDA (zero silent MLP drop).")
    else:
        validate_hardware_mode("a100_gpu", strict_run=False)
        print("[PASS] 5. Hardware guard: CUDA GPU detected; --hardware a100_gpu validated.")
    # 5b. PATCH2: when the CPU-with-network mode is the one requested, prove the identical ResMLP trains and predicts on CPU
    if getattr(args, "hardware", None) == "train2_cpu_mlp":
        validate_hardware_mode("train2_cpu_mlp", strict_run=False)
        head_c = Stage2DualHeadBase(top_k=8, seed=42, hardware="train2_cpu_mlp")
        Xc = np.random.default_rng(11).normal(size=(4000, 48)).astype(np.float32)
        yc = (Xc[:, 0] + 0.5 * np.random.default_rng(12).normal(size=4000) > 0).astype(np.float32)
        t_c = time.time()
        mlp_c = head_c._fit_torch_mlp(Xc, yc, np.ones(len(yc)))
        pc = mlp_c.predict_proba(Xc)[:, 1]
        assert mlp_c is not None and np.isfinite(pc).all() and head_c._mlp_name() == "cpu_resmlp"
        acc_c = float(((pc >= 0.5) == (yc > 0.5)).mean())
        # PATCH3 (Antigravity's review): the trained network must survive a pickle round trip with identical predictions
        mlp_rt = pickle.loads(pickle.dumps(mlp_c))
        assert np.allclose(mlp_rt.predict_proba(Xc[:32])[:, 1], pc[:32], atol=1e-6), "ResMLP pickle round trip changed predictions"
        print(f"[PASS] 5b. train2_cpu_mlp: the same ResMLP trains on the CPU ({time.time() - t_c:.1f}s for 4,000 rows; "
              f"in-sample accuracy {acc_c:.2f} on a synthetic signal; member name 'cpu_resmlp'; pickle round trip identical).")

    # 6. Verify NestedStage2DualModel on synthetic 8-year minute data (HMM + dual heads + disjoint folds)
    rng = np.random.default_rng(7)
    n_syn = 1200
    yrs_s = np.repeat(ALL_YEARS, n_syn // 8)
    dates_s = np.array([f"{y}-01-{(i%20)+1:02d}" for i, y in enumerate(yrs_s)])
    day569_s = pd.DataFrame(rng.normal(size=(len(set(dates_s)), 4)), index=sorted(set(dates_s)), columns=list(HMM_BASE_COLS))
    X_s = rng.normal(size=(n_syn, 40)).astype(np.float32)
    r_l = 0.001 * X_s[:, 0] + rng.normal(scale=0.005, size=n_syn)
    r_s = -0.001 * X_s[:, 0] + rng.normal(scale=0.005, size=n_syn)
    ev_s = pd.DataFrame(
        dict(
            date=dates_s,
            day_idx=np.arange(n_syn) // 5,
            g_t0=np.arange(n_syn) * 10,
            g_t1=np.arange(n_syn) * 10 + 15,
            long_net_ret=r_l,
            short_net_ret=r_s,
            y_long=(r_l > 0).astype(int),
            y_short=(r_s > 0).astype(int),
        )
    )
    tr_m = ~np.isin(yrs_s, ["2022", "2023"])
    mdl = NestedStage2DualModel(
        top_k=12, seed=42, hardware="train2_cpu", allow_numpy_fallback=True
    ).fit_nested(X_s[tr_m], ev_s[tr_m].reset_index(drop=True), day569_s)
    pl, ps = mdl.predict_actions(X_s[~tr_m], dates_s[~tr_m], day569_s)
    assert len(pl) == int((~tr_m).sum()) and np.isfinite(pl).all() and np.isfinite(ps).all()
    print(
        f"[PASS] 6. NestedStage2DualModel (HMM + dual Long/Short heads + disjoint inner folds): "
        f"best_thr={mdl.best_thr_:.2f}, OOS p_long [{pl.min():.3f}, {pl.max():.3f}]."
    )
    # 6b. PATCH3 (Antigravity's review): in a network mode, fit the full dual model WITH the ResMLP and push it through the
    #     run's own save_frozen_model() (the step that would have crashed), then reload it and compare predictions.
    if getattr(args, "hardware", None) in MLP_HARDWARE and (args.hardware != "a100_gpu" or cuda_present):
        mdl_n = NestedStage2DualModel(
            top_k=12, seed=42, hardware=args.hardware, allow_numpy_fallback=False
        ).fit_nested(X_s[tr_m], ev_s[tr_m].reset_index(drop=True), day569_s)
        pl_n, ps_n = mdl_n.predict_actions(X_s[~tr_m], dates_s[~tr_m], day569_s)
        members = [nm for nm, _, _ in mdl_n.head_long_.models_]
        assert any("resmlp" in nm for nm in members), f"network missing from the ensemble: {members}"
        with tempfile.TemporaryDirectory() as td:
            pkl_p, _sha = save_frozen_model(dict(model=mdl_n, learner_cols=[f"c{i}" for i in range(X_s.shape[1])]),
                                            dict(check="6b"), td, "verify_6b")
            with open(pkl_p, "rb") as fh:
                mdl_back = pickle.load(fh)["model"]
        pl_b, ps_b = mdl_back.predict_actions(X_s[~tr_m], dates_s[~tr_m], day569_s)
        assert np.allclose(pl_b, pl_n, atol=1e-6) and np.allclose(ps_b, ps_n, atol=1e-6), "frozen model reload changed predictions"
        print(f"[PASS] 6b. Network-mode dual model ({', '.join(members)}) saved with save_frozen_model(), reloaded, "
              f"identical predictions on {len(pl_n)} test rows.")
    # 7. PATCH1 (Claude, 22 Nov 2026): FULL-SIZE output write test. The 22 Nov Colab run crashed after all 28 fits when
    #    writing the path-0 journal (L1_regime mixed matrix floats with calibration text). Replay one full year of
    #    decision minutes through StridedMatrixSnapshotProvider exactly as the driver does (snapshot rows at decision
    #    minutes + fallback rows at fill / exit minutes), then write and read back both parquet outputs.
    row569_v, _base_v, feat_v, _lc_v = load_stage2_strided_matrix(
        os.path.expanduser(args.wave1a), os.path.expanduser(args.wave1b), os.path.expanduser(args.wave1b_extra),
        os.path.expanduser(args.exclude_csv), stride=args.stride, cut="2023-12-31",
    )
    eng_p0v = MinuteReplayEngine(W, StridedMatrixSnapshotProvider(W, row569_v, feat_v, prov))
    ev_y = ev_all[ev_all["date"].str[:4] == "2016"].reset_index(drop=True)
    pred_y: Dict[Tuple[str, int], Tuple[float, float, float]] = {}
    act_y: Dict[Tuple[str, int], Tuple[int, float]] = {}
    for k, (d_k, m_k) in enumerate(zip(ev_y["date"].astype(str).values, ev_y["minute"].astype(int).values)):
        if k % 40 == 0:
            side_k = 1 if (k // 40) % 2 == 0 else -1
            pred_y[(d_k, m_k)] = (0.70, 0.20, 0.55) if side_k > 0 else (0.20, 0.70, 0.55)
            act_y[(d_k, m_k)] = (side_k, 0.70)
        else:
            pred_y[(d_k, m_k)] = (0.40, 0.40, 0.55)
    pol_y = Stage2MinutePolicy("VerifyFullYearJournal", act_y, horizon_min=args.horizon, k_sl=args.k_sl, k_tp=args.k_tp,
                               pred_by_dm=pred_y)
    res_y = eng_p0v.run(pol_y, account_mode=True, record_all_decisions=True, journal_decision_minutes=set(pred_y.keys()))
    dec_y = assemble_path_decision_log(0, pred_y, pol_y, res_y.journal)
    reg_types = {type(v).__name__ for v in res_y.journal["L1_regime"].tolist()}
    assert reg_types == {"str"}, f"L1_regime still mixes types: {reg_types}"
    with tempfile.TemporaryDirectory() as td:
        pj, pdc = os.path.join(td, "journal.parquet"), os.path.join(td, "decisions.parquet")
        parquet_safe(res_y.journal).to_parquet(pj, index=False)
        parquet_safe(dec_y).to_parquet(pdc, index=False)
        rj, rd = pd.read_parquet(pj), pd.read_parquet(pdc)
    assert len(rj) == len(res_y.journal) and len(rd) == len(dec_y) == len(pred_y)
    assert len(res_y.blotter) > 0, "the full-year test must include fills and exits (fallback snapshot rows)"
    print(
        f"[PASS] 7. Full-size output write: 2016 path-0 style journal {len(rj):,} rows + decision log {len(rd):,} rows "
        f"written to parquet and read back ({len(res_y.blotter)} trades, L1_regime one type: {sorted(reg_types)})."
    )
    print("\nALL 7 STAGE-2 COMPLIANCE & PARITY CHECKS PASSED. ZERO real strategy results were scored.")


def main() -> None:
    ap = argparse.ArgumentParser(description="Stage 2 Minute-by-Minute L1-L9 Learner")
    ap.add_argument("--verify-stage2", action="store_true", help="Run synthetic/parity compliance check (ZERO real outcomes scored)")
    ap.add_argument("--run", action="store_true", help="Launch full Stage 2 Purged CPCV run (ONLY after Claude re-audit + owner word)")
    ap.add_argument(
        "--hardware",
        choices=["a100_gpu", "train2_cpu", "train2_cpu_mlp"],
        default=None,
        help="Explicit pre-registered hardware/model ensemble: 'a100_gpu' (LogReg+LGBM+CUDA ResMLP; HARD STOP without CUDA) or 'train2_cpu' (LogReg+LGBM; NO MLP).",
    )
    ap.add_argument(
        "--stage1-summary",
        default=None,
        help="Path to stage1_filter_summary_v1.json (REQUIRED for --run; loads Stage-1 B & E p-values for joint Holm family m=3).",
    )
    ap.add_argument("--data-dir", default=None)
    ap.add_argument("--panel", default=None)
    ap.add_argument("--daily", default=None)
    ap.add_argument("--vix", default=None)
    ap.add_argument("--dividends", default=None)
    ap.add_argument("--wave1a", default=r"D:\0dte\ibkr_analysis\minute_matrix\v1")
    ap.add_argument("--wave1b", default=os.path.join(_THIS_DIR, "wave1b_v1"))
    ap.add_argument("--wave1b-extra", default=os.path.join(_THIS_DIR, "wave1b_extra_v1"))
    ap.add_argument("--exclude-csv", default=os.path.join(_ANATOMY_DIR, "LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv"))
    ap.add_argument("--out", default=os.path.join(_THIS_DIR, "stage2_minute_out"))
    ap.add_argument("--stride", type=int, default=5, help="Frozen decision cadence in minutes (default 5m)")
    ap.add_argument("--horizon", type=int, default=60, help="Frozen Triple-Barrier vertical horizon in minutes (default 60m)")
    ap.add_argument("--k-sl", type=float, default=1.0, help="Frozen stop-loss multiple of H-minute ATR")
    ap.add_argument("--k-tp", type=float, default=1.5, help="Frozen take-profit multiple of H-minute ATR")
    ap.add_argument("--top-k", type=int, default=48, help="Frozen top inner-selected features per head")
    ap.add_argument("--random-runs", type=int, default=8000)
    ap.add_argument("--prior-trials", type=int, default=8, help="Stage-1 trials added before Stage 2")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument(
        "--resume-checkpoint",
        default=None,
        help="PATCH1: crash recovery only - load the 28 split predictions saved by an earlier identical run "
        "(checkpoint_split_oos_v1.pkl) and skip refitting. The design and event set must match exactly.",
    )
    args = ap.parse_args()

    if args.verify_stage2 or not args.run:
        verify_stage2_compliance(args)
        if not args.run:
            print("\nSTOP: Stage 2 verified. Awaiting Claude's re-audit & owner's written PREREG approval + hardware choice + launch word.")
        return
    run_stage2_driver(args)


if __name__ == "__main__":
    main()
