"""
tests/test_weather_replay.py
Unit tests verifying the WeatherReplayEngine on historical station-day scenarios.
"""

from datetime import datetime
import pytest

try:
    from src.execution.weather_replay import MetarObservation, WeatherReplayEngine
except ImportError:
    from core.weather_replay import MetarObservation, WeatherReplayEngine


def test_weather_replay_winning_day():
    engine = WeatherReplayEngine(bankroll_usd=100.0, max_event_stake_usd=10.0)

    # Simulated METAR stream showing vigorous dawn heating in Miami
    observations = [
        MetarObservation(datetime(2026, 11, 8, 6, 53), temp_f=73.0, dewpoint_f=68.0, wind_speed_kt=4.0, solar_hour=6.88),
        MetarObservation(datetime(2026, 11, 8, 7, 53), temp_f=77.0, dewpoint_f=66.0, wind_speed_kt=6.0, solar_hour=7.88),
    ]

    # Available Polymarket brackets
    brackets = [
        ("KMIA-80-81", 80.0, 81.9, 0.12),
        ("KMIA-82-83", 82.0, 83.9, 0.22),
        ("KMIA-84-85", 84.0, 85.9, 0.35),
        ("KMIA-86-87", 86.0, 87.9, 0.18),
    ]

    # Replay where actual max hits 84.5°F (KMIA-84-85 wins)
    result = engine.replay_station_day(
        station="KMIA",
        date_str="2026-11-08",
        observations=observations,
        available_brackets=brackets,
        actual_tmax_f=84.5,
        nwp_mean_f=84.0,
    )

    assert result.winning_bracket_id == "KMIA-84-85"
    assert len(result.orders_executed) >= 1
    # Check that winning bracket was bought and produced positive PnL
    winning_orders = [o for o in result.orders_executed if o.bracket_id == "KMIA-84-85"]
    assert len(winning_orders) == 1
    assert result.net_pnl_usd > 0
    assert result.roi_pct > 0
