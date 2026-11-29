import sqlite3
from datetime import date, datetime

import pytest

from adapters.broker import OptionContract
from core import eventlog
from core.clock import ET

ARMING = eventlog.Arming(
    session_date=date(2026, 11, 2),
    env="preview",
    release="v-test",
    commit_sha="0" * 40,
    config_sha256="f" * 64,
    config_path="/tmp/preview.yaml",
    armed_at=datetime(2026, 11, 2, 5, 0, tzinfo=ET),
)


def test_log_is_wal(tmp_path):
    conn = eventlog.open_log(tmp_path / "log.db")
    assert conn.execute("PRAGMA journal_mode").fetchone()[0] == "wal"


def test_arming_round_trips(tmp_path):
    conn = eventlog.open_log(tmp_path / "log.db")
    eventlog.append_arming(conn, ARMING)
    assert eventlog.armings(conn, ARMING.session_date, "preview") == [ARMING]
    assert eventlog.armings(conn, ARMING.session_date, "prod") == []


@pytest.mark.parametrize(
    "statement", ["UPDATE armings SET env = 'prod'", "DELETE FROM armings"]
)
def test_log_is_append_only(tmp_path, statement):
    conn = eventlog.open_log(tmp_path / "log.db")
    eventlog.append_arming(conn, ARMING)
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        with conn:
            conn.execute(statement)
    assert eventlog.armings(conn, ARMING.session_date, "preview") == [ARMING]


def test_reopening_keeps_rows(tmp_path):
    path = tmp_path / "log.db"
    eventlog.append_arming(eventlog.open_log(path), ARMING)
    assert len(eventlog.armings(eventlog.open_log(path), ARMING.session_date, "preview")) == 1


# M3: the night's records


from dataclasses import fields as _fields
from decimal import Decimal


def _columns(conn, table):
    return [row[1] for row in conn.execute(f"PRAGMA table_info({table})") if row[1] != "id"]


def test_every_record_matches_its_table(tmp_path):
    conn = eventlog.open_log(tmp_path / "log.db")
    for record, table in eventlog._TABLE_FOR.items():
        assert [f.name for f in _fields(record)] == _columns(conn, table), table


def test_records_round_trip_exactly(tmp_path):
    conn = eventlog.open_log(tmp_path / "log.db")
    at = datetime(2026, 11, 2, 10, 30, tzinfo=ET)
    call_id = eventlog.append(conn, eventlog.AgentCall(
        session_date=date(2026, 11, 2), env="preview", source="agent", shadow=True, model="m", prompt_version="p1",
        bundle_version="b1", decided_at=at, requested_at=at, answered_at=at, prompt="full prompt",
        response='{"action": "hold"}', status="ok", decision={"action": "hold"}, detail="", input_tokens=10,
        output_tokens=5, cache_read_tokens=0, cost_usd=Decimal("0.0132"), cache_write_tokens=0))
    eventlog.append(conn, eventlog.GateDecisionRecord(
        session_date=date(2026, 11, 2), env="preview", at=at, agent_call_id=call_id, kind="entry",
        intent={"limit_price": Decimal("0.33")}, approved=False, halt=False,
        checks=[{"name": "armed", "passed": False, "reason": "not armed", "halts": False}]))
    row = conn.execute("SELECT cost_usd, decision, shadow FROM agent_calls").fetchone()
    assert row == ("0.0132", '{"action": "hold"}', 1)
    assert conn.execute("SELECT intent FROM gate_decisions").fetchone()[0] == '{"limit_price": "0.33"}'


def test_new_tables_are_append_only(tmp_path):
    conn = eventlog.open_log(tmp_path / "log.db")
    at = datetime(2026, 11, 2, 10, 30, tzinfo=ET)
    eventlog.append(conn, eventlog.Event(date(2026, 11, 2), "preview", at, "state", "pre_open → trading"))
    for statement in ("UPDATE events SET detail = 'x'", "DELETE FROM events"):
        with pytest.raises(sqlite3.IntegrityError, match="append-only"):
            with conn:
                conn.execute(statement)


def test_sessions_view_takes_the_last_arming_and_final_state(tmp_path):
    conn = eventlog.open_log(tmp_path / "log.db")
    day = date(2026, 11, 2)
    eventlog.append_arming(conn, ARMING)
    eventlog.append_arming(conn, ARMING.__class__(**{**ARMING.__dict__, "config_sha256": "e" * 64}))
    at = datetime(2026, 11, 2, 16, 5, tzinfo=ET)
    eventlog.append(conn, eventlog.Event(day, "preview", at, "final_state", "halted: daily loss stop"))
    eventlog.append(conn, eventlog.Event(day, "preview", at, "final_state", "off"))
    row = eventlog.session_row(conn, day, "preview")
    assert row[4] == "e" * 64 and row[6] == "off"
    assert eventlog.session_row(conn, day, "prod") is None


def test_an_older_log_gains_the_new_columns(tmp_path):
    path = tmp_path / "old.db"
    old = sqlite3.connect(path)
    old.execute("CREATE TABLE contracts (con_id INTEGER PRIMARY KEY, symbol TEXT NOT NULL, expiry TEXT NOT NULL,"
                " strike REAL NOT NULL, option_right TEXT NOT NULL, trading_class TEXT NOT NULL,"
                " multiplier TEXT NOT NULL, last_trade_time TEXT NOT NULL, time_zone TEXT NOT NULL,"
                " first_seen TEXT NOT NULL)")
    old.execute("INSERT INTO contracts VALUES (1, 'SPY', '20261102', 585.0, 'C', 'SPY', '100', '20261102:1615',"
                " 'US/Eastern', '2026-11-02T09:00:00-05:00')")
    old.commit()
    old.close()
    conn = eventlog.open_log(path)
    assert _columns(conn, "contracts")[-1] == "min_tick"
    [contract] = eventlog.contracts_expiring(conn, "SPY", "20261102")
    assert contract.con_id == 1 and contract.min_tick is None
    eventlog.open_log(path)  # opening again changes nothing


def test_contracts_read_back_as_recorded(tmp_path):
    conn = eventlog.open_log(tmp_path / "log.db")
    c = OptionContract(5, "SPY", "20261102", 585.0, "P", "SPY", "100", "20261102:1615", "US/Eastern", 0.01)
    eventlog.append_contracts(conn, [c], datetime(2026, 11, 2, 9, 0, tzinfo=ET))
    assert eventlog.contracts_expiring(conn, "SPY", "20261102") == [c]
    assert eventlog.contracts_expiring(conn, "SPY", "20261103") == []


def test_a_quote_keeps_the_exchange_time_of_its_last_trade(tmp_path):
    from adapters.broker import Quote
    conn = eventlog.open_log(tmp_path / "q.db")
    traded = datetime(2026, 11, 2, 9, 45, 12, tzinfo=ET)
    eventlog.append_quotes(conn, [Quote(5851, None, 0.41, 0.43, 10, 12, 0.42, 1, 3, trade_time=traded),
                                  Quote(5852, None, 0.11, 0.12, 10, 12, None, None, 3)],
                           datetime(2026, 11, 2, 10, 0, 12, tzinfo=ET))  # arrived 15 minutes later: delayed data
    rows = conn.execute("SELECT con_id, received_us, trade_us FROM quotes ORDER BY id").fetchall()
    assert rows[0][2] == eventlog.micros(traded) and rows[0][1] - rows[0][2] == 15 * 60 * 1_000_000
    assert rows[1][2] is None


def test_tonights_log_from_the_older_recorder_gains_the_trade_time_column(tmp_path):
    path = tmp_path / "old.db"
    old = sqlite3.connect(path)
    old.execute("CREATE TABLE quotes (id INTEGER PRIMARY KEY, received_us INTEGER NOT NULL, broker_us INTEGER,"
                " con_id INTEGER NOT NULL, bid REAL, ask REAL, bid_size REAL, ask_size REAL, last REAL,"
                " last_size REAL, data_type INTEGER NOT NULL)")
    old.execute("INSERT INTO quotes (received_us, con_id, data_type) VALUES (1, 5851, 3)")
    old.commit()
    old.close()
    conn = eventlog.open_log(path)
    assert _columns(conn, "quotes")[-1] == "trade_us"
    assert conn.execute("SELECT con_id, trade_us FROM quotes").fetchall() == [(5851, None)]


def test_a_nights_quotes_are_found_by_time_even_in_a_log_made_before_the_index(tmp_path):
    """Replay, the bench and the night study read one night at a time: without the time index each night reads
    the whole log (a year of Databento nights is about 30 million rows)."""
    import sqlite3
    path = tmp_path / "old.db"
    conn = eventlog.open_log(path)
    conn.execute("DROP INDEX quotes_by_time")  # as a log made before the index existed
    conn.commit()
    conn.close()
    conn = eventlog.open_log(path)  # the first open builds it
    names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'index'")}
    assert {"quotes_by_time", "quotes_by_contract"} <= names
    plan = " ".join(r[-1] for r in conn.execute(
        "EXPLAIN QUERY PLAN SELECT received_us, con_id FROM quotes WHERE received_us >= ? AND received_us < ?"
        " ORDER BY received_us, id", (0, 1)))
    assert "quotes_by_time" in plan, plan
