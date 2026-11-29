import copy
from datetime import time
from decimal import Decimal as D
from pathlib import Path

import pytest
import yaml

from core.config import ConfigError
from core.decision import contract, rule, validate
from test_decision import CTX

ROOT = Path(__file__).resolve().parent.parent
SETTINGS = rule.RangeSettings(time(9, 30), time(10, 0), "debit_spread", D("0.5"), D("2"), time(15, 0))


def snap(now, mid, bars=(), options=None, positions=()):
    if options is None:
        options = [
            {"right": "C", "strike": 585.0, "bid": 0.55, "ask": 0.57},
            {"right": "C", "strike": 586.0, "bid": 0.21, "ask": 0.23},
            {"right": "C", "strike": 587.0, "bid": 0.07, "ask": 0.08},
            {"right": "P", "strike": 584.0, "bid": 0.30, "ask": 0.32},
            {"right": "P", "strike": 583.0, "bid": 0.10, "ask": 0.12},
        ]
    return {"now": f"2026-11-02T{now}-05:00", "underlying": {"mid": mid}, "bars": list(bars), "options": options,
            "positions": list(positions)}


RANGE_BARS = [["09:30:00", 585.0, 585.4, 584.9, 585.2, 50], ["09:59:00", 585.2, 585.3, 584.6, 585.0, 40]]


def test_the_committed_rule_is_stand_aside():
    assert isinstance(rule.load(ROOT / "agent" / "rule.yaml"), rule.StandAside)


def write(tmp_path, data):
    path = tmp_path / "rule.yaml"
    path.write_text(yaml.safe_dump(data))
    return path


FILLED = {"name": "opening_range", "opening_range": {"range_start": "09:30", "range_end": "10:00",
                                                     "structure": "debit_spread", "stop_fraction": 0.5,
                                                     "target_multiple": 2, "time_exit": "15:00"}}


def test_opening_range_needs_every_value(tmp_path):
    assert isinstance(rule.load(write(tmp_path, FILLED)), rule.OpeningRange)
    blank = {"name": "opening_range", "opening_range": {k: None for k in FILLED["opening_range"]}}
    with pytest.raises(ConfigError) as err:
        rule.load(write(tmp_path, blank))
    assert str(err.value).count("missing") == 6


@pytest.mark.parametrize("key, value, problem", [
    ("stop_fraction", 1.0, "above 0 and below 1"),
    ("target_multiple", 1, "above 1"),
    ("structure", "iron_condor", "must be one of"),
    ("range_end", "09:15", "range_start < range_end < time_exit"),
])
def test_opening_range_values_are_checked(tmp_path, key, value, problem):
    data = copy.deepcopy(FILLED)
    data["opening_range"][key] = value
    with pytest.raises(ConfigError, match=problem):
        rule.load(write(tmp_path, data))


def test_an_unknown_rule_or_key_is_refused(tmp_path):
    with pytest.raises(ConfigError, match="name: must be one of"):
        rule.load(write(tmp_path, {"name": "momentum"}))
    with pytest.raises(ConfigError, match="extra: unknown key"):
        rule.load(write(tmp_path, {"name": "stand_aside", "extra": 1}))


def test_it_stands_aside_while_the_range_forms_then_buys_the_upside_break():
    r = rule.OpeningRange(SETTINGS)
    assert r.decide(snap("09:45:00", 585.1, RANGE_BARS[:1]), "SPY")["action"] == "stand_aside"
    assert r.decide(snap("10:00:30", 585.2, RANGE_BARS), "SPY")["action"] == "stand_aside"  # inside 584.6–585.4
    answer = r.decide(snap("10:05:00", 585.5, RANGE_BARS), "SPY")
    assert answer["action"] == "enter"
    e = answer["enter"]
    assert e["structure"] == "call_debit_spread" and [l["strike"] for l in e["legs"]] == [586.0, 587.0]
    assert e["max_entry_price"] == pytest.approx(0.16)  # 0.23 − 0.07, the far side
    assert e["exit_plan"] == {"stop_premium": pytest.approx(0.08), "target_premium": pytest.approx(0.32),
                              "invalidation_price": 584.6, "time_exit": "15:00"}
    ctx = validate.Context(CTX.now.replace(hour=10, minute=5), "SPY", D("585.5"), frozenset(), time(14, 47),
                           time(15, 23))
    assert validate.consistency(contract.parse(answer), ctx) == []  # the validator accepts it
    assert r.decide(snap("10:06:00", 585.6, RANGE_BARS), "SPY")["action"] == "stand_aside"  # one attempt a night


def test_a_downside_break_buys_puts_and_a_target_is_capped_at_the_width():
    r = rule.OpeningRange(rule.RangeSettings(time(9, 30), time(10, 0), "debit_spread", D("0.5"), D("10"),
                                             time(15, 0)))
    e = r.decide(snap("10:05:00", 584.5, RANGE_BARS), "SPY")["enter"]
    assert e["structure"] == "put_debit_spread" and [l["strike"] for l in e["legs"]] == [584.0, 583.0]
    assert e["exit_plan"]["target_premium"] == 1.0 and e["exit_plan"]["invalidation_price"] == 585.4


def test_a_long_option_and_holding_an_open_position():
    r = rule.OpeningRange(rule.RangeSettings(time(9, 30), time(10, 0), "long_option", D("0.5"), D("2"),
                                             time(15, 0)))
    e = r.decide(snap("10:05:00", 585.5, RANGE_BARS), "SPY")["enter"]
    assert e["structure"] == "long_call" and e["max_entry_price"] == pytest.approx(0.23)
    assert rule.OpeningRange(SETTINGS).decide(snap("10:05:00", 585.5, RANGE_BARS, positions=[{"position_id": "p1"}]),
                                              "SPY")["action"] == "hold"


def test_no_quotes_past_the_mid_means_no_trade():
    r = rule.OpeningRange(SETTINGS)
    answer = r.decide(snap("10:05:00", 585.5, RANGE_BARS, options=[]), "SPY")
    assert answer["action"] == "stand_aside" and not r.attempted


def test_the_rule_trades_through_the_engine(tmp_path, write_config):
    from test_engine import BOOK, GOOD, Harness, et
    from core.engine import Mode
    h = Harness(tmp_path, write_config, rule_only=True,
                rule=rule.OpeningRange(rule.RangeSettings(time(9, 39), time(9, 41), "debit_spread", D("0.5"),
                                                          D("2"), time(15, 0))))
    h.loop.start(et(9, 35), GOOD)
    for minute, mid in ((39, 584.9), (40, 585.0), (41, 584.95)):
        h.clock.set(et(9, minute))
        h.quotes(mid, BOOK)
    h.at(et(9, 41))  # the range: 584.94–585.01 from the 09:39 and 09:40 bars
    assert h.loop.mode is Mode.RULE and not h.book.positions
    h.clock.set(et(9, 41, 30))
    h.quotes(585.12, {**BOOK, (587, "C"): (0.04, 0.05)})  # SPY above the range: buy the 586/587 call spread
    h.at(et(9, 41, 37))
    h.at(et(9, 41, 38))  # the legs' next quote fills the entry
    assert h.events("entry_filled")[0].startswith("p1: 15 × call_debit_spread buy 586C/sell 587C at 0.08")
    assert h.trades() == [] and h.book.positions["p1"].source == "rule"


# intraday_momentum: the morning's move, traded later in its direction

MOMENTUM = rule.MomentumSettings(time(9, 30), time(10, 0), time(14, 0), D("0.001"), "debit_spread", D("0.5"), D("2"),
                                 time(15, 0))
MORNING_UP = [["09:30:00", 584.0, 584.5, 583.9, 584.3, 30], ["09:59:00", 584.9, 585.2, 584.8, 585.1, 30]]


def test_momentum_measures_the_morning_then_buys_calls_after_a_rise():
    r = rule.IntradayMomentum(MOMENTUM)
    assert r.decide(snap("09:45:00", 584.4, MORNING_UP[:1]), "SPY")["rationale"] == "Measuring the morning move."
    waiting = r.decide(snap("10:00:30", 585.1, MORNING_UP), "SPY")
    assert waiting["action"] == "stand_aside" and "Morning move +1.1 from 584.0" in waiting["rationale"]
    answer = r.decide(snap("14:00:00", 585.5, [["13:59:00", 585.4, 585.6, 585.3, 585.5, 9]]), "SPY")
    assert answer["action"] == "enter"
    e = answer["enter"]
    assert e["structure"] == "call_debit_spread" and [l["strike"] for l in e["legs"]] == [586.0, 587.0]
    assert e["exit_plan"]["invalidation_price"] == 584.0  # where the morning's rise would be erased
    ctx = validate.Context(CTX.now.replace(hour=14, minute=0), "SPY", D("585.5"), frozenset(), time(14, 47),
                           time(15, 23))
    assert validate.consistency(contract.parse(answer), ctx) == []
    assert r.decide(snap("14:01:00", 585.6), "SPY")["action"] == "stand_aside"  # one attempt a night


def test_momentum_buys_puts_after_a_fall_and_skips_a_small_or_erased_move():
    down = [["09:30:00", 586.0, 586.1, 585.0, 585.2, 30], ["09:59:00", 585.2, 585.3, 584.8, 585.0, 30]]
    e = rule.IntradayMomentum(MOMENTUM).decide(snap("10:00:30", 585.0, down), "SPY")  # before entry_after
    assert e["action"] == "stand_aside"
    r = rule.IntradayMomentum(MOMENTUM)
    r.decide(snap("10:00:30", 585.0, down), "SPY")
    put = r.decide(snap("14:00:00", 584.5), "SPY")["enter"]
    assert put["structure"] == "put_debit_spread" and put["exit_plan"]["invalidation_price"] == 586.0
    flat = [["09:30:00", 585.0, 585.1, 584.9, 585.0, 30], ["09:59:00", 585.0, 585.2, 584.9, 585.3, 30]]
    small = rule.IntradayMomentum(MOMENTUM)
    small.decide(snap("10:00:30", 585.3, flat), "SPY")
    assert "below 0.001 of 585.0" in small.decide(snap("14:00:00", 585.3), "SPY")["rationale"]  # 0.3 < 0.585
    erased = rule.IntradayMomentum(MOMENTUM)
    erased.decide(snap("10:00:30", 585.1, MORNING_UP), "SPY")
    answer = erased.decide(snap("14:00:00", 583.9), "SPY")
    assert answer["action"] == "stand_aside" and "already erased" in answer["rationale"] and not erased.attempted


def test_momentum_needs_every_value_and_ordered_times(tmp_path):
    filled = {"name": "intraday_momentum", "intraday_momentum": {
        "measure_start": "09:30", "measure_end": "10:00", "entry_after": "14:00", "min_move_fraction": 0.001,
        "structure": "debit_spread", "stop_fraction": 0.5, "target_multiple": 2, "time_exit": "15:00"}}
    assert isinstance(rule.load(write(tmp_path, filled)), rule.IntradayMomentum)
    blank = {"name": "intraday_momentum", "intraday_momentum": {k: None for k in filled["intraday_momentum"]}}
    with pytest.raises(ConfigError) as err:
        rule.load(write(tmp_path, blank))
    assert str(err.value).count("missing") == 8
    early = copy.deepcopy(filled)
    early["intraday_momentum"]["entry_after"] = "09:45"
    with pytest.raises(ConfigError, match="measure_start < measure_end <= entry_after < time_exit"):
        rule.load(write(tmp_path, early))


def test_the_momentum_rule_trades_through_the_engine(tmp_path, write_config):
    from test_engine import BOOK, GOOD, Harness, et
    from core.engine import Mode
    h = Harness(tmp_path, write_config, rule_only=True,
                rule=rule.IntradayMomentum(rule.MomentumSettings(time(9, 41), time(9, 43), time(9, 45), D("0.0001"),
                                                                  "debit_spread", D("0.5"), D("2"), time(15, 0))))
    h.loop.start(et(9, 35), GOOD)
    for minute, mid in ((41, 584.9), (42, 585.0), (43, 585.05)):
        h.clock.set(et(9, minute))
        h.quotes(mid, BOOK)
    h.at(et(9, 43))  # the morning move: 584.90 → 585.00 over the 09:41 and 09:42 bars
    assert h.loop.mode is Mode.RULE and not h.book.positions
    h.clock.set(et(9, 45))
    h.quotes(585.12, {**BOOK, (587, "C"): (0.04, 0.05)})
    h.at(et(9, 45))  # the entry time: SPY rose, so the 586/587 call spread
    h.at(et(9, 45, 1))  # the legs' next quote fills it
    assert h.events("entry_filled")[0].startswith("p1: 15 × call_debit_spread buy 586C/sell 587C at 0.08")
    calls = [r[0] for r in h.conn.execute("SELECT response FROM agent_calls WHERE source = 'rule' ORDER BY id")]
    assert "Morning move +0.1" in calls[-1] and h.book.positions["p1"].source == "rule"
