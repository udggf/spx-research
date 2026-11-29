"""Offline unit tests for `tools/record_multi_options.py` (Audit Items G.1 - G.7).
Never connects to IBKR or places orders.
"""
from __future__ import annotations

import ast
import math
import sqlite3
from datetime import date, datetime, time, timezone
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

from tools import record_multi_options as rec

ET = ZoneInfo("America/New_York")
KST = ZoneInfo("Asia/Seoul")


def test_readonly_and_no_order_imports():
    src_path = Path(rec.__file__)
    text = src_path.read_text("utf-8")
    tree = ast.parse(text)
    imported_names: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            for alias in node.names:
                imported_names.add(alias.name)
        elif isinstance(node, ast.Import):
            for alias in node.names:
                imported_names.add(alias.name)
    forbidden = {"Order", "MarketOrder", "LimitOrder", "StopOrder", "placeOrder", "cancelOrder"}
    assert not (imported_names & forbidden), f"Unexpected order imports: {imported_names & forbidden}"
    assert "readonly=True" in text


def test_market_hours_guards():
    # US regular session: Tue 2026-11-17 10:00 ET (open), 16:00 ET (closed), Sat (closed)
    us_open = datetime(2026, 11, 17, 10, 0, tzinfo=ET).astimezone(timezone.utc)
    us_close = datetime(2026, 11, 17, 16, 0, tzinfo=ET).astimezone(timezone.utc)
    us_sat = datetime(2026, 11, 21, 11, 0, tzinfo=ET).astimezone(timezone.utc)
    assert rec.is_us_market_open(us_open) is True
    assert rec.is_us_market_open(us_close) is False
    assert rec.is_us_market_open(us_sat) is False

    # KR KSE session: Tue 2026-11-17 10:00 KST (open), 15:45 KST (closed), Sun (closed)
    kr_open = datetime(2026, 11, 17, 10, 0, tzinfo=KST).astimezone(timezone.utc)
    kr_close = datetime(2026, 11, 17, 15, 45, tzinfo=KST).astimezone(timezone.utc)
    kr_sun = datetime(2026, 11, 22, 10, 0, tzinfo=KST).astimezone(timezone.utc)
    assert rec.is_kr_market_open(kr_open) is True
    assert rec.is_kr_market_open(kr_close) is False
    assert rec.is_kr_market_open(kr_sun) is False


def test_cboe_parser_filters_roots_expired_0dte_and_nulls(tmp_path: Path):
    payload = {
        "timestamp": "2026-11-17 15:00:00",
        "data": {
            "current_price": 150.0,
            "options": [
                # Non-standard B1VDA binary root must be rejected (G.5)
                {
                    "option": "B1VDA261120C00150000",
                    "bid": 0.60, "ask": 0.75, "last_trade_price": None,
                    "iv": None, "delta": None, "gamma": None, "theta": None, "vega": None,
                    "volume": float("nan"), "open_interest": None, "last_trade_time": "2026-11-17T10:00:00",
                },
                # Standard root with missing Greeks/volume/OI -> NULL instead of 0 (G.4)
                {
                    "option": "NVDA261120C00150000",
                    "bid": 2.40, "ask": 2.50, "last_trade_price": None,
                    "iv": None, "delta": None, "gamma": None, "theta": None, "vega": None,
                    "volume": float("nan"), "open_interest": None, "last_trade_time": "2026-11-17T10:00:00",
                },
                # Same-day 0DTE option: included before 16:00 ET, rejected at/after 16:00 ET (G.2)
                {
                    "option": "NVDA261117P00150000",
                    "bid": 1.10, "ask": 1.20, "last_trade_price": 1.15,
                    "iv": 0.45, "delta": -0.49, "gamma": 0.08, "theta": -0.10, "vega": 0.05,
                    "volume": 120, "open_interest": 500, "last_trade_time": "2026-11-17T09:55:00",
                },
            ],
        },
    }
    spot_open, feed_ts, rows_open = rec._parse_cboe_json_rows(
        "NVDA", payload, 1794927600, date(2026, 11, 17), time(10, 0), band_pct=0.10, max_dte=21
    )
    assert spot_open == 150.0
    assert len(rows_open) == 2
    assert all(r[4] == "NVDA" for r in rows_open)  # option_root == NVDA
    # Verify NULLs (None) on missing last_px, iv, Greeks, volume, open_interest and is_delayed=1, data_type=3
    nvda_c = [r for r in rows_open if r[8] == "C"][0]
    assert nvda_c[14] is None  # last
    assert nvda_c[15] is None  # iv
    assert nvda_c[20] is None  # volume (was NaN)
    assert nvda_c[21] is None  # open_interest
    assert nvda_c[22] == 1 and nvda_c[23] == 3 and nvda_c[24] == "CBOE_DELAYED"

    # After 16:00 ET close, 0DTE 2026-11-17 row must be skipped
    _, _, rows_after = rec._parse_cboe_json_rows(
        "NVDA", payload, 1794949200, date(2026, 11, 17), time(16, 1), band_pct=0.10, max_dte=21
    )
    assert len(rows_after) == 1
    assert rows_after[0][7] == "2026-11-20"


def test_ibkr_k200_ticker_parser_handles_nan_null_expiry_and_metadata(tmp_path: Path):
    """Offline mock verification of Audit Item G.3 & G.4 & G.5 without connecting to IBKR."""
    db_path = tmp_path / "test_k200.db"
    conn = rec.init_db(db_path)

    fake_contract = SimpleNamespace(
        lastTradeDateOrContractMonth="20261126",
        right="C",
        strike=350.0,
        tradingClass="K200W",
        multiplier="250000",
    )
    fake_ticker = SimpleNamespace(
        contract=fake_contract,
        bid=2.50,
        ask=2.60,
        last=float("nan"),
        volume=float("nan"),
        openInterest=None,
        marketDataType=3,
        time=datetime(2026, 11, 17, 1, 30, tzinfo=timezone.utc),
        modelGreeks=SimpleNamespace(impliedVol=0.22, delta=0.51, gamma=float("nan"), theta=-0.12, vega=None),
        lastGreeks=None,
    )
    rows = rec._parse_ibkr_tickers_to_rows([fake_ticker], spot=350.0, received_utc=1794879005)
    assert len(rows) == 1
    conn.executemany(rec._INSERT_SQL, rows)
    conn.commit()

    saved = conn.execute(
        "SELECT expiry, trading_class, multiplier, last, gamma, volume, open_interest, is_delayed, data_type "
        "FROM option_quotes_10pct WHERE symbol='K200'"
    ).fetchone()
    conn.close()

    assert saved == ("2026-11-26", "K200W", "250000", None, None, None, None, 1, 3)
