from datetime import date, datetime
from decimal import Decimal as D

import pytest

from adapters.broker import OrderLeg, Quote
from adapters.fakebroker import FakeBroker
from conftest import values
from core import config, eventlog, gate
from core.book import ClosedTrade, Missed
from core.clock import ET
from core.gate import EntryIntent, ExitPlan, Leg
from core.market import Market
from core.orders import Closing, Halt, Opened, OrderManager, Refused, Working
from test_engine import SPY, con, contracts

DAY = date(2026, 11, 2)
SPREAD = (Leg("C", D("585"), "buy"), Leg("C", D("586"), "sell"))
PLAN = ExitPlan(D("0.16"), D("0.60"), datetime(2026, 11, 2, 15, 0).time(), D("583.5"))
APPROVED = gate.Decision(True, False, ())
REJECTED = gate.Decision(False, False, (gate.Check("armed", False, "not armed"),))


def et(h, m, s=0):
    return datetime(2026, 11, 2, h, m, s, tzinfo=ET)


@pytest.fixture
def cfg(tmp_path, write_config):
    return config.load(write_config(values(tmp_path)), "preview").config


class Desk:
    def __init__(self, cfg, tmp_path):
        self.market = Market(SPY, contracts(), 60)
        self.market.streamed = frozenset(c.con_id for c in contracts())
        self.broker = FakeBroker(self.market)
        self.conn = eventlog.open_log(tmp_path / "orders.db")
        self.om = OrderManager(self.broker, cfg, self.conn, DAY, "preview", "SPY")
        self.now = et(9, 41)

    def quote(self, at, book):
        self.now = at
        qs = [Quote(con(s, r), None, b, a, 10, 10, None, None, 1) for (s, r), (b, a) in book.items()]
        self.market.update(qs, at)
        self.broker.step(at)
        return self.om.on_market(at, self.market)

    def enter(self, limit="0.32", qty=3, plan=PLAN, approval=APPROVED):
        intent = EntryIntent("SPY", "call_debit_spread", SPREAD, D("0.35"), D(limit), qty, 100, plan, True)
        return self.om.enter(intent, "long", self.now, self.market, "agent", 1, 2, approval)


BOOK = {(585, "C"): (0.41, 0.43), (586, "C"): (0.11, 0.12)}


@pytest.fixture
def desk(cfg, tmp_path):
    d = Desk(cfg, tmp_path)
    d.quote(et(9, 41), BOOK)
    return d


def test_nothing_reaches_the_broker_without_an_approved_gate_decision(desk):
    with pytest.raises(Refused, match="approved gate decision"):
        desk.enter(approval=REJECTED)
    with pytest.raises(Refused):
        desk.enter(approval=None)
    assert desk.broker.placed == []


def test_an_entry_goes_out_as_one_bracket(desk):
    assert desk.enter() == Working("20261102-preview-e1")
    [tickets] = desk.broker.placed
    entry, target, stop, closeout = tickets
    legs = (OrderLeg(con(585, "C"), "buy"), OrderLeg(con(586, "C"), "sell"))
    assert (entry.action, entry.order_type, entry.limit_price, entry.quantity, entry.legs) == ("BUY", "LMT", D("0.32"),
                                                                                            3, legs)
    assert (target.action, target.order_type, target.limit_price) == ("SELL", "LMT", D("0.60"))
    assert (stop.action, stop.order_type, stop.stop_price) == ("SELL", "STP", D("0.16"))
    assert (closeout.action, closeout.limit_price, closeout.good_after) == ("SELL", D("0.01"), et(15, 23))
    assert {t.parent_ref for t in (target, stop, closeout)} == {entry.ref}
    assert len({t.oca_group for t in (target, stop, closeout)}) == 1 and entry.oca_group is None
    roles = [r[0] for r in desk.conn.execute("SELECT role FROM orders ORDER BY id")]
    assert roles == ["entry", "target", "stop", "closeout"]


def test_a_stop_at_zero_sends_no_stop_order(desk):
    desk.enter(plan=ExitPlan(D("0"), D("0.60"), PLAN.time_exit, None))
    assert [t.order_type for t in desk.broker.placed[0]] == ["LMT", "LMT", "LMT"]


def test_a_fill_opens_the_position_and_the_target_closes_it(desk):
    desk.enter()
    [opened] = desk.quote(et(9, 41, 1), BOOK)
    assert isinstance(opened, Opened) and opened.position.entry_price == D("0.32") and opened.position.quantity == 3
    assert desk.om.positions and not desk.om.working
    [trade] = desk.quote(et(9, 50), {(585, "C"): (1.02, 1.05), (586, "C"): (0.40, 0.42)})
    assert isinstance(trade, ClosedTrade) and trade.exit_price == D("0.60") and trade.reason == "target 0.60"
    assert trade.pnl == D("84.00") and not desk.om.positions
    states = {s.ref: s.status for s in desk.broker.states()}
    assert states["20261102-preview-e1-s"] == "Cancelled" and states["20261102-preview-e1-c"] == "Cancelled"
    assert desk.broker.holdings == {con(585, "C"): 0, con(586, "C"): 0}


def test_the_stop_fills_at_the_bid_side(desk):
    desk.enter()
    desk.quote(et(9, 41, 1), BOOK)
    [trade] = desk.quote(et(9, 50), {(585, "C"): (0.20, 0.22), (586, "C"): (0.08, 0.10)})
    assert trade.exit_price == D("0.10") and trade.reason == "stop 0.16"


def test_an_unfilled_entry_is_requoted_then_cancelled_as_missed(desk):
    desk.enter(limit="0.30")  # the far side is 0.32
    assert desk.quote(et(9, 41, 5), BOOK) == []  # before requote_seconds (6)
    desk.quote(et(9, 41, 6), {(585, "C"): (0.41, 0.44), (586, "C"): (0.11, 0.12)})
    # re-quote 1: far 0.33, mid 0.31 + 0.03 = 0.34, ceiling 0.35 → 0.33
    assert desk.broker.modified[-1].limit_price == D("0.33") and desk.om.working
    [opened] = desk.quote(et(9, 41, 7), BOOK)  # the far side is back at 0.32: filled there
    assert opened.position.entry_price == D("0.32") and not desk.om.working


def test_requotes_stop_at_the_owners_count(cfg, tmp_path):
    d = Desk(cfg, tmp_path)
    d.quote(et(9, 41), BOOK)
    d.enter(limit="0.30")
    wide = {(585, "C"): (0.41, 0.50), (586, "C"): (0.11, 0.12)}  # far 0.39, above the 0.35 ceiling
    d.quote(et(9, 41, 6), wide)
    d.quote(et(9, 41, 12), wide)
    assert [t.limit_price for t in d.broker.modified] == [D("0.35")]  # the ceiling; the second re-quote is the same
    d.quote(et(9, 41, 18), wide)  # max_requotes 2 reached: cancel
    assert d.broker.cancelled == ["20261102-preview-e1"]
    [missed] = d.quote(et(9, 41, 19), wide)
    assert missed == Missed("entry cancelled")
    states = {s.ref: s.status for s in d.broker.states()}
    assert set(states.values()) == {"Cancelled"}  # the exits went with their parent


def test_a_requote_never_lets_the_debit_exceed_the_max_loss(cfg, tmp_path):
    d = Desk(cfg, tmp_path)
    d.quote(et(9, 41), BOOK)
    intent = EntryIntent("SPY", "call_debit_spread", SPREAD, D("0.60"), D("0.28"), 4, 100, PLAN, True)
    d.om.enter(intent, "long", d.now, d.market, "agent", 1, 2, APPROVED)  # 4 × 28 = 112, inside 123.45
    d.quote(et(9, 41, 6), {(585, "C"): (0.45, 0.47), (586, "C"): (0.11, 0.12)})  # far 0.36
    assert d.broker.modified[-1].limit_price == D("0.30")  # 123.45 / 400 = 0.3086, rounded down


def test_a_partial_fill_keeps_what_filled_with_exits_resized(desk):
    desk.broker.partial["20261102-preview-e1"] = 2
    desk.enter(limit="0.32")
    assert desk.quote(et(9, 41, 1), BOOK) == []
    above = {(585, "C"): (0.45, 0.48), (586, "C"): (0.11, 0.12)}
    for s in (7, 13, 19):
        desk.quote(et(9, 41, s), above)
    [opened] = desk.quote(et(9, 41, 20), above)
    assert opened.position.quantity == 2
    resized = {t.ref: t.quantity for t in desk.broker.modified if t.ref != "20261102-preview-e1"}
    assert resized == {"20261102-preview-e1-t": 2, "20261102-preview-e1-s": 2, "20261102-preview-e1-c": 2}


def test_close_reprices_the_target_to_the_bid_and_is_idempotent(desk):
    desk.enter()
    desk.quote(et(9, 41, 1), BOOK)
    result = desk.om.close("p1", et(9, 42), desk.market, "agent exit: thesis_done")
    assert result == Closing("p1", new=True) and desk.broker.modified[-1].limit_price == D("0.29")
    assert desk.om.close("p1", et(9, 42), desk.market, "again") == Closing("p1", new=False)
    [trade] = desk.quote(et(9, 42, 1), BOOK)
    assert trade.exit_price == D("0.29") and trade.reason == "agent exit: thesis_done"


def test_a_close_that_does_not_fill_is_repriced(desk):
    desk.enter()
    desk.quote(et(9, 41, 1), BOOK)
    desk.om.close("p1", et(9, 42), desk.market, "flatten", force=True)
    desk.broker.orders["20261102-preview-e1-t"].ticket = desk.broker.modified[-1]
    lower = {(585, "C"): (0.35, 0.37), (586, "C"): (0.11, 0.12)}
    desk.market.update([Quote(con(585, "C"), None, 0.35, 0.37, 1, 1, None, None, 1)], et(9, 42, 6))
    events = desk.om.on_market(et(9, 42, 6), desk.market)  # re-priced before the broker steps
    assert events == [] and desk.broker.modified[-1].limit_price == D("0.23")
    [trade] = desk.quote(et(9, 42, 7), lower)
    assert trade.exit_price == D("0.23")


def test_close_without_a_quote_waits_unless_forced(desk):
    desk.enter()
    desk.quote(et(9, 41, 1), BOOK)
    desk.market.update([Quote(con(586, "C"), None, 0.11, None, 1, 1, None, None, 1)], et(9, 42))
    assert desk.om.close("p1", et(9, 42), desk.market, "invalidation") is None
    assert desk.om.close("p1", et(9, 42), desk.market, "flatten", force=True) == Closing("p1", True)
    assert desk.broker.modified[-1].limit_price == D("0.01")


def test_a_rejected_exit_halts(desk):
    desk.broker.reject.add("20261102-preview-e1-s")
    desk.enter()
    events = desk.quote(et(9, 41, 1), BOOK)
    assert isinstance(events[0], Opened)
    [halt] = desk.quote(et(9, 41, 2), BOOK)
    assert isinstance(halt, Halt) and "its stop order was inactive" in halt.reason


def test_the_close_out_held_at_the_broker_sells_at_the_flatten_time(desk):
    desk.enter()
    desk.quote(et(9, 41, 1), BOOK)
    assert desk.quote(et(15, 22, 59), BOOK) == []
    [trade] = desk.quote(et(15, 23), BOOK)  # the engine never asked: the broker did it on its own
    assert trade.reason == "close-out order at the flatten time" and trade.exit_price == D("0.29")


def test_adjust_moves_the_broker_held_exits(desk):
    desk.enter()
    desk.quote(et(9, 41, 1), BOOK)
    desk.om.adjust("p1", ExitPlan(D("0.25"), D("0.55"), PLAN.time_exit, D("584")))
    assert [(t.ref[-2:], t.limit_price, t.stop_price) for t in desk.broker.modified] == [
        ("-t", D("0.55"), None), ("-s", None, D("0.25"))]
    assert desk.om.positions["p1"].exit_plan.stop_premium == D("0.25")


def test_zero_check_and_shares_come_from_the_broker(desk):
    assert desk.om.verify_zero() == (True, "")
    desk.enter()
    desk.quote(et(9, 41, 1), BOOK)
    zero, detail = desk.om.verify_zero()
    assert not zero and "OPT" in detail
    desk.broker.shares = 100
    assert desk.om.share_position() == 100


def test_orders_states_and_executions_are_logged(desk):
    desk.enter()
    desk.quote(et(9, 41, 1), BOOK)
    statuses = [r[0] for r in desk.conn.execute(
        "SELECT status FROM order_events e JOIN orders o ON o.id = e.order_id WHERE o.role = 'entry' ORDER BY e.id")]
    assert statuses == ["Filled"]  # filled before the first look; the orders row has the time it was sent
    fills = desk.conn.execute("SELECT con_id, side, quantity, price, commission FROM fills ORDER BY id").fetchall()
    assert fills == [(con(585, "C"), "BOT", 3, "0.32", "1.95"), (con(586, "C"), "SLD", 3, "0.32", "1.95")]
    desk.quote(et(9, 41, 2), BOOK)
    assert desk.conn.execute("SELECT COUNT(*) FROM fills").fetchone() == (2,)  # each execution once


def test_a_close_is_priced_down_to_the_tick(cfg, tmp_path):
    from adapters.broker import OptionContract
    nickel = [OptionContract(c.con_id, c.symbol, c.expiry, c.strike, c.right, c.trading_class, c.multiplier,
                             c.last_trade_time, c.time_zone, 0.05) for c in contracts()]
    d = Desk(cfg, tmp_path)
    d.market = Market(SPY, nickel, 60)
    d.market.streamed = frozenset(c.con_id for c in nickel)
    d.broker.market = d.market
    d.quote(et(9, 41), {(585, "C"): (0.45, 0.50), (586, "C"): (0.15, 0.20)})
    d.enter(limit="0.35")
    d.quote(et(9, 41, 1), {(585, "C"): (0.45, 0.50), (586, "C"): (0.15, 0.20)})
    d.market.update([Quote(con(585, "C"), None, 0.43, 0.47, 1, 1, None, None, 1)], et(9, 42))
    d.om.close("p1", et(9, 42), d.market, "agent exit: other")  # 0.43 − 0.20 = 0.23: sold at 0.20, not 0.23
    assert d.broker.modified[-1].limit_price == D("0.20")


def test_escalation_closes_legs_one_by_one_short_leg_first(desk):
    desk.enter()
    desk.quote(et(9, 41, 1), BOOK)
    desk.broker.combos_fill = False  # nobody trades the spread as one order any more
    desk.om.close("p1", et(15, 23), desk.market, "flatten", force=True)
    assert desk.quote(et(15, 23, 1), BOOK) == []
    desk.om.escalate(et(15, 23, 2), desk.market)
    states = {s.ref: s.status for s in desk.broker.states()}
    assert {states[r] for r in ("20261102-preview-e1-t", "20261102-preview-e1-s", "20261102-preview-e1-c")} == {
        "Cancelled"}
    sent = len(desk.broker.placed)
    assert desk.quote(et(15, 23, 3), BOOK) == []  # nothing yet: the account settles for requote_seconds (6)
    assert len(desk.broker.placed) == sent
    assert desk.quote(et(15, 23, 9), BOOK) == []  # wave 1: buy back the short 586 call at its ask
    first = desk.broker.placed[-1][0]
    assert (first.action, first.legs[0].con_id, first.quantity, first.limit_price) == ("BUY", 5861, 3, D("0.12"))
    assert desk.quote(et(15, 23, 10), BOOK) == []  # filled, and the positions show it; wave 2: sell the long call
    second = desk.broker.placed[-1][0]
    assert (second.action, second.legs[0].con_id, second.limit_price) == ("SELL", 5851, D("0.41"))
    [trade] = desk.quote(et(15, 23, 11), BOOK)
    assert trade.reason == "flatten: legs closed one by one" and trade.exit_price == D("0.29")
    assert desk.om.verify_zero() == (True, "") and not desk.om.positions
    assert [r[0] for r in desk.conn.execute("SELECT role FROM orders WHERE role = 'flatten'")] == ["flatten"] * 2


def test_escalation_reports_a_short_leg_it_cannot_price(desk):
    desk.enter()
    desk.quote(et(9, 41, 1), BOOK)
    desk.broker.combos_fill = False
    desk.om.escalate(et(15, 23), desk.market)
    assert desk.quote(et(15, 23, 1), {(586, "C"): (0.11, None)}) == []  # the account settles first
    events = desk.quote(et(15, 23, 7), {(586, "C"): (0.11, None)})
    assert [type(e).__name__ for e in events] == ["Halt"] and "no ask to buy back at" in events[0].reason



def test_exit_prices_go_on_the_tick_without_risking_more_than_the_plan(desk):
    plan = ExitPlan(D("0.163"), D("0.607"), PLAN.time_exit, None)
    desk.enter(plan=plan)
    _, target, stop, _ = desk.broker.placed[0]
    assert target.limit_price == D("0.60") and stop.stop_price == D("0.17")  # target down, stop up
    desk.quote(et(9, 41, 1), BOOK)
    desk.om.adjust("p1", ExitPlan(D("0.201"), D("0.559"), PLAN.time_exit, None))
    assert [(t.limit_price, t.stop_price) for t in desk.broker.modified] == [(D("0.55"), None), (None, D("0.21"))]


def test_a_partial_exit_keeps_the_stop_and_close_out_on_the_rest(desk):
    """Review R5: with OCA type 1 a 1-lot target fill cancelled the stop and the close-out of the other two. With
    type 2 they shrink to two, the book closes one lot at its own price, and the night goes on."""
    desk.enter(qty=3)
    desk.quote(et(9, 41, 1), BOOK)  # the entry fills 3
    desk.broker.partial["20261102-preview-e1-t"] = 1
    events = desk.quote(et(9, 50), {(585, "C"): (1.02, 1.05), (586, "C"): (0.40, 0.42)})  # the target trades 1 of 3
    exits = {o.ticket.ref[-2:]: (o.status, o.ticket.quantity, o.filled) for o in desk.broker.orders.values()
             if o.ticket.ref.endswith(("-t", "-s", "-c"))}
    assert exits == {"-t": ("Submitted", 3, 1), "-s": ("Submitted", 2, 0), "-c": ("PreSubmitted", 2, 0)}
    assert not any(isinstance(e, Halt) for e in events)
    (part,) = [e for e in events if isinstance(e, ClosedTrade)]
    assert (part.position.quantity, part.exit_price, part.reason) == (1, D("0.60"), "target 0.60 (1 of 3; 2 still held)")
    assert desk.om.positions["p1"].quantity == 2 and desk.om.expected_holdings() == desk.broker.holdings
    assert {r: t.quantity for r, t in desk.om._held["p1"].tickets.items()} == {"target": 3, "stop": 2, "closeout": 2}
    # the market falls to the stop: the other two close there
    events = desk.quote(et(9, 55), {(585, "C"): (0.20, 0.22), (586, "C"): (0.08, 0.10)})
    (rest,) = [e for e in events if isinstance(e, ClosedTrade)]
    assert rest.position.quantity == 2 and rest.reason == "stop 0.16" and "p1" not in desk.om.positions
    assert desk.broker.holdings == {5851: 0, 5861: 0}


def test_an_entry_filled_with_no_average_price_is_booked_at_its_limit_and_halts(desk, monkeypatch):
    # a fill reported without an average price used to open a position priced None, which crashed later
    from dataclasses import replace as copy_with
    from core.orders import Halt
    real = desk.broker.states
    monkeypatch.setattr(desk.broker, "states", lambda: [copy_with(s, avg_fill_price=None) for s in real()])
    desk.enter()
    opened, halt = desk.quote(et(9, 41, 1), BOOK)
    assert isinstance(opened, Opened) and opened.position.entry_price == D("0.32")  # the most it can have cost
    assert isinstance(halt, Halt) and "filled with no average price reported: booked at its limit 0.32" in halt.reason
