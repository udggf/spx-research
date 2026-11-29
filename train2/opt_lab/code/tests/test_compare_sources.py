"""tools/compare_sources.py: one night from your recording and from a Databento import, minute by minute."""
from datetime import datetime

from adapters.broker import OptionContract
from core import eventlog
from core.clock import ET
from tools import compare_sources as cs

DAY = (2026, 10, 30)


def at(h, m, s=0):
    return eventlog.micros(datetime(*DAY, h, m, s, tzinfo=ET))


def write(path, ids, rows):
    conn = eventlog.open_log(path)
    eventlog.append_contracts(conn, [OptionContract(ids[k], "SPY", "20261030", 585.0, k, "SPY", "100", "16:00:00",
                                                    "US/Eastern", 0.01) for k in ("C", "P")],
                              datetime(*DAY, 9, 0, tzinfo=ET))
    eventlog.append_quote_rows(conn, rows)
    conn.commit()
    conn.close()


def row(us, con_id, bid, ask, data_type=1):
    return (us, None, con_id, bid, ask, 1, 1, None, None, data_type, None)


def test_a_night_in_both_sources_is_compared_minute_by_minute(tmp_path, capsys):
    write(tmp_path / "rec.db", {"C": 101, "P": 102}, [
        row(at(9, 30, 10), 101, 1.00, 1.05), row(at(9, 30, 20), 9, 584.90, 584.92, 3),  # SPY delayed: left out
        row(at(9, 30, 50), 101, 1.02, 1.06), row(at(9, 31, 30), 101, 1.10, 1.15)])
    write(tmp_path / "dbn.db", {"C": 501, "P": 502}, [
        row(at(9, 31), 501, 1.01, 1.06), row(at(9, 31), 7, 585.00, 585.02), row(at(9, 32), 501, 1.11, 1.15)])
    assert cs.main(["--recorded", str(tmp_path / "rec.db"), "--databento", str(tmp_path / "dbn.db"),
                    "--day", "2026-10-30"]) == 0
    out = capsys.readouterr().out
    assert "recorded: 2 options, 4 quote rows in the session, 1 of them delayed (left out)" in out
    assert "held by both: 2 options; only recorded: 0; only databento: 0" in out
    assert "SPY: no minute where both had a live quote (a delayed feed is left out)" in out
    # 09:31: recorded 1.02/1.06 (its last quote by then) against Databento's 09:31 bar 1.01/1.06; 09:32 likewise
    assert "options: 2 minutes compared (0 with only recorded, 1 with only databento)" in out
    assert "median +0.0000, typical size 0.0050, 95% within 0.0050, largest 0.0050" in out
    assert "within 0.01: 100%" in out


def test_a_night_missing_from_one_source_says_so(tmp_path, capsys):
    write(tmp_path / "rec.db", {"C": 101, "P": 102}, [row(at(9, 30, 10), 101, 1.00, 1.05)])
    write(tmp_path / "dbn.db", {"C": 501, "P": 502}, [])
    assert cs.main(["--recorded", str(tmp_path / "rec.db"), "--databento", str(tmp_path / "dbn.db"),
                    "--day", "2026-10-30"]) == 1
    assert "no quotes for this night in: databento" in capsys.readouterr().out
    assert not (tmp_path / "missing.db").exists()


def test_delayed_spy_moved_back_by_the_measured_delay(tmp_path, capsys):
    """IBKR's delayed SPY arrives 15 minutes after its price was true; with --shift-delayed it is compared at the
    moment it was true, by the delay measured from its own trade times (never an assumed 15 minutes)."""
    late = 15 * 60_000_000
    rec = [row(at(9, 30, 10), 101, 1.00, 1.05)]
    dbn = [row(at(9, 31), 501, 1.00, 1.05)]
    for m in range(31, 75):  # SPY each minute from 09:31 to 10:14, true price 585 + m/100
        true = at(9, 0) + m * 60_000_000
        price = 585 + m / 100
        rec.append((true + late, None, 9, price, price + 0.02, 1, 1, price, 1, 3, true))  # arrives 15 min late
        dbn.append(row(true, 7, price, price + 0.02))
    write(tmp_path / "rec.db", {"C": 101, "P": 102}, rec)
    write(tmp_path / "dbn.db", {"C": 501, "P": 502}, dbn)
    args = ["--recorded", str(tmp_path / "rec.db"), "--databento", str(tmp_path / "dbn.db"), "--day", "2026-10-30"]
    assert cs.main(args) == 0
    assert "SPY: no minute where both had a live quote (a delayed feed is left out)" in capsys.readouterr().out
    assert cs.main(args + ["--shift-delayed"]) == 0
    out = capsys.readouterr().out
    assert "44 of them delayed, moved back by the measured 900 s" in out
    spy = out.split("SPY: ")[1]
    assert "median +0.0000" in spy and "within 0.01: 100%" in spy  # at true time the two agree
