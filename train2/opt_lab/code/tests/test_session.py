from dataclasses import replace
from datetime import date, datetime, time

import pytest

from core import config
from core.clock import ET
from core.session import ALLOWED, InvalidTransition, PreOpenChecks, Session, State

DAY = date(2026, 11, 2)
TIMES = config.Session(entry_start=time(9, 41), no_new_entries=time(14, 47), flatten=time(15, 23),
                       flatten_margin_minutes=11)
GOOD = PreOpenChecks(armed=True, config_unchanged=True, account_matches_mode=True, data_real_time=True,
                     expiry_loaded=True, flat=True, events_known=True, release_matches=True,
                     fund_left=True)


def at(h, m):
    return datetime(2026, 11, 2, h, m, tzinfo=ET)


def session():
    return Session(TIMES, DAY)


def test_a_clean_night_runs_every_state_in_order():
    s = session()
    path = []
    path += s.pre_open(at(9, 0), GOOD)
    assert s.state is State.PRE_OPEN and s.ready
    path += s.tick(at(9, 41))
    assert s.entries_allowed
    path += s.tick(at(14, 47))
    assert not s.entries_allowed and s.exits_allowed
    path += s.tick(at(15, 23))
    path += s.flatten_sent(at(15, 24))
    path += s.verified(at(15, 25), zero=True)
    path += s.reported(at(15, 30))
    assert [t.to_state for t in path] == [State.TRADING, State.NO_NEW_ENTRIES, State.FLATTEN, State.VERIFY_ZERO,
                                          State.REPORT, State.OFF]
    assert path[0].detail() == "pre_open → trading: entry start"


@pytest.mark.parametrize("check", [f for f in PreOpenChecks.__dataclass_fields__])
def test_any_failed_pre_open_check_means_no_session(check):
    s = session()
    moves = s.pre_open(at(9, 0), replace(GOOD, **{check: False}))
    assert s.state is State.NO_SESSION
    assert moves[0].reason == PreOpenChecks.failures(replace(GOOD, **{check: False}))[0]
    assert not s.entries_allowed and not s.exits_allowed
    s.tick(at(10, 0))
    assert s.state is State.NO_SESSION  # time does not start a session that failed its checks
    assert [t.to_state for t in s.reported(at(10, 0))] == [State.REPORT, State.OFF]


def test_checks_must_pass_before_entry_start():
    s = session()
    moves = s.tick(at(9, 41))
    assert s.state is State.NO_SESSION and "had not passed" in moves[0].reason


def test_checks_passing_late_still_start_trading_at_once():
    s = session()
    moves = s.pre_open(at(9, 40), GOOD)
    assert moves == []
    assert [t.to_state for t in s.tick(at(9, 41))] == [State.TRADING]


def test_several_moves_in_one_tick():
    s = session()
    s.pre_open(at(9, 0), GOOD)
    moves = s.tick(at(15, 30))  # the engine was busy: entry start and flatten both passed
    assert [t.to_state for t in moves] == [State.TRADING, State.FLATTEN]


@pytest.mark.parametrize("when", ["trading", "no_new_entries"])
def test_a_halt_flattens_and_never_returns_to_trading(when):
    s = session()
    s.pre_open(at(9, 0), GOOD)
    s.tick(at(10, 0))
    if when == "no_new_entries":
        s.tick(at(14, 50))
    moves = s.halt(at(14, 55), "daily loss stop")
    assert [t.to_state for t in moves] == [State.HALTED, State.FLATTEN]
    assert s.halted and not s.entries_allowed and s.exits_allowed
    with pytest.raises(InvalidTransition):
        s._go(at(15, 0), State.TRADING, "re-arm")
    s.flatten_sent(at(15, 0))
    s.verified(at(15, 1), zero=True)
    assert s.state is State.REPORT


def test_a_halt_before_the_session_means_no_session():
    s = session()
    moves = s.halt(at(9, 0), "gateway login failed")
    assert s.state is State.NO_SESSION and "gateway login failed" in moves[0].reason


def test_a_halt_while_flattening_is_kept_for_the_report():
    s = session()
    s.pre_open(at(9, 0), GOOD)
    s.tick(at(15, 23))
    assert s.halt(at(15, 24), "watchdog trip") == []
    assert s.state is State.FLATTEN and s.halt_reasons == ["watchdog trip"]


def test_positions_left_after_flatten_send_it_back_to_flatten():
    s = session()
    s.pre_open(at(9, 0), GOOD)
    s.tick(at(15, 23))
    s.flatten_sent(at(15, 24))
    moves = s.verified(at(15, 25), zero=False, detail="100 SPY shares")
    assert s.state is State.FLATTEN and "100 SPY shares" in moves[0].reason


def test_transitions_not_in_the_table_are_refused():
    s = session()
    with pytest.raises(InvalidTransition):
        s.flatten_sent(at(9, 0))  # pre-open cannot jump to verify zero
    s.pre_open(at(9, 0), GOOD)
    s.tick(at(10, 0))
    with pytest.raises(InvalidTransition):
        s.pre_open(at(10, 1), GOOD)  # pre-open checks only run before the session


def test_halted_can_only_flatten():
    assert ALLOWED[State.HALTED] == {State.FLATTEN}
    assert State.TRADING not in set().union(*(ALLOWED[s] for s in (State.HALTED, State.FLATTEN, State.VERIFY_ZERO,
                                                                    State.REPORT, State.OFF)))


def test_truthy_is_not_true():
    assert PreOpenChecks(armed="yes", config_unchanged=True, account_matches_mode=True, data_real_time=True,
                         expiry_loaded=True, flat=True, events_known=True, release_matches=True,
                         fund_left=True).failures() == [
        "tonight's session is not armed"]
