from datetime import date, datetime, time, timedelta, timezone
from decimal import Decimal

import pytest

import record
from adapters.broker import Batch, BrokerDisconnected, OptionContract, Quote
from conftest import values
from core import config, eventlog
from core.clock import ET, ManualClock
from core.market_hours import Xnys
from core.recorder import Recorder, RecorderError

SPY = 756733
DAY = date(2026, 11, 2)
DATA = config.Data(market_data_type="real_time", strike_band_half_width=Decimal("4.5"), recentre_move=Decimal("1.25"), max_market_data_lines=41,
                   record_from=time(7, 30))


def _contracts(strikes=range(580, 591)):
    return [
        OptionContract(con_id=10_000 + s * 10 + (1 if r == "C" else 2), symbol="SPY", expiry="20261102",
                       strike=float(s), right=r, trading_class="SPY", multiplier="100",
                       last_trade_time="16:00:00", time_zone="US/Eastern")
        for s in strikes for r in ("C", "P")
    ]


def _spy(bid, ask, data_type=1):
    return Quote(con_id=SPY, broker_time=datetime(2026, 11, 2, 15, 0, tzinfo=timezone.utc), bid=bid, ask=ask,
                 bid_size=100.0, ask_size=200.0, last=None, last_size=None, data_type=data_type)


class FakeMarketData:
    """Delivers one scripted batch per wait and moves the clock by the time waited."""

    def __init__(self, clock, script=(), contracts=None, kind="paper"):
        self.clock = clock
        self.script = list(script)
        self.contracts = _contracts() if contracts is None else contracts
        self.kind = kind
        self.subscribed: set[int] = set()
        self.most_lines = 0
        self.connected = self.closed = False
        self.fail_after = None

    def connect(self):
        self.connected = True

    def account_kind(self):
        return self.kind

    def underlying(self, symbol):
        return SPY

    def options_expiring(self, symbol, expiry):
        return self.contracts

    def subscribe(self, con_id):
        self.subscribed.add(con_id)
        self.most_lines = max(self.most_lines, len(self.subscribed))

    def unsubscribe(self, con_id):
        self.subscribed.discard(con_id)

    def wait(self, seconds):
        self.clock.advance(timedelta(seconds=seconds))
        if self.fail_after is not None and self.clock.now() >= self.fail_after:
            raise BrokerDisconnected("IB Gateway connection lost")
        return self.script.pop(0) if self.script else Batch([], [])

    def close(self):
        self.closed = True


def _recorder(tmp_path, script, data=DATA, contracts=None):
    clock = ManualClock(datetime(2026, 11, 2, 10, 0, tzinfo=ET))
    source = FakeMarketData(clock, script, contracts)
    conn = eventlog.open_log(tmp_path / "log.db")
    return Recorder(source, conn, clock, "SPY", data, DAY), source, conn


def _options_streamed(source):
    return sorted({c.strike for c in _contracts() if c.con_id in source.subscribed})


def test_places_the_band_on_the_first_real_time_spot(tmp_path):
    rec, source, conn = _recorder(tmp_path, [Batch([_spy(585.0, 585.02)], [])])
    rec.setup()
    assert source.subscribed == {SPY}
    rec.step()
    assert _options_streamed(source) == [float(s) for s in range(581, 590)]
    assert len(source.subscribed) == 1 + 18
    assert rec.rows == 1
    assert conn.execute("SELECT COUNT(*) FROM contracts").fetchone()[0] == 22


def test_moves_the_band_past_the_recentre_distance_without_exceeding_the_lines(tmp_path):
    exact = config.Data(market_data_type="real_time", strike_band_half_width=Decimal("4.5"), recentre_move=Decimal("1.25"),
                        max_market_data_lines=19, record_from=time(7, 30))  # exactly the first band: SPY plus 18 options
    rec, source, _ = _recorder(tmp_path, [
        Batch([_spy(585.0, 585.02)], []),
        Batch([_spy(586.0, 586.02)], []),   # 0.99 from the centre: stays
        Batch([_spy(586.5, 586.52)], []),   # 1.50 from the centre: moves
    ], data=exact)
    rec.setup()
    rec.step()
    rec.step()
    assert _options_streamed(source) == [float(s) for s in range(581, 590)]
    rec.step()
    assert _options_streamed(source) == [float(s) for s in range(583, 591)]
    assert source.most_lines <= 19


def test_records_every_quote_including_options(tmp_path):
    option = Quote(con_id=_contracts()[10].con_id, broker_time=None, bid=1.2, ask=1.25, bid_size=5.0,
                   ask_size=7.0, last=1.22, last_size=1.0, data_type=1)
    rec, _, conn = _recorder(tmp_path, [Batch([_spy(585.0, 585.02), option], [])])
    rec.setup()
    rec.step()
    rows = conn.execute("SELECT con_id, bid, ask, broker_us FROM quotes ORDER BY id").fetchall()
    assert rows == [(SPY, 585.0, 585.02, eventlog.micros(datetime(2026, 11, 2, 15, 0, tzinfo=timezone.utc))),
                    (option.con_id, 1.2, 1.25, None)]


def test_no_band_from_delayed_or_unusable_quotes(tmp_path):
    rec, source, conn = _recorder(tmp_path, [
        Batch([_spy(585.0, 585.02, data_type=3)], []),
        Batch([_spy(585.02, 585.0)], []),  # crossed
    ])
    rec.setup()
    rec.step()
    rec.step()
    assert source.subscribed == {SPY}
    kinds = [kind for _, kind, detail in eventlog.recorder_events(conn) if kind == "data_type"]
    assert kinds == ["data_type", "data_type"]  # delayed seen, then back to real-time


def test_too_many_lines_stops_the_recorder(tmp_path):
    small = config.Data(market_data_type="real_time", strike_band_half_width=Decimal("4.5"), recentre_move=Decimal("1.25"),
                        max_market_data_lines=10, record_from=time(7, 30))
    rec, _, _ = _recorder(tmp_path, [Batch([_spy(585.0, 585.02)], [])], data=small)
    rec.setup()
    with pytest.raises(RecorderError, match="needs 19 market-data lines and the limit is 10"):
        rec.step()


def test_no_options_today_stops_the_recorder(tmp_path):
    rec, _, _ = _recorder(tmp_path, [], contracts=[])
    with pytest.raises(RecorderError, match="no SPY options expiring 2026-11-02"):
        rec.setup()


def test_spot_outside_every_strike_stops_the_recorder(tmp_path):
    rec, _, _ = _recorder(tmp_path, [Batch([_spy(700.0, 700.02)], [])])
    rec.setup()
    with pytest.raises(RecorderError, match="SPY: no strikes within the band"):
        rec.step()


def test_broker_notices_are_logged(tmp_path):
    rec, _, conn = _recorder(tmp_path, [Batch([], ["2104: Market data farm connection is OK"])])
    rec.setup()
    rec.step()
    assert ("broker", "2104: Market data farm connection is OK") in [(k, d) for _, k, d in eventlog.recorder_events(conn)]


def test_stop_unsubscribes_everything(tmp_path):
    rec, source, conn = _recorder(tmp_path, [Batch([_spy(585.0, 585.02)], [])])
    rec.setup()
    rec.step()
    rec.stop()
    assert source.subscribed == set()
    assert eventlog.recorder_events(conn)[-1][1:] == ("stopped", "1 quote rows")


# record.py


def _run(write_config, tmp_path, start, kind="paper", env="preview", fail_after=None, record_from=None):
    clock = ManualClock(start)
    sources = []

    def source_for(cfg):
        source = FakeMarketData(clock, [Batch([_spy(585.0, 585.02)], [])], kind=kind)
        source.fail_after = fail_after
        sources.append(source)
        return source

    data = values(tmp_path)
    data["mode"] = env
    if record_from is not None:
        data["data"]["record_from"] = record_from
    summary = record.run(env, write_config(data, name=f"{env}.yaml"), clock, Xnys(), source_for, "v-test (abc)")
    return summary, sources, clock


def test_records_from_the_open_to_the_close(write_config, tmp_path):
    summary, (source,), clock = _run(write_config, tmp_path, datetime(2026, 11, 2, 15, 59, 50, tzinfo=ET))
    assert clock.now() >= datetime(2026, 11, 2, 16, 0, tzinfo=ET)
    assert summary.startswith("2026-11-02: recorded 1 quote rows")
    assert source.subscribed == set() and source.closed
    events = [k for _, k, _ in eventlog.recorder_events(eventlog.open_log(tmp_path / "eventlog.db"))]
    assert events[0] == "started" and events[-1] == "stopped"


@pytest.mark.parametrize(("record_from", "first"), [("07:30", (7, 30)), ("10:00", (9, 30))])
def test_waits_for_the_owners_start_or_the_open_whichever_comes_first(write_config, tmp_path, record_from, first):
    """The owner's choice (30 October): record the options' pre-market session too, from data.record_from."""
    clock_start = datetime(2026, 11, 2, first[0], first[1], tzinfo=ET) - timedelta(seconds=3)
    _, (source,), _ = _run(write_config, tmp_path, clock_start, record_from=record_from)
    conn = eventlog.open_log(tmp_path / "eventlog.db")
    subscribed_at = [at for at, kind, _ in eventlog.recorder_events(conn) if kind == "subscribed"]
    assert datetime.fromisoformat(subscribed_at[0]) >= datetime(2026, 11, 2, *first, tzinfo=ET)


@pytest.mark.parametrize(
    ("start", "message"),
    [(datetime(2026, 11, 26, 9, 0, tzinfo=ET), "not a trading session"),
     (datetime(2026, 11, 27, 13, 5, tzinfo=ET), "after the 13:00 ET close")],
)
def test_no_session_means_no_connection(write_config, tmp_path, start, message):
    summary, sources, _ = _run(write_config, tmp_path, start)
    assert message in summary
    assert sources == []


def test_preview_refuses_a_live_account(write_config, tmp_path):
    with pytest.raises(RecorderError, match="reached a live account; it must be paper"):
        _run(write_config, tmp_path, datetime(2026, 11, 2, 15, 59, 50, tzinfo=ET), kind="live")
    events = eventlog.recorder_events(eventlog.open_log(tmp_path / "eventlog.db"))
    assert events[-1][1] == "failed"


def test_prod_refuses_a_paper_account(write_config, tmp_path):
    with pytest.raises(RecorderError, match="reached a paper account; it must be live"):
        _run(write_config, tmp_path, datetime(2026, 11, 2, 15, 59, 50, tzinfo=ET), kind="paper", env="prod")


def test_a_lost_connection_is_logged_and_raised(write_config, tmp_path):
    start = datetime(2026, 11, 2, 15, 59, 50, tzinfo=ET)
    with pytest.raises(BrokerDisconnected):
        _run(write_config, tmp_path, start, fail_after=start + timedelta(seconds=3))
    kinds = [k for _, k, _ in eventlog.recorder_events(eventlog.open_log(tmp_path / "eventlog.db"))]
    assert "failed" in kinds and kinds[-1] == "stopped"


# record.py --summary


def test_summary_of_the_latest_night(write_config, tmp_path):
    _run(write_config, tmp_path, datetime(2026, 11, 2, 15, 59, 50, tzinfo=ET))
    text = record.summary(tmp_path / "eventlog.db")
    assert text.startswith("Recorder, 2026-11-02 (ET):")
    assert "started" in text and "stopped" in text
    assert "Quotes: 1 rows from 1 contracts (real-time 1)." in text
    assert "not real-time" not in text


def test_summary_flags_delayed_data(tmp_path):
    rec, _, conn = _recorder(tmp_path, [Batch([_spy(585.0, 585.02, data_type=3)], [])])
    rec.setup()
    rec.step()
    conn.close()
    text = record.summary(tmp_path / "log.db")
    assert "delayed 1" in text and "not real-time" in text


def test_summary_before_anything_is_recorded(tmp_path):
    assert "nothing has been recorded" in record.summary(tmp_path / "absent.db")
    eventlog.open_log(tmp_path / "empty.db").close()
    assert "no recorder events yet" in record.summary(tmp_path / "empty.db")


def test_summary_command_reads_the_config(write_config, tmp_path, capsys):
    data = values(tmp_path)
    path = write_config(data)
    _run(write_config, tmp_path, datetime(2026, 11, 2, 15, 59, 50, tzinfo=ET))
    assert record.main(["--env", "preview", "--config", str(path), "--summary"]) == 0
    assert "Recorder, 2026-11-02 (ET):" in capsys.readouterr().out


# record.py: reconnecting until the close


def test_reconnects_after_a_lost_connection_until_the_close(write_config, tmp_path, capsys):
    clock = ManualClock(datetime(2026, 11, 2, 15, 57, 0, tzinfo=ET))  # the retry comes before the 16:00 close
    attempts = []

    def source_for(cfg):
        source = FakeMarketData(clock, [Batch([_spy(585.0, 585.02)], [])])
        if not attempts:  # the first connection drops after a few seconds
            source.fail_after = clock.now() + timedelta(seconds=3)
        attempts.append(source)
        return source

    summary = record.run_until_close(
        "preview", write_config(), clock, Xnys(), source_for, "v-test",
        sleep=lambda s: clock.advance(timedelta(seconds=s)),
    )
    assert len(attempts) == 2
    assert summary.startswith("2026-11-02: recorded")
    kinds = [k for _, k, _ in eventlog.recorder_events(eventlog.open_log(tmp_path / "eventlog.db"))]
    assert kinds.count("started") == 2 and "failed" in kinds and kinds[-1] == "stopped"
    assert "retrying in 60 s" in capsys.readouterr().err


def test_stops_retrying_once_the_session_is_over(write_config, tmp_path):
    clock = ManualClock(datetime(2026, 11, 2, 15, 59, 30, tzinfo=ET))
    attempts = []

    def source_for(cfg):
        source = FakeMarketData(clock)
        source.fail_after = clock.now()  # the gateway never answers
        attempts.append(source)
        return source

    summary = record.run_until_close(
        "preview", write_config(), clock, Xnys(), source_for, "v-test",
        sleep=lambda s: clock.advance(timedelta(seconds=s)),
    )
    assert "after the 16:00 ET close" in summary
    assert len(attempts) == 1


def test_other_problems_are_not_retried(write_config, tmp_path):
    clock = ManualClock(datetime(2026, 11, 2, 15, 59, 50, tzinfo=ET))
    with pytest.raises(RecorderError, match="it must be paper"):
        record.run_until_close(
            "preview", write_config(), clock, Xnys(), lambda cfg: FakeMarketData(clock, kind="live"), "v-test",
            sleep=lambda s: pytest.fail("must not retry"),
        )


# Delayed data, by the owner's choice: recorded and labelled, never mistaken for real-time.

DELAYED = config.Data(market_data_type="delayed", strike_band_half_width=Decimal("4.5"),
                      recentre_move=Decimal("1.25"), max_market_data_lines=41, record_from=time(7, 30))


def test_delayed_mode_places_the_band_from_delayed_quotes(tmp_path):
    rec, source, conn = _recorder(tmp_path, [Batch([_spy(585.0, 585.02, data_type=3)], [])], data=DELAYED)
    rec.setup()
    rec.step()
    assert _options_streamed(source) == [float(s) for s in range(581, 590)]
    assert conn.execute("SELECT DISTINCT data_type FROM quotes").fetchall() == [(3,)]
    assert not [k for _, k, _ in eventlog.recorder_events(conn) if k == "data_type"]


def test_delayed_mode_follows_a_real_time_underlying_and_says_so(tmp_path):
    # better than asked: the night is recorded, and the log says the type was not the one asked for (30 October:
    # the account still streamed options real-time after its subscriptions were cancelled)
    rec, source, conn = _recorder(tmp_path, [Batch([_spy(585.0, 585.02, data_type=1)], [])], data=DELAYED)
    rec.setup()
    rec.step()
    assert _options_streamed(source) == [float(s) for s in range(581, 590)]
    details = [d for _, k, d in eventlog.recorder_events(conn) if k == "data_type"]
    assert details and "expected 3: delayed" in details[0]


def test_delayed_mode_never_follows_a_frozen_underlying(tmp_path):
    rec, source, conn = _recorder(tmp_path, [Batch([_spy(585.0, 585.02, data_type=4)], [])], data=DELAYED)
    rec.setup()
    rec.step()
    assert source.subscribed == {SPY}  # a frozen price is no spot to centre the band on


def test_summary_of_a_night_with_real_time_options_and_a_delayed_underlying(tmp_path):
    from adapters.broker import Quote as Q
    options = [c for c in _contracts() if 584 <= c.strike <= 586]
    quotes = [Q(con_id=c.con_id, broker_time=None, bid=1.0, ask=1.1, bid_size=1.0, ask_size=1.0, last=None,
                last_size=None, data_type=1) for c in options]
    rec, _, conn = _recorder(tmp_path, [Batch([_spy(585.0, 585.02, data_type=3)], []), Batch(quotes, [])],
                             data=DELAYED)
    rec.setup()
    rec.step()
    rec.step()
    conn.close()
    text = record.summary(tmp_path / "log.db", expected_type=3)
    assert f"data_type   {len(options)} contracts: data type 1 (expected 3: delayed)" in text  # one line, not six
    assert text.count("data_type") == 1
    assert "Real-time quotes from 6 contracts and delayed from 1" in text and "out of step" in text
    assert "check the market-data subscription" not in text


def test_summary_explains_delayed_data(tmp_path):
    rec, _, conn = _recorder(tmp_path, [Batch([_spy(585.0, 585.02, data_type=3)], [])], data=DELAYED)
    rec.setup()
    rec.step()
    conn.close()
    text = record.summary(tmp_path / "log.db", expected_type=3)
    assert "delayed 1" in text
    assert "15 minutes behind" in text and "never used for a trading decision" in text
    assert "check the market-data subscription" not in text



def test_the_recorder_says_it_is_waiting_then_recording(write_config, tmp_path, capsys):
    """The owner saw a silent window before the open and thought it was stuck (30 October)."""
    _run(write_config, tmp_path, datetime(2026, 11, 2, 7, 29, 55, tzinfo=ET), record_from="07:30")
    printed = capsys.readouterr().out
    assert ("RECORDER (preview): connected to a paper account; waiting for the pre-open start (data.record_from) at "
            "07:30 ET (22:30 Brisbane). Leave this window open.") in printed
    assert "RECORDER (preview): recording until the 16:00 ET close (07:00 Brisbane)." in printed


def test_the_console_gets_one_line_per_kind_of_ibkr_notice(tmp_path):
    # 30 October: 60 identical 10091 lines, one per option, filled the owner's window
    notices = [f"10091: Part of requested market data requires additional subscription for API. reqId {n}"
               for n in range(3)]
    script = [Batch([_spy(585.0, 585.02)], notices),
              Batch([], ["1100: Connectivity between IBKR and Trader Workstation has been lost.", notices[0]]),
              Batch([], ["1100: Connectivity between IBKR and Trader Workstation has been lost."])]
    clock = ManualClock(datetime(2026, 11, 2, 10, 0, tzinfo=ET))
    conn = eventlog.open_log(tmp_path / "log.db")
    said, heard = [], []
    rec = Recorder(FakeMarketData(clock, script), conn, clock, "SPY", DATA, DAY, say=said.append)
    rec.on_notices = lambda batch, at: heard.append(batch)
    rec.setup()
    for _ in script:
        rec.step()
    assert said == ["IBKR notice 10091: Part of requested market data requires additional subscription for API."
                    " reqId 0 (any more like it go to the log only)",
                    "IBKR notice 1100: Connectivity between IBKR and Trader Workstation has been lost.",
                    "IBKR notice 1100: Connectivity between IBKR and Trader Workstation has been lost."]
    assert len([d for _, k, d in eventlog.recorder_events(conn) if k == "broker"]) == 6  # every one in the log
    assert len(heard) == 3
