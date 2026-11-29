"""A recorded night, read back from the event log so the engine can run it again (SPEC §11, KICKOFF M8).

The quotes come back in the order they arrived, grouped as the recorder received them, with their arrival times;
each is the full top of book IBKR sent. Nothing here decides anything: `replay.py` feeds these batches to the same
decision loop that runs live, with a manual clock.
"""
from __future__ import annotations

import heapq
import sqlite3
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta, timezone
from typing import Iterator

from adapters.broker import OptionContract, Quote
from core import eventlog
from core.clock import ET, at_et

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)
DATA_TYPES = {1: "real-time", 2: "frozen", 3: "delayed", 4: "delayed-frozen"}


class ReplayError(RuntimeError):
    """The night cannot be replayed as recorded."""


@dataclass(frozen=True)
class RecordedNight:
    day: date
    symbol: str
    underlying_con_id: int
    contracts: list[OptionContract]
    quote_rows: int
    data_types: dict[int, int]  # rows by IBKR data type
    first: datetime  # first quote's arrival, ET
    last: datetime

    @property
    def delayed(self) -> bool:
        return set(self.data_types) != {1}


def _et(micros: int) -> datetime:
    return (_EPOCH + timedelta(microseconds=micros)).astimezone(ET)


def _bounds(day: date) -> tuple[int, int]:
    start = at_et(day, time(0, 0))
    return eventlog.micros(start), eventlog.micros(start + timedelta(days=1))


def load_night(conn: sqlite3.Connection, day: date, symbol: str) -> RecordedNight:
    contracts = eventlog.contracts_expiring(conn, symbol, day.strftime("%Y%m%d"))
    if not contracts:
        raise ReplayError(f"no {symbol} options expiring {day} were recorded")
    lo, hi = _bounds(day)
    con_ids = {row[0] for row in conn.execute(
        "SELECT DISTINCT con_id FROM quotes WHERE received_us >= ? AND received_us < ?", (lo, hi))}
    if not con_ids:
        raise ReplayError(f"no quotes were recorded on {day}")
    others = con_ids - {c.con_id for c in contracts}
    if len(others) != 1:
        raise ReplayError(f"cannot tell the underlying's quotes apart: {len(others)} non-option contracts quoted")
    rows, first, last = conn.execute(
        "SELECT COUNT(*), MIN(received_us), MAX(received_us) FROM quotes WHERE received_us >= ? AND received_us < ?",
        (lo, hi)).fetchone()
    types = dict(conn.execute(
        "SELECT data_type, COUNT(*) FROM quotes WHERE received_us >= ? AND received_us < ? GROUP BY data_type",
        (lo, hi)).fetchall())
    return RecordedNight(day, symbol, others.pop(), contracts, rows, types, _et(first), _et(last))


_COLUMNS = "received_us, broker_us, con_id, bid, ask, bid_size, ask_size, last, last_size, data_type"


def _rows(conn: sqlite3.Connection, lo: int, hi: int, where: str, shift_us: int) -> Iterator[tuple]:
    cursor = conn.execute(f"SELECT {_COLUMNS} FROM quotes WHERE received_us >= ? AND received_us < ? AND {where}"
                          " ORDER BY received_us, id", (lo, hi))
    for row in cursor:
        if shift_us:
            yield (row[0] - shift_us, None if row[1] is None else row[1] - shift_us, *row[2:])
        else:
            yield row


def batches(conn: sqlite3.Connection, day: date,
            delayed_shift: timedelta | None = None) -> Iterator[tuple[datetime, list[Quote]]]:
    """(arrival time, quotes) in arrival order, one batch per arrival time. With `delayed_shift`, delayed quotes
    (types 3 and 4) are moved back by it, to the moment their prices were true (bridge 3, core/delay.py), and merged
    in time order with the live ones, which stay where they are; the log itself is never changed."""
    lo, hi = _bounds(day)
    if delayed_shift is None:
        rows: Iterator[tuple] = _rows(conn, lo, hi, "1 = 1", 0)
    else:
        shift = delayed_shift // timedelta(microseconds=1)
        rows = heapq.merge(_rows(conn, lo, hi, "data_type = 1", 0), _rows(conn, lo, hi, "data_type != 1", shift),
                           key=lambda row: row[0])
    current: int | None = None
    batch: list[Quote] = []
    for received, broker, con_id, bid, ask, bid_size, ask_size, last, last_size, data_type in rows:
        if received != current and batch:
            yield _et(current), batch
            batch = []
        current = received
        batch.append(Quote(con_id, _et(broker) if broker is not None else None, bid, ask, bid_size, ask_size,
                           last, last_size, data_type))
    if batch:
        yield _et(current), batch


def first_arrival(conn: sqlite3.Connection, day: date, delayed_shift: timedelta) -> datetime:
    """The first quote's time once delayed quotes are moved back by `delayed_shift`."""
    lo, hi = _bounds(day)
    live, late = conn.execute(
        "SELECT MIN(CASE WHEN data_type = 1 THEN received_us END), MIN(CASE WHEN data_type != 1 THEN received_us END)"
        " FROM quotes WHERE received_us >= ? AND received_us < ?", (lo, hi)).fetchone()
    shifted = None if late is None else late - delayed_shift // timedelta(microseconds=1)
    return _et(min(t for t in (live, shifted) if t is not None))
