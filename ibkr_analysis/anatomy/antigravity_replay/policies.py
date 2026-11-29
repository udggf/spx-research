"""Fixed calibration policies for Playbook B (Connors dip-buy) and Playbook E (late-day fade).

Matches PREREG_2026-11-22_v2-1-playbook-B_v1.md and PREREG_2026-11-22_v2-1-playbook-E_v1.md exactly.
"""
from __future__ import annotations

from typing import Any, Dict, Optional

import numpy as np

from antigravity_replay.engine import OrderIntent, Position, ReplayPolicy
from antigravity_replay.market_data import MarketWorld


class PlaybookBPolicy(ReplayPolicy):
    """Playbook B: Connors cumulative RSI(2) < 35 & close > SMA200, MOC entry, close > SMA5 MOC exit.

    Supports:
    - BASE: l1='OFF', l2='OFF', l3_rv='OFF', l3_cs='OFF', stop_atr=None
    - FULL (2016-19 plateau pick): l1='OFF', l2='OFF', l3_rv='OFF', l3_cs='ON', stop_atr=None
    - Minute-by-minute intraday stop grid: stop_atr in (1.0, 2.0, 3.0) ATR(14) below signal-day low.
    """

    def __init__(
        self,
        name: str = "PlaybookB_BASE",
        l1: str = "OFF",
        l2_band: Optional[float] = None,
        l3_rv: Optional[float] = None,
        l3_cs: bool = False,
        stop_atr: Optional[float] = None,
    ):
        self.name = name
        self.l1 = l1
        self.l2_band = l2_band
        self.l3_rv = l3_rv
        self.l3_cs = l3_cs
        self.stop_atr = stop_atr
        self.needs_intraday_bars = False  # Intraday stops are handled automatically by engine on every 1m bar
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
        # 1. Exit check for open position
        if pos is not None:
            if snap.get("CAL_playbook_B_exit_sma5", False):
                return OrderIntent(
                    action="EXIT",
                    order_type="MOC",
                    reason_code="close>SMA5",
                )
            return OrderIntent(action="HOLD", reason_code="HOLD_BELOW_SMA5")

        if exited_today:
            return OrderIntent(action="NOTHING", reason_code="NO_REENTRY_EXIT_DAY")

        # 2. Entry check: Base L4 + optional L1/L2/L3 filters
        if not snap.get("CAL_playbook_B_fire", False):
            return OrderIntent(action="NOTHING", reason_code="L4_NO_DIP")

        reasons = ["L4_CUM_RSI2_LT_35_ABOVE_SMA200"]
        if self.l1 == "VIX<35":
            if not (snap.get("CAL_vix_prev", np.nan) < 35.0):
                return OrderIntent(action="NOTHING", reason_code="FILTER_L1_VIX_GE_35")
            reasons.append("L1_VIX_LT_35")
        elif self.l1 == "UP":
            if snap.get("CAL_ruleA_daily_num", 0) != 1:
                return OrderIntent(action="NOTHING", reason_code="FILTER_L1_NOT_UP")
            reasons.append("L1_RULEA_UP")

        if self.l2_band is not None:
            if not (snap.get("CAL_support_dist_atr", np.inf) <= self.l2_band):
                return OrderIntent(action="NOTHING", reason_code="FILTER_L2_SUPPORT")
            reasons.append(f"L2_SUP_LE_{self.l2_band}ATR")

        if self.l3_rv is not None:
            if not (snap.get("CAL_relvol_daily", np.nan) >= self.l3_rv):
                return OrderIntent(action="NOTHING", reason_code="FILTER_L3_RVOL")
            reasons.append(f"L3_RVOL_GE_{self.l3_rv}")

        if self.l3_cs:
            if not snap.get("CAL_cs_below_med", False):
                return OrderIntent(action="NOTHING", reason_code="FILTER_L3_CS_SPREAD")
            reasons.append("L3_CS_LT_MED")

        stop_adj = None
        stop_px_init = None
        if self.stop_atr is not None:
            stop_adj = float(world.al[day_idx] - self.stop_atr * world.atr14_adj[day_idx])
            stop_px_init = stop_adj / float(world.fac[day_idx])
            reasons.append(f"L5_STOP_{self.stop_atr}ATR")

        return OrderIntent(
            action="ENTER",
            side=1,
            order_type="MOC",
            stop_adj=stop_adj,
            stop_px_initial=stop_px_init,
            reason_code="|".join(reasons),
            meta=dict(
                vix_prev=round(float(snap.get("CAL_vix_prev", np.nan)), 2),
                ruleA_state=snap.get("CAL_ruleA_daily", ""),
                cum_rsi2=round(float(snap.get("CAL_cum_rsi2", np.nan)), 1),
                above_sma200=bool(snap.get("CAL_above_sma200", False)),
                support_dist_atr=round(float(snap.get("CAL_support_dist_atr", np.nan)), 2),
                relvol=round(float(snap.get("CAL_relvol_daily", np.nan)), 2),
                cs_bp=round(float(snap.get("CAL_cs_bp", np.nan)), 2),
            ),
        )


class PlaybookEPolicy(ReplayPolicy):
    """Playbook E: Late-day fade (15:50 -> 15:59 move > 1.5 sd -> fade at 16:00 MOC to next 09:30 MOO).

    Supports:
    - BASE: l1='OFF', l2=False, l3=False
    - PICK (2016-19 plateau pick): l1='OFF', l2=True, l3=False
    """

    def __init__(
        self,
        name: str = "PlaybookE_BASE",
        l1: str = "OFF",
        l2: bool = False,
        l3: bool = False,
    ):
        self.name = name
        self.l1 = l1
        self.l2 = l2
        self.l3 = l3
        self.needs_intraday_bars = False
        self.allow_reentry_same_day = True
        self.excess_benchmark = "overnight"
        # Matches playbook_E_v1.py line 125: overnight position is marked flat at entry close,
        # full $0.009/sh round-trip commission is settled at next-morning MOO exit.
        self.deduct_entry_comm_at_close = False

    def decide_moo(
        self,
        day_idx: int,
        world: MarketWorld,
        snap: Dict[str, Any],
        pos: Optional[Position],
    ) -> OrderIntent:
        if pos is not None:
            return OrderIntent(
                action="EXIT",
                order_type="MOO",
                reason_code="next open (MOO)",
            )
        return OrderIntent(action="NOTHING")

    def decide_moc(
        self,
        day_idx: int,
        world: MarketWorld,
        snap: Dict[str, Any],
        pos: Optional[Position],
        exited_today: bool,
    ) -> OrderIntent:
        if pos is not None:
            return OrderIntent(action="HOLD")
        # Full trading days only (known at 15:59 before 16:00 MOC)
        if not snap.get("CAL_is_full_day", False):
            return OrderIntent(action="NOTHING", reason_code="HALF_DAY_SKIP")
        if not snap.get("CAL_playbook_E_fire", False):
            return OrderIntent(action="NOTHING", reason_code="L4_NO_LATE_MOVE")

        r10 = float(snap["CAL_move_1550_1559"])
        side = int(snap["CAL_playbook_E_side"])
        reasons = [f"L4_LATE_FADE_{'SHORT' if side < 0 else 'LONG'}"]

        if self.l1 == "calm":
            if not snap.get("CAL_calm_prev", False):
                return OrderIntent(action="NOTHING", reason_code="FILTER_L1_NOT_CALM")
            reasons.append("L1_CALM")
        elif self.l1 == "DOWN":
            if snap.get("CAL_ruleA_prev_num", 0) != -1:
                return OrderIntent(action="NOTHING", reason_code="FILTER_L1_NOT_DOWN")
            reasons.append("L1_RULEA_DOWN")

        if self.l2:
            posr = float(snap.get("CAL_pos_in_day_range_1559", 0.5))
            ok_l2 = ((r10 > 0) and (posr >= 0.9)) or ((r10 < 0) and (posr <= 0.1))
            if not ok_l2:
                return OrderIntent(action="NOTHING", reason_code="FILTER_L2_NOT_EXTREME")
            reasons.append("L2_EXTREME_10PCT")

        if self.l3:
            if not (snap.get("CAL_close_window_relvol", np.nan) >= 1.0):
                return OrderIntent(action="NOTHING", reason_code="FILTER_L3_VOL_LT_1X")
            reasons.append("L3_VOL_GE_1X")

        return OrderIntent(
            action="ENTER",
            side=side,
            order_type="MOC",
            reason_code="|".join(reasons),
            meta=dict(
                vix_prev=round(float(snap.get("CAL_vix_prev", np.nan)), 2),
                ruleA_state=snap.get("CAL_ruleA_prev", ""),
                move_1550_1559_pct=round(100.0 * r10, 3),
                move_in_sd=round(float(snap.get("CAL_move_in_sd", np.nan)), 2),
                pos_in_day_range=round(float(snap.get("CAL_pos_in_day_range_1559", np.nan)), 2),
                close_window_relvol=round(float(snap.get("CAL_close_window_relvol", np.nan)), 2),
                price_1559=round(float(snap.get("CAL_price_1559", np.nan)), 2),
            ),
        )
