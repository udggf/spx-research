"""How late a night's delayed quotes arrived, measured from the night's own data (bridge 3, `docs/DATA_BRIDGE.html`).

IBKR's delayed feed holds prices back about 15 minutes. Each quote carries the exchange's time of the last trade
(`trade_us`, to the second), so arrival time minus trade time is at least the delay: more when the contract has not
traded since, never less. For each minute of arrivals the smallest gap is close to the delay itself, and the night's
delay is the median of those minima. With fewer than MIN_MINUTES minutes that hold a delayed quote with a trade time
(a night recorded before 30 October's update has none), the delay is not measured, and nothing is shifted by a guess.
"""
from __future__ import annotations

from datetime import timedelta
from statistics import median
from typing import Iterable

MIN_MINUTES = 30  # minutes of delayed quotes with trade times needed to measure the delay
_MINUTE_US = 60_000_000


def measure(pairs: Iterable[tuple[int, int | None]]) -> timedelta | None:
    """The delay from (arrival, exchange trade time) pairs of delayed quotes, in microseconds since the epoch; None
    when there are too few to tell."""
    minima: dict[int, int] = {}
    for received, trade in pairs:
        if trade is None or trade > received:
            continue
        minute = received // _MINUTE_US
        gap = received - trade
        if gap < minima.get(minute, gap + 1):
            minima[minute] = gap
    if len(minima) < MIN_MINUTES:
        return None
    return timedelta(microseconds=int(median(minima.values())))


def label(delay: timedelta) -> str:
    seconds = round(delay.total_seconds())
    return f"{seconds // 60} min {seconds % 60:02d} s"
