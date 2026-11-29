"""
core/multivariate_kelly.py
Analytical Smoczynski-Tomkins Multivariate Kelly Solver with Bayesian Tail Shrinkage
for 1-of-N Mutually Exclusive Prediction Markets.
"""

from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
import numpy as np


@dataclass(frozen=True)
class BracketMarket:
    bracket_id: str
    lower_bound: float
    upper_bound: float
    raw_p: float           # Model probability
    market_ask: float       # CLOB best ask price \pi_i
    z_score: float          # Standardized distance from nowcast mean: (T_mid - \mu) / \sigma


@dataclass
class AllocationResult:
    bracket_id: str
    target_stake_pct: float  # Fraction of bankroll f_i^*
    revenue_rate: float      # r_i = p_i / \pi_i
    calibrated_p: float
    market_ask: float


class WeatherMultiKellyOptimizer:
    """
    Multivariate Kelly Optimizer for mutually exclusive, collectively exhaustive
    temperature brackets on prediction markets (Polymarket / Kalshi).
    
    Eliminates multi-bracket self-cannibalization by solving the exact Karush-Kuhn-Tucker
    (KKT) conditions derived by Smoczynski and Tomkins (2010), paired with Bayesian
    epistemic tail shrinkage to resolve the Longshot Inversion Bias.
    """

    def __init__(
        self,
        tail_shrinkage_alpha: float = 0.35,
        max_tail_z: float = 2.50,
        fractional_kelly: float = 0.50,  # Half-Kelly safety scaling
        min_bracket_edge: float = 0.03,  # Minimum 3% probability edge
    ):
        self.alpha = tail_shrinkage_alpha
        self.max_tail_z = max_tail_z
        self.fractional_kelly = fractional_kelly
        self.min_edge = min_bracket_edge

    def apply_tail_shrinkage(self, brackets: List[BracketMarket]) -> List[BracketMarket]:
        """
        Dampens Gaussian tail probabilities to prevent epistemic variance from generating
        artificial positive edge on cheap tail contracts.
        Formula: p_i_shrunk = p_i^(1 + \alpha * |z_i|), with hard clip at |z_i| > max_tail_z.
        """
        shrunk_brackets = []
        unnormalized_p = []

        for b in brackets:
            # Hard clip beyond max Z-score threshold
            if abs(b.z_score) > self.max_tail_z:
                p_shrunk = 0.0
            else:
                # Exponential penalty scaling with distance from forecast mean
                penalty = 1.0 + self.alpha * abs(b.z_score)
                p_shrunk = max(0.0, b.raw_p) ** penalty

            unnormalized_p.append(p_shrunk)

        total_mass = sum(unnormalized_p)
        if total_mass <= 0:
            return brackets

        for b, p_norm in zip(brackets, unnormalized_p):
            calibrated_p = p_norm / total_mass
            shrunk_brackets.append(
                BracketMarket(
                    bracket_id=b.bracket_id,
                    lower_bound=b.lower_bound,
                    upper_bound=b.upper_bound,
                    raw_p=calibrated_p,
                    market_ask=b.market_ask,
                    z_score=b.z_score,
                )
            )
        return shrunk_brackets

    def solve(
        self,
        raw_brackets: List[BracketMarket],
        bankroll_usd: float,
        max_event_stake_usd: float,
    ) -> List[AllocationResult]:
        """
        Computes the exact Smoczynski-Tomkins portfolio on the 1-of-N simplex.
        """
        if bankroll_usd <= 0 or max_event_stake_usd <= 0:
            return []

        # Step 1: Apply epistemic tail shrinkage
        brackets = self.apply_tail_shrinkage(raw_brackets)

        # Step 2: Filter invalid prices and verify positive edge
        valid = [
            b for b in brackets
            if 0.01 <= b.market_ask <= 0.99 and (b.raw_p - b.market_ask) >= self.min_edge
        ]
        if not valid:
            return []

        # Sort descending by revenue rate r_i = p_i / \pi_i
        sorted_brackets = sorted(
            valid, key=lambda b: (b.raw_p / b.market_ask), reverse=True
        )

        # Step 3: Sequential reserve rate scan
        # R(S_k) = (1 - \sum p_i) / (1 - \sum \pi_i)
        cum_p = 0.0
        cum_pi = 0.0
        active_set: List[BracketMarket] = []
        optimal_reserve = 1.0

        for b in sorted_brackets:
            candidate_p = cum_p + b.raw_p
            candidate_pi = cum_pi + b.market_ask

            if candidate_pi >= 1.0 or candidate_p >= 1.0:
                break

            candidate_reserve = (1.0 - candidate_p) / (1.0 - candidate_pi)
            revenue_rate = b.raw_p / b.market_ask

            # KKT Stationarity: bracket enters active set iff r_i > R(S_{k-1})
            if revenue_rate > candidate_reserve:
                active_set.append(b)
                cum_p = candidate_p
                cum_pi = candidate_pi
                optimal_reserve = candidate_reserve
            else:
                break

        if not active_set:
            return []

        # Step 4: Enforce Topological Adjacency Constraint
        # Must be either single-shot (k=1) or adjacent 2-bracket straddle (k=2)
        if len(active_set) > 2:
            # Truncate to top 2 to eliminate multi-bracket cannibalization
            active_set = active_set[:2]
            cum_p = sum(b.raw_p for b in active_set)
            cum_pi = sum(b.market_ask for b in active_set)
            optimal_reserve = (1.0 - cum_p) / (1.0 - cum_pi)

        if len(active_set) == 2:
            # Confirm the two brackets are contiguous
            b1, b2 = active_set[0], active_set[1]
            are_contiguous = (
                np.isclose(b1.upper_bound, b2.lower_bound) or
                np.isclose(b2.upper_bound, b1.lower_bound)
            )
            if not are_contiguous:
                # Gap straddle detected: revert to single-shot modal winner
                active_set = [active_set[0]]
                optimal_reserve = (1.0 - active_set[0].raw_p) / (1.0 - active_set[0].market_ask)

        # Step 5: Calculate exact stakes: f_i^* = p_i - \pi_i * R(S^*)
        results = []
        total_stake_pct = 0.0

        for b in active_set:
            f_i = b.raw_p - (b.market_ask * optimal_reserve)
            # Scale by fractional Kelly multiplier
            f_i_scaled = max(0.0, f_i * self.fractional_kelly)
            total_stake_pct += f_i_scaled

            results.append(
                AllocationResult(
                    bracket_id=b.bracket_id,
                    target_stake_pct=f_i_scaled,
                    revenue_rate=(b.raw_p / b.market_ask),
                    calibrated_p=b.raw_p,
                    market_ask=b.market_ask,
                )
            )

        # Enforce maximum capital stake ceiling
        total_dollar_alloc = total_stake_pct * bankroll_usd
        if total_dollar_alloc > max_event_stake_usd:
            scale_down = max_event_stake_usd / total_dollar_alloc
            for res in results:
                res.target_stake_pct *= scale_down

        return results
