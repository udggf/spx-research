import copy
import json
from datetime import date, datetime, time
from decimal import Decimal as D

import pytest

from adapters.broker import OptionContract, Quote
from conftest import values
from core import config, eventlog
from adapters.fakebroker import FakeBroker
from core.book import SimBook
from core.orders import OrderManager
from core.clock import ET, ManualClock
from core.decision import agent, profile
from core.decision.rule import StandAside
from core.engine import DecisionLoop, Mode, Night
from core.market import Market
from core.session import PreOpenChecks, Session, State
from test_decision import ENTER

DAY = date(2026, 11, 2)
SPY = 756733
SHA = "a" * 64
GOOD = PreOpenChecks(armed=True, config_unchanged=True, account_matches_mode=True, data_real_time=True,
                     expiry_loaded=True, flat=True, events_known=True, release_matches=True,
                     fund_left=True)
PROFILE = profile.Profile("anthropic", "claude-test", "Decide.", "v-test", 1000, "low", 60, 20,
                          profile.Prices(D("1"), D("5"), D("0.1"), D("1.25")))


def et(h, m, s=0):
    return datetime(2026, 11, 2, h, m, s, tzinfo=ET)


def contracts():
    out = []
    for strike in range(582, 590):
        for right, offset in (("C", 1), ("P", 2)):
            out.append(OptionContract(strike * 10 + offset, "SPY", "20261102", float(strike), right, "SPY", "100",
                                      "16:00:00", "US/Eastern", 0.01))
    return out


def subdir(tmp_path, name):
    path = tmp_path / name
    path.mkdir()
    return path


def con(strike, right):
    return strike * 10 + (1 if right == "C" else 2)


class Harness:
    def __init__(self, tmp_path, write_config, answers=None, cfg_changes=None, armed=SHA, latency=0.0,
                 rule_only=False, broker=False, rule=None, asynchronous=False, bench_structures=(), profile=None,
                 menu=None):
        data = values(tmp_path)
        for section, changes in (cfg_changes or {}).items():
            data[section].update(changes)
        self.cfg = config.load(write_config(data), "preview").config
        self.clock = ManualClock(et(9, 30))
        self.conn = eventlog.open_log(tmp_path / "engine.db")
        stamp = agent.Stamp(self.conn, DAY, "preview", shadow=True)
        self.market = Market(SPY, contracts(), 60)
        self.market.streamed = frozenset(c.con_id for c in contracts())
        self.book = SimBook()
        if broker:
            self.broker = FakeBroker(self.market, clock=self.clock)
            self.book = OrderManager(self.broker, self.cfg, self.conn, DAY, "preview", "SPY")
        self.backend = agent.ScriptedBackend(answers or [], self.clock, latency)
        the_agent = None if rule_only else agent.Agent(self.backend, profile or PROFILE,
                                                       self.cfg.agent.deadline_seconds,
                                                       self.cfg.agent.max_spend_per_night_usd, stamp, self.clock)
        self.sha = SHA
        self.last_spy, self.last_type, self.last_options = None, 1, {}
        self.loop = DecisionLoop(
            cfg=self.cfg, night=Night("preview", DAY, "SPY", armed, et(16, 0)), conn=self.conn, market=self.market,
            book=self.book, session=Session(self.cfg.session, DAY),
            rule=agent.RuleDecider(rule or StandAside(), stamp, self.clock, "SPY"), agent=the_agent, prompt="Decide.",
            bars_lookback=20, config_sha256=lambda: self.sha, asynchronous=asynchronous,
            bench_structures=bench_structures, menu=menu,
        )

    def quotes(self, spy=None, options=None, data_type=1):
        """spy: the underlying's mid (bid and ask 0.01 either side); options: {(strike, right): (bid, ask)}."""
        qs = []
        if spy is not None:
            self.last_spy, self.last_type = spy, data_type
        self.last_options.update(options or {})
        if spy is not None:
            qs.append(Quote(SPY, None, spy - 0.01, spy + 0.01, 100, 100, spy, 10, data_type))
        for (strike, right), (bid, ask) in (options or {}).items():
            qs.append(Quote(con(strike, right), None, bid, ask, 10, 10, None, None, data_type))
        self.loop.on_quotes(qs, self.clock.now())

    def at(self, when, fresh=True):
        """Move to `when`; by default the feed first re-sends every last quote, as a live stream would."""
        self.clock.set(when)
        if fresh:
            self.quotes(self.last_spy, dict(self.last_options), self.last_type)
        self.loop.tick(when)

    def events(self, kind=None):
        rows = eventlog.events_for(self.conn, DAY, "preview")
        return [detail for _, k, detail in rows if kind is None or k == kind]

    def trades(self):
        return self.conn.execute("SELECT position_id, source, simulated, quantity, entry_price, exit_price,"
                                 " exit_reason, pnl_usd FROM trades ORDER BY id").fetchall()


BOOK = {(585, "C"): (0.41, 0.43), (586, "C"): (0.11, 0.12), (585, "P"): (0.40, 0.42), (584, "P"): (0.12, 0.13)}


def start(h, spy=585.12):
    h.loop.start(et(9, 35), GOOD)
    h.clock.set(et(9, 40))
    h.quotes(spy, BOOK)
    h.at(et(9, 41))


def enter(**changes):
    obj = copy.deepcopy(ENTER)
    obj["enter"].update(changes)
    return json.dumps(obj)


HOLD = json.dumps({**ENTER, "action": "hold", "enter": None})


def test_a_rule_only_night_runs_start_to_finish(tmp_path, write_config):
    h = Harness(tmp_path, write_config, rule_only=True)
    start(h)
    assert h.loop.mode is Mode.RULE and h.loop.session.state is State.TRADING
    h.at(et(9, 41, 37))
    h.quotes(585.20)
    h.at(et(14, 47))
    h.at(et(15, 23))
    h.loop.finish(et(16, 0))
    states = h.events("state")
    assert states[0] == "pre_open → trading: entry start" and states[-1] == "report → off: report written"
    assert h.events("final_state") == ["off; clean; 0 trades, realised 0 USD (simulated)"]
    calls = h.conn.execute("SELECT source, shadow, status FROM agent_calls").fetchall()
    assert calls == [("rule", 1, "ok")] * 3  # 09:41, 09:41:37, 14:47 (still deciding exits after the cut-off)


def test_an_agent_entry_fills_at_the_far_side_and_its_target_closes_it(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()])
    start(h)
    assert h.events("entry_sent") and not h.book.positions  # accepted, waiting for its legs' next quote
    h.at(et(9, 41, 1))
    # 585/586 call spread: far side 0.43 − 0.11 = 0.32; mid 0.305 + 0.03 = 0.335; ceiling 0.32 → limit 0.32
    assert h.events("entry_filled") == ["p1: 3 × call_debit_spread buy 585C/sell 586C at 0.32 (simulated)"]
    gate_row = h.conn.execute("SELECT kind, approved, intent FROM gate_decisions").fetchone()
    assert gate_row[:2] == ("entry", 1) and json.loads(gate_row[2])["quantity"] == 3
    assert [r[0] for r in h.conn.execute("SELECT source FROM agent_calls")] == ["agent", "rule_shadow"]
    h.clock.set(et(9, 50))
    h.quotes(586.5, {(585, "C"): (1.02, 1.05), (586, "C"): (0.40, 0.42)})  # far value 1.02 − 0.42 = 0.60
    assert h.trades() == [("p1", "agent", 1, 3, "0.32", "0.6", "target 0.6", "84.00")]
    assert not h.book.positions


def test_the_stop_fills_at_the_far_side_below_it_on_a_gap(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()])
    start(h)
    h.clock.set(et(9, 50))
    h.quotes(585.0, {(585, "C"): (0.20, 0.22), (586, "C"): (0.08, 0.10)})  # far value 0.10, under the 0.16 stop
    assert h.trades()[0][5:] == ("0.1", "stop 0.16", "-66.00")


def test_a_gate_rejection_is_logged_with_every_check(tmp_path, write_config):
    obj = json.loads(enter(structure="long_call", legs=[{"right": "C", "strike": 585, "side": "buy"}]))
    obj["enter"]["exit_plan"]["target_premium"] = 0.9
    obj["enter"]["max_entry_price"] = 0.45
    h = Harness(tmp_path, write_config, answers=[json.dumps(obj)])
    start(h)
    assert h.events("entry_rejected")[0].startswith("allowed_structure: 'long_call' is not in the allowed menu")
    approved, checks = h.conn.execute("SELECT approved, checks FROM gate_decisions").fetchone()
    assert approved == 0 and len(json.loads(checks)) == 22
    assert not h.book.positions and h.loop.entries == 0


def test_a_size_field_gets_the_entry_rejected(tmp_path, write_config):
    obj = json.loads(enter())
    obj["enter"]["quantity"] = 50
    h = Harness(tmp_path, write_config, answers=[json.dumps(obj)])
    start(h)
    assert "no_agent_quantity" in h.events("entry_rejected")[0] and not h.book.positions


def test_a_conditional_entry_fires_when_the_trigger_trades(tmp_path, write_config):
    trigger = {"when": "above", "price": 585.5, "until": "11:00"}
    h = Harness(tmp_path, write_config, answers=[enter(trigger=trigger, max_entry_price=0.40)])
    start(h)
    assert not h.book.positions and h.loop.pending is not None
    assert "if the underlying trades above 585.5 before 11:00" in h.events("pending")[0]
    h.clock.set(et(9, 44))
    h.quotes(585.49)
    assert h.loop.pending is not None
    h.clock.set(et(9, 45))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})
    assert h.events("pending")[-1] == "trigger hit: underlying 585.50 above 585.5"
    h.clock.set(et(9, 45, 1))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})  # the legs' next quote fills it
    # far side 0.57 − 0.19 = 0.38 is below the mid 0.365 + 0.03 and the ceiling 0.40
    assert h.events("entry_filled") == ["p1: 3 × call_debit_spread buy 585C/sell 586C at 0.38 (simulated)"]


def test_a_conditional_entry_lapses_and_stand_aside_cancels_one(tmp_path, write_config):
    trigger = {"when": "above", "price": 585.5, "until": "09:45"}
    h = Harness(tmp_path, write_config, answers=[enter(trigger=trigger)])
    start(h)
    h.clock.set(et(9, 45))
    h.quotes(585.2)
    assert h.loop.pending is None and h.events("pending")[-1] == "conditional entry lapsed at its time"

    stand = json.dumps({**ENTER, "action": "stand_aside", "enter": None})
    h2 = Harness(subdir(tmp_path, "b"), write_config, answers=[enter(trigger={**trigger, "until": "11:00"}), stand])
    start(h2)
    h2.at(et(9, 41, 37))
    assert h2.loop.pending is None and h2.events("pending")[-1].endswith("agent stands aside")


def test_invalidation_closes_without_asking_the_agent(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()])
    start(h)
    h.clock.set(et(9, 43))
    h.quotes(583.5, {(585, "C"): (0.30, 0.31), (586, "C"): (0.08, 0.09)})  # far value 0.21: above the stop
    assert h.trades()[0][6] == "invalidation: underlying 583.50 through 583.5"
    assert len(h.backend.requests) == 1


def test_time_exit_closes_at_its_time(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 600)
    start(h)
    h.at(et(15, 0))
    assert h.trades()[0][6] == "time exit 15:00"


def test_agent_exit_and_adjust(tmp_path, write_config):
    plan = {"stop_premium": 0.25, "target_premium": 0.6, "invalidation_price": 584.0, "time_exit": "14:00"}
    adjust = json.dumps({**ENTER, "action": "adjust_exit", "enter": None,
                         "adjust_exit": {"position_id": "p1", "exit_plan": plan}})
    loosen = json.dumps({**ENTER, "action": "adjust_exit", "enter": None,
                         "adjust_exit": {"position_id": "p1", "exit_plan": {**plan, "target_premium": 1.1}}})
    leave = json.dumps({**ENTER, "action": "exit", "enter": None,
                        "exit": {"position_id": "p1", "reason": "thesis_done"}})
    h = Harness(tmp_path, write_config, answers=[enter(), adjust, loosen, leave])
    start(h)
    h.at(et(9, 41, 37))
    assert h.book.positions["p1"].exit_plan.stop_premium == D("0.25")
    h.at(et(9, 42, 14))
    assert h.events("adjust_rejected") == ["target: the target is above the spread's width 1"]
    h.at(et(9, 42, 51))
    assert h.trades()[0][5:7] == ("0.29", "agent exit: thesis_done")  # 0.41 − 0.12 at the far side
    kinds = [r[0] for r in h.conn.execute("SELECT kind FROM gate_decisions")]
    assert kinds == ["entry", "adjustment", "adjustment"]


def test_the_daily_loss_stop_halts_and_flattens(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()], cfg_changes={"gate": {"daily_loss_stop": 50}})
    start(h)
    h.clock.set(et(9, 50))
    h.quotes(585.0, {(585, "C"): (0.27, 0.28), (586, "C"): (0.09, 0.10)})  # far value 0.17: −45 open, stop 0.16
    assert h.loop.session.state is State.TRADING
    h.quotes(584.9, {(585, "C"): (0.26, 0.27)})  # far value 0.16: the stop fills, −48, not yet 50
    assert h.trades()[0][6] == "stop 0.16" and h.loop.session.state is State.TRADING
    h2 = Harness(subdir(tmp_path, "x"), write_config, answers=[enter()], cfg_changes={"gate": {"daily_loss_stop": 40}})
    start(h2)
    h2.clock.set(et(9, 50))
    h2.quotes(585.0, {(585, "C"): (0.27, 0.28), (586, "C"): (0.09, 0.10)})  # −45 open ≥ 40
    assert h2.events("halt")[0].startswith("daily loss stop: today's loss 45.00 has reached 40")
    assert h2.loop.session.state is State.REPORT and h2.trades()[0][6] == "flatten"
    h2.at(et(9, 51))
    assert len(h2.backend.requests) == 1  # a halted night asks for nothing more


def test_repeated_failures_hand_over_to_the_rule(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=["bad"] * 3)
    start(h)
    h.at(et(9, 41, 37))
    h.at(et(9, 42, 14))
    assert h.loop.mode is Mode.RULE
    assert h.events("agent_failures") == ["3 failed answers in a row; owner's choice: rule"]
    h.at(et(9, 42, 51))
    assert len(h.backend.requests) == 3
    last = h.conn.execute("SELECT source, shadow FROM agent_calls ORDER BY id DESC LIMIT 1").fetchone()
    assert last == ("rule", 1)  # a shadow night: nothing can trade, so every call is marked shadow


@pytest.mark.parametrize("choice, mode, state", [("stand_aside", Mode.STAND_ASIDE, State.TRADING),
                                                 ("halt", Mode.AGENT, State.REPORT)])
def test_the_owners_other_failure_choices(tmp_path, write_config, choice, mode, state):
    h = Harness(tmp_path, write_config, answers=[agent.BackendError("down")] * 3,
                cfg_changes={"agent": {"on_repeated_failure": choice}})
    start(h)
    h.at(et(9, 41, 37))
    h.at(et(9, 42, 14))
    assert h.loop.mode is mode and h.loop.session.state is state


def test_the_spend_cap_stops_agent_calls_and_entries(tmp_path, write_config):
    costly = agent.Reply(HOLD, input_tokens=2_000_000)  # $2 a call against a $2.71 cap
    h = Harness(tmp_path, write_config, answers=[costly, costly, costly])
    start(h)
    h.at(et(9, 41, 37))
    h.at(et(9, 42, 14))
    assert h.loop.mode is Mode.STAND_ASIDE and len(h.backend.requests) == 2
    assert h.events("spend_cap")[0].startswith("tonight's spend 4.00 has reached the cap 2.71")


def test_a_late_answer_is_not_used(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()], latency=14)
    start(h)
    assert not h.book.positions
    assert h.conn.execute("SELECT status FROM agent_calls WHERE source = 'agent'").fetchone() == ("late",)


def test_a_config_change_halts(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD] * 3)
    start(h)
    h.sha = "b" * 64
    h.at(et(9, 41, 5))
    assert h.events("halt") == ["the config changed since arming"] and h.loop.session.halted


def test_delayed_data_halts_and_a_stale_quote_skips_the_decision(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD] * 3)
    start(h)
    h.clock.set(et(9, 41, 30))
    h.quotes(585.2, data_type=3)
    h.at(et(9, 41, 37))
    assert h.events("halt") == ["the underlying's market data is type 3, not real-time"]

    h2 = Harness(subdir(tmp_path, "s"), write_config, answers=[HOLD] * 3)
    start(h2)
    h2.at(et(9, 41, 48), fresh=False)  # the last quote is from 09:41, 48 s old: above 47, halt
    assert h2.events("halt") == ["the underlying's last quote is 48 s old"]

    h3 = Harness(subdir(tmp_path, "t"), write_config, answers=[HOLD] * 3)
    start(h3)
    h3.clock.set(et(9, 41, 20))
    h3.quotes(585.2)
    h3.at(et(9, 41, 37), fresh=False)  # 17 s old: above 9, stand aside without asking
    assert h3.events("no_decision") and len(h3.backend.requests) == 1


def test_an_unarmed_night_has_no_session(tmp_path, write_config):
    h = Harness(tmp_path, write_config, armed=None, rule_only=True)
    h.loop.start(et(9, 35), PreOpenChecks(False, False, True, True, True, True, True, True, True))
    h.at(et(9, 41))
    h.loop.finish(et(16, 0))
    assert h.loop.session.state is State.OFF
    assert h.events("final_state") == ["off; clean; 0 trades, realised 0 USD (simulated)"]
    assert h.conn.execute("SELECT COUNT(*) FROM agent_calls").fetchone() == (0,)


def test_a_run_that_ends_early_flattens_and_says_so(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()])
    start(h)
    h.at(et(9, 41, 1))
    h.loop.finish(et(10, 0))
    assert h.trades()[0][6] == "flatten"
    assert h.events("final_state")[0].startswith("off; halted: the run ended before the night finished; 1 trades")


def test_bars_are_stored_as_they_complete(tmp_path, write_config):
    h = Harness(tmp_path, write_config, rule_only=True)
    start(h)
    h.clock.set(et(9, 42, 5))
    h.quotes(585.3)
    rows = h.conn.execute("SELECT start, close FROM bars ORDER BY id").fetchall()
    assert rows == [(et(9, 40).isoformat(), "585.12"), (et(9, 41).isoformat(), "585.12")]


def test_the_snapshot_reaches_the_agent(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter(), HOLD])
    start(h)
    h.at(et(9, 41, 37))
    system, user = h.backend.requests[1]
    assert system[0] == "Decide." and '"allowed_structures": [\n  "call_debit_spread"' in system[1]
    snap = json.loads(user)
    assert snap["now"] == "2026-11-02T09:41:37-05:00"
    assert snap["session"]["entries_used"] == 1 and snap["session"]["minutes_to_flatten"] == pytest.approx(341.4, 0.01)
    assert snap["positions"][0]["position_id"] == "p1" and snap["positions"][0]["value_far"] == 0.29
    assert {o["strike"] for o in snap["options"]} == set(map(float, range(582, 590)))
    assert snap["underlying"]["mid"] == 585.12 and snap["pending_entry"] is None


def test_no_entry_after_the_cut_off_even_if_asked(tmp_path, write_config):
    late = enter()
    h = Harness(tmp_path, write_config, answers=[HOLD, late])
    start(h)
    h.at(et(14, 47))  # no new entries from here; the agent is still asked, for exits
    assert h.events("entry_not_taken") == ["agent asked to enter in state no_new_entries"]
    assert h.conn.execute("SELECT COUNT(*) FROM gate_decisions").fetchone() == (0,)


def test_an_entry_whose_limit_does_not_reach_the_far_side_is_missed(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter(max_entry_price=0.30)])
    start(h)  # far side 0.32, ceiling 0.30
    assert h.events("entry_missed") == ["limit 0.30 is below the far side 0.32"]
    assert not h.book.positions and h.loop.entries == 1  # an approved entry counts, filled or not


def test_an_unusable_answer_cancels_a_pending_entry(tmp_path, write_config):
    trigger = {"when": "above", "price": 585.5, "until": "11:00"}
    h = Harness(tmp_path, write_config, answers=[enter(trigger=trigger), "garbled"])
    start(h)
    h.at(et(9, 41, 37))
    assert h.loop.pending is None
    assert h.events("pending")[-1] == "conditional entry cancelled: agent answer malformed"


def test_a_position_with_no_quote_at_flatten_closes_at_its_worst_case(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 700)
    start(h)
    h.at(et(9, 41, 1))
    h.clock.set(et(15, 22, 59))
    h.quotes(585.12, {(586, "C"): (0.05, None)})  # the sold leg has no ask: the spread cannot be valued
    h.at(et(15, 23))
    assert h.trades()[0][5:] == ("0", "flatten; no quote, closed at its worst case 0", "-96.00")
    assert h.loop.session.state is State.REPORT


def test_the_engine_halts_when_the_watchdog_has_halted_the_night(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD] * 50)
    start(h)
    eventlog.append(h.conn, eventlog.Event(DAY, "preview", et(9, 41, 2), "watchdog_halt", "no engine heartbeat for 20 s"))
    h.at(et(9, 41, 3))  # the next heartbeat reads it
    assert h.events("halt") == ["the watchdog halted the night: no engine heartbeat for 20 s"]
    # one flattener at a time: the watchdog owns the flatten, so the engine stops where it is and sends nothing
    assert h.loop.session.state is State.FLATTEN and h.loop.hands_off
    assert h.events("engine_flatten") == ["the watchdog owns the flatten; the engine sends no more orders"]
    beats = h.conn.execute("SELECT state FROM heartbeats ORDER BY id").fetchall()
    # 09:41 (written before the move to trading); 09:41:03, after the quotes that arrived first had already read the
    # watchdog's halt (it is checked on every quote batch and tick, not only at heartbeats)
    assert beats == [("pre_open",), ("flatten",)]


def test_an_entry_still_working_counts_against_max_open_positions(tmp_path, write_config):
    """Review R4: a resting entry is invisible as a position, but it can still fill; a second entry must wait."""
    h = Harness(tmp_path, write_config, answers=[enter(max_entry_price=0.31), enter(max_entry_price=0.31)] + [HOLD] * 50,
                cfg_changes={"gate": {"max_open_positions": 1}, "orders": {"requote_seconds": 30, "max_requotes": 3}},
                broker=True)
    start(h)  # 09:41: the ceiling 0.31 is below the far side 0.32, so the entry rests at the broker
    assert list(h.book.working) and not h.book.positions
    h.at(et(9, 41, 37))  # the next interval: a second entry
    approved = [a for (a,) in h.conn.execute("SELECT approved FROM gate_decisions ORDER BY id")]
    assert approved == [1, 0]
    checks = json.loads(h.conn.execute("SELECT checks FROM gate_decisions ORDER BY id DESC").fetchone()[0])
    check = next(c for c in checks if c["name"] == "max_open_positions")
    assert (check["passed"], check["reason"]) == (False, "1 open; the limit is 1")
    h.clock.set(et(9, 41, 40))
    h.quotes(585.12, {(585, "C"): (0.40, 0.42), (586, "C"): (0.11, 0.12)})  # the far side falls to 0.31
    h.at(et(9, 41, 41))
    assert len(h.book.positions) == 1


def test_a_rejected_target_halts_and_the_flatten_carries_on(tmp_path, write_config):
    """Review R7: the halt's flatten used to re-price the dead target, which crashes inside ib_async."""
    h = Harness(tmp_path, write_config, answers=[enter()] + [HOLD] * 50, broker=True)
    h.broker.reject.add("20261102-preview-e1-t")
    start(h)
    h.at(et(9, 41, 1))
    for s in range(2, 60):
        h.at(et(9, 41, s))
    assert h.events("halt")[0] == "p1: its target order was inactive by the broker while the position is open"
    assert "20261102-preview-e1-t" not in [t.ref for t in h.broker.modified]
    why = h.conn.execute("SELECT e.detail FROM order_events e JOIN orders o ON o.id = e.order_id WHERE"
                         " o.broker_order_id = '20261102-preview-e1-t' AND e.status = 'Inactive'").fetchone()[0]
    assert why.endswith("IBKR: 201: Order rejected - reason: scripted by the test")  # the reason reaches the log (R24)
    assert h.broker.holdings == {5851: 0, 5861: 0} and h.loop.session.state is State.REPORT  # closed leg by leg


def test_an_exit_racing_a_target_fill_does_not_crash(tmp_path, write_config):
    exit_answer = json.dumps({**json.loads(HOLD), "action": "exit",
                              "exit": {"position_id": "p1", "reason": "thesis_done"}})
    h = Harness(tmp_path, write_config, answers=[enter(), exit_answer] + [HOLD] * 5, broker=True)
    start(h)
    h.at(et(9, 41, 1))
    h.clock.set(et(9, 41, 37))
    h.broker.step(et(9, 41, 37))
    h.quotes(586.5, {(585, "C"): (1.02, 1.05), (586, "C"): (0.40, 0.42)})  # the target fills in this second
    h.loop.tick(et(9, 41, 37))  # the exit answer is acted on in the same second
    h.at(et(9, 41, 38))
    assert len(h.trades()) == 1 and not h.book.positions  # closed once, whichever got there first


# --- review R13: no entry fills once new entries have stopped, and every re-quote passes the gate ---

def test_a_working_entry_is_cancelled_at_the_no_new_entries_time(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[HOLD, enter(max_entry_price=0.31)] + [HOLD] * 50,
                cfg_changes={"session": {"no_new_entries": "09:42"},
                             "orders": {"requote_seconds": 30, "max_requotes": 3}}, broker=True)
    start(h)
    h.at(et(9, 41, 37))  # sent, resting at 0.31 below the far side 0.32
    assert list(h.book.working)
    h.at(et(9, 42, 0))
    assert h.events("entry_cancelled") == ["working entry cancelled: no new entries from now on"]
    h.clock.set(et(9, 42, 20))
    h.quotes(585.12, {(585, "C"): (0.40, 0.42), (586, "C"): (0.11, 0.12)})  # the far side falls to its limit
    h.at(et(9, 42, 21))
    assert h.events("entry_filled") == [] and not h.book.positions


def test_a_working_entry_is_cancelled_when_an_event_window_opens(tmp_path, write_config):
    from dataclasses import replace as _replace
    from core.events import MarketEvent
    h = Harness(tmp_path, write_config, answers=[enter(max_entry_price=0.31)] + [HOLD] * 50,
                cfg_changes={"orders": {"requote_seconds": 30, "max_requotes": 3}}, broker=True)
    cpi = MarketEvent(DAY, time(9, 50), "cpi", "a test release")  # the window opens 7 minutes before: 09:43
    h.loop.night = _replace(h.loop.night, events=(cpi,))
    start(h)  # 09:41: sent, resting
    assert list(h.book.working)
    h.at(et(9, 43, 0))
    assert h.events("entry_cancelled")[0].startswith("working entry cancelled: cpi at 09:50 ET")


def test_a_re_quote_the_gate_refuses_cancels_the_entry(tmp_path, write_config):
    """The bought leg's spread widens to 0.16 (the limit is 0.07): the re-quote, at a new price, fails the gate."""
    h = Harness(tmp_path, write_config, answers=[enter(max_entry_price=0.31)] + [HOLD] * 50,
                cfg_changes={"orders": {"requote_seconds": 6, "max_requotes": 3}}, broker=True)
    start(h)
    h.clock.set(et(9, 41, 3))
    h.quotes(585.12, {(585, "C"): (0.30, 0.46), (586, "C"): (0.11, 0.12)})  # far side 0.35: still no fill
    for s in range(4, 12):
        h.at(et(9, 41, s))
    details = [d for (d,) in h.conn.execute("SELECT detail FROM order_events WHERE status = 'CancelRequested'")]
    assert details and details[0].startswith("re-quote refused by the gate:")
    assert h.trades() == [] and not h.book.positions
    kinds = [k for (k,) in h.conn.execute("SELECT kind FROM gate_decisions ORDER BY id")]
    assert kinds == ["entry", "requote"]
    from core import report
    text = report.night(h.conn, DAY, "preview")
    assert "requote    rejected" in text and "spread 0.16 is wider than 0.07" in text


def test_an_entry_with_no_stop_is_refused_by_the_gate(tmp_path, write_config):
    """Review R16: a stop of 0 placed no stop order at IBKR, while the gate's bracket check always passed."""
    plan = json.loads(enter())["enter"]["exit_plan"]
    plan["stop_premium"] = 0
    h = Harness(tmp_path, write_config, answers=[enter(exit_plan=plan)] + [HOLD] * 5, broker=True)
    start(h)
    assert h.broker.placed == [] and not h.book.working
    assert h.events("entry_rejected")[0].startswith("bracket_attached: the entry has no broker-held stop")


def test_a_conditional_entry_that_fires_through_its_invalidation_is_dropped(tmp_path, write_config):
    """Review R17: SPY gaps from 585.12 straight through the trigger (584.5) and the invalidation (584.0)."""
    obj = json.loads(enter(trigger={"when": "below", "price": 584.5, "until": "11:00"}, max_entry_price=0.40))
    obj["enter"]["exit_plan"].update(stop_premium=0.05, target_premium=0.60, invalidation_price=584.0)
    h = Harness(tmp_path, write_config, answers=[json.dumps(obj)] + [HOLD] * 10)
    start(h)
    assert h.loop.pending is not None
    h.clock.set(et(9, 45))
    h.quotes(583.90, {(585, "C"): (0.20, 0.22), (586, "C"): (0.06, 0.07)})
    assert h.loop.pending is None and h.events("entry_filled") == [] and h.trades() == []
    assert h.events("pending")[-1] == ("conditional entry dropped: the underlying 583.90 is already through its "
                                       "invalidation 584.0")


# Review R24: IB Gateway losing IBKR, or another login taking the market data

def test_no_entry_while_ib_gateway_has_lost_ibkr_and_entries_resume_when_it_is_back(tmp_path, write_config):
    h = Harness(tmp_path, write_config, answers=[enter(), enter()])
    h.loop.start(et(9, 35), GOOD)
    h.clock.set(et(9, 40))
    h.quotes(585.12, BOOK)
    h.loop.on_notices(["1100: Connectivity between IBKR and Trader Workstation has been lost."], et(9, 40, 30))
    h.at(et(9, 41))
    assert not h.book.positions and h.backend.requests == []  # not even asked: nothing could reach IBKR
    assert h.events("connectivity") == ["1100: Connectivity between IBKR and Trader Workstation has been lost.: no new"
                                        " entries until it is back"]
    assert h.events("no_decision")[-1].startswith("IBKR unreachable (1100: ")
    h.loop.on_notices(["1102: Connectivity between IBKR and Trader Workstation has been restored - data maintained."],
                      et(9, 41, 20))
    h.at(et(9, 41, 37))
    h.at(et(9, 41, 38))  # the legs' next quote fills the entry
    assert h.events("connectivity")[-1].endswith(": new entries allowed again")
    assert h.events("entry_filled") == ["p1: 3 × call_debit_spread buy 585C/sell 586C at 0.32 (simulated)"]


def test_a_competing_session_stops_entries_until_quotes_return(tmp_path, write_config):
    trigger = {"when": "above", "price": 585.5, "until": "11:00"}
    h = Harness(tmp_path, write_config, answers=[enter(trigger=trigger, max_entry_price=0.40)])
    start(h)
    assert h.loop.pending is not None
    h.loop.on_notices(["10197: No market data during competing live session"], et(9, 41, 5))
    h.loop.on_quotes([], et(9, 41, 5))  # the same step's batch: no proof the data is back
    h.clock.set(et(9, 41, 6))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})  # quotes again: back, then the trigger
    h.clock.set(et(9, 41, 7))
    h.quotes(585.50, {(585, "C"): (0.55, 0.57), (586, "C"): (0.19, 0.20)})  # the legs' next quote fills it
    assert h.events("connectivity") == ["10197: No market data during competing live session: no new entries until it"
                                        " is back", "quotes are back after the competing session: new entries allowed"
                                        " again"]
    assert h.events("entry_filled")  # the conditional entry fired once the data was back


def test_a_simulated_entry_waits_for_the_next_quote_and_never_gets_the_better_price(tmp_path, write_config):
    """Owner, 31 October: an order reaches the market after the decision. Decided at a far side of 0.32, limit 0.32."""
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    moved = Harness(tmp_path / "a", write_config, answers=[enter()])
    start(moved)
    moved.clock.set(et(9, 41, 1))
    moved.quotes(585.2, {(585, "C"): (0.43, 0.45)})  # far side now 0.45 − 0.11 = 0.34: past the limit
    assert not moved.book.positions and moved.events("entry_missed") == [
        "s1: by the legs' next quote the far side was 0.34, past the limit 0.32: missed"]
    better = Harness(tmp_path / "b", write_config, answers=[enter()])
    start(better)
    better.clock.set(et(9, 41, 1))
    better.quotes(585.0, {(585, "C"): (0.38, 0.40)})  # far side now 0.29: better, but the order offered 0.32
    assert better.events("entry_filled") == ["p1: 3 × call_debit_spread buy 585C/sell 586C at 0.32 (simulated)"]
