"""The decision loop driving real orders, through the broker simulator (M6)."""
import json

from core.session import State
from test_engine import BOOK, HOLD, Harness, enter, et, start


def test_an_entry_is_sent_filled_and_closed_by_its_broker_held_target(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 50, broker=True)
    start(h)
    assert h.events("entry_sent") == ["20261102-preview-e1: 3 × call_debit_spread buy 585C/sell 586C limit 0.32,"
                                      " with its target, stop and close-out"]
    h.clock.set(et(9, 41, 1))
    h.quotes(585.12, BOOK)
    assert h.events("entry_filled") == ["p1: 3 × call_debit_spread buy 585C/sell 586C at 0.32"]
    h.clock.set(et(9, 50))
    h.quotes(586.5, {(585, "C"): (1.02, 1.05), (586, "C"): (0.40, 0.42)})
    assert h.trades() == [("p1", "agent", 0, 3, "0.32", "0.60", "target 0.6", "84.00")]  # simulated = 0


def test_the_flatten_waits_for_the_broker_and_verifies_zero(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 50,
                cfg_changes={"session": {"no_new_entries": "09:45", "flatten": "09:46"}}, broker=True)
    obj = json.loads(enter())
    obj["enter"]["exit_plan"]["time_exit"] = "09:46"
    h.backend.answers[0] = json.dumps(obj)
    start(h)
    h.clock.set(et(9, 41, 1))
    h.quotes(585.12, BOOK)
    h.clock.set(et(9, 46))
    h.loop.tick(et(9, 46))  # time exit and flatten: the target is re-priced to the bid, filled on the next look
    assert h.loop.session.state in (State.FLATTEN, State.REPORT)
    h.at(et(9, 46, 1))
    assert h.loop.session.state is State.REPORT
    states = h.events("state")
    assert states[-2:] == ["flatten → verify_zero: flatten orders done",
                           "verify_zero → report: zero option and share positions confirmed"]
    # whichever sells first at 09:46: the broker's own close-out, or the engine's re-priced target
    assert h.trades()[0][6] in ("close-out order at the flatten time", "time exit 09:46", "flatten")
    assert h.broker.holdings == {5851: 0, 5861: 0}


def test_a_rejected_exit_order_halts_and_flattens(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 50, broker=True)
    h.broker.reject.add("20261102-preview-e1-t")
    start(h)
    h.clock.set(et(9, 41, 1))
    h.quotes(585.12, BOOK)  # filled; the target was refused
    assert "its target order was inactive" in h.events("halt")[0]
    assert h.loop.session.state in (State.FLATTEN, State.REPORT)


def test_shares_appearing_halt_the_night(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD] * 50, broker=True)
    start(h)
    h.broker.shares = 100
    h.at(et(9, 41, 5))
    assert h.events("halt") == ["100 shares of the underlying are held"]
    assert h.loop.session.state is State.FLATTEN  # the zero check cannot pass while the shares are there


def test_the_flatten_stays_open_while_a_close_cannot_fill(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 50,
                cfg_changes={"session": {"no_new_entries": "09:45", "flatten": "09:46"}}, broker=True)
    obj = json.loads(enter())
    obj["enter"]["exit_plan"]["time_exit"] = "09:46"
    h.backend.answers[0] = json.dumps(obj)
    start(h)
    h.clock.set(et(9, 41, 1))
    h.quotes(585.12, BOOK)
    h.clock.set(et(9, 45, 59))
    h.quotes(585.12, {(586, "C"): (0.11, None)})  # the sold leg has no ask: nothing can sell the spread
    for s in range(0, 5):
        h.at(et(9, 46, s), fresh=False)
    assert h.loop.session.state is State.FLATTEN and h.book.positions
    assert "flatten → verify_zero: flatten orders done" not in h.events("state")
    h.clock.set(et(9, 46, 5))
    h.quotes(585.12, BOOK)
    h.at(et(9, 46, 6), fresh=False)
    assert h.loop.session.state is State.REPORT and not h.book.positions


def test_shares_are_sold_leg_by_leg_and_the_zero_check_then_passes(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD] * 50, broker=True)
    start(h)
    h.broker.shares = 100
    h.at(et(9, 41, 5))  # halt → flatten → the zero check fails → shares sold at the bid
    assert h.events("flatten_escalated") == ["the broker still holds 100 STK 756733: closing legs one by one, short"
                                             " legs first"]
    for s in range(6, 20):  # the account settles for requote_seconds (6) before the first leg order
        h.at(et(9, 41, s))
    assert h.broker.shares == 0 and h.loop.session.state is State.REPORT


def test_a_spread_that_will_not_close_as_one_is_closed_leg_by_leg(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 50,
                cfg_changes={"session": {"no_new_entries": "09:45", "flatten": "09:46"}}, broker=True)
    obj = json.loads(enter())
    obj["enter"]["exit_plan"]["time_exit"] = "09:46"
    h.backend.answers[0] = json.dumps(obj)
    start(h)
    h.clock.set(et(9, 41, 1))
    h.quotes(585.12, BOOK)
    assert h.book.positions
    h.broker.combos_fill = False
    for s in range(0, 35):  # budget: 6 s × (2 + 1) = 18 s of trying the spread as one order; then 6 s to settle
        h.at(et(9, 46, s))
    assert h.events("flatten_escalated")[0].startswith("the spreads have not closed as one order")
    assert h.trades()[0][6] == "flatten: legs closed one by one"
    assert h.loop.session.state is State.REPORT and h.broker.holdings == {5851: 0, 5861: 0}
