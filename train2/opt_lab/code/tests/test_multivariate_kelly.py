"""
tests/test_multivariate_kelly.py
Unit tests verifying Smoczynski-Tomkins Multivariate Kelly Solver, Tail Shrinkage,
and Anti-Cannibalization Constraints.
"""

import pytest
try:
    from src.execution.multivariate_kelly import BracketMarket, WeatherMultiKellyOptimizer
except ImportError:
    from core.multivariate_kelly import BracketMarket, WeatherMultiKellyOptimizer


def test_singapore_empirical_resolution_of_longshot_trap():
    """
    Empirical Singapore (WSSS) test case from forensic autopsy:
    Modal winner: 30°C (p=0.495, ask=0.350, z=0.0)
    OTM tail: 33°C (p=0.247, ask=0.100, z=3.0)
    Flank brackets: 29°C (p=0.08, ask=0.06), 31°C (p=0.08, ask=0.07), 32°C (p=0.05, ask=0.05)
    
    Verifies that tail shrinkage + Smoczynski-Tomkins eliminates the 33°C longshot trap
    and allocates capital to the modal winner.
    """
    brackets = [
        BracketMarket("WSSS-29C", 28.5, 29.5, raw_p=0.08, market_ask=0.06, z_score=-1.0),
        BracketMarket("WSSS-30C", 29.5, 30.5, raw_p=0.495, market_ask=0.35, z_score=0.0),
        BracketMarket("WSSS-31C", 30.5, 31.5, raw_p=0.08, market_ask=0.07, z_score=1.0),
        BracketMarket("WSSS-32C", 31.5, 32.5, raw_p=0.05, market_ask=0.05, z_score=2.0),
        BracketMarket("WSSS-33C", 32.5, 33.5, raw_p=0.247, market_ask=0.10, z_score=3.0),
    ]

    optimizer = WeatherMultiKellyOptimizer(tail_shrinkage_alpha=0.35, max_tail_z=2.50)
    allocations = optimizer.solve(brackets, bankroll_usd=100.0, max_event_stake_usd=10.0)

    # 33C has z=3.0 > max_tail_z=2.5, so its calibrated probability is clipped to 0
    bracket_ids = [a.bracket_id for a in allocations]
    assert "WSSS-33C" not in bracket_ids, "Tail longshot WSSS-33C should be suppressed"
    assert "WSSS-30C" in bracket_ids, "Modal winner WSSS-30C must be selected"

    # Total stake must respect max_event_stake_usd ($10.00)
    total_dollar_stake = sum(a.target_stake_pct * 100.0 for a in allocations)
    assert total_dollar_stake <= 10.01


def test_adjacent_two_bracket_boundary_straddle():
    """
    Test boundary split case: e.g. T ~ N(51.9°F, 1.0^2) across 50-51°F and 52-53°F.
    Both contiguous brackets have positive edge and clear the 2-bracket reserve hurdle.
    """
    brackets = [
        BracketMarket("KAUS-50-51", 50.0, 52.0, raw_p=0.40, market_ask=0.25, z_score=-0.4),
        BracketMarket("KAUS-52-53", 52.0, 54.0, raw_p=0.42, market_ask=0.26, z_score=0.4),
        BracketMarket("KAUS-54-55", 54.0, 56.0, raw_p=0.10, market_ask=0.12, z_score=1.8),
    ]

    optimizer = WeatherMultiKellyOptimizer()
    allocations = optimizer.solve(brackets, bankroll_usd=100.0, max_event_stake_usd=15.0)

    # Should select exactly the 2 contiguous brackets
    assert len(allocations) == 2
    selected_ids = {a.bracket_id for a in allocations}
    assert selected_ids == {"KAUS-50-51", "KAUS-52-53"}


def test_gap_straddle_rejection():
    """
    Test non-contiguous gap straddle: e.g. edge on 76-77°F and 80-81°F while skipping 78-79°F.
    The optimizer must reject the gap straddle and collapse to single-shot modal winner.
    """
    brackets = [
        BracketMarket("KAUS-76-77", 76.0, 78.0, raw_p=0.35, market_ask=0.20, z_score=-1.2),
        BracketMarket("KAUS-78-79", 78.0, 80.0, raw_p=0.20, market_ask=0.22, z_score=0.0), # No edge
        BracketMarket("KAUS-80-81", 80.0, 82.0, raw_p=0.36, market_ask=0.21, z_score=1.2),
    ]

    optimizer = WeatherMultiKellyOptimizer()
    allocations = optimizer.solve(brackets, bankroll_usd=100.0, max_event_stake_usd=15.0)

    # Non-contiguous gap: must fall back to single-shot
    assert len(allocations) == 1
