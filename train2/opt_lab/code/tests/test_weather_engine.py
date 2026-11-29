"""
tests/test_weather_engine.py
End-to-end integration tests for the WeatherExecutionEngine master pipeline.
"""

import pytest
try:
    from src.execution.multivariate_kelly import BracketMarket
    from src.execution.synoptic_regime import SynopticRegimeInputs
    from src.execution.weather_engine import WeatherExecutionEngine
    from src.execution.weather_risk_gate import WeatherGateContext
except ImportError:
    from core.multivariate_kelly import BracketMarket
    from core.synoptic_regime import SynopticRegimeInputs
    from core.weather_engine import WeatherExecutionEngine
    from core.weather_risk_gate import WeatherGateContext


@pytest.fixture
def base_gate_ctx():
    return WeatherGateContext(
        portfolio_exposure_usd=10.0,
        max_portfolio_exposure_usd=30.0,
        current_station_exposure_usd=0.0,
        max_station_exposure_usd=5.0,
        daily_drawdown_usd=1.0,
        max_daily_drawdown_usd=10.0,
        active_station_open_orders=0,
        max_station_orders=3,
        has_unreconciled_orders=False,
        is_safe_passage_online=True,
    )


def test_weather_engine_kdal_compression_execution(base_gate_ctx):
    """
    KDAL 5 Nov: Pre-frontal compression shifts mean from 76.8°F to ~79.6°F.
    With well-behaved phase variance (sigma_adj = 1.92°F <= 2.10°F),
    engine executes modal winner in the 80-81°F bracket.
    """
    engine = WeatherExecutionEngine(min_edge_threshold=0.03)

    kdal_syn = SynopticRegimeInputs(
        mu_mos=76.8,
        sigma_mos=1.20,
        mae_mos=1.10,
        ens_std=0.60,
        d_front_km=125.0,
        grad_p_hpa_100km=3.4,
        v850_kt=38.0,
        theta850_deg=225.0,
        theta_opt_deg=230.0,
        vsfc_kt=18.0,
        dt_fropa_hr=2.0,
        v_front_kmh=35.0,
        grad_t_front=0.04,
        sigma_tfropa_hr=0.75,
    )

    brackets = [
        BracketMarket("KDAL-76-77", 76.0, 77.9, raw_p=0.30, market_ask=0.32, z_score=-1.0),
        BracketMarket("KDAL-78-79", 78.0, 79.9, raw_p=0.30, market_ask=0.25, z_score=0.0),
        BracketMarket("KDAL-80-81", 80.0, 81.9, raw_p=0.25, market_ask=0.15, z_score=1.0),
        BracketMarket("KDAL-82-83", 82.0, 83.9, raw_p=0.10, market_ask=0.10, z_score=2.0),
    ]

    decision = engine.evaluate_station_event(
        station="KDAL",
        syn=kdal_syn,
        brackets=brackets,
        gate_ctx=base_gate_ctx,
        bankroll_usd=100.0,
        is_celsius=False,
    )

    assert decision.status == "EXECUTED"
    assert len(decision.orders) >= 1
    bracket_ids = {o.bracket_id for o in decision.orders}
    assert any(b_id in bracket_ids for b_id in ["KDAL-78-79", "KDAL-80-81"])


def test_weather_engine_abstains_on_extreme_katl_variance(base_gate_ctx):
    """
    KATL 5 Nov: Frontal timing uncertainty explodes sigma_adj > 2.10°F.
    Stage 1 Volatility Gate must trigger ABSTAIN.
    """
    engine = WeatherExecutionEngine()

    katl_syn = SynopticRegimeInputs(
        mu_mos=74.2,
        sigma_mos=1.40,
        mae_mos=1.35,
        ens_std=1.50,
        d_front_km=95.0,
        grad_p_hpa_100km=3.8,
        v850_kt=42.0,
        theta850_deg=240.0,
        theta_opt_deg=245.0,
        vsfc_kt=19.0,
        dt_fropa_hr=1.0,
        v_front_kmh=55.0,
        grad_t_front=0.12,
        sigma_tfropa_hr=3.5,  # High frontal timing error
    )

    brackets = [
        BracketMarket("KATL-74-75", 74.0, 75.9, raw_p=0.35, market_ask=0.20, z_score=0.0),
    ]

    decision = engine.evaluate_station_event(
        station="KATL",
        syn=katl_syn,
        brackets=brackets,
        gate_ctx=base_gate_ctx,
        bankroll_usd=100.0,
        is_celsius=False,
    )

    assert decision.status == "ABSTAINED"
    assert "STAGE_1_ABSTAIN" in decision.rationale
    assert len(decision.orders) == 0


def test_weather_engine_triggers_buy_no_on_overpriced_favorite(base_gate_ctx):
    """
    Final hours: Market bids YES to 88¢ on an outcome with true nowcast probability ~55%.
    Engine must buy the complementary NO token at 12¢.
    """
    engine = WeatherExecutionEngine()

    benign_syn = SynopticRegimeInputs(
        mu_mos=84.5,
        sigma_mos=1.10,
        mae_mos=0.80,
        ens_std=0.70,
        d_front_km=500.0,  # No front
        grad_p_hpa_100km=1.5,
        v850_kt=10.0,
        theta850_deg=180.0,
        theta_opt_deg=180.0,
        vsfc_kt=8.0,
        dt_fropa_hr=10.0,
        v_front_kmh=30.0,
        grad_t_front=0.02,
        sigma_tfropa_hr=1.0,
    )

    # Full set of discrete brackets for Miami
    brackets = [
        BracketMarket("KMIA-82-83", 82.0, 83.9, raw_p=0.25, market_ask=0.08, z_score=-1.0),
        BracketMarket("KMIA-84-85", 84.0, 85.9, raw_p=0.55, market_ask=0.88, z_score=0.0), # Overpriced favorite!
        BracketMarket("KMIA-86-87", 86.0, 87.9, raw_p=0.20, market_ask=0.04, z_score=1.0),
    ]
    no_quotes = {"KMIA-84-85": 0.12}

    decision = engine.evaluate_station_event(
        station="KMIA",
        syn=benign_syn,
        brackets=brackets,
        gate_ctx=base_gate_ctx,
        bankroll_usd=100.0,
        is_celsius=False,
        no_token_quotes=no_quotes,
    )

    assert decision.status == "EXECUTED"
    assert len(decision.orders) == 1
    assert decision.orders[0].token_type == "NO"
    assert decision.orders[0].price == 0.12
    assert decision.orders[0].bracket_id == "KMIA-84-85"
