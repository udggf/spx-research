"""The Bollinger-band and RSI reversal setup (3 November 2026). The numbers here are for the tests only; the
release's block in agent/rule.yaml is blank."""
import math
from decimal import Decimal as D
from pathlib import Path

import pytest
import yaml

from core.config import ConfigError
from core.decision import rule
from test_rule import snap

ROOT = Path(__file__).resolve().parent.parent
BLOCK = {"bar_minutes": 1, "history_sessions": 0, "band_period": 20, "band_width": 2, "rsi_period": 6, "rsi_above": 70, "rsi_below": 30,
         "entry_from": "09:45", "entry_until": "14:00", "max_attempts": 2, "new0_for_puts": "ignore",
         "new0_for_calls": "ignore", "trend_minutes": [], "trend_swing_bars": 2, "trend_rule": "with",
         "structure": "debit_spread",
         "stop_fraction": 0.5, "target_multiple": 2, "time_exit": "15:30"}


def build(**changes):
    return rule.from_data({"name": "band_reversal", "band_reversal": {**BLOCK, **changes}}, "test")


def bars(closes, start_minute=30):
    """One-minute bars from 09:<start_minute>, one per close."""
    out = []
    for n, c in enumerate(closes):
        minute = start_minute + n
        out.append([f"{9 + minute // 60:02d}:{minute % 60:02d}:00", c, c + 0.02, c - 0.02, c, 10])
    return out


QUIET = [585 + 0.05 * math.sin(n) for n in range(25)]  # 09:30-09:54, inside narrow bands


# --- the formulas, as moomoo computes them ---

def test_bollinger_uses_the_population_standard_deviation():
    lower, middle, upper = rule.bollinger([D(1), D(2), D(3)], 3, D(2))
    assert middle == 2 and float(upper) == pytest.approx(2 + 2 * math.sqrt(2 / 3))
    assert float(lower) == pytest.approx(2 - 2 * math.sqrt(2 / 3))
    assert rule.bollinger([D(9), D(1), D(2), D(3)], 3, D(2))[1] == 2  # only the last `period` closes


def test_rsi_is_the_running_average_of_gains_over_moves():
    # changes +1, +1, -1 with N=2: gains 1, 1, 0.5; moves 1, 1, 1 -> 50
    assert rule.rsi([D(1), D(2), D(3), D(2)], 2) == 50
    assert rule.rsi([D(1), D(1), D(1)], 6) == 50  # nothing moved: 50, as the dashboard's analyzer
    assert rule.rsi([D(1)], 6) is None  # no change yet
    assert rule.rsi([D(1), D(2), D(3)], 6) == 100


# --- loading ---

def test_the_committed_block_is_blank_and_off_the_menu():
    data = yaml.safe_load((ROOT / "agent" / "rule.yaml").read_text())
    assert set(data["band_reversal"]) == set(BLOCK) and all(v is None for v in data["band_reversal"].values())
    assert "band_reversal" not in data["menu"]["setups"]


@pytest.mark.parametrize(("key", "value", "problem"), [
    ("rsi_above", 100, "above 0 and below 100"),
    ("rsi_below", 75, "rsi_below must be under rsi_above"),
    ("band_period", 1, "must be"),
    ("entry_until", "16:00", "entry_from < entry_until < time_exit"),
    ("max_attempts", 0, "must be"),
    ("bar_minutes", None, "missing; there is no default"),
])
def test_its_values_are_checked(key, value, problem):
    with pytest.raises(ConfigError, match=problem):
        build(**{key: value})


# --- trading ---

def test_it_waits_for_enough_candles_then_buys_puts_on_a_close_above_the_band():
    r = build()
    assert r.decide(snap("09:44:00", 585.0, bars(QUIET[:14])), "SPY")["rationale"] == "Outside 09:45–14:00."
    early = r.decide(snap("09:46:00", 585.0, bars(QUIET[:16])), "SPY")
    assert early["rationale"] == "Warming up: 16 of 20 1-minute candles."
    quiet = r.decide(snap("09:55:00", 585.0, bars(QUIET)), "SPY")
    assert quiet["action"] == "stand_aside" and quiet["rationale"].startswith("No reversal signal: 1-minute close")
    assert r.decide(snap("09:55:30", 585.0, bars(QUIET)), "SPY")["rationale"] == (
        "No new candle since the last one judged.")
    spike = QUIET + [585.5, 585.9]  # two sharp rises: the 09:56 candle closes far above the band, RSI near 100
    answer = r.decide(snap("09:57:00", 585.9, bars(spike)), "SPY")
    assert answer["action"] == "enter" and answer["rationale"].startswith("Above the upper band")
    e = answer["enter"]
    assert (e["direction"], e["structure"]) == ("short", "put_debit_spread")
    assert e["exit_plan"]["invalidation_price"] is None and e["exit_plan"]["time_exit"] == "15:30"


def test_a_close_below_the_band_buys_calls_and_the_attempts_are_capped():
    r = build(max_attempts=1)
    drop = QUIET + [584.5, 584.1]
    answer = r.decide(snap("09:57:00", 584.1, bars(drop)), "SPY")
    assert answer["action"] == "enter" and answer["enter"]["structure"] == "call_debit_spread"
    later = r.decide(snap("09:58:00", 583.7, bars(drop + [583.7])), "SPY")
    assert later["rationale"] == "Tonight's 1 attempts are used."


def test_candles_longer_than_a_bar_take_their_bars_high_low_and_last_close():
    from datetime import date
    day = date(2026, 11, 2)
    r = build(bar_minutes=5, band_period=3, rsi_period=2)
    closes = [585.0] * 5 + [585.1] * 5 + [585.0] * 5 + [585.05] * 4  # 09:30-09:48
    r._update(bars(closes), day)
    done = r.candles(day, 9 * 3600 + 49 * 60)  # 09:49: the 09:45 candle is still forming
    assert [c[0][1] for c in done] == [34200, 34500, 34800]
    assert done[1] == ((day, 34500), D("585.12"), D("585.08"), D("585.1"), D("585.1"))  # high, low, close, open
    assert len(r.candles(day, 9 * 3600 + 50 * 60)) == 4
    answer = r.decide(snap("09:49:00", 585.0, bars(closes)), "SPY")
    assert answer["rationale"].startswith("No reversal signal: 5-minute close 585.0, bands")


def test_new0_follows_the_owners_formula():
    highs = [D(10 + i) for i in range(25)]
    lows = [D(i) for i in range(25)]
    closes = [D(10 + i) for i in range(25)]  # every close at its window's high
    mid = rule.new0_mid(highs, lows, closes)
    assert mid[19] is None and mid[20] is not None
    rsv = D(100) * (closes[20] - min(lows[:21])) / (max(highs[:21]) - min(lows[:21]))
    assert mid[20] == (rsv + 4 * 50) / 5  # seeded at 50 on the first full window
    assert mid[21] == (D(100) * (closes[21] - lows[1]) / (highs[21] - lows[1]) + 4 * mid[20]) / 5


def test_new0_required_for_puts_needs_its_see_top():
    rise = QUIET + [585.0 + 0.12 * (n + 1) for n in range(6)]  # six steady rises lift the mid line past 80
    sustained = build(new0_for_puts="required").decide(snap("10:01:00", 585.72, bars(rise)), "SPY")
    assert sustained["action"] == "enter" and "NEW0 mid 82.5" in sustained["rationale"]
    short = build(new0_for_puts="required").decide(snap("10:00:00", 585.6, bars(rise[:-1])), "SPY")
    assert short["action"] == "stand_aside" and "NEW0 mid 78.7" in short["rationale"]  # above the band, not 看顶
    flat_then_up = [585.0] * 22 + [584.0] * 3 + [585.5, 585.9]
    blocked = build(new0_for_puts="required").decide(snap("09:57:00", 585.9, bars(flat_then_up)), "SPY")
    taken = build().decide(snap("09:57:00", 585.9, bars(flat_then_up)), "SPY")
    assert taken["action"] == "enter" and blocked["action"] == "stand_aside"
    assert "No reversal signal" in blocked["rationale"]


def test_on_the_menu_it_is_offered_like_any_setup():
    data = {"name": "stand_aside", "menu": {"setups": ["band_reversal"]}, "band_reversal": BLOCK}
    the_menu = rule.menu_from_data(data, "test")
    offers, _ = the_menu.offer(snap("09:57:00", 585.9, bars(QUIET + [585.5, 585.9])), "SPY")
    assert [o.setup for o in offers] == ["band_reversal"]


# --- the trend filter: support and resistance on longer charts ---

def P(*xs):
    return [D(str(x)) for x in xs]


def test_the_trend_turns_on_a_close_beyond_the_last_swing():
    up = P(582.0, 583.0, 582.5, 584.0, 583.5, 585.0, 584.6, 585.2)  # higher highs and lows, flat candles
    assert rule.structure_trend(up, up, up, 1) == "up"  # 585.2 closes above the 585.0 swing high
    down = P(585.0, 584.0, 584.5, 583.0, 583.5, 582.0, 582.4, 581.8)
    assert rule.structure_trend(down, down, down, 1) == "down"
    assert rule.structure_trend(up[:3], up[:3], up[:3], 1) is None  # a swing, but no break yet
    turn = up + P(584.9, 584.5)  # closes below the last swing low (584.6): the trend turns down
    assert rule.structure_trend(turn, turn, turn, 1) == "down"
    # a swing high needs `swing` candles after it: with 2, the 585.0 high is not confirmed by one candle
    assert rule.structure_trend(P(584, 585, 584.9), P(584, 585, 584.9), P(584, 585, 584.9), 2) is None


def _session(day, closes15):
    """1-minute bars from 09:30, fifteen per 15-minute close, each candle walking from the last close to its own."""
    from datetime import datetime
    from core.clock import ET
    from core.eventlog import Bar
    out, last = [], closes15[0]
    for k, target in enumerate(closes15):
        for m in range(15):
            price = D(str(round(last + (target - last) * (m + 1) / 15, 4)))
            minute = 30 + k * 15 + m
            start = datetime(day.year, day.month, day.day, 9 + minute // 60, minute % 60, tzinfo=ET)
            out.append(Bar(day, 1, start, price, price, price, price, 1, 1))
        last = target
    return out


UPTREND = [582.0, 583.0, 582.5, 584.0, 583.5, 585.0, 584.6, 585.2]


@pytest.mark.parametrize(("rule_name", "data", "action"), [
    ("with", QUIET + [584.5, 584.1], "enter"),  # calls with the 15-minute uptrend
    ("with", QUIET + [585.5, 585.9], "stand_aside"),  # puts against it
    ("not_against", QUIET + [585.5, 585.9], "stand_aside"),  # an uptrend is against puts
    ("not_against", QUIET + [584.5, 584.1], "enter"),
])
def test_the_trend_filter_takes_signals_with_the_longer_chart(rule_name, data, action):
    from datetime import date
    r = build(trend_minutes=[15], trend_swing_bars=1, trend_rule=rule_name, history_sessions=1)
    r.warm(_session(date(2026, 10, 30), UPTREND))
    answer = r.decide(snap("09:57:00", data[-1], bars(data)), "SPY")
    assert answer["action"] == action, answer["rationale"]
    assert "trend 15m up" in answer["rationale"]
    if action == "stand_aside":
        assert "the trend filter blocks it (15m)" in answer["rationale"]


def test_an_unknown_trend_blocks_and_charts_are_named():
    r = build(trend_minutes=[15, 60, 240], trend_swing_bars=2)  # nothing carried in: no swings yet
    answer = r.decide(snap("09:57:00", 584.1, bars(QUIET + [584.5, 584.1])), "SPY")
    assert answer["action"] == "stand_aside"
    assert "trend 15m unknown, 1h unknown, 4h unknown" in answer["rationale"]
    assert answer["rationale"].endswith("the trend filter blocks it (15m, 1h, 4h).")


def test_longer_candles_start_at_the_open():
    from datetime import date
    r = build(trend_minutes=[60])
    day = date(2026, 10, 30)
    r.warm(_session(day, UPTREND))  # 09:30-11:29
    hours = r.candles(date(2026, 11, 2), 0, 60, from_open=True)
    assert [c[0][1] for c in hours] == [9 * 3600 + 1800, 10 * 3600 + 1800]  # 09:30 and 10:30, as on a chart
    assert r.candles(date(2026, 11, 2), 0, 240, from_open=True)[0][0][1] == 9 * 3600 + 1800


@pytest.mark.parametrize("value", [[15, 15], [0], "15", [15, 60, 240, 5, 30, 120]])
def test_the_charts_list_is_checked(value):
    with pytest.raises(ConfigError, match="trend_minutes: must be a list"):
        build(trend_minutes=value)


def test_a_hold_time_exits_that_long_after_entry_never_after_time_exit():
    held = build(hold_minutes=30)
    answer = held.decide(snap("09:57:20", 585.9, bars(QUIET + [585.5, 585.9])), "SPY")
    assert answer["enter"]["exit_plan"]["time_exit"] == "10:28"  # 09:57:20 + 30 min, up to the minute
    late = build(hold_minutes=30, entry_until="15:20", time_exit="15:30")
    afternoon = bars(QUIET + [585.5, 585.9], start_minute=30 + 5 * 60 + 15)  # 14:45 to 15:11
    capped = late.decide(snap("15:12:00", 585.9, afternoon), "SPY")
    assert capped["action"] == "enter" and capped["enter"]["exit_plan"]["time_exit"] == "15:30"  # never later
    assert build().s.hold_minutes is None and build(hold_minutes="none").s.hold_minutes is None  # left out: time_exit
    with pytest.raises(ConfigError, match="hold_minutes: must be a whole number of 1 or more, or none"):
        build(hold_minutes=0)



# --- the regime filters and candle patterns (owner, 3 November 2026) ---

def test_adx_follows_wilders_definition():
    rising = [D(100 + i) for i in range(30)]
    highs, lows = [x + 1 for x in rising], [x - 1 for x in rising]
    assert rule.adx(highs, lows, rising, 5) == 100  # only up-moves: +DI carries everything, DX 100 throughout
    assert rule.adx(highs[:10], lows[:10], rising[:10], 5) is None  # 2N candles needed
    flat = [D(100)] * 30
    assert rule.adx([x + 1 for x in flat], [x - 1 for x in flat], flat, 5) == 0  # no directional movement


def test_natr_is_wilders_atr_as_a_share_of_the_close():
    closes = [D(100)] * 6
    series = rule.natr([D(101)] * 6, [D(99)] * 6, closes, 3)
    assert series[0] == 2 and all(v == 2 for v in series)  # every true range 2 on a close of 100: 2%


def test_the_volatility_filter_lets_through_only_its_state():
    spike = QUIET + [585.5, 585.9]  # the last candles widen the ranges: volatility rising
    rising = build(natr_period=3, natr_lookback=5, natr_state="rising").decide(
        snap("09:57:00", 585.9, bars(spike)), "SPY")
    falling = build(natr_period=3, natr_lookback=5, natr_state="falling").decide(
        snap("09:57:00", 585.9, bars(spike)), "SPY")
    assert rising["action"] == "enter" and "volatility rising" in rising["rationale"]
    assert falling["action"] == "stand_aside" and "the volatility filter wants it falling" in falling["rationale"]


CHOP = [585.0, 586.0, 585.0, 586.0, 585.0, 586.0, 585.0, 586.0, 585.0, 586.5]  # swings, then a break up


def test_a_weak_adx_sets_the_trend_filter_aside():
    from datetime import date
    data = QUIET + [585.5, 585.9]  # puts, against the carried-in 15-minute uptrend

    def night(**adx):
        r = build(trend_minutes=[15], trend_swing_bars=1, history_sessions=1, **adx)
        r.warm(_session(date(2026, 10, 30), CHOP))
        return r.decide(snap("09:57:00", 585.9, bars(data)), "SPY")

    assert night()["action"] == "stand_aside"  # no ADX filter: the uptrend blocks puts
    weak = night(adx_minutes=15, adx_period=2, adx_level=60)  # the swings make a weak trend (ADX about 40)
    assert weak["action"] == "enter" and "15m ADX 40.1 (a weak trend: the trend filter is set aside)" in \
        weak["rationale"]
    assert night(adx_minutes=15, adx_period=2, adx_level=30)["action"] == "stand_aside"  # strong enough: it applies


def test_candle_patterns_follow_the_dashboard_geometry():
    S, T = D(2), D("0.1")
    assert rule.candle_patterns(None, (D(10), D("10.05"), D(8), D(10)), S, T) == {"hammer"}
    assert rule.candle_patterns(None, (D(10), D(12), D("9.95"), D(10)), S, T) == {"shooting_star"}
    assert rule.candle_patterns((D(10), D(10), D(9), D(9)), (D("8.9"), D("10.2"), D("8.8"), D("10.1")), S, T) == {
        "bullish_engulfing"}
    assert rule.candle_patterns((D(9), D(10), D(9), D(10)), (D("10.1"), D("10.2"), D("8.8"), D("8.9")), S, T) == {
        "bearish_engulfing"}
    assert rule.candle_patterns(None, (D(10), D(11), D(9), D("10.5")), S, T) == set()  # an ordinary candle


def test_the_candle_must_form_a_pattern_pointing_the_trades_way():
    spike = QUIET + [585.5, 585.9]  # the signal candle opens 585.5, closes 585.9: no bearish pattern
    answer = build(candle_patterns=["shooting_star", "bearish_engulfing"], shadow_to_body_min=2,
                   tiny_shadow_to_range_max=0.1).decide(snap("09:57:00", 585.9, bars(spike)), "SPY")
    assert answer["action"] == "stand_aside" and "the candle forms none of bearish_engulfing, shooting_star" in \
        answer["rationale"]
    star = bars(QUIET + [585.5]) + [["09:56:00", 585.5, 586.4, 585.48, 585.52, 10]]  # long upper shadow
    taken = build(candle_patterns=["shooting_star"], shadow_to_body_min=2, tiny_shadow_to_range_max=0.1).decide(
        snap("09:57:00", 585.52, star), "SPY")
    assert taken["action"] in ("enter", "stand_aside")
    assert "candle shooting_star" in taken["rationale"] or "No reversal signal" in taken["rationale"]


@pytest.mark.parametrize(("changes", "problem"), [
    ({"adx_minutes": 15}, "the ADX filter needs all of"),
    ({"natr_period": 14, "natr_lookback": 10}, "the volatility filter needs all of"),
    ({"adx_minutes": 15, "adx_period": 14, "adx_level": 20}, "give trend_minutes too"),
    ({"candle_patterns": ["hammer"]}, "hammer and shooting_star need"),
    ({"candle_patterns": ["doji"]}, "must be a list of different names"),
])
def test_the_filters_are_all_or_nothing(changes, problem):
    with pytest.raises(ConfigError, match=problem):
        build(**changes)
