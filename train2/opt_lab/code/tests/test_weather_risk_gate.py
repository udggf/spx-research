"""
tests/test_weather_risk_gate.py
Unit tests verifying the WeatherRiskGate deterministic invariant checks.
"""

import pytest
try:
    from src.execution.weather_risk_gate import WeatherGateContext, WeatherRiskGate
except ImportError:
    from core.weather_risk_gate import WeatherGateContext, WeatherRiskGate


@pytest.fixture
def base_context():
    return WeatherGateContext(
        portfolio_exposure_usd=15.0,
        max_portfolio_exposure_usd=30.0,
        current_station_exposure_usd=3.0,
        max_station_exposure_usd=10.0,
        daily_drawdown_usd=2.0,
        max_daily_drawdown_usd=10.0,
        active_station_open_orders=1,
        max_station_orders=3,
        has_unreconciled_orders=False,
        is_safe_passage_online=True,
    )


def test_gate_approves_valid_order(base_context):
    approved, reason = WeatherRiskGate.inspect_order("KMIA", 2.0, base_context)
    assert approved is True
    assert reason == "APPROVED"


def test_gate_halts_on_offline_signer(base_context):
    base_context.is_safe_passage_online = False
    approved, reason = WeatherRiskGate.inspect_order("KMIA", 2.0, base_context)
    assert approved is False
    assert "SafePassage signer daemon offline" in reason


def test_gate_halts_on_unreconciled_orders(base_context):
    base_context.has_unreconciled_orders = True
    approved, reason = WeatherRiskGate.inspect_order("KMIA", 2.0, base_context)
    assert approved is False
    assert "Active unexplained reconciliation discrepancy" in reason


def test_gate_halts_on_drawdown_cap(base_context):
    base_context.daily_drawdown_usd = 10.50
    approved, reason = WeatherRiskGate.inspect_order("KMIA", 2.0, base_context)
    assert approved is False
    assert "Daily drawdown" in reason


def test_gate_rejects_global_exposure_breach(base_context):
    # Current $15.00 + Order $16.00 > $30.00
    approved, reason = WeatherRiskGate.inspect_order("KMIA", 16.0, base_context)
    assert approved is False
    assert "Global exposure cap exceeded" in reason


def test_gate_rejects_station_concentration_breach(base_context):
    # Station $3.00 + Order $8.00 > $10.00
    approved, reason = WeatherRiskGate.inspect_order("KMIA", 8.0, base_context)
    assert approved is False
    assert "Station KMIA exposure cap exceeded" in reason
