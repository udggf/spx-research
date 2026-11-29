"""Bridge 3: a delayed night's delay measured from its own exchange trade times, and quotes moved back by it."""
from datetime import date, datetime, timedelta, timezone

import pytest

import record
import replay
from adapters.broker import Batch, Quote
from adapters.replay import batches, first_arrival
from conftest import values
from core import config, delay, eventlog, report
from core.clock import ET, ManualClock
from core.market_hours import Xnys
from test_recorder import FakeMarketData, SPY
from test_study import Session, contracts, et, option_quotes, true_spot

DAY = date(2026, 11, 2)
LATE = timedelta(minutes=15)


def us(t):
    return eventlog.micros(t)


def test_the_delay_is_the_median_of_each_minutes_smallest_gap():
    pairs = []
    for minute in range(40):
        arrival = et(10, 0) + timedelta(minutes=minute)
        pairs += [(us(arrival), us(arrival - LATE - timedelta(seconds=s))) for s in (0.4, 7, 30)]  # older trades
    assert delay.measure(pairs) == timedelta(minutes=15, seconds=0.4)
    assert delay.label(delay.measure(pairs)) == "15 min 00 s"
    assert delay.measure(pairs[:29 * 3]) is None  # under 30 minutes: not measured, never guessed
    assert delay.measure([(1, None), (5, 9)]) is None  # no trade time, or one after the arrival: ignored


def record_delayed_night(conn, end=et(10, 4)):
    """Every quote 15 minutes late, as once the options go delayed too, each with the exchange's trade time."""
    eventlog.append_contracts(conn, contracts(), et(9, 29))
    t = et(9, 29)
    while t <= end:
        s = true_spot(t)
        quotes = [Quote(q.con_id, None, q.bid, q.ask, 10, 10, None, None, 3, trade_time=t)
                  for q in option_quotes(t)]
        quotes.append(Quote(SPY, None, s - 0.01, s + 0.01, 100, 100, None, None, 3, trade_time=t))
        eventlog.append_quotes(conn, quotes, t + LATE)
        t += timedelta(seconds=30)


def test_shifted_batches_put_each_delayed_quote_at_its_true_time(tmp_path):
    conn = eventlog.open_log(tmp_path / "night.db")
    record_delayed_night(conn, end=et(9, 31))
    eventlog.append_quotes(conn, [Quote(SPY, None, 1.0, 1.1, 1, 1, None, None, 1)], et(9, 44, 45))  # a live one
    plain = [at for at, _ in batches(conn, DAY)]
    shifted = [at for at, _ in batches(conn, DAY, LATE)]
    assert plain[0] == et(9, 44) and shifted[0] == et(9, 29) and first_arrival(conn, DAY, LATE) == et(9, 29)
    assert shifted == sorted(shifted) and et(9, 44, 45) in shifted  # the live quote stays where it was


def test_a_delayed_night_replayed_on_true_time(tmp_path, write_config):
    data = values(tmp_path)
    data["session"].update(entry_start="09:41", no_new_entries="09:47", flatten="09:50")
    loaded = config.load(write_config(data), "preview")
    source = eventlog.open_log(tmp_path / "night.db")
    record_delayed_night(source)
    measured = replay.measured_delay(source, DAY)
    assert measured == LATE

    def trading_starts(shift, name):
        out = eventlog.open_log(tmp_path / f"{name}.db")
        replay.replay(loaded.config, loaded.sha256, DAY, source, out, Session(et(10, 5)), 60, 20,
                      delayed_shift=shift)
        at = next(at for at, kind, detail in eventlog.events_for(out, DAY, "preview")
                  if kind == "state" and detail.startswith("pre_open → trading"))
        return datetime.fromisoformat(at), report.night(out, DAY, "preview")
    shifted_at, text = trading_starts(measured, "shifted")
    plain_at, _ = trading_starts(None, "plain")
    assert shifted_at == et(9, 41)  # the entry start meets the 09:41 prices
    assert plain_at == et(9, 44)  # unshifted, nothing arrives before 09:44, and the schedule runs 15 minutes ahead
    assert "DELAYED QUOTES SHIFTED back 15 min 00 s" in text


def test_a_night_with_no_trade_times_is_not_shifted_by_a_guess(tmp_path):
    conn = eventlog.open_log(tmp_path / "old.db")
    eventlog.append_contracts(conn, contracts(), et(9, 29))
    eventlog.append_quotes(conn, [Quote(SPY, None, 1.0, 1.1, 1, 1, None, None, 3)], et(9, 44))
    with pytest.raises(replay.ReplayError, match="give --delay-seconds"):
        replay.measured_delay(conn, DAY)


class DelayedFeed(FakeMarketData):
    """A delayed SPY quote every second, 15 minutes late, with its trade time."""

    def wait(self, seconds):
        self.clock.advance(timedelta(seconds=seconds))
        now = self.clock.now()
        return Batch([Quote(SPY, None, 585.0, 585.02, 1, 1, None, None, 3, trade_time=now - LATE)], [])


def test_on_delayed_data_the_recorder_stays_on_for_the_delay_after_the_close(tmp_path, write_config, capsys):
    clock = ManualClock(datetime(2026, 11, 2, 15, 15, tzinfo=ET))
    data = values(tmp_path)
    data["data"]["market_data_type"] = "delayed"
    summary = record.run("preview", write_config(data), clock, Xnys(), lambda cfg: DelayedFeed(clock), "v-test")
    assert summary.endswith("–16:15 ET")
    assert clock.now() >= datetime(2026, 11, 2, 16, 15, tzinfo=ET)
    conn = eventlog.open_log(tmp_path / "eventlog.db")
    after = [d for _, k, d in eventlog.recorder_events(conn) if k == "after_close"]
    assert after == ["delayed feed 15 min 00 s behind: recording until 16:15:00 ET"]
    assert "the delayed feed runs 15 min 00 s behind; recording until 16:15 ET" in capsys.readouterr().out
