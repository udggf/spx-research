"""Earlier sessions carried into tonight (owner, 3 November 2026; core/history.py): read from the same data, only
sessions before tonight, only real-time quotes, built into bars as the engine builds them."""
from datetime import timedelta
from decimal import Decimal as D

from core import eventlog, history
from core.decision import rule
from test_bench import DAYS, ShortHours, record_nights
from test_reversal import BLOCK, bars
from test_rule import snap


def test_earlier_sessions_only_and_in_order(tmp_path, write_config):
    _, data = record_nights(tmp_path, write_config, DAYS[:3])
    conn = eventlog.open_log(data["eventlog"])
    h = history.earlier(conn, DAYS[2], "SPY", ShortHours(), 60, 2)
    assert h.sessions == (DAYS[0], DAYS[1]) and h.missing == () and h.absent == 0
    days = {b.start.date() for b in h.bars}
    assert days == {DAYS[0], DAYS[1]}  # never tonight's (DAYS[2]) or later
    assert [b.start for b in h.bars] == sorted(b.start for b in h.bars)
    first = [b for b in h.bars if b.start.date() == DAYS[0]]
    assert first[0].start.strftime("%H:%M") == "09:30" and len(first) == 20  # ShortHours: 09:30-09:50
    assert all(b.data_type == 1 and b.high >= b.low for b in h.bars)
    assert first[1].close > first[0].close  # SPY rises a cent a second in the feed
    assert history.earlier(conn, DAYS[0], "SPY", ShortHours(), 60, 2).sessions == ()  # nothing earlier recorded


def test_a_delayed_session_is_skipped_and_said_so(tmp_path, write_config):
    _, data = record_nights(tmp_path, write_config, DAYS[:3], delayed=(DAYS[1],))
    conn = eventlog.open_log(data["eventlog"])
    h = history.earlier(conn, DAYS[2], "SPY", ShortHours(), 60, 2)
    assert h.sessions == (DAYS[0],)
    assert h.missing == (f"{DAYS[1]}: no real-time SPY quotes in {DAYS[1]}'s regular hours",)
    assert h.absent > 0  # the test calendar opens every day; days before the recordings hold nothing
    assert h.note(2).startswith(f"1 of 2 earlier sessions carried in ({DAYS[0]}), 20 bars; skipped: ")
    assert h.note(2).endswith("earlier sessions not in the data")


def test_a_reversal_on_long_candles_starts_warmed_up(tmp_path, write_config):
    _, data = record_nights(tmp_path, write_config, DAYS[:3])
    conn = eventlog.open_log(data["eventlog"])
    settings = {**BLOCK, "bar_minutes": 5, "history_sessions": 2, "band_period": 6, "entry_from": "09:30"}
    cold = rule.from_data({"name": "band_reversal", "band_reversal": {**settings, "history_sessions": 0}}, "t")
    warm = rule.from_data({"name": "band_reversal", "band_reversal": settings}, "t")
    the_menu = rule.menu_from_data({"name": "stand_aside", "menu": {"setups": ["band_reversal"]},
                                    "band_reversal": settings}, "t")
    assert history.wanted(cold, None) == 0 and history.wanted(warm, the_menu) == 2
    note = history.warm(conn, DAYS[2], "SPY", ShortHours(), 60, warm, the_menu)
    assert note == f"2 of 2 earlier sessions carried in ({DAYS[0]}, {DAYS[1]}), 40 bars"
    tonight = bars([585.0, 585.1, 585.2, 585.3, 585.4, 585.5])  # 09:30-09:35: one 5-minute candle done
    at = snap("09:35:30", 585.5, tonight)
    at["now"] = f"{DAYS[2]}T09:35:30-05:00"
    assert cold.decide(at, "SPY")["rationale"] == "Warming up: 1 of 7 5-minute candles."
    answer = warm.decide(at, "SPY")  # 4 candles from each earlier session, and tonight's first
    assert "Warming up" not in answer["rationale"] and answer["rationale"].startswith(("No reversal signal",
                                                                                         "Above", "Below"))
    assert len(warm.candles(DAYS[2], 9 * 3600 + 35 * 60 + 30)) == 9
    assert history.warm(conn, DAYS[2], "SPY", ShortHours(), 60, cold) is None  # nobody asked: nothing read


def test_a_candle_never_spans_two_sessions():
    r = rule.from_data({"name": "band_reversal", "band_reversal": {**BLOCK, "bar_minutes": 15}}, "t")
    from datetime import date, datetime
    from core.clock import ET
    from core.eventlog import Bar
    day1, day2 = date(2026, 11, 2), date(2026, 11, 3)
    r.warm([Bar(day1, 1, datetime(2026, 11, 2, 15, 59, tzinfo=ET), D(1), D(2), D(0), D(1), 1, 1)])
    r._update([["09:30:00", 5, 6, 4, 5, 1]], day2)
    done = r.candles(day2, 9 * 3600 + 45 * 60)
    assert [c[0] for c in done] == [(day1, 15 * 3600 + 45 * 60), (day2, 9 * 3600 + 30 * 60)]
    assert done[0][3] == 1 and done[1][3] == 5


def test_a_replayed_night_carries_in_the_nights_before_it(tmp_path, write_config):
    import replay
    from core import config
    path, data = record_nights(tmp_path, write_config, DAYS[:3])
    cfg = config.load(path, "preview").config
    source = eventlog.open_log(data["eventlog"])
    out = eventlog.open_log(tmp_path / "out.db")
    the_rule = rule.from_data({"name": "band_reversal", "band_reversal": {**BLOCK, "history_sessions": 1}}, "t")
    replay.replay(cfg, "sha", DAYS[2], source, out, ShortHours(), 60, 20, the_rule=the_rule)
    notes = [d for _, k, d in eventlog.events_for(out, DAYS[2], "preview") if k == "history"]
    assert notes == [f"1 of 1 earlier session carried in ({DAYS[1]}), 20 bars"]
    assert {key[0] for key in the_rule.bars} == {DAYS[1], DAYS[2]}  # the night before, then tonight's own
