"""Shared fixtures. The values here exist only to exercise the code; they are not suggestions for the owner's
config (CLAUDE.md rule 2) and never reach runtime."""
from __future__ import annotations

from pathlib import Path

import pytest
import yaml

TEST_VALUES = {
    "mode": "preview",
    "underlyings": ["SPY"],
    "eventlog": None,  # set per test to a temporary path
    "gateway": {"host": "gateway.test", "port": 40404, "engine_client_id": 7, "watchdog_client_id": 8,
                "order_client_id": 9, "daily_restart": "23:45"},
    "session": {
        "entry_start": "09:41",
        "no_new_entries": "14:47",
        "flatten": "15:23",
        "flatten_margin_minutes": 11,
    },
    "gate": {
        "trading_capital_usd": 9876.5,  # with these shares the ceilings below stay the night's limits
        "trading_capital_since": "2026-01-02",
        "trading_capital_floor_usd": 0,
        "max_loss_per_trade_fraction": 0.5,
        "max_loss_per_trade": 123.45,
        "max_open_positions": 3,
        "max_trades_per_session": 5,
        "daily_loss_stop_fraction": 0.75,
        "daily_loss_stop": 456.78,
        "allowed_structures": ["call_debit_spread", "put_debit_spread"],
        "max_entry_above_mid": 0.03,
        "max_quote_spread": 0.07,
        "max_quote_age_seconds": 9,
        "halt_quote_age_seconds": 47,
        "commission_per_contract": 0.21,
        "max_friction_fraction": 0.6,
    },
    "data": {"market_data_type": "real_time", "strike_band_half_width": 4.5, "recentre_move": 1.25,
             "max_market_data_lines": 41, "record_from": "07:30"},
    "agent": {"decision_interval_seconds": 37, "deadline_seconds": 13, "max_spend_per_night_usd": 2.71,
              "max_consecutive_failures": 3, "on_repeated_failure": "rule"},
    "orders": {"requote_seconds": 6, "max_requotes": 2},
    "watchdog": {"heartbeat_seconds": 3, "stale_seconds": 19},
    "events": {"calendar": None,  # set per test to a calendar in the test's directory
               "rules": {"cpi": {"mode": "window", "before_minutes": 7, "after_minutes": 23},
                         "fomc": {"mode": "all_day"}, "election": {"mode": "flag_only"}}},
}

TEST_CALENDAR = """complete_through: 2026-12-31
events:
  - {date: 2026-11-10, time: '08:30', type: cpi, note: test CPI}
  - {date: 2026-11-18, time: '14:00', type: fomc, note: test FOMC}
"""


def values(tmp_path: Path) -> dict:
    data = yaml.safe_load(yaml.safe_dump(TEST_VALUES))  # a deep copy
    data["eventlog"] = str(tmp_path / "eventlog.db")
    calendar = tmp_path / "events.yaml"
    if not calendar.exists():
        calendar.write_text(TEST_CALENDAR)
    data["events"]["calendar"] = str(calendar)
    return data


@pytest.fixture
def write_config(tmp_path):
    """Write a config dict (default: the test values) as YAML and return its path."""
    def write(data: dict | None = None, text: str | None = None, name: str = "preview.yaml") -> Path:
        path = tmp_path / name
        path.write_text(text if text is not None else yaml.safe_dump(data or values(tmp_path), sort_keys=False))
        return path
    return write
