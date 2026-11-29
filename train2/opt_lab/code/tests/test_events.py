from datetime import date, datetime, time
from pathlib import Path

import pytest

from conftest import values
from core import events
from core.decision import bundle
from core.clock import ET
from core.config import ConfigError, EventRule

ROOT = Path(__file__).resolve().parent.parent
RULES = {"cpi": EventRule("window", 15, 30), "fomc": EventRule("all_day", None, None),
         "election": EventRule("flag_only", None, None)}


def write(tmp_path, text):
    path = tmp_path / "cal.yaml"
    path.write_text(text)
    return path


CAL = """complete_through: 2026-11-30
events:
  - {date: 2026-11-10, time: '08:30', type: cpi, note: October CPI}
  - {date: 2026-11-03, time: null, type: election, note: midterms}
"""


def test_a_calendar_loads_sorted_with_its_hash(tmp_path):
    cal = events.load(write(tmp_path, CAL))
    assert [e.type for e in cal.events] == ["election", "cpi"] and cal.complete_through == date(2026, 11, 30)
    assert cal.on(date(2026, 11, 10)) == (events.MarketEvent(date(2026, 11, 10), time(8, 30), "cpi", "October CPI"),)
    assert len(cal.sha256) == 64


@pytest.mark.parametrize("text, problem", [
    ("complete_through: 2026-11-30\nevents:\n  - {date: 2026-11-10, time: 8:30, type: cpi, note: x}\n",
     "time: must be a quoted"),
    ("complete_through: 2026-11-30\nevents:\n  - {date: 2026-11-10, type: cpi, note: x}\n", "exactly date, time"),
    ("complete_through: soon\nevents: []\n", "complete_through: must be a date"),
    ("events: []\nsource: x\n", "nothing else"),
])
def test_a_bad_calendar_is_refused(tmp_path, text, problem):
    with pytest.raises(ConfigError, match=problem):
        events.load(write(tmp_path, text))


def test_the_calendar_must_cover_the_night_and_every_type_needs_a_rule(tmp_path):
    cal = events.load(write(tmp_path, CAL))
    assert events.problems(cal, RULES, date(2026, 11, 30)) == []
    assert "complete through 2026-11-30, not through 2026-12-01" in events.problems(cal, RULES, date(2026, 12, 1))[0]
    assert events.problems(cal, {"cpi": RULES["cpi"]}, date(2026, 11, 2)) == [
        "no rule in the config's events.rules for: election"]


def test_the_committed_calendar_is_complete_through_2026():
    cal = events.load(ROOT / "data" / "events.yaml")
    assert cal.complete_through == date(2026, 12, 31)  # the owner checked 2026; FOMC 2027 is not in yet
    in_2026 = [(e.day, e.at, e.type) for e in cal.events if e.day.year == 2026]
    assert in_2026 == [(date(2026, 11, 3), None, "election"), (date(2026, 11, 6), time(8, 30), "jobs"),
                       (date(2026, 11, 10), time(8, 30), "cpi"), (date(2026, 12, 4), time(8, 30), "jobs"),
                       (date(2026, 12, 9), time(14, 0), "fomc"), (date(2026, 12, 10), time(8, 30), "cpi")]
    assert [e.day.month for e in cal.events if e.day.year == 2027 and e.type == "cpi"] == list(range(1, 13))


def at(h, m):
    return datetime(2026, 11, 10, h, m, tzinfo=ET)


def test_a_window_blocks_new_entries_around_the_event_only():
    cpi = events.MarketEvent(date(2026, 11, 10), time(8, 30), "cpi", "October CPI")
    assert events.blocks([cpi], RULES, at(8, 14)) == []
    assert events.blocks([cpi], RULES, at(8, 15)) == ["cpi at 08:30 ET: no new entries 08:15–09:00 ET"]
    assert events.blocks([cpi], RULES, at(9, 0)) != [] and events.blocks([cpi], RULES, at(9, 1)) == []


def test_all_day_flag_only_and_untimed_windows():
    fomc = events.MarketEvent(date(2026, 11, 10), time(14, 0), "fomc", "statement")
    vote = events.MarketEvent(date(2026, 11, 10), None, "election", "midterms")
    untimed = events.MarketEvent(date(2026, 11, 10), None, "cpi", "time not set")
    assert events.blocks([fomc], RULES, at(9, 45)) == ["fomc today (statement): no new entries all day"]
    assert events.blocks([vote], RULES, at(9, 45)) == []
    assert "all day" in events.blocks([untimed], RULES, at(9, 45))[0]
    assert events.blocks([vote], {}, at(9, 45)) == ["election: no rule for this event type"]


def test_arming_refuses_a_calendar_that_does_not_cover_tonight(write_config, tmp_path):
    import arm
    from core.clock import ManualClock
    from core.market_hours import Xnys
    from core.release import Release
    data = values(tmp_path)
    (tmp_path / "events.yaml").write_text("complete_through: 2026-10-31\nevents: []\n")
    with pytest.raises(arm.NotArmed, match="complete through 2026-10-31, not through 2026-11-02"):
        arm.arm("preview", write_config(data), ManualClock(datetime(2026, 11, 2, 5, 0, tzinfo=ET)), Xnys(),
                lambda: Release("v-test", "c" * 40))


def test_an_event_window_stops_an_entry_and_the_agent_is_told(tmp_path, write_config):
    import json
    from test_engine import Harness, enter, start
    from core.engine import Night
    h = Harness(tmp_path, write_config, answers=[enter()])
    cpi = events.MarketEvent(date(2026, 11, 2), time(9, 45), "cpi", "test CPI")  # window 09:38–10:08 in conftest
    h.loop.night = Night("preview", h.loop.night.day, "SPY", h.loop.night.armed_sha256, h.loop.night.last_trade_time,
                         (cpi,))
    h.loop.system = (h.loop.system[0], bundle.box(h.cfg, "SPY", 100, h.loop.night.last_trade_time, (cpi,)))
    start(h)
    assert h.events("entry_rejected") == ["event_window: cpi at 09:45 ET: no new entries 09:38–10:08 ET"]
    box = json.loads(h.backend.requests[0][0][1].split("\n\n", 1)[1])
    assert box["market_events_tonight"] == [{"type": "cpi", "time_et": "09:45", "note": "test CPI",
                                             "effect": "no new entries 7 min before to 23 min after"}]
