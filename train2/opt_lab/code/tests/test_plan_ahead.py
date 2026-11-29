"""The plan-ahead design (owner, 2 November 2026; docs/decisions/PROPOSAL_2026-11-02_ai-plans-ahead.md): a plan of up
to two waiting entries, one cancels the other, and the agent asked on events instead of every interval."""
import copy
import json
from datetime import datetime
from decimal import Decimal as D

import pytest

from conftest import values
from core import config
from core.clock import ET
from core.decision import contract, validate
from test_decision import ENTER
from test_engine import Harness, et, start, subdir

CALL = {**ENTER["enter"], "max_entry_price": 0.40, "trigger": {"when": "above", "price": 585.5, "until": "11:00"}}
PUT = {"direction": "short", "structure": "put_debit_spread",
       "legs": [{"right": "P", "strike": 585, "side": "buy"}, {"right": "P", "strike": 584, "side": "sell"}],
       "max_entry_price": 0.32,
       "exit_plan": {"stop_premium": 0.16, "target_premium": 0.60, "invalidation_price": 586.5, "time_exit": "15:00"},
       "trigger": {"when": "below", "price": 584.8, "until": "11:00"}}
HOLD = json.dumps({**ENTER, "action": "hold", "enter": None})
EVENTS = {"move_fraction": 0.002, "move_minutes": 10, "position_progress": 0.8, "heartbeat_minutes": "none",
          "max_calls_per_night": 3}


def plan(*entries):
    return {**copy.deepcopy(ENTER), "action": "plan", "enter": None, "plan": {"entries": list(entries)}}


# --- the config ---

def test_left_out_it_is_todays_bot(tmp_path, write_config):
    agent = config.load(write_config(values(tmp_path)), "preview").config.agent
    assert (agent.ask_on, agent.waiting_entries, agent.events, agent.asks_on_events) == (None, 1, None, False)


def test_events_need_every_number_of_the_owners(tmp_path, write_config):
    data = values(tmp_path)
    data["agent"].update(ask_on="events")
    with pytest.raises(config.ConfigError, match="agent.events: missing; with ask_on: events"):
        config.load(write_config(data), "preview")
    data["agent"]["events"] = {k: v for k, v in EVENTS.items() if k != "move_minutes"}
    with pytest.raises(config.ConfigError, match="agent.events.move_minutes: missing"):
        config.load(write_config(data), "preview")
    data["agent"]["events"] = dict(EVENTS)
    agent = config.load(write_config(data), "preview").config.agent
    assert agent.asks_on_events and agent.events.heartbeat_minutes is None and agent.events.move_fraction == D("0.002")
    data["agent"]["max_waiting_entries"] = 3
    with pytest.raises(config.ConfigError, match="max_waiting_entries: must be a whole number from 1 to 2"):
        config.load(write_config(data), "preview")


# --- the answer format ---

def test_a_plan_of_two_waiting_entries_reads(tmp_path):
    d = contract.parse(plan(CALL, PUT))
    assert d.action == "plan" and [e.trigger.when for e in d.plan] == ["above", "below"]
    assert contract.to_dict(d)["plan"]["entries"][1]["trigger"] == {"when": "below", "price": "584.8", "until": "11:00"}
    old = copy.deepcopy(ENTER)  # an answer written before plans existed has no plan key
    assert contract.parse(old).plan is None and "plan" in contract.SCHEMA["required"]


@pytest.mark.parametrize(("entries", "problem"), [
    ([CALL, {**PUT, "trigger": {**PUT["trigger"], "when": "above", "price": 586}}], "one above a level and one below"),
    ([CALL, {**PUT, "trigger": {**PUT["trigger"], "price": 585.6}}], "below level 585.6 must be under the above level"),
    ([{**CALL, "trigger": None}], "a plan's entry waits for its trigger"),
    ([CALL, PUT, CALL], "must be a list of 1 to 2 waiting entries"),
])
def test_a_plan_that_breaks_the_format_is_refused(entries, problem):
    with pytest.raises(contract.Malformed, match=problem):
        contract.parse(plan(*entries))


def test_the_owners_setting_caps_the_waiting_entries():
    ctx = validate.Context(datetime(2026, 11, 2, 10, 0, tzinfo=ET), "SPY", D("585.12"), frozenset(),
                           datetime(2026, 11, 2, 14, 47).time(), datetime(2026, 11, 2, 15, 23).time())
    checked = validate.check(json.dumps(plan(CALL, PUT)), ctx)
    assert checked.status == validate.INCONSISTENT
    assert checked.problems == ("plan: 2 waiting entries; your config allows 1 (agent.max_waiting_entries)",)
    from dataclasses import replace
    assert validate.check(json.dumps(plan(CALL, PUT)), replace(ctx, max_waiting=2)).usable
    bad = validate.check(json.dumps(plan({**CALL, "trigger": {**CALL["trigger"], "price": 585.0}})), ctx)
    assert "plan entry 1: trigger above 585.0 is not above the current price" in bad.problems[0]


# --- the engine ---

def test_one_side_fires_and_the_other_is_cancelled_first(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[json.dumps(plan(CALL, PUT))],
                cfg_changes={"agent": {"max_waiting_entries": 2}})
    start(h)
    assert len(h.loop.waiting) == 2 and not h.book.positions
    assert [e for e in h.events("pending") if e.startswith("plan: ")] == [
        "plan: call_debit_spread buy 585C/sell 586C if the underlying trades above 585.5 before 11:00",
        "plan: put_debit_spread buy 585P/sell 584P if the underlying trades below 584.8 before 11:00"]
    h.clock.set(et(9, 45))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})
    assert h.loop.waiting == []
    assert h.events("pending")[-2:] == ["conditional entry (below 584.8) cancelled: the other side fired",
                                        "trigger hit: underlying 585.50 above 585.5"]
    h.clock.set(et(9, 45, 1))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})
    assert len(h.events("entry_filled")) == 1 and "call_debit_spread" in h.events("entry_filled")[0]
    h.clock.set(et(9, 46))
    h.quotes(584.70, {(585, "P"): (0.60, 0.62), (584, "P"): (0.20, 0.21)})  # the cancelled side never fires
    assert len(h.events("entry_filled")) == 1


def test_a_plan_with_two_entries_is_refused_when_the_owner_allows_one(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[json.dumps(plan(CALL, PUT))])
    start(h)
    assert h.loop.waiting == []


def calls(h):
    return h.conn.execute("SELECT COUNT(*) FROM agent_calls WHERE source = 'agent'").fetchone()[0]


def test_asked_on_events_not_every_interval(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD] * 6,
                cfg_changes={"agent": {"ask_on": "events", "max_waiting_entries": 2, "events": dict(EVENTS)}})
    start(h)  # 09:41, the start of the entry window: the first ask
    assert calls(h) == 1
    for minute in (42, 43, 44):  # every interval would have asked three more times (37 s)
        h.at(et(9, minute))
    assert calls(h) == 1
    h.clock.set(et(9, 45))
    h.quotes(586.40)  # +0.22% within 10 minutes: the move event
    assert h.events("ask")[-1] == "the underlying moved from 585.12 to 586.40 within 10 min"
    h.at(et(9, 45, 1))
    assert calls(h) == 2
    h.at(et(9, 47))
    assert calls(h) == 2


def test_the_calls_cap_and_the_heartbeat(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD] * 6,
                cfg_changes={"agent": {"ask_on": "events",
                                       "events": {**EVENTS, "max_calls_per_night": 2, "heartbeat_minutes": 2}}})
    start(h)
    h.at(et(9, 42))
    assert calls(h) == 1
    h.at(et(9, 43, 1))  # two minutes with nothing happening: the heartbeat asks
    assert calls(h) == 2
    for minute in (46, 49, 52):
        h.at(et(9, minute))
    assert calls(h) == 2 and any("calls are used" in e for e in h.events("no_decision"))


def test_a_rule_still_reads_every_interval(tmp_path, write_config):
    """Asking on events is for the agent only: a rule needs every bar to see its break."""
    h = Harness(tmp_path, write_config, rule_only=True,
                cfg_changes={"agent": {"ask_on": "events", "events": dict(EVENTS)}})
    start(h)
    assert not h.loop._on_events and h.loop.next_decision is not None and h.loop.next_decision < et(10, 0)


def test_a_position_near_its_target_asks_again(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[json.dumps(plan(CALL, PUT)), HOLD, HOLD],
                cfg_changes={"agent": {"ask_on": "events", "max_waiting_entries": 2,
                                       "events": {**EVENTS, "move_fraction": 0.5}}})  # no move event in this test
    start(h)
    h.clock.set(et(9, 45))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})
    h.clock.set(et(9, 45, 1))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})  # filled at 0.38; target 0.60
    assert h.events("ask") == ["a waiting entry fired"]
    h.at(et(9, 45, 2))
    asked = calls(h)
    h.clock.set(et(9, 50))
    h.quotes(585.90, {(585, "C"): (0.75, 0.77), (586, "C"): (0.19, 0.20)})  # mid 0.565: (0.565 - 0.38) / (0.60 - 0.38) = 84% of the way
    assert h.events("ask")[-1] == "p1 is 84% of the way to its target"
    h.at(et(9, 50, 1))
    assert calls(h) == asked + 1
    h.clock.set(et(9, 51))
    h.quotes(585.95, {(585, "C"): (0.76, 0.78), (586, "C"): (0.19, 0.20)})
    assert h.events("ask")[-1] == "p1 is 84% of the way to its target"  # asked once, not on every quote



def test_no_more_asks_once_tonights_entries_are_used_and_nothing_is_open(tmp_path, write_config):
    """The owner's bench, 3 November: after the night's one entry (filled or missed) four more calls a night asked
    a question whose answer could change nothing."""
    data_changes = {"agent": {"ask_on": "events", "max_waiting_entries": 2,
                              "events": {**EVENTS, "heartbeat_minutes": 1}},
                    "gate": {"max_trades_per_session": 1}}
    immediate = copy.deepcopy(ENTER)
    immediate["enter"]["max_entry_price"] = 0.40
    h = Harness(tmp_path, write_config, answers=[json.dumps(immediate)] + [HOLD] * 5, cfg_changes=data_changes)
    start(h)
    h.at(et(9, 41, 1))
    assert len(h.events("entry_filled")) == 1
    pid = next(iter(h.book.positions))
    h.book.close(pid, et(9, 41, 30), h.market, "test")  # the night's one trade is over
    asked = calls(h)
    for minute in (43, 45, 47):  # the 1-minute heartbeat would have asked each time
        h.at(et(9, minute))
    assert calls(h) == asked
    assert any("no more asks tonight" in e for e in h.events("no_decision"))
