"""
core/weather_replay.py
Historical Replay Simulator for 0DTE Weather Prediction Markets.
Replays station-day METAR time series against CLOB order books,
evaluating nowcast signals, multivariate Kelly sizing, and invariant risk gates.
"""

from dataclasses import dataclass, field
from datetime import datetime, time
from typing import Dict, List, Optional, Tuple
import numpy as np

try:
    from src.execution.multivariate_kelly import BracketMarket, WeatherMultiKellyOptimizer
    from src.execution.weather_risk_gate import WeatherGateContext, WeatherRiskGate
except ImportError:
    from core.multivariate_kelly import BracketMarket, WeatherMultiKellyOptimizer
    from core.weather_risk_gate import WeatherGateContext, WeatherRiskGate


@dataclass
class MetarObservation:
    timestamp: datetime
    temp_f: float
    dewpoint_f: float
    wind_speed_kt: float
    solar_hour: float  # Local solar decimal hour (e.g. 7.88 = 07:53 AM)


@dataclass
class SimulatedOrder:
    bracket_id: str
    target_stake_usd: float
    fill_price: float
    shares: float
    status: str = "FILLED"


@dataclass
class ReplayStationDayResult:
    station: str
    date_str: str
    actual_tmax_f: float
    winning_bracket_id: str
    orders_executed: List[SimulatedOrder]
    gross_payout_usd: float
    total_staked_usd: float
    net_pnl_usd: float
    roi_pct: float
    gate_vetoes: List[str] = field(default_factory=list)


class WeatherReplayEngine:
    """
    Simulates same-day execution of weather models against historical observations
    and discrete prediction market books.
    """

    def __init__(
        self,
        bankroll_usd: float = 100.0,
        max_event_stake_usd: float = 10.0,
        max_portfolio_exposure_usd: float = 30.0,
        max_daily_drawdown_usd: float = 10.0,
    ):
        self.bankroll_usd = bankroll_usd
        self.max_event_stake_usd = max_event_stake_usd
        self.max_portfolio_exposure_usd = max_portfolio_exposure_usd
        self.max_daily_drawdown_usd = max_daily_drawdown_usd
        self.optimizer = WeatherMultiKellyOptimizer()

    def replay_station_day(
        self,
        station: str,
        date_str: str,
        observations: List[MetarObservation],
        available_brackets: List[Tuple[str, float, float, float]], # (id, lower_f, upper_f, clob_ask)
        actual_tmax_f: float,
        nwp_mean_f: float,
        nwp_std_f: float = 1.40,
    ) -> ReplayStationDayResult:
        """
        Runs a full station-day simulation.
        Step 1: Ingest dawn METAR (07:00-08:30) to compute Stage B0 heating delta.
        Step 2: Generate calibrated bracket probabilities.
        Step 3: Run Multivariate Kelly Solver.
        Step 4: Inspect against deterministic risk gate.
        Step 5: Execute fills and score against actual settlement maximum.
        """
        gate_vetoes = []
        orders_executed = []

        # 1. Evaluate Stage B0 Dawn Observations
        # Dawn heating rate: delta between first morning obs (~06:00) and ~07:53 obs
        morning_obs = [obs for obs in observations if 6.0 <= obs.solar_hour <= 8.5]
        if morning_obs:
            first_t = morning_obs[0].temp_f
            last_t = morning_obs[-1].temp_f
            dt_hours = max(0.5, morning_obs[-1].solar_hour - morning_obs[0].solar_hour)
            heating_rate = (last_t - first_t) / dt_hours
            
            # If heating rate is high and dewpoint depression is large, shift nowcast mean upward
            dewpoint_depr = last_t - morning_obs[-1].dewpoint_f
            nowcast_bias = (heating_rate - 2.0) * 0.40 + (dewpoint_depr - 5.0) * 0.05
            nowcast_mean_f = nwp_mean_f + float(np.clip(nowcast_bias, -1.5, 2.5))
        else:
            nowcast_mean_f = nwp_mean_f

        # 2. Build Bracket Probabilities via normal CDF integration
        bracket_markets = []
        for b_id, lower, upper, clob_ask in available_brackets:
            # Midpoint & Z-score
            mid = (lower + upper) / 2.0
            z = (mid - nowcast_mean_f) / nwp_std_f
            
            # Simple Gaussian density approximation
            raw_p = float(np.exp(-0.5 * z**2) / (nwp_std_f * np.sqrt(2 * np.pi)) * (upper - lower))
            bracket_markets.append(
                BracketMarket(
                    bracket_id=b_id,
                    lower_bound=lower,
                    upper_bound=upper,
                    raw_p=raw_p,
                    market_ask=clob_ask,
                    z_score=z,
                )
            )

        # Normalize probabilities across brackets
        total_p = sum(b.raw_p for b in bracket_markets)
        if total_p > 0:
            bracket_markets = [
                BracketMarket(
                    b.bracket_id, b.lower_bound, b.upper_bound,
                    b.raw_p / total_p, b.market_ask, b.z_score
                )
                for b in bracket_markets
            ]

        # 3. Multivariate Kelly Optimization
        allocations = self.optimizer.solve(
            bracket_markets,
            bankroll_usd=self.bankroll_usd,
            max_event_stake_usd=self.max_event_stake_usd,
        )

        # 4. Invariant Risk Gate Inspection
        current_committed = 0.0
        gate_ctx = WeatherGateContext(
            portfolio_exposure_usd=0.0,
            max_portfolio_exposure_usd=self.max_portfolio_exposure_usd,
            current_station_exposure_usd=0.0,
            max_station_exposure_usd=self.max_event_stake_usd,
            daily_drawdown_usd=0.0,
            max_daily_drawdown_usd=self.max_daily_drawdown_usd,
            active_station_open_orders=0,
            max_station_orders=3,
            has_unreconciled_orders=False,
            is_safe_passage_online=True,
        )

        for alloc in allocations:
            target_stake = alloc.target_stake_pct * self.bankroll_usd
            if target_stake < 0.50:
                continue

            approved, reason = WeatherRiskGate.inspect_order(station, target_stake, gate_ctx)
            if not approved:
                gate_vetoes.append(f"{alloc.bracket_id}: {reason}")
                continue

            shares = target_stake / alloc.market_ask
            orders_executed.append(
                SimulatedOrder(
                    bracket_id=alloc.bracket_id,
                    target_stake_usd=target_stake,
                    fill_price=alloc.market_ask,
                    shares=shares,
                )
            )
            current_committed += target_stake
            gate_ctx.portfolio_exposure_usd += target_stake
            gate_ctx.current_station_exposure_usd += target_stake
            gate_ctx.active_station_open_orders += 1

        # 5. Settlement & PnL Scoring
        # Find winning bracket
        winning_bracket = None
        for b_id, lower, upper, _ in available_brackets:
            if lower <= actual_tmax_f <= upper:
                winning_bracket = b_id
                break

        gross_payout = 0.0
        total_staked = sum(o.target_stake_usd for o in orders_executed)

        for order in orders_executed:
            if order.bracket_id == winning_bracket:
                # Wins $1.00 per share
                gross_payout += order.shares * 1.00

        net_pnl = gross_payout - total_staked
        roi_pct = (net_pnl / total_staked * 100.0) if total_staked > 0 else 0.0

        return ReplayStationDayResult(
            station=station,
            date_str=date_str,
            actual_tmax_f=actual_tmax_f,
            winning_bracket_id=winning_bracket or "OUT_OF_BOUNDS",
            orders_executed=orders_executed,
            gross_payout_usd=round(gross_payout, 2),
            total_staked_usd=round(total_staked, 2),
            net_pnl_usd=round(net_pnl, 2),
            roi_pct=round(roi_pct, 2),
            gate_vetoes=gate_vetoes,
        )
