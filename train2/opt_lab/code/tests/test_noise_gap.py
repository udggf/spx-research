"""The noise-area breakout (Zarattini, Aziz & Barbon 2024) and the opening gap (3 November 2026), on earlier
sessions carried in. The numbers here are for the tests only; the release's blocks in agent/rule.yaml are blank."""
from datetime import date, datetime
from decimal import Decimal as D
from pathlib import Path

import pytest
import yaml

from core.clock import ET
from core.config import ConfigError
from core.decision import rule
from core.eventlog import Bar
from test_rule import snap

ROOT = Path(__file__).resolve().parent.parent
NOISE = {"lookback_sessions": 2, "check_every_minutes": 30, "entry_from": "10:00", "entry_until": "15:00",
         "max_attempts": 2, "structure": "debit_spread", "stop_fraction": 0.5, "target_multiple": 2,
         "time_exit": "15:30"}
GAP = {"mode": "fade", "min_gap_fraction": 0.002, "max_gap_fraction": 0.01, "entry_at": "09:45",
       "structure": "debit_spread", "stop_fraction": 0.5, "target_multiple": 2, "time_exit": "15:00"}
D1, D2 = date(2026, 10, 29), date(2026, 10, 30)


def build(name, block, **changes):
    return rule.from_data({"name": name, name: {**block, **changes}}, "test")


def session(day, open_, per_minute, minutes=90):
    """1-minute bars from 09:30: the first opens at `open_`, each closes `per_minute` further on."""
    out, price = [], D(str(open_))
    for m in range(minutes):
        close = price + D(str(per_minute))
        start = datetime(day.year, day.month, day.day, 9 + (30 + m) // 60, (30 + m) % 60, tzinfo=ET)
        out.append(Bar(day, 1, start, price, max(price, close), min(price, close), close, 1, 1))
        price = close
    return out


def today(*closes, open_=585.0):
    out, price = [], open_
    for m, c in enumerate(closes):
        out.append([f"09:{30 + m:02d}:00", price, max(price, c), min(price, c), c, 10])
        price = c
    return out


def test_the_committed_blocks_are_blank():
    data = yaml.safe_load((ROOT / "agent" / "rule.yaml").read_text())
    for name, block in (("noise_breakout", NOISE), ("gap", GAP)):
        assert set(data[name]) == set(block) and all(v is None for v in data[name].values())


# --- noise_breakout ---

def warmed(**changes):
    r = build("noise_breakout", NOISE, **changes)
    r.warm(session(D1, 585.0, 0.02))  # up 0.60 by 10:00
    r.warm(session(D2, 585.0, -0.02))  # down 0.60 by 10:00; closes at 583.20 (the previous close)
    return r


def test_sigma_is_the_average_move_from_the_open_by_that_time():
    r = warmed()
    assert r.history_sessions == 2
    assert float(r.sigma([D1, D2], 30)) == pytest.approx(0.6 / 585)  # both moved 0.60 in 30 minutes
    assert float(r.sigma([D1, D2], 60)) == pytest.approx(1.2 / 585)


def test_a_break_above_the_noise_area_buys_calls_with_the_bound_as_invalidation():
    # 10:00: σ = 0.60/585; upper = max(open 585.0, previous close 583.2) × (1 + σ) = 585.60
    inside = warmed().decide(snap("10:00:10", 585.3, today(585.0)), "SPY")
    assert inside["action"] == "stand_aside" and inside["rationale"].startswith("Inside the noise area")
    r = warmed()
    answer = r.decide(snap("10:00:10", 585.8, today(585.0)), "SPY")
    assert answer["action"] == "enter", answer["rationale"]
    assert answer["enter"]["structure"] == "call_debit_spread"
    assert answer["enter"]["exit_plan"]["invalidation_price"] == pytest.approx(585.6)
    assert "30 min after the open" in answer["rationale"]
    assert r.decide(snap("10:10:00", 585.9, today(585.0)), "SPY")["rationale"] == "Waiting for the next check."


def test_a_break_below_buys_puts_and_too_few_sessions_stand_aside():
    # lower = min(open 585.0, previous close 583.2) × (1 − σ) = 582.60
    puts = [{"right": "P", "strike": 582.0, "bid": 0.30, "ask": 0.32},
            {"right": "P", "strike": 581.0, "bid": 0.10, "ask": 0.12}]
    answer = warmed().decide(snap("10:00:10", 582.5, today(585.0), options=puts), "SPY")
    assert answer["enter"]["structure"] == "put_debit_spread"
    assert answer["enter"]["exit_plan"]["invalidation_price"] == pytest.approx(583.2 * (1 - 0.6 / 585))
    short = build("noise_breakout", NOISE, lookback_sessions=3)
    short.warm(session(D2, 585.0, 0.01))
    assert short.decide(snap("10:00:10", 586.0, today(585.0)), "SPY")["rationale"] == (
        "Only 1 of 3 earlier sessions carried in: no noise area.")


# --- gap ---

def gapped(**changes):
    r = build("gap", GAP, **changes)
    r.warm(session(D2, 583.5, -0.005, 60))  # closes at 583.20
    return r


def test_fade_buys_against_an_unfilled_gap_with_the_days_high_as_invalidation():
    r = gapped()
    assert r.history_sessions == 1
    assert r.decide(snap("09:40:00", 585.0, today(585.1)), "SPY")["rationale"] == "Waiting for 09:45."
    answer = r.decide(snap("09:45:10", 584.6, today(585.2, 584.8, 584.6)), "SPY")  # gap +0.31%
    e = answer["enter"]
    assert answer["action"] == "enter" and e["structure"] == "put_debit_spread"
    assert e["exit_plan"]["invalidation_price"] == 585.2
    assert "gap +0.309%" in answer["rationale"]
    assert r.decide(snap("09:46:00", 584.5, today(585.2)), "SPY")["rationale"] == "One attempt a night, already made."


def test_follow_buys_with_the_gap_and_the_previous_close_as_invalidation():
    answer = gapped(mode="follow").decide(snap("09:45:10", 585.3, today(585.1, 585.3)), "SPY")
    assert answer["enter"]["structure"] == "call_debit_spread"
    assert answer["enter"]["exit_plan"]["invalidation_price"] == 583.2


@pytest.mark.parametrize(("changes", "mid", "why"), [
    ({"min_gap_fraction": 0.005}, 584.6, "Gap outside"),
    ({}, 583.1, "already filled"),
    ({"mode": "follow"}, 584.9, "not holding the gap"),
])
def test_no_gap_trade_when_the_gap_is_small_filled_or_not_holding(changes, mid, why):
    answer = gapped(**changes).decide(snap("09:45:10", mid, today(585.1)), "SPY")
    assert answer["action"] == "stand_aside" and why in answer["rationale"]


def test_without_the_previous_close_there_is_no_gap():
    answer = build("gap", GAP).decide(snap("09:45:10", 584.6, today(585.1)), "SPY")
    assert answer["rationale"].startswith("No previous close carried in")


@pytest.mark.parametrize(("name", "block", "key", "value", "problem"), [
    ("gap", GAP, "max_gap_fraction", 0.001, "min_gap_fraction must be under max_gap_fraction"),
    ("gap", GAP, "mode", "reverse", "must be one of"),
    ("noise_breakout", NOISE, "entry_until", "09:00", "entry_from < entry_until < time_exit"),
    ("noise_breakout", NOISE, "lookback_sessions", None, "missing; there is no default"),
])
def test_values_are_checked(name, block, key, value, problem):
    with pytest.raises(ConfigError, match=problem):
        build(name, block, **{key: value})


def test_both_go_on_the_menu_and_ask_for_their_sessions():
    data = {"name": "stand_aside", "menu": {"setups": ["noise_breakout", "gap"]}, "noise_breakout": NOISE,
            "gap": GAP}
    the_menu = rule.menu_from_data(data, "t")
    assert the_menu.ids == ("noise_breakout", "gap") and the_menu.history_sessions == 2
