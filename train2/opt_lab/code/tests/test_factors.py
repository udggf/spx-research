"""The factor library and the factor lab (owner, 3 November 2026): yes/no statements about SPY's bars, worked out
causally bar by bar, the same code for the lab and the factor_combo setup."""
import copy
import sys
from datetime import date, datetime
from decimal import Decimal as D
from pathlib import Path

import pytest
import yaml

import bench as bench_cli
from core import factors
from core.clock import ET
from core.config import ConfigError
from core.decision import rule
from test_bench import DAYS, FLAT, ShortHours, record_nights, spec_file
from test_rule import snap

ROOT = Path(__file__).resolve().parent.parent
LIB = factors.load_library()
DAY1, DAY2, DAY3 = date(2026, 10, 28), date(2026, 10, 29), date(2026, 10, 30)


def feed(state, day, closes, start_minute=0, spread="0.02"):
    """1-minute bars from 09:30 + start_minute, each opening at the previous close."""
    prev = D(str(closes[0]))
    for k, c in enumerate(closes):
        c = D(str(c))
        at = 9 * 3600 + 30 * 60 + (start_minute + k) * 60
        state.add(day, at, prev, max(prev, c) + D(spread), min(prev, c) - D(spread), c)
        prev = c
    return state


def test_the_committed_library_loads_strictly(tmp_path):
    assert LIB["rsi"]["period"] == 6 and LIB["trend"]["charts"] == (15, 60)
    names = [n for n, _ in factors.factor_names(LIB)]
    assert len(names) == len(set(names)) == 39 and "trend_1h_up" in names and "hour_14" in names
    data = yaml.safe_load((ROOT / "agent" / "factors.yaml").read_text())
    broken = copy.deepcopy(data)
    broken["rsi"]["low"] = None
    path = tmp_path / "factors.yaml"
    path.write_text(yaml.safe_dump(broken))
    with pytest.raises(ConfigError, match="rsi.low: missing; there is no default"):
        factors.load_library(path)
    broken = copy.deepcopy(data)
    broken["rsi"]["low"] = 90
    path.write_text(yaml.safe_dump(broken))
    with pytest.raises(ConfigError, match="rsi: low must be under high"):
        factors.load_library(path)


def test_the_rsi_and_the_bands_match_the_setups_own():
    closes = [585 + (k % 7) * 0.1 - (k % 3) * 0.15 for k in range(40)]
    s = feed(factors.FactorState(LIB), DAY1, closes)
    assert s.rsi_values[-1] == rule.rsi([D(str(c)) for c in closes], 6)
    lower, _mid, upper = rule.bollinger([D(str(c)) for c in closes], 20, D(2))
    c = D(str(closes[-1]))
    assert s.current["bb_above_upper"] == (c > upper) and s.current["bb_below_lower"] == (c < lower)


def test_factors_wait_for_their_indicators_then_read_the_latest_bar():
    s = factors.FactorState(LIB)
    feed(s, DAY1, [585.0] * 5)
    assert s.current["bb_above_upper"] is None and s.current["ma_fast_above_slow"] is None  # warming up
    feed(s, DAY1, [585.0 + 0.01 * k for k in range(60)], start_minute=5)  # a steady rise
    v = s.current
    assert v["ma_fast_above_slow"] is True and v["macd_above_signal"] is True and v["rsi_high"] is True
    assert v["above_open"] is True and v["prev_day_up"] is None  # no earlier day yet
    assert v["hour_10"] is True and v["hour_11"] is False  # the last bar ends at 10:35


def test_bars_before_the_open_or_seen_twice_are_ignored():
    s = factors.FactorState(LIB)
    assert s.add(DAY1, 9 * 3600, D(1), D(1), D(1), D(1)) is False  # 09:00, before the open
    assert s.add(DAY1, 34200, D(585), D(586), D(584), D(585)) is True
    assert s.add(DAY1, 34200, D(585), D(586), D(584), D(590)) is False  # the snapshot sends it again
    assert s.closes[-1] == D(585)


def test_the_days_before_today_feed_the_daily_factors():
    s = factors.FactorState(LIB)
    feed(s, DAY1, [580.0] * 10)
    feed(s, DAY2, [582.0] * 10)  # closes above the day before
    feed(s, DAY3, [581.0] * 3)
    v = s.current
    assert s.daily_closes == [D("580.0"), D("582.0")]
    assert v["prev_day_up"] is True and v["below_prev_close"] is True and v["above_prev_close"] is False
    assert v["daily_rsi_low"] is None  # 6 daily changes needed


def test_the_longer_charts_read_support_and_resistance():
    s = factors.FactorState(LIB)
    up = [582.0, 583.0, 584.0, 583.0, 582.5, 583.5, 584.5, 585.5]  # a swing high at 584, then a close above it
    closes, prev = [], up[0]
    for target in up:
        closes += [prev + (target - prev) * (m + 1) / 15 for m in range(15)]
        prev = target
    feed(s, DAY1, closes)
    assert s.trend[15] == "up" and s.current["trend_15m_up"] is True and s.current["trend_15m_down"] is False


def test_the_state_is_causal_and_repeatable():
    closes = [585 + ((k * 7) % 11) * 0.05 for k in range(120)]
    a = feed(factors.FactorState(LIB), DAY1, closes[:80])
    first = dict(a.current)
    b = feed(factors.FactorState(LIB), DAY1, closes)  # the same bars and then more
    c = feed(factors.FactorState(LIB), DAY1, closes[:80])
    assert c.current == first  # the same bars give the same reading
    assert b.last_key > c.last_key  # more bars were read into b; c, stopped at the same bar as a, reads the same


COMBO = {"factors": ["above_open", "ma_fast_above_slow"], "direction": "calls", "history_sessions": 0,
         "entry_from": "09:30", "entry_until": "15:00", "max_attempts": 2, "cooldown_minutes": 10,
         "structure": "debit_spread", "stop_fraction": 0.5, "target_multiple": 2, "time_exit": "15:30"}


def combo(**changes):
    return rule.from_data({"name": "factor_combo", "factor_combo": {**COMBO, **changes}}, "t")


def rising(n, start=585.0):
    out = []
    for k in range(n):
        c = round(start + 0.01 * k, 2)
        m = 30 + k
        out.append([f"{9 + m // 60:02d}:{m % 60:02d}:00", c, c + 0.02, c - 0.02, c, 10])
    return out


def test_a_combination_trades_when_every_factor_holds_then_cools_down():
    r = combo()
    early = r.decide(snap("09:41:00", 585.1, rising(11)), "SPY")
    assert early["action"] == "stand_aside" and "Not known yet: ma_fast_above_slow" in early["rationale"]
    bars = rising(11)
    for k in range(11, 60):  # feed minute by minute, as the engine does
        bars = rising(k + 1)
        answer = r.decide(snap(f"{9 + (31 + k) // 60:02d}:{(31 + k) % 60:02d}:00", bars[-1][4], bars[-30:]), "SPY")
        if answer["action"] == "enter":
            break
    assert answer["action"] == "enter" and answer["enter"]["structure"] == "call_debit_spread"
    assert answer["rationale"].startswith("All hold: above_open, ma_fast_above_slow")
    fired = 31 + k  # minutes after 09:00 of the entry
    bars = rising(k + 4)
    later = r.decide(snap(f"{9 + (fired + 3) // 60:02d}:{(fired + 3) % 60:02d}:00", bars[-1][4], bars[-30:]), "SPY")
    assert later["rationale"].startswith("Cooling down")  # 3 minutes later, inside the 10-minute cooldown


def test_a_combination_is_checked_against_the_library():
    with pytest.raises(ConfigError, match="factor names from agent/factors.yaml"):
        combo(factors=["volume_spike"])
    with pytest.raises(ConfigError, match="must be one of"):
        combo(direction="up")
    assert combo(direction="puts").s.direction == "puts" and combo().history_sessions == 0


def test_the_lab_finds_on_some_nights_and_checks_on_the_others(tmp_path, write_config, capsys):
    sys.path.insert(0, str(ROOT / "tools"))
    import factor_lab
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    spec = spec_file(tmp_path, cfg_path, data, [FLAT])
    bench_cli.main(["--spec", str(spec), "--split"], now=datetime(2026, 11, 10, tzinfo=ET), hours=ShortHours())
    capsys.readouterr()
    assert factor_lab.main(["--spec", str(spec), "--discovery", "2"], hours=ShortHours()) == 1
    assert "must leave some to check" in capsys.readouterr().err
    assert factor_lab.main(["--spec", str(spec), "--discovery", "1", "--min-nights", "1", "--top", "5"],
                           hours=ShortHours()) == 0
    out = capsys.readouterr().out
    assert "Discovery: the first 1 development nights (2026-11-02 to 2026-11-02); check: the other 1" in out
    assert "39 factors and" in out and "Each factor alone, discovery, 30 minutes" in out
    assert "checked on the other 1 nights" in out and "hold in the check" in out


def test_the_lab_exports_every_minute_for_an_analysis_elsewhere(tmp_path, write_config, capsys):
    import csv
    sys.path.insert(0, str(ROOT / "tools"))
    import factor_lab
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    spec = spec_file(tmp_path, cfg_path, data, [FLAT])
    bench_cli.main(["--spec", str(spec), "--split"], now=datetime(2026, 11, 10, tzinfo=ET), hours=ShortHours())
    out_file = tmp_path / "factors.csv"
    assert factor_lab.main(["--spec", str(spec), "--discovery", "1", "--min-nights", "1", "--export", str(out_file),
                            "--with-iv"], hours=ShortHours()) == 0
    assert "(the sealed nights are not in it)" in capsys.readouterr().out
    rows = list(csv.DictReader(out_file.open()))
    assert {r["night"] for r in rows} == {"2026-11-02", "2026-11-03"}  # development only: 2026-11-04 is sealed
    assert {r["set"] for r in rows} == {"discovery", "check"}
    first = rows[0]
    assert set(first) >= {"night", "time_et", "spy", "below_open", "rsi_low", "move_15m", "move_30m", "atm_iv",
                          "atm_iv_change_15m", "skew_2_strikes"}
    assert first["bb_above_upper"] in ("", "0", "1") and first["hour_10"] in ("0", "1")
    assert any(r["atm_iv"] for r in rows) and all(r["atm_iv"] == "" or 0 < float(r["atm_iv"]) < 10 for r in rows)
