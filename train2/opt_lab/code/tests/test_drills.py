"""Fault drills: one per row of SPEC §10 (KICKOFF M8, `docs/PROMOTION.md` A4).

Each drill breaks one thing on purpose, through the replayable fakes (the market-data feed, the broker simulator and
the manual clock), and checks the response the SPEC table promises. `test_every_failure_row_has_a_drill` reads the
table, so a new row without a drill fails the suite. Run them on every release before a Preview night:

    pytest tests/test_drills.py
"""
import json
from datetime import date, datetime, timedelta
from decimal import Decimal as D
from pathlib import Path

import pytest

import run
from adapters.broker import BrokerDisconnected, OrderLeg, Position, Quote, Ticket
from adapters.fakebroker import FakeBroker
from arm import NotArmed, arm
from conftest import values
from core import config, eventlog
from core.clock import ET, ManualClock
from core.decision.agent import BackendTimeout
from core.market import Market
from core.market_hours import Xnys
from core.release import Release
from core.session import State
from test_engine import BOOK, GOOD, HOLD, SPY, Harness, con, contracts, enter, et, start
from test_shadow import CODE, FakeSource, Hours10, armed, night  # noqa: F401 (night is a fixture)

ROOT = Path(__file__).resolve().parent.parent
DAY = date(2026, 11, 2)
DRILLS: dict[str, str] = {}


def drill(row: str):
    def register(fn):
        DRILLS[row] = fn.__name__
        return fn
    return register


def spec_rows() -> list[str]:
    text = (ROOT / "docs" / "SPEC.md").read_text()
    section = text[text.index("## 10. Failure modes"):text.index("## 11.")]
    rows = [line.split("|")[1].strip() for line in section.splitlines() if line.startswith("|")]
    return [r for r in rows if r and r != "Failure" and not set(r) <= {"-"}]


def test_every_failure_row_has_a_drill():
    assert sorted(spec_rows()) == sorted(DRILLS), set(spec_rows()) ^ set(DRILLS)


def timed(answer_time="09:46"):
    obj = json.loads(enter())
    obj["enter"]["exit_plan"]["time_exit"] = answer_time
    return json.dumps(obj)


# --- the gateway ---

@drill("Gateway login fails / 2FA missed")
def test_gateway_login_fails(night):
    path, profile_path, clock = night
    armed(path, clock)
    clock.set(et(9, 35))

    class Unreachable(FakeSource):
        def connect(self):
            raise BrokerDisconnected("cannot reach IB Gateway at gateway.test:40404: refused")

    made = []
    run.run("preview", path, clock, Hours10(), lambda cfg: Unreachable(clock),
            lambda cfg, market: made.append(1), None, CODE, profile_path,
            sleep=lambda s: clock.advance(timedelta(seconds=s)))
    conn = eventlog.open_log(config.load(path, "preview").config.eventlog)
    kinds = [k for _, k, _ in eventlog.events_for(conn, DAY, "preview")]
    assert "connection" in kinds and kinds[-1] == "no_session" and made == []  # no order connection, no session


def _lost(night, message):
    from test_run import entry, trading_night
    path, _, clock = night
    armed(path, clock)
    clock.set(et(9, 35))

    class Dropping(FakeSource):
        def wait(self, seconds):
            batch = super().wait(seconds)
            if self.clock.now() >= et(9, 43):
                raise BrokerDisconnected(message)
            return batch

    return trading_night(night, source=Dropping(clock), answers=[entry()] + [HOLD] * 50)


@drill("Gateway disconnect mid-session")
def test_gateway_disconnect_mid_session(night):
    _, broker, conn = _lost(night, "IB Gateway connection lost")
    halts = [d for _, k, d in eventlog.events_for(conn, DAY, "preview") if k == "halt"]
    assert halts[0] == "broker connection lost: IB Gateway connection lost"
    assert broker.holdings == {5851: 0, 5861: 0}  # flattened on reconnect


@drill("Same username logged in elsewhere")
def test_same_username_elsewhere(night):
    _, broker, conn = _lost(night, "1100: connectivity lost; a competing session logged in with this username")
    halts = [d for _, k, d in eventlog.events_for(conn, DAY, "preview") if k == "halt"]
    assert "competing session" in halts[0] and broker.holdings == {5851: 0, 5861: 0}


@drill("Gateway scheduled restart")
def test_gateway_restart_inside_the_session(tmp_path, write_config):
    data = values(tmp_path)
    data["gateway"]["daily_restart"] = "12:00"
    with pytest.raises(NotArmed, match="daily restart at 12:00 ET falls inside"):
        arm("preview", write_config(data), ManualClock(datetime(2026, 11, 2, 5, 0, tzinfo=ET)), Xnys(),
            lambda: Release("v-test", "c" * 40))


# --- market data ---

@drill("Delayed or frozen data")
def test_frozen_data_halts(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD] * 5)
    start(h)
    h.clock.set(et(9, 41, 30))
    h.quotes(585.2, data_type=2)  # frozen
    h.at(et(9, 41, 37), fresh=False)
    assert h.events("halt") == ["the underlying's market data is type 2, not real-time"]
    assert not h.loop.session.entries_allowed


@drill("Stale quotes")
def test_stale_quotes(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD] * 5)
    start(h)
    h.clock.set(et(9, 41, 20))
    h.quotes(585.2)
    h.at(et(9, 41, 37), fresh=False)  # 17 s: stand aside
    assert h.events("no_decision") and not h.events("halt")
    h.at(et(9, 42, 14), fresh=False)  # 54 s: halt
    assert h.events("halt") == ["the underlying's last quote is 54 s old"]


@drill("Unusable option quote")
def test_unusable_option_quote(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()])
    h.loop.start(et(9, 35), GOOD)
    h.clock.set(et(9, 41))
    h.quotes(585.12, {**BOOK, (585, "C"): (None, 0.43)})  # nobody bids for the leg it buys
    h.at(et(9, 41), fresh=False)
    assert "entry_price_sane: C 585 has no complete quote" in h.events("entry_rejected")[0]


# --- the agent ---

@drill("Agent malformed / late answer")
def test_agent_malformed_or_late(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter(), "{not json", HOLD.replace("hold", "buy"), "late"])
    start(h)
    h.at(et(9, 41, 1))  # the legs' next quote fills the entry
    plan = h.book.positions["p1"].exit_plan
    h.backend.answers[-1] = BackendTimeout("no answer in 13 s")
    for t in (et(9, 41, 37), et(9, 42, 14), et(9, 42, 51)):
        h.at(t)
    assert h.book.positions["p1"].exit_plan == plan  # the open position kept its plan
    assert h.events("agent_failures") == ["3 failed answers in a row; owner's choice: rule"]
    statuses = [r[0] for r in h.conn.execute("SELECT status FROM agent_calls WHERE source = 'agent'")]
    assert statuses == ["ok", "malformed", "malformed", "late"]


@drill("Agent sends quantity or loosens stop past max loss")
def test_agent_quantity_or_loose_stop(tmp_path, write_config):
    obj = json.loads(enter())
    obj["enter"]["contracts"] = 25
    h = Harness(tmp_path, write_config, answers=[json.dumps(obj), enter(), json.dumps({
        **json.loads(HOLD), "action": "adjust_exit", "adjust_exit": {"position_id": "p1", "exit_plan": {
            "stop_premium": -0.05, "target_premium": 0.6, "invalidation_price": None, "time_exit": "15:00"}}})])
    start(h)
    assert "no_agent_quantity" in h.events("entry_rejected")[0]
    assert "size field 'contracts' ignored" in h.conn.execute("SELECT detail FROM agent_calls LIMIT 1").fetchone()[0]
    h.at(et(9, 41, 37))
    h.at(et(9, 42, 14))
    assert h.book.positions["p1"].exit_plan.stop_premium == D("0.16")  # the loosening was refused
    assert "stop must be at least 0" in h.conn.execute(
        "SELECT detail FROM agent_calls WHERE source = 'agent' ORDER BY id DESC LIMIT 1").fetchone()[0]


# --- orders ---

@drill("Entry not filled")
def test_entry_not_filled(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter(max_entry_price=0.30)] + [HOLD] * 5, broker=True)
    start(h)  # far side 0.32; the ceiling 0.30 never reaches it
    for s in range(1, 20):
        h.at(et(9, 41, s))
    assert h.events("entry_missed") == ["entry cancelled"] and not h.book.positions
    assert h.broker.cancelled == ["20261102-preview-e1"]


@drill("Partial fill")
def test_partial_fill(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 5, broker=True)
    h.broker.partial["20261102-preview-e1"] = 1
    start(h)
    h.at(et(9, 41, 1))  # one of the three fills at 0.32
    h.clock.set(et(9, 41, 2))
    h.quotes(585.12, {(585, "C"): (0.45, 0.48), (586, "C"): (0.11, 0.12)})  # then the market moves away
    for s in range(3, 22):
        h.at(et(9, 41, s))
    assert h.book.positions["p1"].quantity == 1
    resized = {t.ref[-2:]: t.quantity for t in h.broker.modified if t.ref != "20261102-preview-e1"}
    assert resized == {"-t": 1, "-s": 1, "-c": 1}


@drill("Bracket child rejected")
def test_bracket_child_rejected(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 5, broker=True)
    h.broker.reject.add("20261102-preview-e1-s")
    start(h)
    h.at(et(9, 41, 1))
    h.at(et(9, 41, 2))
    assert "its stop order was inactive" in h.events("halt")[0]
    assert h.loop.session.state in (State.FLATTEN, State.REPORT)


# --- the engine and the broker's state ---

@drill("Engine crash")
def test_engine_crash(tmp_path, write_config):
    from watchdog import Watchdog
    cfg = config.load(write_config(values(tmp_path)), "preview").config
    conn = eventlog.open_log(tmp_path / "crash.db")
    clock = ManualClock(et(10, 0))
    market = Market(SPY, contracts(), 60)
    market.update([Quote(con(s, r), None, b, a, 1, 1, None, None, 1) for (s, r), (b, a) in BOOK.items()], clock.now())
    broker = FakeBroker(market, clock=clock)
    broker.holdings = {5851: 3, 5861: -3}
    eventlog.append_contracts(conn, contracts(), clock.now())
    eventlog.append(conn, eventlog.Heartbeat(DAY, "preview", et(10, 0), "trading"))  # then silence
    dog = Watchdog(cfg, broker, conn, clock, DAY)
    for s in range(20, 30):
        clock.set(et(10, 0, s))
        dog.step()
    assert dog.tripped.startswith("no engine heartbeat") and dog.flat and broker.global_cancels == 1


@drill("Position ≠ log")
def test_position_differs_from_the_log(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 5, broker=True)
    start(h)
    h.at(et(9, 41, 1))
    h.broker.holdings[5871] = 2  # something the book never bought
    for s in range(2, 9):
        h.at(et(9, 41, s))
    halt = h.events("halt")[0]
    assert halt.startswith("reconcile: contract 5871: the broker holds 2, the book expects 0")


@drill("IBKR closes a position itself before expiry")
def test_broker_closes_a_position_itself(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 5, broker=True)
    start(h)
    h.at(et(9, 41, 1))
    h.broker.holdings = {5851: 0, 5861: 0}  # IBKR closed it on its own
    for s in range(2, 9):
        h.at(et(9, 41, s))
    assert "the broker holds 0, the book expects 3" in h.events("halt")[0]


@drill("Daily loss stop")
def test_daily_loss_stop(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()], cfg_changes={"gate": {"daily_loss_stop": 40}})
    start(h)
    h.clock.set(et(9, 50))
    h.quotes(585.0, {(585, "C"): (0.27, 0.28), (586, "C"): (0.09, 0.10)})
    assert h.events("halt")[0].startswith("daily loss stop")
    assert h.loop.session.state is State.REPORT and not h.book.positions


@drill("Whole VM down")
def test_whole_vm_down(tmp_path):
    market = Market(SPY, contracts(), 60)
    market.update([Quote(con(s, r), None, b, a, 1, 1, None, None, 1) for (s, r), (b, a) in BOOK.items()], et(9, 41))
    broker = FakeBroker(market)
    legs = (OrderLeg(5851, "buy"), OrderLeg(5861, "sell"))
    broker.place([Ticket("e1", legs, "BUY", 3, "LMT", D("0.32"), None),
                  Ticket("e1-t", legs, "SELL", 3, "LMT", D("0.60"), None, "e1", "x"),
                  Ticket("e1-s", legs, "SELL", 3, "STP", None, D("0.16"), "e1", "x"),
                  Ticket("e1-c", legs, "SELL", 3, "LMT", D("0.01"), None, "e1", "x", good_after=et(15, 23))])
    broker.step(et(9, 41, 1))  # filled; then the server is gone, and nobody else acts
    assert broker.holdings == {5851: 3, 5861: -3}
    broker.step(et(15, 23))  # the close-out held at the broker fires at the flatten time
    assert broker.holdings == {5851: 0, 5861: 0}
    assert {r: o.status for r, o in broker.orders.items() if r != "e1"} == {
        "e1-t": "Cancelled", "e1-s": "Cancelled", "e1-c": "Filled"}


@drill("Share position appears (exercise/assignment)")
def test_share_position_appears(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD] * 5, broker=True)
    start(h)
    h.broker.shares = -100  # assigned on a short call
    for s in range(5, 20):  # the first leg order waits requote_seconds (6 here) for the account to settle
        h.at(et(9, 41, s))
    assert h.events("halt") == ["-100 shares of the underlying are held"]
    assert h.broker.shares == 0 and h.loop.session.state is State.REPORT


@drill("Flatten incomplete near the last trading time")
def test_flatten_incomplete(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[timed()] + [HOLD] * 50,
                cfg_changes={"session": {"no_new_entries": "09:45", "flatten": "09:46"}}, broker=True)
    start(h)
    h.at(et(9, 41, 1))
    h.broker.combos_fill = False
    for s in range(0, 35):  # the budget (18 s here), then requote_seconds for the account to settle, then the legs
        h.at(et(9, 46, s))
    assert h.events("flatten_escalated") and h.trades()[0][6] == "flatten: legs closed one by one"
    assert h.broker.holdings == {5851: 0, 5861: 0} and h.loop.session.state is State.REPORT


# --- one flattener at a time (review R2, R8) ---

def test_the_engine_and_the_watchdog_never_flatten_at_once(tmp_path, write_config):
    """The spread will not close as one order, so the engine closes it leg by leg after its flatten budget; the
    watchdog, watching the same account, must not start its own flatten beside it (the two overshoot)."""
    from watchdog import Watchdog
    h = Harness(tmp_path, write_config, answers=[timed()] + [HOLD] * 50,
                cfg_changes={"session": {"no_new_entries": "09:45", "flatten": "09:46"}}, broker=True)
    eventlog.append_contracts(h.conn, contracts(), h.clock.now())
    start(h)
    h.at(et(9, 41, 1))
    h.broker.combos_fill = False
    dog = Watchdog(h.cfg, h.broker, h.conn, h.clock, DAY)
    seen = []
    for s in range(0, 40):
        h.at(et(9, 46, s))
        dog.step()
        seen.append(dict(h.broker.holdings))
    assert dog.tripped is None and h.broker.holdings == {5851: 0, 5861: 0}
    assert all(held.get(5851, 0) >= 0 and held.get(5861, 0) <= 0 for held in seen)  # never past flat


def test_once_the_watchdog_trips_the_engine_sends_nothing(tmp_path, write_config):
    """The engine hung long enough for the watchdog to trip, then came back: the watchdog owns the flatten."""
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 50, broker=True)
    start(h)
    h.at(et(9, 41, 1))
    sent = sum(len(batch) for batch in h.broker.placed)
    eventlog.append(h.conn, eventlog.Event(DAY, "preview", et(9, 42), "watchdog_halt", "no engine heartbeat for 20 s"))
    for s in range(1, 30):
        h.at(et(9, 42, s))
    h.at(et(15, 23))  # past the flatten time
    assert sum(len(batch) for batch in h.broker.placed) == sent and h.broker.modified == []
    assert h.loop.hands_off and h.events("engine_flatten")[-1].startswith("the watchdog owns the flatten")


def test_a_crash_in_the_middle_of_a_flatten_leaves_the_watchdog_watching(tmp_path, write_config):
    """A crash writes a final state while positions are still held: that is not the night being over."""
    from watchdog import Watchdog
    cfg = config.load(write_config(values(tmp_path)), "preview").config
    conn = eventlog.open_log(tmp_path / "crash.db")
    clock = ManualClock(et(10, 0))
    market = Market(SPY, contracts(), 60)
    market.update([Quote(con(s, r), None, b, a, 1, 1, None, None, 1) for (s, r), (b, a) in BOOK.items()], clock.now())
    broker = FakeBroker(market, clock=clock)
    broker.holdings = {5851: 3, 5861: -3}
    eventlog.append_contracts(conn, contracts(), clock.now())
    eventlog.append(conn, eventlog.Heartbeat(DAY, "preview", et(10, 0), "flatten"))
    eventlog.append(conn, eventlog.Event(DAY, "preview", et(10, 0), "final_state",
                                         "flatten; halted: the run ended before the night finished; 0 trades"))
    dog = Watchdog(cfg, broker, conn, clock, DAY)
    for s in range(20, 30):
        clock.set(et(10, 0, s))
        dog.step()
    assert dog.tripped.startswith("no engine heartbeat") and dog.flat


def test_the_watchdog_acts_when_the_engine_says_done_but_the_broker_still_holds(tmp_path, write_config):
    from watchdog import Watchdog
    cfg = config.load(write_config(values(tmp_path)), "preview").config
    conn = eventlog.open_log(tmp_path / "done.db")
    flatten = datetime.combine(DAY, cfg.session.flatten, tzinfo=ET)
    clock = ManualClock(flatten + timedelta(seconds=cfg.watchdog.stale_seconds + 1))
    market = Market(SPY, contracts(), 60)
    market.update([Quote(con(s, r), None, b, a, 1, 1, None, None, 1) for (s, r), (b, a) in BOOK.items()], clock.now())
    broker = FakeBroker(market, clock=clock)
    broker.holdings = {5851: 3, 5861: -3}
    eventlog.append_contracts(conn, contracts(), clock.now())
    eventlog.append(conn, eventlog.Heartbeat(DAY, "preview", clock.now(), "report"))  # alive, and thinks it is flat
    dog = Watchdog(cfg, broker, conn, clock, DAY)
    dog.step()
    assert dog.tripped.startswith("2 positions in SPY still held")
    # while the engine is alive and still flattening, the same holdings are its own to close
    eventlog.append(conn, eventlog.Heartbeat(DAY, "preview", clock.now(), "flatten"))
    assert Watchdog(cfg, broker, conn, clock, DAY)._reason(clock.now()) is None


# --- IBKR's timing: cancels confirmed later, positions reported behind fills (review R10, R27) ---

class Lagging(FakeBroker):
    """The fake broker with IBKR's delays: a cancel is confirmed only `cancel_steps` exchange steps later, and the
    order can still fill meanwhile; positions are reported `position_steps` steps behind the fills."""
    cancel_steps = 3
    position_steps = 3

    def lag(self):
        self._cancelling: dict[str, int] = {}
        self._history: list[dict[int, int]] = []
        return self

    def cancel(self, ref):
        self._check()
        self.cancelled.append(ref)
        o = self.orders.get(ref)
        if o is not None and o.status in ("Submitted", "PreSubmitted"):
            self._cancelling.setdefault(ref, self.cancel_steps)

    def cancel_all(self):
        self._check()
        self.global_cancels += 1
        for ref, o in self.orders.items():
            if o.status in ("Submitted", "PreSubmitted"):
                self._cancelling.setdefault(ref, self.cancel_steps)

    def step(self, now):
        if not self._history:
            self._history.append(dict(self.holdings))  # what was held before the first step
        super().step(now)  # an order still being cancelled can fill
        for ref in list(self._cancelling):
            o = self.orders[ref]
            self._cancelling[ref] -= 1
            if o.status not in ("Submitted", "PreSubmitted") or self._cancelling[ref] <= 0:
                if o.status in ("Submitted", "PreSubmitted"):
                    o.status = "Cancelled"
                del self._cancelling[ref]
        self._history.append(dict(self.holdings))

    def positions(self):
        self._check()
        seen = self._history[-1 - self.position_steps] if len(self._history) > self.position_steps else (
            self._history[0] if self._history else self.holdings)
        return [Position(c, "SPY", "OPT", None, None, None, float(q), 0.0) for c, q in seen.items() if q]

    def open_orders(self):
        from dataclasses import replace
        return [replace(o, status="PendingCancel") if o.broker_order_id.removeprefix("perm-") in self._cancelling
                else o for o in super().open_orders()]


def test_an_emergency_flatten_waits_for_its_cancels_and_the_positions(tmp_path, write_config):
    """The watchdog cancels everything while a target is about to fill: the target fills during the cancel, and
    IBKR's positions still show the spread. Buying the short leg back then would leave it long 3."""
    from core.emergency import Emergency
    clock = ManualClock(et(10, 0))
    market = Market(SPY, contracts(), 60)
    market.update([Quote(con(s, r), None, b, a, 1, 1, None, None, 1) for (s, r), (b, a) in BOOK.items()], clock.now())
    broker = Lagging(market, clock=clock).lag()
    broker.holdings = {5851: 3, 5861: -3}
    spread = (OrderLeg(5851, "buy"), OrderLeg(5861, "sell"))
    broker.place([Ticket("e1-t", spread, "SELL", 3, "LMT", D("0.29"), None)])  # marketable at the spread's bid
    conn = eventlog.open_log(tmp_path / "em.db")
    em = Emergency(broker, conn, DAY, "preview", "SPY", D("0.01"), 10, "watchdog")
    seen = []
    for s in range(30):
        clock.set(et(10, 0, s))
        if em.step(clock.now()):
            break
        seen.append(dict(broker.holdings))
    assert broker.holdings == {5851: 0, 5861: 0}
    assert all(h.get(5851, 0) >= 0 and h.get(5861, 0) <= 0 for h in seen)  # never past flat
    waits = [d for _, k, d in eventlog.events_for(conn, DAY, "preview") if d.startswith("waiting before")]
    assert "waiting before the next wave: the positions to settle after the cancels" in waits


def test_the_engines_leg_by_leg_flatten_waits_for_positions_to_show_each_wave(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[timed()] + [HOLD] * 50,
                cfg_changes={"session": {"no_new_entries": "09:45", "flatten": "09:46"}}, broker=True)
    start(h)
    h.at(et(9, 41, 1))
    h.broker.__class__ = Lagging
    h.broker.lag()
    h.broker.combos_fill = False  # the spread will not close as one order: legs, one wave at a time
    seen = []
    for s in range(0, 59):
        h.at(et(9, 46, s))
        seen.append(dict(h.broker.holdings))
    assert h.broker.holdings == {5851: 0, 5861: 0}
    assert all(held.get(5851, 0) >= 0 and held.get(5861, 0) <= 0 for held in seen)  # never past flat
