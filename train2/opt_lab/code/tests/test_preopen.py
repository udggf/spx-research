from datetime import date, datetime

import pytest

from adapters.broker import OpenOrder, OptionContract, Position
from core.clock import ET
from core.eventlog import Arming
from core.preopen import last_trade_time, pre_open_checks
from core.release import Release

ARMING = Arming(session_date=date(2026, 11, 2), env="preview", release="v-test", commit_sha="a" * 40,
                config_sha256="f" * 64, config_path="/x", armed_at=datetime(2026, 11, 2, 5, 0, tzinfo=ET))


def contract(con_id=1, last="16:00:00", zone="US/Eastern", tick=0.01):
    return OptionContract(con_id=con_id, symbol="SPY", expiry="20261102", strike=585.0, right="C",
                          trading_class="SPY", multiplier="100", last_trade_time=last, time_zone=zone, min_tick=tick)


def good(**changes):
    args = dict(env="preview", armings_today=[ARMING], config_sha256_now="f" * 64, account_kind="paper",
                underlying_data_type=1, contracts=[contract(1), contract(2)], positions=[], open_orders=[],
                event_problems=[], code=Release("v-test", "a" * 40), fund_left=True)
    args.update(changes)
    return pre_open_checks(**args)


def test_all_good():
    checks, last = good()
    assert checks.failures() == []
    assert last == datetime(2026, 11, 2, 16, 0, tzinfo=ET)


@pytest.mark.parametrize(
    ("changes", "failure"),
    [
        ({"armings_today": []}, "not armed"),
        ({"config_sha256_now": "0" * 64}, "config changed"),
        ({"account_kind": "live"}, "does not match"),
        ({"env": "prod"}, "does not match"),
        ({"underlying_data_type": 3}, "not real-time"),
        ({"underlying_data_type": None}, "not real-time"),
        ({"contracts": []}, "did not load"),
        ({"contracts": [contract(1), contract(2, last="later")]}, "did not load"),
        ({"contracts": [contract(1), contract(2, last="13:00:00")]}, "did not load"),
        ({"positions": [Position(9, "SPY", "STK", None, None, None, 100.0, 585.0)]}, "already open"),
        ({"open_orders": [OpenOrder("7", None, 9, "SPY", "SELL", 1.0, "LMT", "Submitted")]}, "already open"),
        # review R9: the code that runs must be the release that was armed
        ({"code": Release("v-test", "b" * 40)}, "not the release that was armed"),
        ({"code": Release("v-other", "a" * 40)}, "not the release that was armed"),
        ({"code": "a1b2c3 (not a release: uncommitted changes)"}, "not the release that was armed"),
        ({"fund_left": False}, "the bot's fund is below your floor or used up"),
    ],
)
def test_each_failure_means_no_session(changes, failure):
    checks, _ = good(**changes)
    assert any(failure in f for f in checks.failures()), checks.failures()


def test_a_closed_out_position_line_counts_as_flat():
    checks, _ = good(positions=[Position(9, "SPY", "OPT", "C", 585.0, "20261102", 0.0, 0.0)])
    assert checks.flat


def test_last_trade_needs_one_readable_time():
    assert last_trade_time([]) is None
    assert last_trade_time([contract(1, last="13:00:00")]) == datetime(2026, 11, 2, 13, 0, tzinfo=ET)


def test_an_event_calendar_that_does_not_cover_tonight_means_no_session():
    checks, _ = good(event_problems=["the event calendar is complete through 2026-10-31, not through 2026-11-02"])
    assert checks.failures() == ["the event calendar does not cover tonight, or an event type has no rule"]


@pytest.mark.parametrize("ticks", [(None, None), (0.01, 0.05), (0.01, None)])
def test_no_session_without_one_minimum_tick(ticks):
    # without it no close could be priced; the leg flatten used to invent 0.01 (rule 2)
    checks, _ = good(contracts=[contract(1, tick=ticks[0]), contract(2, tick=ticks[1])])
    assert checks.failures() == ["today's expiry, strikes, last trading time or single minimum tick did not load"]
