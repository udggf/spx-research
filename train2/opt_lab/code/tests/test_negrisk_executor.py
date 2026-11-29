"""
tests/test_negrisk_executor.py
Unit tests verifying Polymarket NegRisk favorite evaluation and Buy-NO sizing.
"""

import pytest
try:
    from src.execution.negrisk_executor import NegRiskFavoriteHarvester
except ImportError:
    from core.negrisk_executor import NegRiskFavoriteHarvester


def test_evaluates_overpriced_favorite():
    harvester = NegRiskFavoriteHarvester(min_favorite_p=0.50, min_overpricing_delta=0.08)
    
    # Model nowcast indicates favorite has 60% probability, but market bids YES to 85¢ (NO ask = 15¢)
    # Expected edge on NO: (1 - 0.60) - 0.15 = 0.25 (25% edge)
    opp = harvester.evaluate_favorite_for_buy_no(
        market_id="0x123",
        bracket_id="KMIA-84-85",
        model_p_yes=0.60,
        clob_yes_ask=0.85,
        clob_no_ask=0.15,
        bankroll_usd=100.0,
        max_single_bet_usd=10.0,
    )

    assert opp is not None
    assert opp.bracket_id == "KMIA-84-85"
    assert opp.expected_edge_no == pytest.approx(0.25)
    assert 1.0 <= opp.recommended_stake_usd <= 10.0


def test_ignores_fairly_priced_favorite():
    harvester = NegRiskFavoriteHarvester(min_favorite_p=0.50, min_overpricing_delta=0.08)
    
    # Model nowcast is 65%, market ask is 68% (overpricing delta = 0.03 < 0.08)
    opp = harvester.evaluate_favorite_for_buy_no(
        market_id="0x123",
        bracket_id="KMIA-84-85",
        model_p_yes=0.65,
        clob_yes_ask=0.68,
        clob_no_ask=0.32,
        bankroll_usd=100.0,
        max_single_bet_usd=10.0,
    )

    assert opp is None
