"""Append-only SQLite event log in WAL mode (SPEC §9).

Arming records (M1); recordings: contracts, quotes and recorder events (M4a); and, from M3, the night itself: state
changes and other events, bars, every agent call with its full prompt and answer, every gate decision with each
check, orders, their status changes, and fills. Triggers refuse UPDATE and DELETE, so a row once written stays as
written: a session's final state is a later `events` row, and the `sessions` view reads it from there.

Quote times are integer microseconds since the Unix epoch, which is compact at millions of rows a night and has no
timezone to get wrong; every other time is ISO 8601 in ET.
"""
from __future__ import annotations

import contextlib
import json
import sqlite3
from dataclasses import dataclass, fields
from decimal import Decimal
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable

from adapters.broker import OptionContract, Quote

_EPOCH = datetime(1970, 1, 1, tzinfo=timezone.utc)

_TABLES = {
    "armings": """
        CREATE TABLE IF NOT EXISTS armings (
            id INTEGER PRIMARY KEY,
            session_date TEXT NOT NULL,
            env TEXT NOT NULL,
            release TEXT NOT NULL,
            commit_sha TEXT NOT NULL,
            config_sha256 TEXT NOT NULL,
            config_path TEXT NOT NULL,
            armed_at TEXT NOT NULL
        )
    """,
    "contracts": """
        CREATE TABLE IF NOT EXISTS contracts (
            con_id INTEGER PRIMARY KEY,
            symbol TEXT NOT NULL,
            expiry TEXT NOT NULL,
            strike REAL NOT NULL,
            option_right TEXT NOT NULL,
            trading_class TEXT NOT NULL,
            multiplier TEXT NOT NULL,
            last_trade_time TEXT NOT NULL,
            time_zone TEXT NOT NULL,
            first_seen TEXT NOT NULL,
            min_tick REAL
        )
    """,
    "quotes": """
        CREATE TABLE IF NOT EXISTS quotes (
            id INTEGER PRIMARY KEY,
            received_us INTEGER NOT NULL,
            broker_us INTEGER,
            con_id INTEGER NOT NULL,
            bid REAL,
            ask REAL,
            bid_size REAL,
            ask_size REAL,
            last REAL,
            last_size REAL,
            data_type INTEGER NOT NULL
        )
    """,
    "recorder_events": """
        CREATE TABLE IF NOT EXISTS recorder_events (
            id INTEGER PRIMARY KEY,
            at TEXT NOT NULL,
            kind TEXT NOT NULL,
            detail TEXT NOT NULL
        )
    """,
    "events": """
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY,
            session_date TEXT NOT NULL,
            env TEXT NOT NULL,
            at TEXT NOT NULL,
            kind TEXT NOT NULL,
            detail TEXT NOT NULL
        )
    """,
    "bars": """
        CREATE TABLE IF NOT EXISTS bars (
            id INTEGER PRIMARY KEY,
            session_date TEXT NOT NULL,
            con_id INTEGER NOT NULL,
            start TEXT NOT NULL,
            open TEXT NOT NULL,
            high TEXT NOT NULL,
            low TEXT NOT NULL,
            close TEXT NOT NULL,
            quotes INTEGER NOT NULL,
            data_type INTEGER NOT NULL
        )
    """,
    "agent_calls": """
        CREATE TABLE IF NOT EXISTS agent_calls (
            id INTEGER PRIMARY KEY,
            session_date TEXT NOT NULL,
            env TEXT NOT NULL,
            source TEXT NOT NULL,
            shadow INTEGER NOT NULL,
            model TEXT NOT NULL,
            prompt_version TEXT NOT NULL,
            bundle_version TEXT NOT NULL,
            decided_at TEXT NOT NULL,
            requested_at TEXT,
            answered_at TEXT,
            prompt TEXT NOT NULL,
            response TEXT NOT NULL,
            status TEXT NOT NULL,
            decision TEXT NOT NULL,
            detail TEXT NOT NULL,
            input_tokens INTEGER,
            output_tokens INTEGER,
            cache_read_tokens INTEGER,
            cost_usd TEXT,
            cache_write_tokens INTEGER
        )
    """,
    "gate_decisions": """
        CREATE TABLE IF NOT EXISTS gate_decisions (
            id INTEGER PRIMARY KEY,
            session_date TEXT NOT NULL,
            env TEXT NOT NULL,
            at TEXT NOT NULL,
            agent_call_id INTEGER,
            kind TEXT NOT NULL,
            intent TEXT NOT NULL,
            approved INTEGER NOT NULL,
            halt INTEGER NOT NULL,
            checks TEXT NOT NULL
        )
    """,
    "orders": """
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY,
            session_date TEXT NOT NULL,
            env TEXT NOT NULL,
            at TEXT NOT NULL,
            gate_decision_id INTEGER,
            role TEXT NOT NULL,
            broker_order_id TEXT,
            parent_broker_order_id TEXT,
            legs TEXT NOT NULL,
            action TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            order_type TEXT NOT NULL,
            limit_price TEXT,
            aux_price TEXT,
            shadow INTEGER NOT NULL
        )
    """,
    "order_events": """
        CREATE TABLE IF NOT EXISTS order_events (
            id INTEGER PRIMARY KEY,
            order_id INTEGER NOT NULL,
            at TEXT NOT NULL,
            status TEXT NOT NULL,
            filled INTEGER NOT NULL,
            remaining INTEGER NOT NULL,
            avg_fill_price TEXT,
            detail TEXT NOT NULL
        )
    """,
    "fills": """
        CREATE TABLE IF NOT EXISTS fills (
            id INTEGER PRIMARY KEY,
            session_date TEXT NOT NULL,
            env TEXT NOT NULL,
            at TEXT NOT NULL,
            broker_exec_id TEXT NOT NULL,
            broker_order_id TEXT NOT NULL,
            con_id INTEGER NOT NULL,
            side TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            price TEXT NOT NULL,
            commission TEXT
        )
    """,
    "heartbeats": """
        CREATE TABLE IF NOT EXISTS heartbeats (
            id INTEGER PRIMARY KEY,
            session_date TEXT NOT NULL,
            env TEXT NOT NULL,
            at TEXT NOT NULL,
            state TEXT NOT NULL
        )
    """,
    "trades": """
        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY,
            session_date TEXT NOT NULL,
            env TEXT NOT NULL,
            position_id TEXT NOT NULL,
            source TEXT NOT NULL,
            simulated INTEGER NOT NULL,
            structure TEXT NOT NULL,
            legs TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            multiplier INTEGER NOT NULL,
            entry_price TEXT NOT NULL,
            exit_price TEXT NOT NULL,
            opened_at TEXT NOT NULL,
            closed_at TEXT NOT NULL,
            exit_reason TEXT NOT NULL,
            pnl_usd TEXT NOT NULL,
            agent_call_id INTEGER,
            gate_decision_id INTEGER
        )
    """,
}

# The spec's `sessions` table (SPEC §9) as a view: the latest arming per night and environment, with the final state
# taken from the last `final_state` event.
_VIEWS = """
    CREATE VIEW IF NOT EXISTS sessions AS
    SELECT a.session_date, a.env, a.release, a.commit_sha, a.config_sha256, a.armed_at,
           (SELECT e.detail FROM events e
             WHERE e.session_date = a.session_date AND e.env = a.env AND e.kind = 'final_state'
             ORDER BY e.id DESC LIMIT 1) AS final_state
      FROM armings a
     WHERE a.id IN (SELECT MAX(id) FROM armings GROUP BY session_date, env);
"""


@dataclass(frozen=True)
class Arming:
    session_date: date
    env: str
    release: str
    commit_sha: str
    config_sha256: str
    config_path: str
    armed_at: datetime  # ET


# Columns added after a table first shipped, in the order they were added; always at the end of the table.
_ADDED_COLUMNS = {
    "contracts": [("min_tick", "REAL")],
    "agent_calls": [("cache_write_tokens", "INTEGER")],
    "fills": [("order_ref", "TEXT")],
    "quotes": [("trade_us", "INTEGER")],  # the exchange's time of the last trade (owner, 30 October)
}


def open_log(path: Path) -> sqlite3.Connection:
    conn = sqlite3.connect(path)
    mode = conn.execute("PRAGMA journal_mode=WAL").fetchone()[0]
    if str(mode).lower() != "wal":
        conn.close()
        raise RuntimeError(f"{path}: the event log needs WAL mode, got {mode!r}")
    for table, ddl in _TABLES.items():
        conn.executescript(f"""
            {ddl};
            CREATE TRIGGER IF NOT EXISTS {table}_no_update BEFORE UPDATE ON {table}
            BEGIN SELECT RAISE(ABORT, '{table} is append-only'); END;
            CREATE TRIGGER IF NOT EXISTS {table}_no_delete BEFORE DELETE ON {table}
            BEGIN SELECT RAISE(ABORT, '{table} is append-only'); END;
        """)
    for table, columns in _ADDED_COLUMNS.items():  # logs created before a column existed gain it, empty
        present = {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}
        for name, kind in columns:
            if name not in present:
                with conn:
                    conn.execute(f"ALTER TABLE {table} ADD COLUMN {name} {kind}")
    conn.execute("CREATE INDEX IF NOT EXISTS quotes_by_contract ON quotes (con_id, received_us)")
    # a night's quotes by time (replay, the bench, the night study): without it each night reads the whole log; on
    # a log made before it existed, the first open builds it once (about 20 s for a year of Databento nights)
    conn.execute("CREATE INDEX IF NOT EXISTS quotes_by_time ON quotes (received_us)")
    conn.executescript(_VIEWS)
    return conn


def append_arming(conn: sqlite3.Connection, arming: Arming) -> int:
    with conn:
        cursor = conn.execute(
            "INSERT INTO armings (session_date, env, release, commit_sha, config_sha256, config_path, armed_at)"
            " VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                arming.session_date.isoformat(),
                arming.env,
                arming.release,
                arming.commit_sha,
                arming.config_sha256,
                arming.config_path,
                arming.armed_at.isoformat(),
            ),
        )
    return cursor.lastrowid


def armings(conn: sqlite3.Connection, session_date: date, env: str) -> list[Arming]:
    rows = conn.execute(
        "SELECT session_date, env, release, commit_sha, config_sha256, config_path, armed_at"
        " FROM armings WHERE session_date = ? AND env = ? ORDER BY id",
        (session_date.isoformat(), env),
    ).fetchall()
    return [
        Arming(
            session_date=date.fromisoformat(row[0]),
            env=row[1],
            release=row[2],
            commit_sha=row[3],
            config_sha256=row[4],
            config_path=row[5],
            armed_at=datetime.fromisoformat(row[6]),
        )
        for row in rows
    ]


def scratch(conn: sqlite3.Connection) -> sqlite3.Connection:
    """A log that is thrown away if it is not finished (a replay, a bench night): commits stop waiting for the disk,
    which on Windows is most of a replay's time. `settle` makes it durable once it is finished."""
    conn.execute("PRAGMA synchronous=OFF")
    return conn


def settle(conn: sqlite3.Connection) -> None:
    """Write a scratch log to disk in full, waiting for the disk, before it is kept."""
    conn.execute("PRAGMA synchronous=FULL")
    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")


def micros(moment: datetime) -> int:
    """Integer microseconds since the Unix epoch, exactly."""
    return (moment - _EPOCH) // timedelta(microseconds=1)


def _committing(conn: sqlite3.Connection, commit: bool):
    """Commit when done, or (commit=False) leave the rows in the caller's transaction for one commit at its end."""
    return conn if commit else contextlib.nullcontext()


def append_contracts(conn: sqlite3.Connection, contracts: Iterable[OptionContract], seen_at: datetime,
                     commit: bool = True) -> None:
    """Record option contracts once each; a contract already recorded keeps its first row."""
    with _committing(conn, commit):
        conn.executemany(
            "INSERT OR IGNORE INTO contracts (con_id, symbol, expiry, strike, option_right, trading_class, multiplier,"
            " last_trade_time, time_zone, first_seen, min_tick) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            [
                (c.con_id, c.symbol, c.expiry, c.strike, c.right, c.trading_class, c.multiplier,
                 c.last_trade_time, c.time_zone, seen_at.isoformat(), c.min_tick)
                for c in contracts
            ],
        )


def contracts_expiring(conn: sqlite3.Connection, symbol: str, expiry: str) -> list[OptionContract]:
    """The recorded option contracts of one symbol and expiry (YYYYMMDD), by strike then right."""
    rows = conn.execute(
        "SELECT con_id, symbol, expiry, strike, option_right, trading_class, multiplier, last_trade_time, time_zone,"
        " min_tick FROM contracts WHERE symbol = ? AND expiry = ? ORDER BY strike, option_right",
        (symbol, expiry),
    ).fetchall()
    return [OptionContract(*row) for row in rows]


def append_quotes(conn: sqlite3.Connection, quotes: Iterable[Quote], received_at: datetime) -> int:
    received = micros(received_at)
    rows = [
        (received, micros(q.broker_time) if q.broker_time else None, q.con_id, q.bid, q.ask,
         q.bid_size, q.ask_size, q.last, q.last_size, q.data_type, micros(q.trade_time) if q.trade_time else None)
        for q in quotes
    ]
    with conn:
        conn.executemany(
            "INSERT INTO quotes (received_us, broker_us, con_id, bid, ask, bid_size, ask_size, last, last_size,"
            " data_type, trade_us) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            rows,
        )
    return len(rows)


def append_quote_rows(conn: sqlite3.Connection, rows: list[tuple]) -> int:
    """Many quotes, already in the table's column order (received_us, broker_us, con_id, bid, ask, bid_size, ask_size,
    last, last_size, data_type, trade_us), for importing history, where a night is millions of rows. Not committed:
    the importer commits everything once at the end, so an import that stops leaves nothing behind."""
    conn.executemany(
        "INSERT INTO quotes (received_us, broker_us, con_id, bid, ask, bid_size, ask_size, last, last_size,"
        " data_type, trade_us) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        rows,
    )
    return len(rows)


def append_recorder_event(conn: sqlite3.Connection, at: datetime, kind: str, detail: str,
                          commit: bool = True) -> None:
    with _committing(conn, commit):
        conn.execute("INSERT INTO recorder_events (at, kind, detail) VALUES (?, ?, ?)", (at.isoformat(), kind, detail))


def recorder_events(conn: sqlite3.Connection) -> list[tuple[str, str, str]]:
    return conn.execute("SELECT at, kind, detail FROM recorder_events ORDER BY id").fetchall()


def recorder_events_on(conn: sqlite3.Connection, day: date) -> list[tuple[str, str, str]]:
    """Recorder events whose ET timestamp falls on `day`."""
    return conn.execute(
        "SELECT at, kind, detail FROM recorder_events WHERE substr(at, 1, 10) = ? ORDER BY id", (day.isoformat(),)
    ).fetchall()


def latest_recorder_day(conn: sqlite3.Connection) -> date | None:
    row = conn.execute("SELECT at FROM recorder_events ORDER BY id DESC LIMIT 1").fetchone()
    return datetime.fromisoformat(row[0]).date() if row else None


def quote_counts(conn: sqlite3.Connection, start: datetime, end: datetime) -> tuple[int, int, dict[int, int]]:
    """Quote rows received in [start, end): total, distinct contracts, and rows by IBKR data type."""
    lo, hi = micros(start), micros(end)
    total, distinct = conn.execute(
        "SELECT COUNT(*), COUNT(DISTINCT con_id) FROM quotes WHERE received_us >= ? AND received_us < ?", (lo, hi)
    ).fetchone()
    by_type = dict(conn.execute(
        "SELECT data_type, COUNT(*) FROM quotes WHERE received_us >= ? AND received_us < ? GROUP BY data_type",
        (lo, hi),
    ).fetchall())
    return total, distinct, by_type


def delayed_trade_times(conn: sqlite3.Connection, start: datetime, end: datetime):
    """(arrival, exchange trade time) in microseconds of the delayed quotes received in [start, end) that carry a
    trade time, in arrival order (core/delay.py measures the delay from them)."""
    return conn.execute(
        "SELECT received_us, trade_us FROM quotes WHERE received_us >= ? AND received_us < ? AND data_type IN (3, 4)"
        " AND trade_us IS NOT NULL ORDER BY received_us", (micros(start), micros(end)))


def contracts_by_type(conn: sqlite3.Connection, start: datetime, end: datetime) -> dict[int, int]:
    """How many contracts sent quotes of each IBKR data type in [start, end)."""
    return dict(conn.execute(
        "SELECT data_type, COUNT(DISTINCT con_id) FROM quotes WHERE received_us >= ? AND received_us < ?"
        " GROUP BY data_type", (micros(start), micros(end))).fetchall())



# M3: the night's records. Each dataclass's fields are its table's columns, minus the id.


@dataclass(frozen=True)
class Event:
    session_date: date
    env: str
    at: datetime
    kind: str  # e.g. state, halt, disconnect, watchdog, flatten, final_state, spend_cap
    detail: str


@dataclass(frozen=True)
class Bar:
    session_date: date
    con_id: int
    start: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    quotes: int
    data_type: int


@dataclass(frozen=True)
class AgentCall:
    session_date: date
    env: str
    source: str  # agent; rule (deciding for the night); rule_shadow (beside the agent, never acted on)
    shadow: bool
    model: str
    prompt_version: str
    bundle_version: str
    decided_at: datetime  # when the decision was due
    requested_at: datetime | None
    answered_at: datetime | None
    prompt: str  # in full
    response: str  # in full, as received
    status: str  # ok, late, malformed, error, capped
    decision: dict | None  # the parsed decision (used only if status is ok); None is stored as JSON null
    detail: str  # validation notes, violations
    input_tokens: int | None
    output_tokens: int | None
    cache_read_tokens: int | None
    cost_usd: Decimal | None
    cache_write_tokens: int | None


@dataclass(frozen=True)
class GateDecisionRecord:
    session_date: date
    env: str
    at: datetime
    agent_call_id: int | None
    kind: str  # entry or adjustment
    intent: dict
    approved: bool
    halt: bool
    checks: list  # [{"name", "passed", "reason", "halts"}, ...]


@dataclass(frozen=True)
class OrderRecord:
    session_date: date
    env: str
    at: datetime
    gate_decision_id: int | None
    role: str  # entry, stop, target, close, flatten, closeout
    broker_order_id: str | None  # our order reference (IBKR's orderRef); IBKR's permanent ID is in its order events
    parent_broker_order_id: str | None  # the parent's reference, for a bracket's exits
    legs: list
    action: str  # BUY or SELL
    quantity: int
    order_type: str
    limit_price: Decimal | None
    aux_price: Decimal | None
    shadow: bool


@dataclass(frozen=True)
class OrderEvent:
    order_id: int
    at: datetime
    status: str
    filled: int
    remaining: int
    avg_fill_price: Decimal | None
    detail: str


@dataclass(frozen=True)
class Fill:
    session_date: date
    env: str
    at: datetime
    broker_exec_id: str
    broker_order_id: str
    con_id: int
    side: str
    quantity: int
    price: Decimal
    commission: Decimal | None
    order_ref: str | None  # our reference of the order that filled


@dataclass(frozen=True)
class TradeRecord:
    """One closed trade, written when it closes: the morning report and the promotion scorecard read these."""
    session_date: date
    env: str
    position_id: str
    source: str  # agent or rule: who decided the entry
    simulated: bool  # shadow or replay: filled by the simulator, not the broker
    structure: str
    legs: list  # [{"right", "strike", "side"}, ...]
    quantity: int
    multiplier: int
    entry_price: Decimal  # per share
    exit_price: Decimal  # per share
    opened_at: datetime
    closed_at: datetime
    exit_reason: str
    pnl_usd: Decimal  # before commissions
    agent_call_id: int | None
    gate_decision_id: int | None


@dataclass(frozen=True)
class Heartbeat:
    """The engine is alive (SPEC §3): the watchdog trips when these stop."""
    session_date: date
    env: str
    at: datetime
    state: str


_TABLE_FOR = {
    Event: "events", Bar: "bars", AgentCall: "agent_calls", GateDecisionRecord: "gate_decisions",
    OrderRecord: "orders", OrderEvent: "order_events", Fill: "fills", TradeRecord: "trades",
    Heartbeat: "heartbeats",
}


def latest_heartbeat(conn: sqlite3.Connection, session_date: date, env: str) -> tuple[datetime, str] | None:
    row = conn.execute("SELECT at, state FROM heartbeats WHERE session_date = ? AND env = ? ORDER BY id DESC LIMIT 1",
                       (session_date.isoformat(), env)).fetchone()
    return (datetime.fromisoformat(row[0]), row[1]) if row else None


def watchdog_halts(conn: sqlite3.Connection, session_date: date, env: str) -> list[str]:
    """The watchdog's halts tonight, newest last."""
    return [r[0] for r in conn.execute(
        "SELECT detail FROM events WHERE session_date = ? AND env = ? AND kind = 'watchdog_halt' ORDER BY id",
        (session_date.isoformat(), env))]


def _sql(value):
    if value is None or isinstance(value, (int, str)) and not isinstance(value, bool):
        return value
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (datetime, date)):
        return value.isoformat()
    if isinstance(value, Decimal):
        return str(value)
    if isinstance(value, (dict, list, tuple)):
        return json.dumps(value, sort_keys=True, default=str)
    raise TypeError(f"cannot store {type(value).__name__}")


def append(conn: sqlite3.Connection, record) -> int:
    """Append one record to its table; returns the new row's id."""
    table = _TABLE_FOR[type(record)]
    names = [f.name for f in fields(record)]
    values = [_sql(getattr(record, name)) for name in names]
    if isinstance(record, AgentCall) and record.decision is None:
        values[names.index("decision")] = "null"
    with conn:
        cursor = conn.execute(
            f"INSERT INTO {table} ({', '.join(names)}) VALUES ({', '.join('?' * len(names))})", values
        )
    return cursor.lastrowid


def events_for(conn: sqlite3.Connection, session_date: date, env: str) -> list[tuple[str, str, str]]:
    return conn.execute(
        "SELECT at, kind, detail FROM events WHERE session_date = ? AND env = ? ORDER BY id",
        (session_date.isoformat(), env),
    ).fetchall()


def session_row(conn: sqlite3.Connection, session_date: date, env: str) -> tuple | None:
    return conn.execute(
        "SELECT session_date, env, release, commit_sha, config_sha256, armed_at, final_state FROM sessions"
        " WHERE session_date = ? AND env = ?",
        (session_date.isoformat(), env),
    ).fetchone()
