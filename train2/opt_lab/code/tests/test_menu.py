"""The rule menu (owner, 3 November 2026; docs/decisions/DECISION_2026-11-03_rule-menu.md): code works out the setups,
the AI only picks one or stands aside, and a pick goes through every check as before."""
import copy
import json
from dataclasses import replace
from datetime import time
from decimal import Decimal as D
from pathlib import Path

import pytest
import yaml

from core import bench, eventlog
from core.config import ConfigError
from core.decision import agent, bundle, contract, menu, profile, rule, validate
from test_decision import CTX
from test_engine import PROFILE, Harness, et, start
from test_rule import RANGE_BARS, snap

ROOT = Path(__file__).resolve().parent.parent
RANGE = {"range_start": "09:30", "range_end": "10:00", "structure": "debit_spread", "stop_fraction": 0.5,
         "target_multiple": 2, "time_exit": "15:00"}
MOMENTUM = {"measure_start": "09:30", "measure_end": "10:00", "entry_after": "15:30", "min_move_fraction": 0.002,
            "structure": "debit_spread", "stop_fraction": 0.5, "target_multiple": 2, "time_exit": "15:50"}
RULE_DATA = {"name": "stand_aside", "menu": {"setups": ["opening_range", "intraday_momentum"]},
             "opening_range": RANGE, "intraday_momentum": MOMENTUM}
TRADE = {"direction": "long", "structure": "call_debit_spread",
         "legs": [{"right": "C", "strike": 586, "side": "buy"}, {"right": "C", "strike": 587, "side": "sell"}],
         "max_entry_price": 0.16,
         "exit_plan": {"stop_premium": 0.08, "target_premium": 0.32, "invalidation_price": 584.0, "time_exit": "15:00"},
         "trigger": None}
OFFERS = (menu.Offer("opening_range", TRADE, "Opening range broken up."),)
MENU_PROFILE = replace(PROFILE, decides="menu")


def pick(setup="opening_range", size_view=None, **extra):
    return {"action": "pick", "pick": {"setup": setup, "size_view": size_view}, "confidence": 0.6, "drivers": [],
            "rationale": "Clean break.", **extra}


STAND = {"action": "stand_aside", "pick": None, "confidence": 0.7, "drivers": [], "rationale": "Quiet day."}


# --- reading a pick ---

def test_a_pick_becomes_the_setups_own_trade():
    answer = menu.resolve(pick(size_view=0.5), OFFERS, "SPY")
    assert answer["action"] == "enter" and answer["underlying"] == "SPY"
    assert answer["enter"] == {**TRADE, "size_view": 0.5}
    assert TRADE.get("size_view") is None  # the offer itself is never changed
    d = contract.parse(answer)
    assert [(leg.strike, leg.side) for leg in d.enter.legs] == [(586, "buy"), (587, "sell")]
    assert d.enter.max_entry_price == D("0.16") and d.enter.size_view == D("0.5")
    assert contract.parse(menu.resolve(STAND, OFFERS, "SPY")).action == "stand_aside"


@pytest.mark.parametrize(("answer", "problem"), [
    (pick("intraday_momentum"), "'intraday_momentum' is not offered now (offered: opening_range)"),
    (pick(size_view=1.5), "pick.size_view: must be a number from 0 to 1"),
    (pick(size_view=True), "pick.size_view: must be a number from 0 to 1"),
    ({**pick(), "pick": {"setup": "opening_range", "size_view": None, "strike": 590}}, "pick.strike: unknown key"),
    ({**pick(), "pick": {"setup": "opening_range", "size_view": None, "quantity": 3}}, "pick.quantity: unknown key"),
    (pick(enter=TRADE), "enter: not part of a menu answer"),
    ({**copy.deepcopy(STAND), "action": "enter"}, "action: must be one of pick, stand_aside"),
    ({**STAND, "pick": {"setup": "opening_range", "size_view": None}}, "pick: must be null when the action"),
    ({**STAND, "action": "pick"}, "pick: must be an object"),
    ([], "answer: must be a JSON object"),
])
def test_anything_but_a_clean_pick_or_stand_aside_is_refused(answer, problem):
    with pytest.raises(contract.Malformed) as err:
        menu.resolve(answer, OFFERS, "SPY")
    assert any(problem in p for p in err.value.problems), err.value.problems


def test_the_validator_reads_menu_answers_only_when_setups_are_offered():
    ctx = replace(CTX, offered=OFFERS)
    checked = validate.check(json.dumps(pick()), ctx)
    assert checked.usable and checked.decision.enter.legs[0].strike == 586
    assert validate.check(json.dumps(pick()), CTX).status == validate.MALFORMED  # a free-form night: no pick action
    free = validate.check(json.dumps({**pick(), "action": "enter"}), ctx)
    assert free.status == validate.MALFORMED  # a menu night: no free-form trade
    sized = validate.check(json.dumps({**pick(), "pick": {"setup": "opening_range", "size_view": None,
                                                          "contracts": 2}}), ctx)
    assert sized.status == validate.MALFORMED and sized.violations  # logged as a size field the AI must never send


# --- the menu in the rule file ---

def write(tmp_path, data):
    path = tmp_path / "rule.yaml"
    path.write_text(yaml.safe_dump(data))
    return path


def test_the_committed_menu_lists_the_owners_setups():
    the_menu = rule.load_menu(ROOT / "agent" / "rule.yaml")
    assert the_menu.ids == ("intraday_momentum", "range_fade", "trend_pullback")
    assert isinstance(rule.load(ROOT / "agent" / "rule.yaml"), rule.StandAside)  # the release still never trades


@pytest.mark.parametrize(("change", "problem"), [
    ({"menu": {"setups": []}}, "menu.setups: must be a list of one or more setups"),
    ({"menu": {"setups": ["opening_range", "opening_range"]}}, "opening_range is listed twice"),
    ({"menu": {"setups": ["premium_selling"]}}, "premium_selling is bench only and never on the menu"),
    ({"menu": {"setups": ["vwap"]}}, "'vwap' is not a setup"),
    ({"menu": {"setups": ["opening_range"], "extra": 1}}, "menu.extra: unknown key"),
    ({"opening_range": {**RANGE, "stop_fraction": None}}, "opening_range.stop_fraction: missing"),
    ({"intraday_momentum": None}, "intraday_momentum: must be a mapping"),
])
def test_a_broken_menu_is_refused_when_the_file_loads(tmp_path, change, problem):
    data = {**copy.deepcopy(RULE_DATA), **change}
    with pytest.raises(ConfigError, match=problem):
        rule.load(write(tmp_path, data))  # even with name: stand_aside, a broken menu never waits for its night


def test_no_menu_block_means_no_menu(tmp_path):
    path = write(tmp_path, {"name": "stand_aside"})
    assert rule.menu_from_data({"name": "stand_aside"}, "x") is None
    with pytest.raises(ConfigError, match="menu: missing"):
        rule.load_menu(path)
    with pytest.raises(ConfigError, match="name: menu takes every setup"):
        rule.load(write(tmp_path, {"name": "menu"}))


# --- working out the setups ---

def test_a_setup_is_offered_once_with_its_whole_trade_and_positions_do_not_hide_it():
    the_menu = rule.menu_from_data(RULE_DATA, "x")
    offers, notes = the_menu.offer(snap("09:45:00", 585.1, RANGE_BARS[:1]), "SPY")
    assert offers == [] and [n.setup for n in notes] == ["opening_range", "intraday_momentum"]
    assert notes[0].why == "Opening range still forming."
    held = snap("10:05:00", 585.5, RANGE_BARS, positions=[{"position_id": "p1"}])
    offers, notes = the_menu.offer(held, "SPY")
    assert [o.setup for o in offers] == ["opening_range"] and notes[0].offered
    assert offers[0].enter["legs"] == [{"right": "C", "strike": 586, "side": "buy"},
                                       {"right": "C", "strike": 587, "side": "sell"}]
    again, notes = the_menu.offer(snap("10:06:00", 585.6, RANGE_BARS), "SPY")
    assert again == [] and notes[0].why == "One attempt a night, already made."
    view = menu.view(notes, offers)
    assert view[0] == {"id": "opening_range", "offered": False, "why": "One attempt a night, already made.",
                       "trade": offers[0].enter}


def test_a_setup_that_breaks_offers_nothing():
    class Broken:
        name, version = "broken", "1"

        def decide(self, snapshot, underlying):
            raise KeyError("bars")

    offers, notes = rule.Menu([("broken", Broken())]).offer(snap("10:05:00", 585.5), "SPY")
    assert offers == [] and notes[0].why.startswith("cannot run: KeyError")


def test_take_every_setup_trades_like_the_rule_alone():
    every = rule.from_data({**RULE_DATA, "name": "menu"}, "x")
    alone = rule.OpeningRange(rule.RangeSettings(time(9, 30), time(10, 0), "debit_spread", D("0.5"), D("2"),
                                                 time(15, 0)))
    for now, mid, bars in (("09:45:00", 585.1, RANGE_BARS[:1]), ("10:05:00", 585.5, RANGE_BARS)):
        a, b = every.decide(snap(now, mid, bars), "SPY"), alone.decide(snap(now, mid, bars), "SPY")
        assert a["action"] == b["action"] and a["enter"] == b["enter"]
    assert every.name == "menu"


# --- the profile and the answer format ---

def test_the_profile_says_whether_the_agent_picks_from_the_menu(tmp_path):
    data = {"provider": "anthropic", "model": "claude-test", "prompt_file": "agent/prompts/v3-menu.md",
            "max_tokens": 100, "effort": "low", "bar_seconds": 60, "bars_lookback": 20,
            "price_per_mtok": {"input": 1, "output": 5, "cache_read": 0.1, "cache_write": 1.25}}
    assert profile.from_data(data, ROOT, "p").decides == "free"  # left out: today's agent
    menu_profile = profile.from_data({**data, "decides": "menu"}, ROOT, "p")
    assert menu_profile.decides == "menu"
    assert agent.answer_schema(menu_profile) is menu.SCHEMA and agent.answer_schema(PROFILE) is contract.SCHEMA
    assert agent.bundle_version(menu_profile) == bundle.MENU_BUNDLE_VERSION != bundle.BUNDLE_VERSION
    with pytest.raises(ConfigError, match="decides: must be one of"):
        profile.from_data({**data, "decides": "auto"}, ROOT, "p")
    openai = {**data, "provider": "openai_compatible", "effort": "omit", "decides": "menu",
              "endpoint": {"base_url": "https://example.com/v1", "api_key_env": "EXAMPLE_KEY"}}
    backend = agent.OpenAICompatibleBackend(profile.from_data(openai, ROOT, "p"), environ={"EXAMPLE_KEY": "k"})
    assert '"pick"' in backend.extra_system and "max_entry_price" not in backend.extra_system


# --- the engine ---

MENU_DATA = {"name": "stand_aside", "menu": {"setups": ["opening_range"]},
             "opening_range": {**RANGE, "range_start": "09:40", "range_end": "09:45"}}
BREAK = {(586, "C"): (0.20, 0.22), (587, "C"): (0.06, 0.07)}


def calls(h):
    return h.conn.execute("SELECT COUNT(*) FROM agent_calls WHERE source = 'agent'").fetchone()[0]


def menu_night(tmp_path, write_config, answers, cfg_changes=None):
    h = Harness(tmp_path, write_config, answers=[json.dumps(a) for a in answers], cfg_changes=cfg_changes,
                profile=MENU_PROFILE, menu=rule.menu_from_data(MENU_DATA, "test"))
    start(h)
    for minute in (42, 43, 44, 45):  # SPY inside its range: nothing offered, nobody asked
        h.at(et(9, minute))
    assert calls(h) == 0
    h.clock.set(et(9, 46))
    h.quotes(585.60, BREAK)  # above the range high of 585.12
    h.at(et(9, 46))
    return h


def test_the_agent_is_asked_only_when_a_setup_is_offered_and_its_pick_trades_codes_trade(tmp_path, write_config):
    h = menu_night(tmp_path, write_config, [pick()])
    assert calls(h) == 1
    assert h.events("setup_offered") == ["opening_range: call_debit_spread buy 586C/sell 587C up to 0.16; Opening "
                                         "range 585.12–585.12 broken up at 585.6."]
    sent = h.backend.requests[0][1]
    assert '"setups"' in sent and '"offered":true' in sent.replace(" ", "")
    h.at(et(9, 46, 1))
    filled = h.events("entry_filled")
    assert len(filled) == 1 and "call_debit_spread" in filled[0]
    row = h.conn.execute("SELECT bundle_version, decision FROM agent_calls WHERE source = 'agent'").fetchone()
    assert row[0] == bundle.MENU_BUNDLE_VERSION and json.loads(row[1])["enter"]["legs"][0]["strike"] == "586"
    for minute in (47, 48, 49):
        h.at(et(9, minute))
    assert calls(h) == 1  # the setup's one offer is used: no more calls tonight


def test_standing_aside_passes_on_the_setup_for_the_night(tmp_path, write_config):
    h = menu_night(tmp_path, write_config, [STAND])
    h.at(et(9, 46, 1))
    assert h.events("entry_filled") == [] and calls(h) == 1
    for minute in (47, 48):
        h.at(et(9, minute))
    assert calls(h) == 1 and len(h.events("setup_offered")) == 1


def test_a_free_form_trade_on_a_menu_night_is_not_used(tmp_path, write_config):
    free = {"action": "enter", "underlying": "SPY", "enter": TRADE, "exit": None, "adjust_exit": None, "plan": None,
            "confidence": 0.5, "drivers": [], "rationale": "my own trade"}
    h = menu_night(tmp_path, write_config, [free])
    h.at(et(9, 46, 1))
    status = h.conn.execute("SELECT status FROM agent_calls WHERE source = 'agent'").fetchone()[0]
    assert status == validate.MALFORMED and h.events("entry_filled") == []


def test_the_size_view_on_a_pick_can_only_lower_codes_size(tmp_path, write_config):
    h = menu_night(tmp_path, write_config, [pick(size_view=0.5)], cfg_changes={"agent": {"size_view": "use"}})
    assert h.events("size_view") == ["code allows 7, the AI's view 0.5: 3"]


def test_an_offer_when_tonights_entries_are_used_asks_nobody(tmp_path, write_config):
    h = menu_night(tmp_path, write_config, [pick()], cfg_changes={"gate": {"max_trades_per_session": 1}})
    assert calls(h) == 1  # this offer is asked; the next setup's offer would find the entry used
    h.at(et(9, 46, 1))
    h.loop.entries = 1
    h.loop.menu = rule.Menu([("opening_range", rule.from_data({"name": "opening_range",
                                                               "opening_range": MENU_DATA["opening_range"]}, "t"))])
    for minute in range(47, 50):
        h.at(et(9, minute))
    assert calls(h) == 1
    assert any("setup offered but not asked: tonight's 1 entry is used" in e for e in h.events("no_decision"))


def test_a_menu_agent_needs_its_menu_and_is_never_asked_on_events(tmp_path, write_config):
    with pytest.raises(ValueError, match="no menu was loaded"):
        Harness(tmp_path, write_config, profile=MENU_PROFILE)
    events = {"move_fraction": 0.002, "move_minutes": 10, "position_progress": 0.8, "heartbeat_minutes": "none",
              "max_calls_per_night": 3}
    with pytest.raises(ValueError, match="ask_on: events is for an agent that designs its trades"):
        Harness(tmp_path, write_config, profile=MENU_PROFILE, menu=rule.menu_from_data(MENU_DATA, "t"),
                cfg_changes={"agent": {"ask_on": "events", "events": events}})


def test_a_logged_menu_night_replays_as_a_menu_night(tmp_path, write_config):
    h = menu_night(tmp_path, write_config, [pick()])
    backend = agent.ReplayBackend(h.conn, h.loop.night.day, "preview")
    assert backend.decides == "menu" and backend.answers == 1


def test_a_bench_agent_on_the_menu_needs_a_menu(tmp_path):
    item = {"name": "picker", "rule": {"name": "stand_aside"}, "agent": {
        "provider": "anthropic", "model": "claude-test", "prompt_file": "agent/prompts/v3-menu.md", "max_tokens": 100,
        "effort": "low", "bar_seconds": 60, "bars_lookback": 20, "decides": "menu",
        "price_per_mtok": {"input": 1, "output": 5, "cache_read": 0.1, "cache_write": 1.25}}}
    with pytest.raises(bench.BenchError, match="needs a menu block"):
        bench._candidate(item, ROOT, "candidates[0]")
    ok = bench._candidate({**item, "rule": RULE_DATA}, ROOT, "candidates[0]")
    assert ok.new_menu().ids == ("opening_range", "intraday_momentum") and ok.new_menu() is not ok.new_menu()
    free = bench._candidate({**item, "agent": {k: v for k, v in item["agent"].items() if k != "decides"},
                             "rule": RULE_DATA}, ROOT, "candidates[0]")
    assert free.new_menu() is None


def test_the_model_check_offers_a_made_up_setup_to_a_menu_profile(tmp_path, capsys):
    import sys
    sys.path.insert(0, str(ROOT / "tools"))
    import model_check
    data = {"provider": "ollama", "model": "qwen3.5:9b", "prompt_file": "agent/prompts/v3-menu.md",
            "max_tokens": 400, "effort": "none", "bar_seconds": 60, "bars_lookback": 20, "decides": "menu",
            "endpoint": {"base_url": "http://localhost:11434", "answer_format": "schema", "context_tokens": 16384},
            "price_per_mtok": {"input": 0, "output": 0, "cache_read": 0, "cache_write": 0}}
    path = tmp_path / "profile.yaml"
    path.write_text(yaml.safe_dump(data))
    backend = agent.ScriptedBackend([agent.Reply(json.dumps(pick()), 900, 40), agent.Reply(json.dumps(STAND), 900, 40),
                                     agent.Reply(json.dumps(pick("vwap")), 900, 40)])
    code = model_check.main(["--calls", "3", "--deadline", "30", "--profile", str(path)],
                            backend_factory=lambda prof: backend)
    out = capsys.readouterr().out
    assert code == 2 and "Answers usable: 2 of 3." in out and "'vwap' is not offered now" in out
    offered = json.loads(backend.requests[0][1])["setups"]
    assert offered[0]["id"] == "opening_range" and offered[0]["trade"]["structure"] == "call_debit_spread"
    assert json.loads(backend.requests[1][1])["setups"][0]["trade"]["structure"] == "put_debit_spread"


def test_the_lab_lists_the_menus_night(tmp_path, write_config):
    from core import lab
    h = menu_night(tmp_path, write_config, [pick(size_view=0.5)])
    h.loop.finish(et(9, 47))
    rows = lab._replayed(tmp_path / "engine.db", h.loop.night.day, "preview")["menu"]
    assert [(r["kind"], r["setup"]) for r in rows] == [("offered", "opening_range"), ("picked", "opening_range")]
    assert rows[0]["at"] == "09:46:00" and rows[0]["what"].startswith("call_debit_spread buy 586C/sell 587C")
    assert rows[1]["what"] == "Clean break." and rows[1]["size_view"] == 0.5
