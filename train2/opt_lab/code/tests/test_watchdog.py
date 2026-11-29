from datetime import date, datetime
from decimal import Decimal as D

import pytest

from adapters.broker import Quote
from adapters.fakebroker import FakeBroker
from conftest import values
from core import config, eventlog
from core.clock import ET, ManualClock
from core.market import Market
from test_engine import BOOK, SPY, con, contracts
from watchdog import Watchdog

DAY = date(2026, 11, 2)


def et(h, m, s=0):
    return datetime(2026, 11, 2, h, m, s, tzinfo=ET)


@pytest.fixture
def setup(tmp_path, write_config):
    cfg = config.load(write_config(values(tmp_path)), "preview").config
    conn = eventlog.open_log(tmp_path / "w.db")
    clock = ManualClock(et(10, 0))
    market = Market(SPY, contracts(), 60)
    market.streamed = frozenset(c.con_id for c in contracts())
    market.update([Quote(con(s, r), None, b, a, 1, 1, None, None, 1) for (s, r), (b, a) in BOOK.items()], clock.now())
    broker = FakeBroker(market, clock=clock)
    broker.holdings = {con(585, "C"): 3, con(586, "C"): -3}
    eventlog.append_contracts(conn, contracts(), clock.now())
    return cfg, conn, clock, broker, Watchdog(cfg, broker, conn, clock, DAY)


def beat(conn, at, state="trading"):
    eventlog.append(conn, eventlog.Heartbeat(DAY, "preview", at, state))


def events(conn, kind):
    return [d for _, k, d in eventlog.events_for(conn, DAY, "preview") if k == kind]


def test_nothing_happens_while_the_engine_beats(setup):
    cfg, conn, clock, broker, dog = setup
    dog.step()  # no heartbeat yet: the engine has not started
    beat(conn, et(10, 0))
    clock.set(et(10, 0, 19))
    dog.step()  # 19 s: not more than stale_seconds
    assert dog.tripped is None and broker.cancelled == [] and broker.placed == []


def test_a_stale_heartbeat_trips_cancel_and_flatten(setup):
    cfg, conn, clock, broker, dog = setup
    from adapters.broker import OrderLeg, Ticket
    legs = (OrderLeg(con(585, "C"), "buy"), OrderLeg(con(586, "C"), "sell"))
    broker.place([Ticket("e1-t", legs, "SELL", 3, "LMT", D("0.60"), None)])  # a target still working
    beat(conn, et(10, 0))
    clock.set(et(10, 0, 20))
    dog.step()
    assert broker.global_cancels == 1 and broker.orders["e1-t"].status == "Cancelled"  # before any wave
    assert dog.tripped == "no engine heartbeat for 20 s (last state trading)"
    assert events(conn, "watchdog_halt") == [dog.tripped]
    for s in range(21, 40):  # the account settles for requote_seconds (6) before the first wave
        clock.set(et(10, 0, s))
        dog.step()
    assert dog.flat and broker.holdings == {con(585, "C"): 0, con(586, "C"): 0}
    waves = [e for e in events(conn, "watchdog_flatten") if not e.startswith("waiting before")]
    assert waves[0].startswith("cancelled every open order")
    assert waves[1].startswith("wave 1: BUY 3 5861 at 0.12") and waves[2].startswith("wave 2: SELL 3 5851 at 0.41")
    assert waves[-1] == "the broker holds nothing in the underlying"


def test_a_finished_night_is_not_watched_for_heartbeats(setup):
    cfg, conn, clock, broker, dog = setup
    beat(conn, et(10, 0), state="off")
    clock.set(et(11, 0))
    dog.step()
    assert dog.tripped is None


def test_positions_held_after_the_flatten_time_trip_it(setup):
    cfg, conn, clock, broker, dog = setup
    clock.set(et(15, 23, 19))
    dog.step()
    assert dog.tripped is None
    clock.set(et(15, 23, 20))
    dog.step()
    assert dog.tripped == "2 positions in SPY still held 19 s after the flatten time"


def test_without_a_recorded_tick_it_cancels_nothing(tmp_path, write_config, setup):
    cfg, _, clock, broker, _ = setup
    conn = eventlog.open_log(tmp_path / "bare.db")
    dog = Watchdog(cfg, broker, conn, clock, DAY)
    beat(conn, et(10, 0))
    clock.set(et(10, 1))
    dog.step()
    dog.step()
    assert dog.tripped and broker.cancelled == [] and broker.placed == []
    assert len(events(conn, "watchdog")) == 1 and "cannot price a close" in events(conn, "watchdog")[0]
