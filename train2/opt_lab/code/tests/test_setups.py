"""The three setups proposed on 3 November 2026 (docs/decisions/PROPOSAL_2026-11-03_new-setups.md): a failed
opening-range break traded the other way, the range break on a later window, and buying a pullback in the morning's
trend. Their numbers are blank in agent/rule.yaml; the numbers here are for the tests only."""
import copy
from pathlib import Path

import pytest
import yaml

from core.config import ConfigError
from core.decision import rule
from test_rule import RANGE_BARS, snap

ROOT = Path(__file__).resolve().parent.parent
FADE = {"range_start": "09:30", "range_end": "10:00", "fade_until": "12:00", "structure": "debit_spread",
        "stop_fraction": 0.5, "target_multiple": 2, "time_exit": "15:00"}
MIDDAY = {"range_start": "11:30", "range_end": "13:30", "structure": "debit_spread", "stop_fraction": 0.5,
          "target_multiple": 2, "time_exit": "15:30"}
PULLBACK = {"measure_start": "09:30", "measure_end": "10:00", "min_move_fraction": 0.001, "pullback_fraction": 0.5,
            "entry_until": "14:00", "structure": "debit_spread", "stop_fraction": 0.5, "target_multiple": 2,
            "time_exit": "15:30"}
BLOCKS = {"range_fade": FADE, "midday_range": MIDDAY, "trend_pullback": PULLBACK}


def build(name, **changes):
    return rule.from_data({"name": name, name: {**BLOCKS[name], **changes}}, "test")


def write(tmp_path, data):
    path = tmp_path / "rule.yaml"
    path.write_text(yaml.safe_dump(data))
    return path


# --- loading: every value the owner's, nothing defaulted ---

def test_the_committed_blocks_hold_the_owners_approved_numbers():
    """Approved 3 November 2026 ("approved"): the proposal's numbers, as the tests here use them."""
    data = yaml.safe_load((ROOT / "agent" / "rule.yaml").read_text())
    approved = {"range_fade": FADE, "midday_range": MIDDAY,
                "trend_pullback": {**PULLBACK, "measure_end": "10:30", "min_move_fraction": 0.003,
                                   "entry_until": "13:00"}}
    for name, block in approved.items():
        assert data[name] == block
        assert rule.from_data({**data, "name": name}, "agent/rule.yaml").name == name
    assert rule.load_menu(ROOT / "agent" / "rule.yaml").ids == (
        "intraday_momentum", "range_fade", "trend_pullback")
    assert isinstance(rule.load(ROOT / "agent" / "rule.yaml"), rule.StandAside)  # the release still never trades


@pytest.mark.parametrize(("name", "key", "value", "problem"), [
    ("range_fade", "fade_until", "09:45", "range_start < range_end < fade_until < time_exit"),
    ("range_fade", "stop_fraction", 1.2, "above 0 and below 1"),
    ("midday_range", "range_end", "11:00", "midday_range: times must run range_start < range_end < time_exit"),
    ("trend_pullback", "pullback_fraction", 1, "above 0 and below 1"),
    ("trend_pullback", "entry_until", "09:50", "measure_start < measure_end < entry_until < time_exit"),
])
def test_each_setups_values_are_checked(name, key, value, problem):
    with pytest.raises(ConfigError, match=problem):
        build(name, **{key: value})


def test_filled_setups_can_go_on_the_menu(tmp_path):
    data = {"name": "stand_aside", "menu": {"setups": list(BLOCKS)}, **copy.deepcopy(BLOCKS)}
    assert rule.load_menu(write(tmp_path, data)).ids == ("range_fade", "midday_range", "trend_pullback")
    every = rule.from_data({**data, "name": "menu"}, "test")
    assert every.name == "menu"


# --- range_fade ---

UP_AND_BACK = RANGE_BARS + [["10:05:00", 585.3, 585.8, 585.2, 585.6, 30]]  # broke above 585.4, the range high


def test_a_failed_break_up_buys_puts_with_the_breaks_high_as_invalidation():
    r = build("range_fade")
    assert r.decide(snap("09:45:00", 585.1, RANGE_BARS[:1]), "SPY")["rationale"] == "Opening range still forming."
    assert "no break yet" in r.decide(snap("10:01:00", 585.0, RANGE_BARS), "SPY")["rationale"]
    held = r.decide(snap("10:06:00", 585.6, UP_AND_BACK), "SPY")
    assert held["action"] == "stand_aside" and "the break holds" in held["rationale"]
    answer = r.decide(snap("10:10:00", 585.1, UP_AND_BACK), "SPY")
    assert answer["action"] == "enter"
    e = answer["enter"]
    assert (e["direction"], e["structure"]) == ("short", "put_debit_spread")
    assert e["legs"] == [{"right": "P", "strike": 584, "side": "buy"}, {"right": "P", "strike": 583, "side": "sell"}]
    assert e["max_entry_price"] == pytest.approx(0.22)  # 584P ask 0.32 less 583P bid 0.10
    assert e["exit_plan"] == {"stop_premium": pytest.approx(0.11), "target_premium": pytest.approx(0.44),
                              "invalidation_price": 585.8, "time_exit": "15:00"}
    assert r.decide(snap("10:20:00", 585.0, UP_AND_BACK), "SPY")["rationale"] == "One attempt a night, already made."


def test_a_range_broken_both_ways_or_too_late_is_no_fade():
    both = RANGE_BARS + [["10:05:00", 585.3, 585.8, 585.2, 585.6, 30], ["10:20:00", 584.9, 585.0, 584.2, 584.8, 30]]
    r = build("range_fade")
    assert "broke both ways" in r.decide(snap("10:25:00", 585.0, both), "SPY")["rationale"]
    late = build("range_fade")
    assert late.decide(snap("12:00:00", 585.1, UP_AND_BACK), "SPY")["rationale"] == "No failed break before 12:00."


def test_a_failed_break_down_buys_calls():
    down = RANGE_BARS + [["10:05:00", 584.7, 584.8, 584.2, 584.4, 30]]  # below 584.6, the range low
    answer = build("range_fade").decide(snap("10:10:00", 585.0, down), "SPY")
    assert answer["enter"]["structure"] == "call_debit_spread"
    assert answer["enter"]["exit_plan"]["invalidation_price"] == 584.2


# --- midday_range ---

def test_the_midday_range_is_the_range_break_on_its_own_window():
    r = build("midday_range")
    assert r.name == "midday_range" and isinstance(r, rule.OpeningRange)
    bars = [["11:30:00", 585.0, 585.4, 584.9, 585.2, 50], ["13:29:00", 585.2, 585.3, 584.6, 585.0, 40]]
    assert r.decide(snap("12:00:00", 585.5, bars[:1]), "SPY")["action"] == "stand_aside"  # still forming
    answer = r.decide(snap("13:31:00", 585.5, bars), "SPY")
    assert answer["action"] == "enter" and answer["enter"]["exit_plan"]["time_exit"] == "15:30"


# --- trend_pullback ---

MORNING_UP = [["09:30:00", 585.0, 585.3, 584.9, 585.2, 50], ["09:59:00", 585.7, 586.1, 585.6, 586.0, 40]]  # +1.00


def test_it_waits_for_the_pullback_then_buys_with_the_trend():
    r = build("trend_pullback")
    assert r.decide(snap("09:45:00", 585.4, MORNING_UP[:1]), "SPY")["rationale"] == "Measuring the morning move."
    waiting = r.decide(snap("10:01:00", 585.8, MORNING_UP), "SPY")
    assert waiting["action"] == "stand_aside" and "waiting for a pullback to 585.50." in waiting["rationale"]
    answer = r.decide(snap("10:30:00", 585.4, MORNING_UP), "SPY")
    e = answer["enter"]
    assert answer["action"] == "enter" and (e["direction"], e["structure"]) == ("long", "call_debit_spread")
    assert e["legs"][0] == {"right": "C", "strike": 586, "side": "buy"}
    assert e["exit_plan"]["invalidation_price"] == 585.0 and e["exit_plan"]["time_exit"] == "15:30"


@pytest.mark.parametrize(("now", "mid", "changes", "why"), [
    ("10:30:00", 584.9, {}, "has erased the morning move"),
    ("10:30:00", 585.4, {"min_move_fraction": 0.01}, "no trend"),
    ("14:00:00", 585.4, {}, "No pullback before 14:00."),
])
def test_no_pullback_trade_when_the_move_is_gone_small_or_late(now, mid, changes, why):
    answer = build("trend_pullback", **changes).decide(snap(now, mid, MORNING_UP), "SPY")
    assert answer["action"] == "stand_aside" and why in answer["rationale"]


def test_a_falling_morning_buys_puts_on_the_bounce():
    down = [["09:30:00", 586.0, 586.1, 585.7, 585.8, 50], ["09:59:00", 585.3, 585.4, 584.9, 585.0, 40]]  # -1.00
    answer = build("trend_pullback").decide(snap("10:30:00", 585.6, down), "SPY")
    assert answer["enter"]["structure"] == "put_debit_spread"
    assert answer["enter"]["exit_plan"]["invalidation_price"] == 586.0
