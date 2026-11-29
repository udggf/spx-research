from datetime import date, datetime, time, timedelta, timezone

import pytest

from core.clock import BRISBANE, ET, ManualClock, SystemClock, at_et


def test_system_clock_is_aware_and_in_et():
    now = SystemClock().now()
    assert now.tzinfo is ET


def test_manual_clock_moves_only_forward():
    clock = ManualClock(datetime(2026, 11, 2, 5, 0, tzinfo=ET))
    clock.advance(timedelta(minutes=30))
    assert clock.now() == datetime(2026, 11, 2, 5, 30, tzinfo=ET)
    with pytest.raises(ValueError, match="backwards"):
        clock.advance(timedelta(seconds=-1))
    with pytest.raises(ValueError, match="backwards"):
        clock.set(datetime(2026, 11, 2, 5, 29, tzinfo=ET))


def test_manual_clock_converts_to_et():
    clock = ManualClock(datetime(2026, 11, 2, 15, 0, tzinfo=timezone.utc))
    assert clock.now().tzinfo is ET
    assert clock.now().hour == 10  # EST, UTC-5


def test_naive_time_is_refused():
    with pytest.raises(ValueError, match="naive"):
        ManualClock(datetime(2026, 11, 2, 5, 0))


def test_at_et_follows_daylight_saving():
    # US daylight saving ends 1 Nov 2026: the open moves from 13:30 to 14:30 UTC.
    assert at_et(date(2026, 10, 30), time(9, 30)).astimezone(timezone.utc).hour == 13
    assert at_et(date(2026, 11, 2), time(9, 30)).astimezone(timezone.utc).hour == 14


def test_brisbane_view_of_the_open():
    # SPEC §1: 11:30 pm Brisbane during US daylight saving, 12:30 am after it ends.
    assert at_et(date(2026, 10, 30), time(9, 30)).astimezone(BRISBANE).strftime("%d %H:%M") == "30 23:30"
    assert at_et(date(2026, 11, 2), time(9, 30)).astimezone(BRISBANE).strftime("%d %H:%M") == "03 00:30"
