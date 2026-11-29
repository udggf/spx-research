"""
core/weather_engine.py
End-to-End 6-Stage Master Execution Engine for 1-of-N Weather Prediction Markets.
Integrates synoptic regime calibration, Bayesian epistemic shrinkage, Smoczynski-Tomkins
multivariate Kelly sizing, non-cannibalizing feasibility wedge enforcement, and risk gates.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import numpy as np

try:
    from src.execution.multivariate_kelly import BracketMarket, WeatherMultiKellyOptimizer
    from src.execution.negrisk_executor import NegRiskFavoriteHarvester, NoArbitrageOpportunity
    from src.execution.synoptic_regime import SynopticRegimeInputs, calibrate_synoptic_regime
    from src.execution.weather_risk_gate import WeatherGateContext, WeatherRiskGate
except ImportError:
    from core.multivariate_kelly import BracketMarket, WeatherMultiKellyOptimizer
    from core.negrisk_executor import NegRiskFavoriteHarvester, NoArbitrageOpportunity
    from core.synoptic_regime import SynopticRegimeInputs, calibrate_synoptic_regime
    from core.weather_risk_gate import WeatherGateContext, WeatherRiskGate


@dataclass
class OrderIntent:
    station: str
    bracket_id: str
    token_type: str        # "YES" or "NO"
    target_stake_usd: float
    price: float
    shares: float
    rationale: str


@dataclass
class ExecutionDecision:
    station: str
    status: str            # "EXECUTED", "ABSTAINED", "GATE_REJECTED"
    orders: List[OrderIntent]
    mu_adj: float
    sigma_adj: float
    rationale: str


class WeatherExecutionEngine:
    """
    Master Decision and Order Generation Daemon.
    Enforces the full 6-stage quantitative decision pipeline:
    1. Synoptic & Volatility Regime Gate
    2. Bayesian Epistemic Tail Shrinkage & Conviction Ranking
    3. Polymarket NegRisk (NO) Arbitrage Evaluation
    4. Contiguity & Cardinality Filter (k_max <= 2, No Gaps)
    5. Single-Shot vs Adjacent 2-Straddle Conditional Hurdle
    6. Non-Cannibalizing Feasible Wedge Projection & Invariant Gate
    """

    def __init__(
        self,
        min_payout_floor_roi: float = 0.15,
        min_edge_threshold: float = 0.04,
        kelly_fraction: float = 0.35,
        max_event_risk_frac: float = 0.05,
    ):
        self.min_roi = min_payout_floor_roi
        self.min_edge = min_edge_threshold
        self.kelly_fraction = kelly_fraction
        self.max_event_risk_frac = max_event_risk_frac
        self.negrisk_harvester = NegRiskFavoriteHarvester()
        self.multi_kelly = WeatherMultiKellyOptimizer(
            fractional_kelly=kelly_fraction,
            min_bracket_edge=min_edge_threshold,
        )

    def evaluate_station_event(
        self,
        station: str,
        syn: SynopticRegimeInputs,
        brackets: List[BracketMarket],
        gate_ctx: WeatherGateContext,
        bankroll_usd: float,
        is_celsius: bool = False,
        no_token_quotes: Optional[Dict[str, float]] = None,
    ) -> ExecutionDecision:
        """
        Runs the full 6-stage decision pipeline for a single station-day event.
        """
        no_quotes = no_token_quotes or {}

        # -------------------------------------------------------------
        # Stage 1: Synoptic Regime Calibration & Volatility Gate
        # -------------------------------------------------------------
        mu_adj, sigma_adj = calibrate_synoptic_regime(syn, is_celsius=is_celsius)
        sigma_max = 1.20 if is_celsius else 2.10

        if sigma_adj > sigma_max:
            return ExecutionDecision(
                station=station,
                status="ABSTAINED",
                orders=[],
                mu_adj=mu_adj,
                sigma_adj=sigma_adj,
                rationale=(
                    f"STAGE_1_ABSTAIN: Frontal phase uncertainty sigma_adj ({sigma_adj:.2f}) "
                    f"exceeds ceiling ({sigma_max:.2f})"
                ),
            )

        # -------------------------------------------------------------
        # Stage 2: Evaluate Negative Risk (NO) Arbitrage
        # -------------------------------------------------------------
        # Re-compute probabilities centered at mu_adj, sigma_adj
        recalibrated_brackets: List[BracketMarket] = []
        for b in brackets:
            mid_t = 0.5 * (b.lower_bound + b.upper_bound)
            z = (mid_t - mu_adj) / sigma_adj
            raw_p = float(
                np.exp(-0.5 * z**2) / (sigma_adj * np.sqrt(2.0 * np.pi))
                * (b.upper_bound - b.lower_bound)
            )
            recalibrated_brackets.append(
                BracketMarket(
                    bracket_id=b.bracket_id,
                    lower_bound=b.lower_bound,
                    upper_bound=b.upper_bound,
                    raw_p=raw_p,
                    market_ask=b.market_ask,
                    z_score=z,
                )
            )

        # Normalize probabilities
        tot_p = sum(b.raw_p for b in recalibrated_brackets)
        if tot_p > 0:
            recalibrated_brackets = [
                BracketMarket(
                    b.bracket_id, b.lower_bound, b.upper_bound,
                    b.raw_p / tot_p, b.market_ask, b.z_score
                )
                for b in recalibrated_brackets
            ]

        # Check if an overpriced favorite warrants a Buy-NO order
        for b in recalibrated_brackets:
            no_ask = no_quotes.get(b.bracket_id)
            if no_ask is not None:
                opp = self.negrisk_harvester.evaluate_favorite_for_buy_no(
                    market_id=b.bracket_id,
                    bracket_id=b.bracket_id,
                    model_p_yes=b.raw_p,
                    clob_yes_ask=b.market_ask,
                    clob_no_ask=no_ask,
                    bankroll_usd=bankroll_usd,
                    max_single_bet_usd=gate_ctx.max_station_exposure_usd,
                )
                if opp is not None:
                    # Run pre-trade gate check on NO order
                    approved, reason = WeatherRiskGate.inspect_order(
                        station, opp.recommended_stake_usd, gate_ctx
                    )
                    if approved:
                        shares = opp.recommended_stake_usd / opp.fav_no_ask
                        return ExecutionDecision(
                            station=station,
                            status="EXECUTED",
                            orders=[
                                OrderIntent(
                                    station=station,
                                    bracket_id=opp.bracket_id,
                                    token_type="NO",
                                    target_stake_usd=opp.recommended_stake_usd,
                                    price=opp.fav_no_ask,
                                    shares=shares,
                                    rationale=(
                                        f"STAGE_3_BUY_NO: Overpriced favorite short. "
                                        f"YES ask={opp.fav_yes_ask:.2f}, model={opp.model_p_yes:.2f}, "
                                        f"edge={opp.expected_edge_no:.2f}"
                                    ),
                                )
                            ],
                            mu_adj=mu_adj,
                            sigma_adj=sigma_adj,
                            rationale="STAGE_3_NEGRISK_FAVORITE_HARVEST",
                        )

        # -------------------------------------------------------------
        # Stages 4, 5, 6: Multivariate Kelly + Feasible Wedge Projection
        # -------------------------------------------------------------
        max_event_stake = min(
            bankroll_usd * self.max_event_risk_frac,
            gate_ctx.max_station_exposure_usd
        )
        allocations = self.multi_kelly.solve(
            recalibrated_brackets,
            bankroll_usd=bankroll_usd,
            max_event_stake_usd=max_event_stake,
        )

        if not allocations:
            return ExecutionDecision(
                station=station,
                status="ABSTAINED",
                orders=[],
                mu_adj=mu_adj,
                sigma_adj=sigma_adj,
                rationale="NO_POSITIVE_EDGE_OR_ALL_FILTERED",
            )

        # Build candidate orders and check the non-cannibalizing feasibility wedge
        approved_orders: List[OrderIntent] = []
        total_staked = sum(a.target_stake_pct * bankroll_usd for a in allocations)

        for alloc in allocations:
            stake_usd = alloc.target_stake_pct * bankroll_usd
            if stake_usd < 0.50:
                continue

            # Verify positive payout floor: (stake / ask) > total_staked * (1 + min_roi)
            gross_win = stake_usd / alloc.market_ask
            if len(allocations) > 1 and gross_win < (total_staked * (1.0 + self.min_roi)):
                # Fails non-cannibalization floor
                continue

            # Invariant Risk Gate Inspection
            approved, reason = WeatherRiskGate.inspect_order(station, stake_usd, gate_ctx)
            if not approved:
                return ExecutionDecision(
                    station=station,
                    status="GATE_REJECTED",
                    orders=[],
                    mu_adj=mu_adj,
                    sigma_adj=sigma_adj,
                    rationale=f"GATE_REJECT: {reason}",
                )

            shares = stake_usd / alloc.market_ask
            approved_orders.append(
                OrderIntent(
                    station=station,
                    bracket_id=alloc.bracket_id,
                    token_type="YES",
                    target_stake_usd=round(stake_usd, 2),
                    price=alloc.market_ask,
                    shares=round(shares, 2),
                    rationale=(
                        f"MultiKelly allocation: p={alloc.calibrated_p:.2f}, "
                        f"ask={alloc.market_ask:.2f}, r={alloc.revenue_rate:.2f}"
                    ),
                )
            )

        if not approved_orders:
            return ExecutionDecision(
                station=station,
                status="ABSTAINED",
                orders=[],
                mu_adj=mu_adj,
                sigma_adj=sigma_adj,
                rationale="CANNIBALIZATION_FLOOR_REJECTED_SECONDARY_STAKES",
            )

        return ExecutionDecision(
            station=station,
            status="EXECUTED",
            orders=approved_orders,
            mu_adj=mu_adj,
            sigma_adj=sigma_adj,
            rationale=f"SUCCESS: {len(approved_orders)} bracket(s) executed",
        )
