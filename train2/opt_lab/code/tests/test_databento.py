"""The Databento importer, on files in the exact CSV layouts Databento's own library writes (databento 0.89)."""
import csv
import io
import sys
from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal as D
from pathlib import Path

import pytest

from adapters import databento as dbn
from adapters.replay import load_night
from core import eventlog
from core.clock import ET

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import import_databento  # noqa: E402

# The definition schema's CSV header, exactly as databento.DBNStore.to_csv writes it.
DEF_HEADER = ("ts_recv,ts_event,rtype,publisher_id,instrument_id,raw_symbol,security_update_action,instrument_class,"
              "min_price_increment,display_factor,expiration,activation,high_limit_price,low_limit_price,"
              "max_price_variation,unit_of_measure_qty,min_price_increment_amount,price_ratio,inst_attrib_value,"
              "underlying_id,raw_instrument_id,market_depth_implied,market_depth,market_segment_id,max_trade_vol,"
              "min_lot_size,min_lot_size_block,min_lot_size_round_lot,min_trade_vol,contract_multiplier,decay_quantity,"
              "original_contract_size,appl_id,maturity_year,decay_start_date,channel_id,currency,settl_currency,"
              "secsubtype,group,exchange,asset,cfi,security_type,unit_of_measure,underlying,strike_price_currency,"
              "strike_price,match_algorithm,main_fraction,price_display_format,sub_fraction,underlying_product,"
              "maturity_month,maturity_day,maturity_week,user_defined_instrument,contract_multiplier_unit,"
              "flow_schedule_type,tick_rule,leg_count,leg_index,leg_instrument_id,leg_raw_symbol,leg_instrument_class,"
              "leg_side,leg_price,leg_delta,leg_ratio_price_numerator,leg_ratio_price_denominator,"
              "leg_ratio_qty_numerator,leg_ratio_qty_denominator,leg_underlying_id").split(",")
# The cbbo-1s / cbbo-1m header, exactly as written by the same library.
CBBO_HEADER = ("ts_recv,ts_event,rtype,publisher_id,instrument_id,side,price,size,flags,bid_px_00,ask_px_00,bid_sz_00,"
               "ask_sz_00,bid_pb_00,ask_pb_00").split(",")
DAYS = [date(2026, 10, 1), date(2026, 10, 2)]


def iso(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f000Z")


def raw_ns(moment: datetime) -> str:
    return str(int(moment.astimezone(timezone.utc).timestamp()) * 1_000_000_000 + moment.microsecond * 1000)


def osi(day: date, right: str, strike: int) -> str:
    return f"SPY   {day:%y%m%d}{right}{strike * 1000:08d}"


def write_csv(path: Path, header: list[str], rows: list[dict]) -> Path:
    buffer = io.StringIO()
    writer = csv.DictWriter(buffer, fieldnames=header, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in header})
    path.write_text(buffer.getvalue())
    return path


def instrument(day: date, right: str, strike: int) -> int:
    return 1000 + (day.day % 10) * 100 + (strike - 580) * 2 + (1 if right == "C" else 2)


def definitions(tmp_path: Path, multiplier: str = "100", expiration: bool = True) -> Path:
    rows = []
    for day in DAYS + [date(2026, 10, 9)]:  # the 9th is a later expiry: never 0DTE in this sample
        published = datetime.combine(day if day in DAYS else DAYS[0], time(8, 0), tzinfo=ET)
        for strike in range(580, 591):
            for right in "CP":
                rows.append({"ts_recv": iso(published), "ts_event": iso(published), "rtype": "19",
                             "publisher_id": "20", "instrument_id": str(instrument(day, right, strike)),
                             "raw_symbol": osi(day, right, strike), "security_update_action": "A",
                             "instrument_class": right, "min_price_increment": "0.010000000",
                             "display_factor": "1.000000000",
                             "expiration": iso(datetime.combine(day, time(16, 0), tzinfo=ET)) if expiration else "",
                             "unit_of_measure_qty": "100.000000000", "contract_multiplier": multiplier,
                             "exchange": "OPRA", "asset": "SPY", "security_type": "OOF", "underlying": "SPY",
                             "strike_price": f"{strike}.000000000"})
    return write_csv(tmp_path / "defs.csv", DEF_HEADER, rows)


def spy_mid(moment: datetime) -> float:
    return 585.0 + ((moment.hour * 60 + moment.minute) % 7) * 0.1


def option_rows(days=DAYS, start=time(9, 30), minutes=40, step=30) -> list[dict]:
    rows = []
    for day in days:
        t0 = datetime.combine(day, start, tzinfo=ET)
        for second in range(0, minutes * 60, step):
            at = t0 + timedelta(seconds=second)
            spy = spy_mid(at)
            for strike in range(582, 589):
                for right in "CP":
                    intrinsic = max(0.0, spy - strike if right == "C" else strike - spy)
                    bid = round(intrinsic + 0.30, 2)
                    rows.append({"ts_recv": iso(at), "ts_event": iso(at - timedelta(microseconds=2)), "rtype": "192",
                                 "publisher_id": "30", "instrument_id": str(instrument(day, right, strike)),
                                 "side": "N", "size": "0", "flags": "0", "bid_px_00": f"{bid:.9f}",
                                 "ask_px_00": f"{bid + 0.02:.9f}", "bid_sz_00": "10", "ask_sz_00": "12",
                                 "bid_pb_00": "21", "ask_pb_00": "22"})
        # a quote of a later expiry, which must be left out
        rows.append({"ts_recv": iso(t0), "ts_event": iso(t0), "rtype": "192", "publisher_id": "30",
                     "instrument_id": str(instrument(date(2026, 10, 9), "C", 585)), "side": "N",
                     "bid_px_00": "1.000000000", "ask_px_00": "1.020000000", "bid_sz_00": "1", "ask_sz_00": "1"})
    return rows


def options(tmp_path: Path, **kw) -> Path:
    return write_csv(tmp_path / "options.csv", CBBO_HEADER, option_rows(**kw))


def underlying(tmp_path: Path, minutes=40) -> Path:
    """SPY in the raw form: integer nanoseconds and prices in billionths, with a symbol column."""
    header = ["ts_recv", "ts_event", "rtype", "publisher_id", "instrument_id", "side", "price", "size", "flags",
              "sequence", "bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00", "bid_ct_00", "ask_ct_00", "symbol"]
    rows = []
    for day in DAYS:
        t0 = datetime.combine(day, time(9, 29), tzinfo=ET)
        for second in range(0, (minutes + 1) * 60, 5):
            at = t0 + timedelta(seconds=second)
            mid = spy_mid(at)
            rows.append({"ts_recv": raw_ns(at), "ts_event": raw_ns(at), "rtype": "195", "publisher_id": "2",
                         "instrument_id": "15144", "side": "N", "price": dbn.UNDEF_PRICE, "size": "0", "flags": "0",
                         "sequence": "1", "bid_px_00": str(round((mid - 0.01) * 1e9)),
                         "ask_px_00": str(round((mid + 0.01) * 1e9)), "bid_sz_00": "300", "ask_sz_00": "200",
                         "bid_ct_00": "3", "ask_ct_00": "2", "symbol": "SPY"})
    return write_csv(tmp_path / "spy.csv", header, rows)


def test_prices_and_times_in_both_forms():
    assert dbn.price("0.410000000") == D("0.41") and dbn.price("410000000") == D("0.41")
    assert dbn.price("") is None and dbn.price(dbn.UNDEF_PRICE) is None
    moment = datetime(2026, 10, 1, 9, 45, 1, tzinfo=ET)
    assert dbn.timestamp("2026-10-01T13:45:01.000000000Z") == moment
    assert dbn.timestamp(raw_ns(moment)) == moment and dbn.timestamp(dbn.UNDEF_TIMESTAMP) is None


def test_definitions_give_strike_last_trade_tick_and_multiplier(tmp_path):
    defs = dbn.read_definitions(definitions(tmp_path), "SPY")
    d = defs[osi(DAYS[0], "C", 585)]
    assert (d.expiry, d.right, d.strike, d.min_tick, d.multiplier) == (DAYS[0], "C", D("585"), D("0.01"), 100)
    assert d.last_trade == datetime(2026, 10, 1, 16, 0, tzinfo=ET)  # Databento: the last eligible trade time


def import_all(tmp_path, *extra):
    out = tmp_path / "databento.db"
    code = import_databento.main(["--definitions", str(definitions(tmp_path)), "--options", str(options(tmp_path)),
                                  "--underlying", str(underlying(tmp_path)), "--out", str(out), *extra])
    return code, out


def test_an_import_becomes_recorded_nights(tmp_path, capsys):
    code, out = import_all(tmp_path)
    printed = capsys.readouterr().out
    assert code == 0, printed
    assert "2026-10-01: 1,120 option quotes from 14 0DTE options" in printed  # 80 moments × 14 options
    assert "Skipped: 2 quotes of later expiries" in printed
    conn = eventlog.open_log(out)
    night = load_night(conn, DAYS[0], "SPY")
    assert not night.delayed and night.underlying_con_id == dbn.contract_id("SPY stock")
    assert len(night.contracts) == 22 and {c.last_trade_time for c in night.contracts} == {"16:00:00"}
    assert {c.min_tick for c in night.contracts} == {0.01} and {c.multiplier for c in night.contracts} == {"100"}
    kinds = [k for _, k, _ in eventlog.recorder_events(conn)]
    assert kinds.count("contracts") == 2 and kinds.count("imported") == 1


def test_the_same_files_are_never_imported_twice(tmp_path, capsys):
    assert import_all(tmp_path)[0] == 0
    code, _ = import_all(tmp_path)
    assert code == 1 and "already imported" in capsys.readouterr().err


def test_missing_multiplier_or_last_trade_must_come_from_the_owner(tmp_path, capsys):
    out = tmp_path / "x.db"
    args = ["--definitions", str(definitions(tmp_path, multiplier="2147483647", expiration=False)),
            "--options", str(options(tmp_path)), "--underlying", str(underlying(tmp_path)), "--out", str(out)]
    # unit_of_measure_qty still says 100, so only the last trading time is missing
    assert import_databento.main(args) == 1
    captured = capsys.readouterr()
    assert "no last trading time" in captured.err and "nothing was written" in captured.err
    assert "importing option quotes" not in captured.out  # said before the long read of the quotes
    conn = eventlog.open_log(out)
    assert conn.execute("SELECT COUNT(*) FROM quotes").fetchone()[0] == 0 and not eventlog.recorder_events(conn)
    conn.close()
    # so the same files import once the owner gives the time, without --again and without counting any twice
    assert import_databento.main(args + ["--last-trade", "16:00"]) == 0
    conn = eventlog.open_log(out)
    assert conn.execute("SELECT COUNT(*) FROM quotes WHERE con_id != ?",
                        (dbn.contract_id("SPY stock"),)).fetchone()[0] == 2 * 1120


def test_wrong_files_are_explained(tmp_path, capsys):
    bad = tmp_path / "bad.csv"
    bad.write_text("a,b\n1,2\n")
    assert import_databento.main(["--definitions", str(definitions(tmp_path)), "--options", str(bad),
                                  "--underlying", str(underlying(tmp_path)), "--out", str(tmp_path / "o.db")]) == 1
    assert "no column ask_px_00, bid_px_00, instrument_id" in capsys.readouterr().err
    binary = tmp_path / "opts.dbn"
    binary.write_bytes(b"DBN")
    with pytest.raises(dbn.DatabentoError, match="Encoding: CSV"):
        list(dbn.read_quotes(binary))


def test_symbol_on_follows_an_id_reused_on_a_later_day():
    ids = {7: [(date(2026, 10, 1), "SPY   261001C00585000"), (date(2026, 10, 2), "SPY   261002P00580000")]}
    assert dbn.symbol_on(ids, 7, datetime(2026, 10, 1, 10, 0, tzinfo=ET)) == "SPY   261001C00585000"
    assert dbn.symbol_on(ids, 7, datetime(2026, 10, 2, 10, 0, tzinfo=ET)) == "SPY   261002P00580000"
    assert dbn.symbol_on(ids, 7, datetime(2026, 9, 30, 10, 0, tzinfo=ET)) is None and dbn.symbol_on(ids, 8, datetime(
        2026, 10, 1, 10, 0, tzinfo=ET)) is None


def test_a_download_split_by_day_and_compressed_imports_from_its_folder(tmp_path, capsys):
    zstandard = pytest.importorskip("zstandard")
    folder = tmp_path / "OPRA-20261001-ABC"
    folder.mkdir()
    for day in DAYS:  # as a batch download splits it, with its own extra files beside the data
        plain = write_csv(tmp_path / "day.csv", CBBO_HEADER, option_rows(days=[day]))
        (folder / f"opra-pillar-{day:%Y%m%d}.cbbo-1s.csv.zst").write_bytes(
            zstandard.ZstdCompressor().compress(plain.read_bytes()))
    for extra in ("metadata.json", "manifest.json", "symbology.csv", "condition.json"):
        (folder / extra).write_text("{}")
    code = import_databento.main(["--definitions", str(definitions(tmp_path)), "--options", str(folder),
                                  "--underlying", str(underlying(tmp_path)), "--out", str(tmp_path / "o.db")])
    printed = capsys.readouterr().out
    assert code == 0, printed
    assert "2026-10-02: 1,120 option quotes from 14 0DTE options" in printed and "symbology" not in printed
    assert "one a minute" not in printed


def test_one_quote_a_minute_is_pointed_out(tmp_path, capsys):
    path = write_csv(tmp_path / "m.csv", CBBO_HEADER, option_rows(step=60))
    assert import_databento.main(["--definitions", str(definitions(tmp_path)), "--options", str(path),
                                  "--underlying", str(underlying(tmp_path)), "--out", str(tmp_path / "o.db")]) == 0
    assert "multiple of 60" in capsys.readouterr().out


def test_binary_and_unreadable_compressed_files_are_explained(tmp_path, monkeypatch):
    packed = tmp_path / "opts.dbn.zst"
    packed.write_bytes(b"\x28\xb5\x2f\xfd")
    with pytest.raises(dbn.DatabentoError, match="Encoding: CSV"):
        list(dbn.read_quotes(packed))
    monkeypatch.setitem(sys.modules, "zstandard", None)  # as if the reader is not installed
    csv_zst = tmp_path / "opts.csv.zst"
    csv_zst.write_bytes(b"\x28\xb5\x2f\xfd")
    with pytest.raises(dbn.DatabentoError, match=r'pip install -e "\.\[databento\]"'):
        list(dbn.read_quotes(csv_zst))
    with pytest.raises(dbn.DatabentoError, match="no file"):
        dbn.files([tmp_path / "nowhere.csv"])


def test_an_imported_night_replays(tmp_path, write_config):
    import replay
    from conftest import values
    from core import config
    code, out = import_all(tmp_path)
    data = values(tmp_path)
    data["session"].update(entry_start="09:41", no_new_entries="09:58", flatten="10:05")
    cfg_path = write_config(data)
    loaded = config.load(cfg_path, "preview")

    class Hours:
        def hours(self, day):
            from core.market_hours import Hours as H
            return H(datetime.combine(day, time(9, 30), tzinfo=ET), datetime.combine(day, time(10, 20), tzinfo=ET))
    replay_out = eventlog.open_log(tmp_path / "r.db")
    loop = replay.replay(loaded.config, loaded.sha256, DAYS[0], eventlog.open_log(out), replay_out, Hours(), 60, 20)
    states = [d for _, k, d in eventlog.events_for(replay_out, DAYS[0], "preview") if k == "state"]
    assert states[0] == "pre_open → trading: entry start" and loop.session.state.value == "off"


def test_one_a_minute_quotes_are_fresh_when_decisions_fall_on_the_minute(tmp_path, write_config):
    """A sampled file stamps each quote exactly on the minute. A decision at that moment sees that moment's quotes
    (rule 4: at or before the decision time), not the previous minute's."""
    import replay
    from conftest import values
    from core import config
    from core.decision import rule as rules
    path = write_csv(tmp_path / "m.csv", CBBO_HEADER, option_rows(step=60))
    out = tmp_path / "m.db"
    assert import_databento.main(["--definitions", str(definitions(tmp_path)), "--options", str(path),
                                  "--underlying", str(underlying(tmp_path)), "--out", str(out)]) == 0
    data = values(tmp_path)
    data["session"].update(entry_start="09:41", no_new_entries="09:58", flatten="10:05")
    data["agent"].update(decision_interval_seconds=60, deadline_seconds=30)
    loaded = config.load(write_config(data), "preview")
    ages: list[float] = []

    class Watching(rules.StandAside):
        def decide(self, snapshot, underlying):
            ages.extend(o["age_seconds"] for o in snapshot["options"] if o["age_seconds"] is not None)
            return super().decide(snapshot, underlying)

    class Hours:
        def hours(self, day):
            from core.market_hours import Hours as H
            return H(datetime.combine(day, time(9, 30), tzinfo=ET), datetime.combine(day, time(10, 20), tzinfo=ET))
    replay.replay(loaded.config, loaded.sha256, DAYS[0], eventlog.open_log(out), eventlog.open_log(tmp_path / "r.db"),
                  Hours(), 60, 20, the_rule=Watching())
    assert ages and max(ages) == 0.0


# --- regression: files written by Databento's own encoder (tests/data/databento/make_fixtures.py, databento-dbn
# 0.73), as the portal writes them for the owner's three downloads: OPRA definitions, OPRA cbbo-1m, EQUS.MINI bbo-1s

FIXTURES = ROOT / "tests" / "data" / "databento"
NIGHT = date(2026, 10, 30)


def fixture(name: str, raw: bool = False) -> Path:
    return FIXTURES / f"{name}{'.raw' if raw else ''}.csv"


def header(path: Path) -> list[str]:
    return path.read_text().splitlines()[0].split(",")


def test_the_encoders_columns_are_the_ones_the_importer_reads():
    for raw in (False, True):
        assert header(fixture("opra-pillar-20261030.definition", raw)) == DEF_HEADER + ["symbol"]
        assert header(fixture("opra-pillar-20261030.cbbo-1m", raw)) == CBBO_HEADER + ["symbol"]
        assert header(fixture("equs-mini-20261030.bbo-1s", raw)) == [
            "ts_recv", "ts_event", "rtype", "publisher_id", "instrument_id", "side", "price", "size", "flags",
            "sequence", "bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00", "bid_ct_00", "ask_ct_00", "symbol"]


@pytest.mark.parametrize("raw", [False, True])
def test_opras_definitions_map_to_contracts_and_their_date_only_expiry_is_no_last_trading_time(raw):
    defs = dbn.read_definitions(fixture("opra-pillar-20261030.definition", raw), "SPY")
    assert len(defs) == 9
    d = defs["SPY   261030C00755000"]
    assert (d.underlying, d.expiry, d.right, d.strike, d.min_tick, d.multiplier) == (
        "SPY", NIGHT, "C", D("755"), D("0.01"), 100)  # multiplier from unit_of_measure_qty: contract_multiplier unset
    assert d.last_trade is None  # 2026-10-30T00:00:00Z is OPRA's date, not 20:00 ET the evening before
    assert defs["SPY   261102C00755000"].expiry == date(2026, 11, 2)
    ids = dbn.instrument_ids(fixture("opra-pillar-20261030.definition", raw), "SPY")
    assert ids[1703] == [(NIGHT, "SPY   261030C00755000")]


@pytest.mark.parametrize("raw", [False, True])
def test_cbbo_1m_rows_map_to_quotes_as_of_the_end_of_each_minute(raw):
    rows = list(dbn.read_quotes(fixture("opra-pillar-20261030.cbbo-1m", raw)))
    first = rows[0]
    assert (first.key, first.at, first.bid, first.ask, first.bid_size, first.ask_size) == (
        "SPY   261030C00754000", datetime(2026, 10, 30, 9, 31, tzinfo=ET), D("1.89"), D("1.91"), 25, 40)
    assert first.trade_at is None and first.last is None and first.last_size is None  # no trade: undefined
    traded = next(r for r in rows if r.key == "SPY   261030C00755000")
    assert (traded.trade_at, traded.last, traded.last_size) == (datetime(2026, 10, 30, 9, 30, 43, tzinfo=ET),
                                                                D("1.45"), 2)
    no_bid = next(r for r in rows if r.instrument_id == 1708 and r.at.minute == 34)
    assert no_bid.bid is None and no_bid.bid_size == 0 and no_bid.ask == D("1.49")  # the 757 put, one side only
    quiet = [r.at.minute for r in rows if r.instrument_id == 1702]
    assert quiet == [31, 32, 34, 35, 36]  # no change in minute 33: Databento wrote no row


def test_both_encodings_read_the_same():
    for name in ("opra-pillar-20261030.cbbo-1m", "equs-mini-20261030.bbo-1s"):
        assert list(dbn.read_quotes(fixture(name))) == list(dbn.read_quotes(fixture(name, raw=True)))
    assert dbn.read_definitions(fixture("opra-pillar-20261030.definition"), "SPY") == dbn.read_definitions(
        fixture("opra-pillar-20261030.definition", raw=True), "SPY")


def run_import(tmp_path, options: str, raw: bool = False, extra=()) -> int:
    return import_databento.main([
        "--definitions", str(fixture("opra-pillar-20261030.definition", raw)),
        "--options", str(fixture(options, raw)), "--underlying", str(fixture("equs-mini-20261030.bbo-1s", raw)),
        "--out", str(tmp_path / "databento.db"), *extra])


@pytest.mark.parametrize("options", ["opra-pillar-20261030.cbbo-1m", "opra-pillar-20261030.cbbo-1m.parent"])
@pytest.mark.parametrize("raw", [False, True])
def test_the_three_downloads_import_as_one_night(tmp_path, capsys, options, raw):
    """Whether the symbol column holds each option's OSI symbol or the parent's name, every row finds its option."""
    assert run_import(tmp_path, options, raw, ["--last-trade", "16:00"]) == 0, capsys.readouterr().err
    out = capsys.readouterr().out
    assert "2026-10-30: 47 option quotes from 8 0DTE options" in out  # 6 minutes × 8, less the quiet minute
    assert "421 SPY quotes. Skipped: 6 quotes of later expiries, 0 with no definition." in out
    conn = eventlog.open_log(tmp_path / "databento.db")
    contracts = conn.execute("SELECT strike, option_right, multiplier, last_trade_time, time_zone, min_tick FROM"
                             " contracts ORDER BY strike, option_right").fetchall()
    assert len(contracts) == 8 and set(c[2:] for c in contracts) == {("100", "16:00:00", "US/Eastern", 0.01)}
    at = lambda h, m, s=0, us=0: eventlog.micros(datetime(2026, 10, 30, h, m, s, us, tzinfo=ET))  # noqa: E731
    columns = "SELECT received_us, broker_us, bid, ask, bid_size, ask_size, last, last_size, trade_us, data_type FROM quotes"
    option = conn.execute(columns + " WHERE con_id = ? ORDER BY received_us LIMIT 1",
                          (dbn.contract_id("SPY   261030C00755000"),)).fetchone()
    # the quote as of the end of its minute; ts_event is the last trade's time, so it goes with the last trade
    assert option == (at(9, 31), None, 1.44, 1.46, 25.0, 40.0, 1.45, 2.0, at(9, 30, 43), 1)
    spy = conn.execute(columns + " WHERE con_id = ? ORDER BY received_us LIMIT 1",
                       (dbn.contract_id("SPY stock"),)).fetchone()
    assert spy == (at(9, 30), None, 755.99, 756.01, 300.0, 200.0, 756.0, 100.0, at(9, 29, 59, 600_000), 1)
    night = load_night(conn, NIGHT, "SPY")
    assert len(night.contracts) == 8 and night.quote_rows == 47 + 421 and not night.delayed


def test_without_the_last_trading_time_the_import_says_what_to_pass(tmp_path, capsys):
    assert run_import(tmp_path, "opra-pillar-20261030.cbbo-1m") == 1
    captured = capsys.readouterr()
    assert "of 9 SPY option definitions, 9 have no last trading time" in captured.err
    assert "--last-trade 16:00" in captured.err and "nothing was written" in captured.err
    assert "importing option quotes" not in captured.out  # before the hour-long read, not after it


def test_definitions_without_a_multiplier_stop_the_import_at_the_start(tmp_path, capsys):
    """The owner's real OPRA definitions (31 October) leave both contract_multiplier and unit_of_measure_qty empty."""
    text = fixture("opra-pillar-20261030.definition").read_text().splitlines()
    head = text[0].split(",")
    column = head.index("unit_of_measure_qty")
    rows = [",".join("" if n == column else v for n, v in enumerate(line.split(","))) for line in text[1:]]
    bare = tmp_path / "defs.csv"
    bare.write_text("\n".join([text[0], *rows]) + "\n")
    common = ["--options", str(fixture("opra-pillar-20261030.cbbo-1m")), "--underlying",
              str(fixture("equs-mini-20261030.bbo-1s")), "--out", str(tmp_path / "d.db"), "--last-trade", "16:00"]
    assert import_databento.main(["--definitions", str(bare), *common]) == 1
    captured = capsys.readouterr()
    assert "9 have no multiplier: pass --multiplier" in captured.err and "--multiplier 100" in captured.err
    assert "importing option quotes" not in captured.out
    assert import_databento.main(["--definitions", str(bare), *common, "--multiplier", "100"]) == 0
    conn = eventlog.open_log(tmp_path / "d.db")
    assert {r[0] for r in conn.execute("SELECT multiplier FROM contracts")} == {"100"}


def test_definitions_without_a_tick_need_it_from_the_owner(tmp_path, capsys):
    """Without a tick every replayed night would refuse to trade (one tick a night, rule 2), so the import asks."""
    text = fixture("opra-pillar-20261030.definition").read_text().splitlines()
    column = text[0].split(",").index("min_price_increment")
    bare = tmp_path / "defs.csv"
    bare.write_text("\n".join([text[0]] + [",".join("" if n == column else v for n, v in enumerate(line.split(",")))
                                           for line in text[1:]]) + "\n")
    common = ["--definitions", str(bare), "--options", str(fixture("opra-pillar-20261030.cbbo-1m")), "--underlying",
              str(fixture("equs-mini-20261030.bbo-1s")), "--out", str(tmp_path / "d.db"), "--last-trade", "16:00"]
    assert import_databento.main(common) == 1
    captured = capsys.readouterr()
    assert "9 have no tick size: pass --tick (SPY's options trade in steps of 0.01: --tick 0.01)" in captured.err
    assert "importing option quotes" not in captured.out
    assert import_databento.main(common + ["--tick", "0.01"]) == 0
    conn = eventlog.open_log(tmp_path / "d.db")
    assert {r[0] for r in conn.execute("SELECT min_tick FROM contracts")} == {0.01}
    assert load_night(conn, NIGHT, "SPY").contracts[0].min_tick == 0.01


def test_an_early_close_ends_the_options_trading_too(tmp_path):
    conn = eventlog.open_log(tmp_path / "out.db")
    defs = dbn.read_definitions(fixture("opra-pillar-20261030.definition"), "SPY")
    importer = import_databento.Importer(conn, defs, {}, "SPY", None, time(16, 0), lambda day: time(13, 0))
    importer.options(fixture("opra-pillar-20261030.cbbo-1m"))
    importer.contracts()
    assert {r[0] for r in conn.execute("SELECT last_trade_time FROM contracts")} == {"13:00:00"}


def test_a_stub_quote_outside_the_session_does_not_stop_the_night(tmp_path, write_config):
    """Databento's SPY files run 04:00-20:00 ET; with few venues open a quote can sit far from every strike (the
    owner's bench, 31 October). The band stays where it was, the night goes on, and the log says how many."""
    import replay
    from conftest import values
    from core import config
    code, out = import_all(tmp_path)
    source = eventlog.open_log(out)
    late = datetime.combine(DAYS[0], time(10, 15), tzinfo=ET)
    after = datetime.combine(DAYS[0], time(10, 30), tzinfo=ET)  # after this test's 10:20 close: not the night's
    eventlog.append_quote_rows(source, [(eventlog.micros(at), None, dbn.contract_id("SPY stock"), 0.01, 999.0,
                                         1.0, 1.0, None, None, 1, None) for at in (late, after)])
    source.commit()
    data = values(tmp_path)
    data["session"].update(entry_start="09:41", no_new_entries="09:58", flatten="10:05")
    loaded = config.load(write_config(data), "preview")

    class Hours:
        def hours(self, day):
            from core.market_hours import Hours as H
            return H(datetime.combine(day, time(9, 30), tzinfo=ET), datetime.combine(day, time(10, 20), tzinfo=ET))
    replay_out = eventlog.open_log(tmp_path / "r.db")
    loop = replay.replay(loaded.config, loaded.sha256, DAYS[0], source, replay_out, Hours(), 60, 20)
    assert loop.session.state.value == "off"
    band = [d for _, k, d in eventlog.events_for(replay_out, DAYS[0], "preview") if k == "band"]
    assert band == ["1 SPY quotes had no strikes near them (1 during the session); the band stayed where it was. "
                    "First: 0.01/999.0 at 10:15:00 ET: no strikes within the band around 499.50"]
