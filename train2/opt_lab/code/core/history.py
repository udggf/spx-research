"""Earlier sessions' SPY bars, carried into tonight so a setup's indicators start warmed up (owner, 3 November 2026).

A setup on long candles (for example 15 minutes, with a 20-candle Bollinger band) would otherwise wait until the
afternoon for enough candles of tonight's own session. Charting platforms read the earlier days too; this does the
same from the data the bot already holds:

- on the bench and in replay, the earlier nights of the same source (the Databento import or the recordings);
- on a live or shadow night, the earlier nights in the event log, which the nightly recorder fills.

Only sessions strictly before tonight are read (causal), only their regular hours, and only real-time quotes (a
delayed quote's price belongs to an earlier moment). The bars are built exactly as the engine builds tonight's (the
same `BarBuilder` on the bid-ask midpoint). A session that is missing or holds no real-time SPY quote is skipped and
said so; nothing is made up. Read-only.
"""
from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone

from adapters.replay import ReplayError, load_night
from core import eventlog
from core.bars import BarBuilder
from core.clock import ET
from core.eventlog import Bar
from core.market import Latest, _dec, two_sided
from core.market_hours import MarketHours

REAL_TIME = 1
_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
LOOK_BACK_DAYS = 14  # calendar days searched per session wanted (weekends and holidays in between)


@dataclass(frozen=True)
class History:
    bars: tuple[Bar, ...]  # oldest first
    sessions: tuple[date, ...]  # the sessions read, oldest first
    missing: tuple[str, ...]  # sessions in the data but not usable, with why
    absent: int = 0  # sessions looked for that the data does not hold at all (not recorded, not imported)

    def note(self, wanted: int) -> str:
        found = ", ".join(d.isoformat() for d in self.sessions) or "none"
        text = f"{len(self.sessions)} of {wanted} earlier session{'s' if wanted != 1 else ''} carried in ({found}), " \
               f"{len(self.bars)} bars"
        if self.missing:
            text += f"; skipped: {'; '.join(self.missing)}"
        if self.absent and len(self.sessions) < wanted:
            text += f"; {self.absent} earlier session{'s' if self.absent != 1 else ''} not in the data"
        return text


def session_bars(conn: sqlite3.Connection, day: date, symbol: str, hours: MarketHours, bar_seconds: int) -> list[Bar]:
    """One session's SPY bars, from its real-time quotes within regular hours; raises ReplayError when it has none."""
    session = hours.hours(day)
    if session is None:
        raise ReplayError(f"{day} is not a trading session")
    night = load_night(conn, day, symbol)
    lo, hi = eventlog.micros(session.open), eventlog.micros(session.close)
    builder = BarBuilder(night.underlying_con_id, bar_seconds)
    bars: list[Bar] = []
    for received, bid, ask in conn.execute(
            "SELECT received_us, bid, ask FROM quotes WHERE con_id = ? AND data_type = ? AND received_us >= ?"
            " AND received_us < ? ORDER BY received_us, id", (night.underlying_con_id, REAL_TIME, lo, hi)):
        q = Latest(_dec(bid), _dec(ask), None, REAL_TIME, None)
        if two_sided(q):
            bars += builder.add((_EPOCH + timedelta(microseconds=received)).astimezone(ET), (q.bid + q.ask) / 2, REAL_TIME)
    bars += builder.close_through(session.close)
    if not bars:
        raise ReplayError(f"no real-time {symbol} quotes in {day}'s regular hours")
    return bars


def earlier(conn: sqlite3.Connection, day: date, symbol: str, hours: MarketHours, bar_seconds: int,
            sessions: int) -> History:
    """Up to `sessions` trading sessions before `day`, newest found first, returned oldest first."""
    found: list[tuple[date, list[Bar]]] = []
    missing: list[str] = []
    absent = 0
    d = day
    for _ in range(sessions * LOOK_BACK_DAYS):
        if len(found) >= sessions:
            break
        d -= timedelta(days=1)
        try:
            if hours.hours(d) is None:
                continue
        except Exception:  # before the calendar's range: nothing earlier to read
            break
        if not conn.execute("SELECT 1 FROM quotes WHERE received_us >= ? AND received_us < ? LIMIT 1",
                            _day_bounds(d)).fetchone():
            absent += 1  # not recorded or not imported: nothing to say about it one by one
            continue
        try:
            found.append((d, session_bars(conn, d, symbol, hours, bar_seconds)))
        except ReplayError as exc:
            missing.append(f"{d}: {exc}")
    found.reverse()
    return History(tuple(b for _, bars in found for b in bars), tuple(d for d, _ in found), tuple(missing), absent)


def _day_bounds(day: date) -> tuple[int, int]:
    start = datetime.combine(day, datetime.min.time(), tzinfo=ET)
    return eventlog.micros(start), eventlog.micros(start + timedelta(days=1))


def wanted(*deciders) -> int:
    """The most earlier sessions any of these rules or menus asks for (`history_sessions`; 0 when none does)."""
    return max([getattr(d, "history_sessions", 0) or 0 for d in deciders if d is not None] + [0])


def warm(conn: sqlite3.Connection, day: date, symbol: str, hours: MarketHours, bar_seconds: int,
         *deciders) -> str | None:
    """Give every rule or menu that wants earlier sessions their bars; the line for the night's log, or None when
    none wants any."""
    sessions = wanted(*deciders)
    if sessions == 0:
        return None
    history = earlier(conn, day, symbol, hours, bar_seconds, sessions)
    for d in deciders:
        if d is not None and hasattr(d, "warm"):
            d.warm(history.bars)
    return history.note(sessions)
