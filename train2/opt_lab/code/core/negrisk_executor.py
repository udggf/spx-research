"""
core/negrisk_executor.py
Execution engine for evaluating and sizing trades on Polymarket's Negative Risk contracts
(CTF / NegRiskAdapter), exploiting the final-hours Favorite-Longshot Bias.
"""

from dataclasses import dataclass
from typing import Optional


@dataclass
class NoArbitrageOpportunity:
    market_id: str
    bracket_id: str
    fav_yes_ask: float       # \pi_i^{YES}
    fav_no_ask: float        # \pi_i^{NO}
    model_p_yes: float       # Model probability p_i
    expected_edge_no: float  # (1 - p_i) - \pi_i^{NO}
    recommended_stake_usd: float


class NegRiskFavoriteHarvester:
    """
    Identifies and sizes short trades on overpriced favorites in the final hours
    leading up to daily temperature settlement on Polymarket.
    
    In Polymarket NegRisk, buying the NO token on bracket i (N_i) is state-wise
    payoff-equivalent to holding all N-1 other YES tokens.
    """

    def __init__(
        self,
        min_favorite_p: float = 0.50,
        min_overpricing_delta: float = 0.08,  # Market ask exceeds model by >= 8¢
        max_no_price: float = 0.35,           # Only buy NO if priced <= 35¢
        fractional_kelly: float = 0.50,
    ):
        self.min_fav_p = min_favorite_p
        self.min_delta = min_overpricing_delta
        self.max_no_price = max_no_price
        self.fractional_kelly = fractional_kelly

    def evaluate_favorite_for_buy_no(
        self,
        market_id: str,
        bracket_id: str,
        model_p_yes: float,
        clob_yes_ask: float,
        clob_no_ask: float,
        bankroll_usd: float,
        max_single_bet_usd: float,
    ) -> Optional[NoArbitrageOpportunity]:
        """
        Evaluates whether a Polymarket weather favorite is overpriced enough to short via NO tokens.
        """
        # Step 1: Verify the bracket is a market favorite with severe overpricing
        if clob_yes_ask < self.min_fav_p:
            return None

        # Check if the market is pricing the favorite significantly above nowcast truth
        overpricing = clob_yes_ask - model_p_yes
        if overpricing < self.min_delta:
            return None

        # Step 2: Calculate Edge on the NO ticket
        # Win probability of NO is p_NO = 1 - p_YES
        p_no = 1.0 - model_p_yes
        edge_no = p_no - clob_no_ask

        if edge_no <= 0.03 or clob_no_ask > self.max_no_price:
            return None

        # Step 3: Exact Kelly Sizing for Single NO Ticket
        # b_NO = (1 - \pi_NO) / \pi_NO
        b_no = (1.0 - clob_no_ask) / clob_no_ask
        f_no = (p_no * b_no - (1.0 - p_no)) / b_no
        f_scaled = max(0.0, f_no * self.fractional_kelly)

        stake_usd = min(f_scaled * bankroll_usd, max_single_bet_usd)
        if stake_usd < 1.00:
            return None

        return NoArbitrageOpportunity(
            market_id=market_id,
            bracket_id=bracket_id,
            fav_yes_ask=clob_yes_ask,
            fav_no_ask=clob_no_ask,
            model_p_yes=model_p_yes,
            expected_edge_no=edge_no,
            recommended_stake_usd=round(stake_usd, 2),
        )
