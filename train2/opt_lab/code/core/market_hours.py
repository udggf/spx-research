"""Exchange hours in ET from exchange_calendars (XNYS): holidays and early closes come from here, never from code.

SPY and its options follow the NYSE holiday and early-close schedule. The options' own last trading time is read
from IBKR contract details in M4; until then the exchange close is the bound.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol

import exchange_calendars

from core.clock import ET


@dataclass(frozen=True)
class Hours:
    open: datetime
    close: datetime


class MarketHours(Protocol):
    def hours(self, day: date) -> Hours | None:
        """That day's open and close in ET, or None when the exchange is closed. Raises outside known dates."""
        ...


class Xnys:
    def __init__(self) -> None:
        self._calendar = exchange_calendars.get_calendar("XNYS")

    def hours(self, day: date) -> Hours | None:
        label = day.isoformat()
        if not self._calendar.is_session(label):  # raises for a date outside the calendar's range
            return None
        return Hours(
            open=self._calendar.session_open(label).tz_convert(ET).to_pydatetime(),
            close=self._calendar.session_close(label).tz_convert(ET).to_pydatetime(),
        )
