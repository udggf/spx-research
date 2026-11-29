"""Minute-by-minute SPY replay engine with strict 9-layer decision journal (Layers 1 -> 9).

Walks chronologically one 1-minute bar at a time (09:30..15:59 + 16:00 MOC auction, plus single
session bar on half-days), blind to future bars and future days.

Verified A2 mechanics:
- MOC fills = official close (ext/spy_daily.csv).
- MOO fills = 1m panel 09:30 open on full days; ext/spy_daily.csv open on half-days.
- Commission = $0.009/share round trip ($0.0045/share per leg).
- Slippage = $0.01/share for market & stop legs; $0 for auction (MOC / MOO) legs.
- Limit orders fill ONLY on a strict 1-cent ($0.01) trade-through.
- Dividends: long receives / short pays when held at close before ex-date.
- Short borrow: 0.30%/year per CALENDAR night held.
- Fixed account rails ($100k): size = min(1, 10% / 36d EWMA vol); total open risk <= 6%;
  no entry if account is down >= 2% on the day; >= 15% drawdown halves new sizes until <= 10%.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

import numpy as np
import pandas as pd

from antigravity_replay.input_interface import MinuteInputProvider
from antigravity_replay.market_data import MarketWorld, minute_to_hhmm

CAP0 = 100_000.0
COMM_RT = 0.009
COMM_LEG = COMM_RT / 2.0
SLIP_MKT_STOP = 0.01
BORROW_ANNUAL = 0.003

_REGIME_LABELS = {1: "UP", -1: "DOWN", 0: "SHAKING"}


def _regime_label(v: Any) -> str:
    """PATCH1 (Claude): journal L1_regime as one type. Text labels pass through; -1/0/+1 map to DOWN/SHAKING/UP;
    NaN / None / empty -> ""."""
    if v is None:
        return ""
    if isinstance(v, str):
        return v
    try:
        fv = float(v)
    except (TypeError, ValueError):
        return str(v)
    if not np.isfinite(fv):
        return ""
    return _REGIME_LABELS.get(int(round(fv)), str(fv))


def _float_or_nan(v: Any) -> float:
    """PATCH1 (Claude): journal numeric columns as float (NaN when missing or not numeric)."""
    try:
        return float(v)
    except (TypeError, ValueError):
        return float("nan")


@dataclass
class OrderIntent:
    """Layer 5 candidate order produced by a pluggable Policy."""
    action: str                      # 'ENTER' | 'EXIT' | 'HOLD' | 'NOTHING'
    side: int = 0                    # +1 long, -1 short (for ENTER)
    order_type: str = "MOC"          # 'MOC' | 'MOO' | 'MARKET' | 'STOP' | 'LIMIT'
    limit_px: Optional[float] = None
    stop_adj: Optional[float] = None # forward-adjusted stop threshold (None = no stop)
    stop_px_initial: Optional[float] = None
    target_px: Optional[float] = None
    reason_code: str = ""
    meta: Dict[str, Any] = field(default_factory=dict)
    stop_dist: Optional[float] = None   # if set, engine anchors stop_px = fill_px - side * stop_dist at actual fill
    target_dist: Optional[float] = None # if set, engine anchors target_px = fill_px + side * target_dist at actual fill


@dataclass
class Position:
    side: int                        # +1 long, -1 short
    shares: int
    size_frac: float
    entry_day_idx: int
    entry_date: str
    entry_ts: str
    entry_px: float
    entry_order_type: str
    entry_fee: float
    entry_slippage_per_sh: float
    stop_adj: Optional[float]
    stop_px_initial: Optional[float]
    target_px: Optional[float]
    div_per_share: float = 0.0       # signed (+ for long received, - for short paid)
    div_usd: float = 0.0             # signed cash impact
    borrow_frac: float = 0.0
    borrow_usd: float = 0.0
    nights: int = 0
    mae_pct: float = 0.0             # <= 0.0 (worst adverse excursion vs entry_px)
    mfe_pct: float = 0.0             # >= 0.0 (best favorable excursion vs entry_px)
    meta: Dict[str, Any] = field(default_factory=dict)


class ReplayPolicy:
    """Base interface for pluggable decision logic (fixed rules or ML model)."""
    name: str = "base_policy"
    needs_intraday_bars: bool = False  # True if policy can emit decisions on 09:30..15:59 BAR steps
    allow_reentry_same_day: bool = False  # False for B (no re-entry on exit day); True for E (exit 09:30 MOO, enter 16:00 MOC)
    excess_benchmark: str = "daily"    # 'daily' (mu252_daily * hold_days) or 'overnight' (mu252_overnight)
    deduct_entry_comm_at_close: bool = True

    def decide_moo(
        self,
        day_idx: int,
        world: MarketWorld,
        snap: Dict[str, Any],
        pos: Optional[Position],
    ) -> OrderIntent:
        return OrderIntent(action="HOLD" if pos is not None else "NOTHING")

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
        return OrderIntent(action="HOLD" if pos is not None else "NOTHING")

    def decide_moc(
        self,
        day_idx: int,
        world: MarketWorld,
        snap: Dict[str, Any],
        pos: Optional[Position],
        exited_today: bool,
    ) -> OrderIntent:
        return OrderIntent(action="HOLD" if pos is not None else "NOTHING")


@dataclass
class ReplayResult:
    policy_name: str
    account_mode: bool
    blotter: pd.DataFrame
    journal: pd.DataFrame
    daily_equity: np.ndarray
    skips: Dict[str, int]
    dates: np.ndarray


class MinuteReplayEngine:
    """Chronological 1-minute SPY replay engine walking Layers 1 -> 9 at every decision."""

    def __init__(
        self,
        world: MarketWorld,
        provider: MinuteInputProvider,
    ):
        self.W = world
        self.provider = provider

    def run(
        self,
        policy: ReplayPolicy,
        account_mode: bool = True,
        journal_trace_dates: Optional[Set[str]] = None,
        record_all_decisions: bool = True,
        max_journal_rows: Optional[int] = None,
        journal_decision_minutes: Optional[Set[Tuple[str, int]]] = None,
    ) -> ReplayResult:
        """Run chronological minute-by-minute replay from 2016-01-01 through world.cut.

        Parameters
        ----------
        policy : ReplayPolicy
            Pluggable decision policy (fixed rule or ML model).
        account_mode : bool
            True = $100k account with fixed Layer 6 rails; False = unit mode (100% notional, no rails).
        journal_trace_dates : set of 'YYYY-MM-DD', optional
            If provided, logs EVERY single minute bar (09:30, 09:31, ..., 16:00) on these dates
            to produce complete minute-by-minute 9-layer playback traces.
        record_all_decisions : bool
            If True, logs all non-NOTHING/HOLD action events (ENTER, EXIT, SKIP) across the entire run.
        """
        W = self.W
        n = W.n
        trace_dates = journal_trace_dates or set()

        pos: Optional[Position] = None
        trades: List[Dict[str, Any]] = []
        journal_rows: List[Dict[str, Any]] = []
        decision_seq = 0

        # Account state (fixed A2 rails)
        realized_cash = CAP0
        eq_unit = CAP0
        peak_eq = CAP0
        cutting = False
        prev_eq = CAP0
        daily_eq = np.full(n, np.nan, dtype=float)
        if W.start_idx > 0:
            daily_eq[W.start_idx - 1] = CAP0
        skips = {"risk": 0, "daily_loss": 0, "zero_shares": 0}

        def _mark_equity(mark_px: float) -> float:
            if not account_mode:
                return eq_unit
            if pos is None:
                return realized_cash
            unrealized = pos.side * pos.shares * (mark_px - pos.entry_px)
            return realized_cash + unrealized

        def _log_journal(
            day_idx: int,
            minute: int,
            phase: str,
            bar_px: float,
            snap: Dict[str, Any],
            intent: OrderIntent,
            l6_status: str,
            l6_rule: str,
            l7_order: str,
            l7_fill: Optional[float],
            l7_fees: float,
            l8_state: str,
            l8_exit_reason: str,
            l9_decision: str,
            reason_codes: str,
        ) -> None:
            nonlocal decision_seq
            if max_journal_rows is not None and len(journal_rows) >= max_journal_rows:
                return
            decision_seq += 1
            d_str = str(W.dates[day_idx])
            ts = f"{d_str} {minute_to_hhmm(minute)}"
            l1_summary = {k: v for k, v in snap.items() if k.startswith(("L1_", "CAL_vix", "CAL_calm", "CAL_ruleA"))}
            l2_summary = {k: v for k, v in snap.items() if k.startswith(("L2_", "CAL_support", "CAL_pos_in_day"))}
            l3_summary = {k: v for k, v in snap.items() if k.startswith(("L3_", "L3a_", "L3b_", "L3c_", "L3d_", "L3e_", "AFML_", "CAL_relvol", "CAL_cs", "CAL_cum", "CAL_move", "CAL_close_window"))}
            l4_summary = {k: v for k, v in snap.items() if k.startswith(("L4_", "CAL_playbook"))}
            journal_rows.append(
                dict(
                    decision_id=f"D{decision_seq:07d}",
                    timestamp=ts,
                    date=d_str,
                    minute=minute,
                    phase=phase,
                    bar_px=round(bar_px, 4),
                    # PATCH1 (Claude, 22 Nov 2026): one type per column. The matrix gives Rule A as -1/0/+1 (float),
                    # the calibration fallback as text, so a mixed column broke the parquet write after the
                    # 28-split Stage 2 fit. Always store the text label ("UP"/"DOWN"/"SHAKING", "" if unknown).
                    L1_regime=_regime_label(snap.get("L1_ruleA_daily", snap.get("CAL_ruleA_daily", snap.get("CAL_ruleA_prev", "")))),
                    L1_vix_prev=_float_or_nan(snap.get("L4_vix_prev", snap.get("CAL_vix_prev", np.nan))),
                    L1_detail=str(l1_summary),
                    L2_detail=str(l2_summary),
                    L3_detail=str(l3_summary),
                    L4_detail=str(l4_summary),
                    L5_action=intent.action,
                    L5_side=intent.side,
                    L5_order_type=intent.order_type,
                    L5_stop_px=round(
                        intent.stop_px_initial if intent.stop_px_initial is not None else pos.stop_px_initial, 4
                    ) if (intent.stop_px_initial is not None or (pos is not None and intent.action == "ENTER" and pos.stop_px_initial is not None)) else np.nan,
                    L5_target_px=round(
                        intent.target_px if intent.target_px is not None else pos.target_px, 4
                    ) if (intent.target_px is not None or (pos is not None and intent.action == "ENTER" and pos.target_px is not None)) else np.nan,
                    L6_status=l6_status,
                    L6_rule=l6_rule,
                    L7_order_type=l7_order,
                    L7_fill_px=round(l7_fill, 4) if l7_fill is not None else np.nan,
                    L7_fees_usd=round(l7_fees, 4),
                    L8_position=l8_state,
                    L8_mae_pct=round(100.0 * pos.mae_pct, 4) if pos is not None else np.nan,
                    L8_mfe_pct=round(100.0 * pos.mfe_pct, 4) if pos is not None else np.nan,
                    L8_exit_reason=l8_exit_reason,
                    L9_decision=l9_decision,
                    reason_codes=reason_codes,
                )
            )

        def _update_excursion(p: Position, lo_px: float, hi_px: float) -> None:
            if p.side > 0:
                adv = (lo_px - p.entry_px) / p.entry_px
                fav = (hi_px - p.entry_px) / p.entry_px
            else:
                adv = (p.entry_px - hi_px) / p.entry_px
                fav = (p.entry_px - lo_px) / p.entry_px
            if adv < p.mae_pct:
                p.mae_pct = adv
            if fav > p.mfe_pct:
                p.mfe_pct = fav

        def _close_position(
            day_idx: int,
            minute: int,
            exit_px: float,
            order_type: str,
            exit_reason: str,
        ) -> Tuple[float, float]:
            nonlocal pos, realized_cash, eq_unit
            assert pos is not None
            p = pos
            exit_slip = SLIP_MKT_STOP if order_type in ("MARKET", "STOP") else 0.0
            # Effective fill price net of exit slippage
            # Note: In Playbook B, slip is subtracted in cps rather than exit_px, so we report raw
            # exit_px and account for slippage in fees/costs (matching Playbook B blotter exactly).
            total_slip_per_sh = p.entry_slippage_per_sh + exit_slip
            cps = COMM_RT + total_slip_per_sh
            hold_days = day_idx - p.entry_day_idx

            # Raw return (unit formula, identical for both B and E)
            raw_ret = (
                p.side * (exit_px - p.entry_px) + p.div_per_share - cps
            ) / p.entry_px - p.borrow_frac

            if policy.excess_benchmark == "overnight":
                exc_ret = raw_ret - p.side * W.mu252_overnight[p.entry_day_idx]
            else:
                exc_ret = raw_ret - hold_days * W.mu252_daily[p.entry_day_idx]

            exit_ts = f"{W.dates[day_idx]} {minute_to_hhmm(minute)}"
            if account_mode:
                sh = p.shares
                exit_comm = COMM_LEG * sh if policy.deduct_entry_comm_at_close else COMM_RT * sh
                exit_slip_usd = exit_slip * sh
                exit_fees_usd = exit_comm + exit_slip_usd
                total_fees_usd = COMM_RT * sh + total_slip_per_sh * sh
                gross_price_pnl = sh * p.side * (exit_px - p.entry_px)
                # Realize price P&L, exit fees, and short borrow (dividends already credited/debited in cash)
                realized_cash += gross_price_pnl - exit_fees_usd - p.borrow_usd
                pnl_usd = gross_price_pnl + p.div_usd - total_fees_usd - p.borrow_usd
                eq_after = realized_cash
            else:
                sh = 0
                exit_fees_usd = 0.0
                total_fees_usd = 0.0
                pnl_usd = float("nan")
                eq_unit *= (1.0 + raw_ret)
                eq_after = eq_unit

            rec = dict(
                entry_ts=p.entry_ts,
                exit_ts=exit_ts,
                entry_date=p.entry_date,
                exit_date=str(W.dates[day_idx]),
                side="long" if p.side > 0 else "short",
                side_num=p.side,
                entry_px=round(p.entry_px, 4),
                exit_px=round(exit_px, 4),
                shares=sh if account_mode else None,
                size_frac=round(p.size_frac, 4),
                fees=round(total_fees_usd, 4) if account_mode else round(cps, 5),
                dividend=round(p.div_per_share, 4),
                dividend_usd=round(p.div_usd, 2) if account_mode else np.nan,
                borrow=round(p.borrow_usd, 4) if account_mode else round(p.borrow_frac, 8),
                borrow_cost_frac=p.borrow_frac,
                nights=p.nights,
                hold_days=hold_days,
                pnl_usd=round(pnl_usd, 2) if account_mode else np.nan,
                raw_ret=raw_ret,
                exc_ret=exc_ret,
                mae_pct=round(100.0 * p.mae_pct, 4),
                mfe_pct=round(100.0 * p.mfe_pct, 4),
                exit_reason=exit_reason,
                exit_order_type=order_type,
                exit_px_source=str(W.open_source[day_idx]) if order_type == "MOO" else ("official close" if order_type == "MOC" else "1m bar"),
                equity_after=round(eq_after, 2),
                stop_px=round(p.stop_px_initial, 2) if p.stop_px_initial is not None else np.nan,
                entry_idx=p.entry_day_idx,
                exit_idx=day_idx,
            )
            rec.update(p.meta)
            trades.append(rec)
            pos = None
            return exit_px, exit_fees_usd

        def _try_open_position(
            day_idx: int,
            minute: int,
            phase: str,
            fill_px: float,
            intent: OrderIntent,
            snap: Dict[str, Any],
            eq_now: float,
            do_log: bool,
        ) -> bool:
            nonlocal pos, realized_cash
            entry_slip = SLIP_MKT_STOP if intent.order_type in ("MARKET", "STOP") else 0.0
            if intent.stop_dist is not None and np.isfinite(intent.stop_dist):
                stop_px_init = fill_px - intent.side * float(intent.stop_dist)
                stop_adj_resolved = stop_px_init * float(W.fac[day_idx])
            else:
                stop_adj_resolved = intent.stop_adj
                stop_px_init = (
                    intent.stop_adj / W.fac[day_idx]
                    if intent.stop_adj is not None and np.isfinite(intent.stop_adj)
                    else intent.stop_px_initial
                )
            if intent.target_dist is not None and np.isfinite(intent.target_dist):
                target_px_resolved = fill_px + intent.side * float(intent.target_dist)
            else:
                target_px_resolved = intent.target_px
            if not account_mode:
                pos = Position(
                    side=intent.side,
                    shares=0,
                    size_frac=1.0,
                    entry_day_idx=day_idx,
                    entry_date=str(W.dates[day_idx]),
                    entry_ts=f"{W.dates[day_idx]} {minute_to_hhmm(minute)}",
                    entry_px=fill_px,
                    entry_order_type=intent.order_type,
                    entry_fee=0.0,
                    entry_slippage_per_sh=entry_slip,
                    stop_adj=stop_adj_resolved,
                    stop_px_initial=stop_px_init,
                    target_px=target_px_resolved,
                    meta=dict(intent.meta),
                )
                if do_log or record_all_decisions:
                    _log_journal(
                        day_idx, minute, phase, fill_px, snap, intent,
                        "ALLOWED", "UNIT_MODE", intent.order_type, fill_px, 0.0,
                        f"OPEN_{'LONG' if intent.side > 0 else 'SHORT'}", "", "ENTER",
                        intent.reason_code or "ENTER_UNIT",
                    )
                return True

            # Layer 6 Risk Governor (fixed $100k rails)
            if (eq_now - prev_eq) / prev_eq <= -0.02:
                skips["daily_loss"] += 1
                if do_log or record_all_decisions:
                    _log_journal(
                        day_idx, minute, phase, fill_px, snap, intent,
                        "BLOCKED", "L6_DAILY_LOSS_2PCT", "NONE", None, 0.0,
                        "FLAT", "", "SKIP", f"{intent.reason_code}|L6_DAILY_LOSS_2PCT",
                    )
                return False

            vol_t = W.vol_a[day_idx]
            w = min(1.0, 0.10 / vol_t) * (0.5 if cutting else 1.0)
            sh = math.floor(w * eq_now / fill_px)
            if sh <= 0:
                skips["zero_shares"] += 1
                if do_log or record_all_decisions:
                    _log_journal(
                        day_idx, minute, phase, fill_px, snap, intent,
                        "BLOCKED", "L6_ZERO_SHARES", "NONE", None, 0.0,
                        "FLAT", "", "SKIP", f"{intent.reason_code}|L6_ZERO_SHARES",
                    )
                return False

            if stop_px_init is not None and np.isfinite(stop_px_init):
                per_share_risk = abs(fill_px - stop_px_init)
            else:
                per_share_risk = 2.0 * W.atr14_adj[day_idx] / W.fac[day_idx]

            if sh * per_share_risk / eq_now > 0.06:
                skips["risk"] += 1
                if do_log or record_all_decisions:
                    _log_journal(
                        day_idx, minute, phase, fill_px, snap, intent,
                        "BLOCKED", "L6_OPEN_RISK_6PCT", "NONE", None, 0.0,
                        "FLAT", "", "SKIP", f"{intent.reason_code}|L6_OPEN_RISK_6PCT",
                    )
                return False

            entry_comm = COMM_LEG * sh if policy.deduct_entry_comm_at_close else 0.0
            entry_fee_usd = entry_comm + entry_slip * sh
            realized_cash -= entry_fee_usd
            pos = Position(
                side=intent.side,
                shares=sh,
                size_frac=sh * fill_px / eq_now,
                entry_day_idx=day_idx,
                entry_date=str(W.dates[day_idx]),
                entry_ts=f"{W.dates[day_idx]} {minute_to_hhmm(minute)}",
                entry_px=fill_px,
                entry_order_type=intent.order_type,
                entry_fee=entry_fee_usd,
                entry_slippage_per_sh=entry_slip,
                stop_adj=stop_adj_resolved,
                stop_px_initial=stop_px_init,
                target_px=target_px_resolved,
                meta=dict(intent.meta),
            )
            if do_log or record_all_decisions:
                _log_journal(
                    day_idx, minute, phase, fill_px, snap, intent,
                    "ALLOWED", "L6_PASS", intent.order_type, fill_px, entry_fee_usd,
                    f"OPEN_{'LONG' if intent.side > 0 else 'SHORT'}({sh}sh)", "", "ENTER",
                    intent.reason_code or "ENTER_OK",
                )
            return True

        # =====================================================================
        # CHRONOLOGICAL DAY-BY-DAY, MINUTE-BY-MINUTE REPLAY LOOP
        # =====================================================================
        for t in range(W.start_idx, n):
            d_str = str(W.dates[t])
            is_trace = d_str in trace_dates
            exited_today = False

            # -----------------------------------------------------------------
            # 0. Overnight Dividend & Short Borrow Accrual (entering day t)
            # -----------------------------------------------------------------
            if pos is not None and t > pos.entry_day_idx:
                nights_step = (pd.Timestamp(W.dates[t]) - pd.Timestamp(W.dates[t - 1])).days
                pos.nights += nights_step
                if W.div[t] > 0.0:
                    signed_div = pos.side * W.div[t]
                    pos.div_per_share += signed_div
                    if account_mode:
                        d_usd = pos.shares * signed_div
                        pos.div_usd += d_usd
                        realized_cash += d_usd
                if pos.side < 0:
                    b_frac = BORROW_ANNUAL * nights_step / 365.0
                    pos.borrow_frac += b_frac
                    if account_mode:
                        pos.borrow_usd += pos.shares * pos.entry_px * b_frac

            # -----------------------------------------------------------------
            # 1. 09:30 MOO AUCTION (Open) — Consumer Rule #1: read pre-open row 569 (NEVER 570!)
            # -----------------------------------------------------------------
            open_px = float(W.o_eff[t])
            if pos is not None and t > pos.entry_day_idx:
                _update_excursion(pos, open_px, open_px)
                snap_moo = self.provider.get_snapshot(t, 569, "MOO")
                # Check overnight gap-through stop first
                stop_hit_open = False
                if pos.stop_adj is not None and np.isfinite(pos.stop_adj):
                    stop_px_t = pos.stop_adj / W.fac[t]
                    if (pos.side > 0 and open_px <= stop_px_t) or (pos.side < 0 and open_px >= stop_px_t):
                        stop_hit_open = True
                        ex_px, ex_fee = _close_position(t, 570, open_px, "STOP", "stop_gap_open")
                        exited_today = True
                        if is_trace or record_all_decisions:
                            _log_journal(
                                t, 570, "MOO", open_px, snap_moo,
                                OrderIntent("EXIT", order_type="STOP", reason_code="STOP_GAP_OPEN"),
                                "N/A", "EXIT_BYPASS", "STOP", ex_px, ex_fee,
                                "FLAT", "stop_gap_open", "EXIT", "STOP_GAP_OPEN",
                            )
                if not stop_hit_open and pos is not None:
                    intent_moo = policy.decide_moo(t, W, snap_moo, pos)
                    if intent_moo.action == "EXIT":
                        ex_px, ex_fee = _close_position(
                            t, 570, open_px, intent_moo.order_type or "MOO",
                            intent_moo.reason_code or "next open (MOO)",
                        )
                        exited_today = True
                        if is_trace or record_all_decisions:
                            _log_journal(
                                t, 570, "MOO", open_px, snap_moo, intent_moo,
                                "N/A", "EXIT_BYPASS", "MOO", ex_px, ex_fee,
                                "FLAT", intent_moo.reason_code or "next open (MOO)",
                                "EXIT", intent_moo.reason_code or "MOO_EXIT",
                            )
                    elif is_trace:
                        _log_journal(
                            t, 570, "MOO", open_px, snap_moo, intent_moo,
                            "N/A", "", "NONE", None, 0.0,
                            f"OPEN_{'LONG' if pos.side > 0 else 'SHORT'}", "", "HOLD", "MOO_HOLD",
                        )
            elif is_trace:
                snap_moo = self.provider.get_snapshot(t, 569, "MOO")
                _log_journal(
                    t, 570, "MOO", open_px, snap_moo, OrderIntent("NOTHING"),
                    "N/A", "", "NONE", None, 0.0, "FLAT", "", "NOTHING", "MOO_FLAT",
                )

            # -----------------------------------------------------------------
            # 2. INTRADAY 1-MINUTE BARS (09:30..15:59) OR HALF-DAY SESSION BAR
            # -----------------------------------------------------------------
            if W.is_full_day[t]:
                pi = int(W.panel_idx[t])
                o_arr = W.m_open[pi]
                h_arr = W.m_high[pi]
                l_arr = W.m_low[pi]
                c_arr = W.m_close[pi]
                v_arr = W.m_vol[pi]

                need_bar_loop = (
                    (pos is not None)
                    or policy.needs_intraday_bars
                    or is_trace
                )
                if need_bar_loop:
                    stop_px_t = (
                        pos.stop_adj / W.fac[t]
                        if (pos is not None and pos.stop_adj is not None and np.isfinite(pos.stop_adj))
                        else None
                    )
                    # Consumer Rule #2: orders formed on row m can ONLY fill starting on bar m+1 (never bar m!)
                    pending_order: Optional[OrderIntent] = None
                    pending_snap: Optional[Dict[str, Any]] = None
                    for k in range(390):
                        m_val = 570 + k
                        bo = float(o_arr[k])
                        bh = float(h_arr[k])
                        bl = float(l_arr[k])
                        bc = float(c_arr[k])
                        bv = float(v_arr[k])

                        # Step 2a: Execute any pending order decided on bar <= m-1 against bar m!
                        if pending_order is not None:
                            po_intent = pending_order
                            po_snap = pending_snap or {}
                            if po_intent.action == "EXIT" and pos is not None:
                                filled = False
                                fill_px = bo
                                if po_intent.order_type == "MARKET":
                                    filled = True
                                    fill_px = bo
                                elif po_intent.order_type == "LIMIT" and po_intent.limit_px is not None:
                                    # Strict 1-cent trade-through on bar m (>= m_decided + 1)
                                    if (pos.side > 0 and bh >= po_intent.limit_px + 0.01) or (pos.side < 0 and bl <= po_intent.limit_px - 0.01):
                                        filled = True
                                        fill_px = po_intent.limit_px
                                elif po_intent.order_type == "STOP" and po_intent.limit_px is not None:
                                    if (pos.side > 0 and bl <= po_intent.limit_px) or (pos.side < 0 and bh >= po_intent.limit_px):
                                        filled = True
                                        fill_px = min(bo, po_intent.limit_px) if pos.side > 0 else max(bo, po_intent.limit_px)
                                if filled:
                                    ex_px, ex_fee = _close_position(
                                        t, m_val, fill_px, po_intent.order_type,
                                        po_intent.reason_code or "intraday_exit",
                                    )
                                    exited_today = True
                                    stop_px_t = None
                                    pending_order = None
                                    if is_trace or record_all_decisions:
                                        _log_journal(
                                            t, m_val, "BAR", bc, po_snap, po_intent,
                                            "N/A", "EXIT_BYPASS", po_intent.order_type, ex_px, ex_fee,
                                            "FLAT", po_intent.reason_code or "intraday_exit",
                                            "EXIT", po_intent.reason_code or "INTRADAY_EXIT",
                                        )
                                elif po_intent.order_type == "MARKET":
                                    pending_order = None
                            elif po_intent.action == "ENTER" and pos is None and (policy.allow_reentry_same_day or not exited_today):
                                filled = False
                                fill_px = bo
                                if po_intent.order_type == "MARKET":
                                    filled = True
                                    fill_px = bo
                                elif po_intent.order_type == "LIMIT" and po_intent.limit_px is not None:
                                    # Strict 1-cent trade-through on bar m (>= m_decided + 1)
                                    if (po_intent.side > 0 and bl <= po_intent.limit_px - 0.01) or (po_intent.side < 0 and bh >= po_intent.limit_px + 0.01):
                                        filled = True
                                        fill_px = po_intent.limit_px
                                elif po_intent.order_type == "STOP" and po_intent.limit_px is not None:
                                    if (po_intent.side > 0 and bh >= po_intent.limit_px) or (po_intent.side < 0 and bl <= po_intent.limit_px):
                                        filled = True
                                        fill_px = max(bo, po_intent.limit_px) if po_intent.side > 0 else min(bo, po_intent.limit_px)
                                if filled:
                                    eq_now = _mark_equity(fill_px)
                                    opened = _try_open_position(
                                        t, m_val, "BAR", fill_px, po_intent, po_snap, eq_now, is_trace
                                    )
                                    pending_order = None
                                    if opened and pos is not None and pos.stop_adj is not None:
                                        stop_px_t = pos.stop_adj / W.fac[t]
                                elif po_intent.order_type == "MARKET":
                                    pending_order = None

                        # Step 2b: Update live 1-minute MAE/MFE & check position stop on bar m (including entry bar m >= entry_min!)
                        if pos is not None and (t > pos.entry_day_idx or (t == pos.entry_day_idx and m_val >= int(pos.entry_ts[-5:-3]) * 60 + int(pos.entry_ts[-2:]))):
                            _update_excursion(pos, bl, bh)
                            if stop_px_t is not None:
                                hit = (pos.side > 0 and bl <= stop_px_t) or (pos.side < 0 and bh >= stop_px_t)
                                if hit:
                                    fill_px = min(bo, stop_px_t) if pos.side > 0 else max(bo, stop_px_t)
                                    snap_bar = self.provider.get_snapshot(t, m_val, "BAR")
                                    ex_px, ex_fee = _close_position(t, m_val, fill_px, "STOP", "stop")
                                    exited_today = True
                                    stop_px_t = None
                                    pending_order = None
                                    if is_trace or record_all_decisions:
                                        _log_journal(
                                            t, m_val, "BAR", bc, snap_bar,
                                            OrderIntent("EXIT", order_type="STOP", reason_code="STOP_1M"),
                                            "N/A", "EXIT_BYPASS", "STOP", ex_px, ex_fee,
                                            "FLAT", "stop", "EXIT", f"STOP_HIT_AT_{minute_to_hhmm(m_val)}",
                                        )
                                    continue

                        # Step 2c: Policy decision at CLOSE of bar m -> queues order for bar m+1 (NEVER fills on bar m!)
                        log_step2c = is_trace or (journal_decision_minutes is not None and (d_str, m_val) in journal_decision_minutes)
                        if policy.needs_intraday_bars or log_step2c:
                            snap_bar = self.provider.get_snapshot(t, m_val, "BAR")
                            intent_bar = (
                                policy.decide_bar(t, m_val, bo, bh, bl, bc, bv, W, snap_bar, pos)
                                if policy.needs_intraday_bars
                                else OrderIntent("HOLD" if pos is not None else "NOTHING")
                            )
                            if intent_bar.action in ("ENTER", "EXIT"):
                                pending_order = intent_bar
                                pending_snap = snap_bar
                                if log_step2c or record_all_decisions:
                                    _log_journal(
                                        t, m_val, "BAR", bc, snap_bar, intent_bar,
                                        "QUEUED", "PENDING_NEXT_BAR", intent_bar.order_type, None, 0.0,
                                        f"OPEN_{'LONG' if pos.side > 0 else 'SHORT'}" if pos is not None else "FLAT",
                                        "", "QUEUE", intent_bar.reason_code or "QUEUED_FOR_M_PLUS_1",
                                    )
                            elif log_step2c:
                                _log_journal(
                                    t, m_val, "BAR", bc, snap_bar, intent_bar,
                                    "N/A", "", "NONE", None, 0.0,
                                    f"OPEN_{'LONG' if pos.side > 0 else 'SHORT'}" if pos is not None else "FLAT",
                                    "", "HOLD" if pos is not None else "NOTHING",
                                    intent_bar.reason_code or ("HOLD" if pos is not None else "NO_SIGNAL"),
                                )
            else:
                # Half-day / non-full day: single synthetic session bar from ext/spy_daily.csv
                bh = float(W.h_file[t])
                bl = float(W.l_file[t])
                bo = float(W.o_file[t])
                bc = float(W.c_official[t])
                if pos is not None and t > pos.entry_day_idx:
                    _update_excursion(pos, bl, bh)
                    if pos.stop_adj is not None and np.isfinite(pos.stop_adj):
                        stop_px_t = pos.stop_adj / W.fac[t]
                        hit = (pos.side > 0 and bl <= stop_px_t) or (pos.side < 0 and bh >= stop_px_t)
                        if hit:
                            fill_px = min(bo, stop_px_t) if pos.side > 0 else max(bo, stop_px_t)
                            snap_hd = self.provider.get_snapshot(t, 780, "HALF_DAY")
                            ex_px, ex_fee = _close_position(t, 780, fill_px, "STOP", "stop")
                            exited_today = True
                            if is_trace or record_all_decisions:
                                _log_journal(
                                    t, 780, "HALF_DAY", bc, snap_hd,
                                    OrderIntent("EXIT", order_type="STOP", reason_code="STOP_HALFDAY"),
                                    "N/A", "EXIT_BYPASS", "STOP", ex_px, ex_fee,
                                    "FLAT", "stop", "EXIT", "STOP_HALFDAY",
                                )

            # -----------------------------------------------------------------
            # 3. 16:00 MOC AUCTION (Official Close; or 13:00 on Half-Days)
            # -----------------------------------------------------------------
            close_px = float(W.c_official[t])
            close_min = 960 if W.is_full_day[t] else 780
            close_phase = "MOC" if W.is_full_day[t] else "HALF_DAY"
            snap_moc = self.provider.get_snapshot(t, close_min, close_phase)

            # Check MOC exit (or end-of-data liquidation)
            if pos is not None and t > pos.entry_day_idx:
                _update_excursion(pos, close_px, close_px)
                intent_exit = policy.decide_moc(t, W, snap_moc, pos, exited_today)
                if intent_exit.action == "EXIT":
                    ex_px, ex_fee = _close_position(
                        t, close_min, close_px, "MOC",
                        intent_exit.reason_code or "moc_exit",
                    )
                    exited_today = True
                    if is_trace or record_all_decisions:
                        _log_journal(
                            t, close_min, close_phase, close_px, snap_moc, intent_exit,
                            "N/A", "EXIT_BYPASS", "MOC", ex_px, ex_fee,
                            "FLAT", intent_exit.reason_code or "moc_exit",
                            "EXIT", intent_exit.reason_code or "MOC_EXIT",
                        )
                elif t == n - 1:
                    ex_px, ex_fee = _close_position(t, close_min, close_px, "MOC", "end of data")
                    exited_today = True
                    if is_trace or record_all_decisions:
                        _log_journal(
                            t, close_min, close_phase, close_px, snap_moc,
                            OrderIntent("EXIT", order_type="MOC", reason_code="END_OF_DATA"),
                            "N/A", "EXIT_BYPASS", "MOC", ex_px, ex_fee,
                            "FLAT", "end of data", "EXIT", "END_OF_DATA",
                        )
                elif is_trace:
                    _log_journal(
                        t, close_min, close_phase, close_px, snap_moc, intent_exit,
                        "N/A", "", "NONE", None, 0.0,
                        f"OPEN_{'LONG' if pos.side > 0 else 'SHORT'}", "", "HOLD", "MOC_HOLD",
                    )

            # Mark-to-market at official close & update drawdown state BEFORE new MOC entries
            eq_close = _mark_equity(close_px)
            if account_mode:
                daily_eq[t] = eq_close
                peak_eq = max(peak_eq, eq_close)
                dd = 1.0 - eq_close / peak_eq
                if dd >= 0.15:
                    cutting = True
                elif dd <= 0.10:
                    cutting = False

            # Check MOC entry
            if pos is None and (policy.allow_reentry_same_day or not exited_today) and t < n - 1:
                intent_entry = policy.decide_moc(t, W, snap_moc, None, exited_today)
                if intent_entry.action == "ENTER":
                    opened = _try_open_position(
                        t, close_min, close_phase, close_px, intent_entry, snap_moc, eq_close, is_trace
                    )
                    if opened and account_mode:
                        daily_eq[t] = _mark_equity(close_px)
                elif is_trace:
                    _log_journal(
                        t, close_min, close_phase, close_px, snap_moc, intent_entry,
                        "N/A", "", "NONE", None, 0.0, "FLAT", "", "NOTHING", "MOC_NO_SIGNAL",
                    )

            if account_mode:
                prev_eq = daily_eq[t]

        blotter_df = pd.DataFrame(trades)
        journal_df = pd.DataFrame(journal_rows)
        return ReplayResult(
            policy_name=policy.name,
            account_mode=account_mode,
            blotter=blotter_df,
            journal=journal_df,
            daily_equity=daily_eq,
            skips=skips,
            dates=W.dates,
        )
