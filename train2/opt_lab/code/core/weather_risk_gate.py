"""
core/weather_risk_gate.py
Deterministic Invariant Risk Gate adapted from 0dte-workbench for Polymarket Weather Trading.
Enforces institutional limits on global exposure, station concentration, drawdown, and reconciliation.
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class WeatherGateContext:
    portfolio_exposure_usd: float
    max_portfolio_exposure_usd: float
    current_station_exposure_usd: float
    max_station_exposure_usd: float
    daily_drawdown_usd: float
    max_daily_drawdown_usd: float
    active_station_open_orders: int
    max_station_orders: int
    has_unreconciled_orders: bool
    is_safe_passage_online: bool


class WeatherRiskGate:
    """
    Synchronous Invariant Check Gate.
    All orders must pass all invariants before being forwarded to CLOB execution.
    """

    @staticmethod
    def inspect_order(
        station: str,
        order_stake_usd: float,
        ctx: WeatherGateContext,
    ) -> Tuple[bool, str]:
        """
        Validates order against invariant safety limits.
        Returns (is_approved, reject_reason).
        """
        # Invariant 1: Hardware Signer connectivity
        if not ctx.is_safe_passage_online:
            return False, "GATE_HALT: SafePassage signer daemon offline"

        # Invariant 2: Exchange reconciliation state
        if ctx.has_unreconciled_orders:
            return False, "GATE_HALT: Active unexplained reconciliation discrepancy"

        # Invariant 3: Daily drawdown limit
        if ctx.daily_drawdown_usd >= ctx.max_daily_drawdown_usd:
            return False, (
                f"GATE_HALT: Daily drawdown (${ctx.daily_drawdown_usd:.2f}) "
                f"exceeded cap (${ctx.max_daily_drawdown_usd:.2f})"
            )

        # Invariant 4: Global portfolio exposure
        if (ctx.portfolio_exposure_usd + order_stake_usd) > ctx.max_portfolio_exposure_usd:
            return False, (
                f"GATE_REJECT: Global exposure cap exceeded "
                f"(${ctx.portfolio_exposure_usd + order_stake_usd:.2f} > "
                f"${ctx.max_portfolio_exposure_usd:.2f})"
            )

        # Invariant 5: Station-level concentration limit
        if (ctx.current_station_exposure_usd + order_stake_usd) > ctx.max_station_exposure_usd:
            return False, (
                f"GATE_REJECT: Station {station} exposure cap exceeded "
                f"(${ctx.current_station_exposure_usd + order_stake_usd:.2f} > "
                f"${ctx.max_station_exposure_usd:.2f})"
            )

        # Invariant 6: Max open orders per station
        if ctx.active_station_open_orders >= ctx.max_station_orders:
            return False, (
                f"GATE_REJECT: Station {station} has reached open order limit "
                f"({ctx.max_station_orders})"
            )

        # Invariant 7: Minimum valid order size
        if order_stake_usd < 0.50:
            return False, f"GATE_REJECT: Order stake (${order_stake_usd:.2f}) below minimum $0.50"

        return True, "APPROVED"
