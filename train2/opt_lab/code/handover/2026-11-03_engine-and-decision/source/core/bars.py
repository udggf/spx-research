"""SPY bars built by the engine from streamed quotes (SPEC §5), the same code live and in replay.

A bar covers `seconds` of ET clock time, aligned to midnight, and is built from the underlying's bid-ask midpoint
(every quote carries one; trades may be sparse or absent on delayed data). A bar is complete once a quote arrives
in a later bar or the clock passes its end; only complete bars reach the agent, so nothing it sees is still
changing. A stretch with no quotes has no bar. A bar's data type is the worst it saw (any non-real-time quote
marks it).
"""
from __future__ import annotations

from datetime import datetime, timedelta
from decimal import Decimal

from core.eventlog import Bar


class BarBuilder:
    def __init__(self, con_id: int, seconds: int):
        if not isinstance(seconds, int) or seconds < 1:
            raise ValueError("bar seconds must be a whole number of at least 1")
        self.con_id = con_id
        self.seconds = seconds
        self._open: Bar | None = None

    def _start(self, at: datetime) -> datetime:
        midnight = at.replace(hour=0, minute=0, second=0, microsecond=0)
        elapsed = int((at - midnight).total_seconds())
        return midnight + timedelta(seconds=elapsed - elapsed % self.seconds)

    def add(self, at: datetime, price: Decimal, data_type: int) -> list[Bar]:
        """Add one midpoint; returns the bar this quote completed, if any."""
        done = self.close_through(at)
        start = self._start(at)
        bar = self._open
        if bar is None:
            self._open = Bar(at.date(), self.con_id, start, price, price, price, price, 1, data_type)
        else:
            self._open = Bar(bar.session_date, self.con_id, bar.start, bar.open, max(bar.high, price),
                             min(bar.low, price), price, bar.quotes + 1, max(bar.data_type, data_type))
        return done

    def close_through(self, now: datetime) -> list[Bar]:
        """Complete the open bar if `now` is at or past its end."""
        bar = self._open
        if bar is not None and now >= bar.start + timedelta(seconds=self.seconds):
            self._open = None
            return [bar]
        return []
