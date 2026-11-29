"""One injected clock, in America/New_York, so live and replay read time the same way (CLAUDE.md).

Code asks a clock for the time; it never calls datetime.now() itself. Brisbane time is for reports and the
command line only.
"""
from __future__ import annotations

from datetime import date, datetime, time, timedelta
from typing import Protocol
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
BRISBANE = ZoneInfo("Australia/Brisbane")


class Clock(Protocol):
    def now(self) -> datetime:
        """The current time, timezone-aware, in ET."""
        ...


class SystemClock:
    """Live: the machine's clock, in ET."""

    def now(self) -> datetime:
        return datetime.now(ET)


class ManualClock:
    """Replay and tests: time moves only when told to, and never backwards."""

    def __init__(self, start: datetime):
        self._now = _aware(start).astimezone(ET)

    def now(self) -> datetime:
        return self._now

    def set(self, moment: datetime) -> None:
        moment = _aware(moment).astimezone(ET)
        if moment < self._now:
            raise ValueError(f"time cannot go backwards: {moment.isoformat()} is before {self._now.isoformat()}")
        self._now = moment

    def advance(self, delta: timedelta) -> None:
        if delta < timedelta(0):
            raise ValueError(f"time cannot go backwards: advance by {delta}")
        self._now += delta


def at_et(day: date, clock_time: time) -> datetime:
    """The ET moment of a wall-clock time on a given day, with that day's daylight-saving offset."""
    return datetime.combine(day, clock_time, tzinfo=ET)


def _aware(moment: datetime) -> datetime:
    if moment.tzinfo is None or moment.utcoffset() is None:
        raise ValueError(f"naive datetime {moment.isoformat()}: give a timezone")
    return moment
