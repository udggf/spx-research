"""The night study and SPY's price from its options (the strategy review's recommendations 1 and 2)."""
from datetime import date, datetime, timedelta
from decimal import Decimal as D

import pytest

import replay
from adapters.broker import OptionContract, Quote
from core import config, eventlog, report, study
from core.clock import ET
from core.market_hours import Hours
from core.parity import ParitySpot
from tools import night_study

DAY = date(2026, 11, 2)
SPY = 756733
STRIKES = (584, 585, 586, 587)


def et(h, m, s=0):
    return datetime(2026, 11, 2, h, m, s, tzinfo=ET)


class Session:
    def __init__(self, close):
        self.close = close

    def hours(self, day):
        return Hours(et(9, 30), self.close)


def contracts():
    return [OptionContract(k * 10 + (1 if r == "C" else 2), "SPY", "20261102", float(k), r, "SPY", "100", "16:00:00",
                           "US/Eastern", 0.01) for k in STRIKES for r in ("C", "P")]


def true_spot(t):
    return 585.0 + 0.01 * (t - et(9, 30)).total_seconds() / 60  # SPY rises a cent a minute


def option_quotes(t):
    s, out = true_spot(t), []
    for c in contracts():
        value = max(s - c.strike, 0) if c.right == "C" else max(c.strike - s, 0)
        value += max(0.30 - 0.08 * abs(c.strike - s), 0.05)  # the same time value for a strike's call and put
        out.append(Quote(c.con_id, None, round(value - 0.01, 2), round(value + 0.01, 2), 10, 10, None, None, 1))
    return out


def record(conn, end, spy_lag=timedelta(minutes=15), spy_type=3, start=et(9, 29)):
    """Options real-time; SPY's own quotes `spy_lag` late, as on 30 October."""
    eventlog.append_contracts(conn, contracts(), start)
    t = start
    while t <= end:
        s = true_spot(t - spy_lag)
        eventlog.append_quotes(conn, option_quotes(t) + [Quote(SPY, None, s - 0.01, s + 0.01, 100, 100, None, None,
                                                                 spy_type)], t)
        t += timedelta(seconds=30)


def test_spys_price_comes_from_the_pair_nearest_the_money():
    p = ParitySpot(contracts(), 9)
    p.update([Quote(5851, None, 1.20, 1.22, 1, 1, None, None, 1), Quote(5852, None, 0.70, 0.72, 1, 1, None, None, 1),
              Quote(5841, None, 2.00, 2.10, 1, 1, None, None, 1), Quote(5842, None, 0.30, 0.40, 1, 1, None, None, 1)],
             et(10, 0))
    assert p.spot(et(10, 0, 5)) == (585.48, 585.5, 585.52)  # 585 + 1.20 − 0.72 ... 585 + 1.22 − 0.70
    assert p.spot(et(10, 0, 10)) is None  # 10 s old: past the owner's 9 s
    p.update([Quote(5851, None, 1.20, 1.22, 1, 1, None, None, 3)], et(10, 1))
    p.update([Quote(5852, None, 0.70, 0.72, 1, 1, None, None, 1)], et(10, 1))
    assert p.spot(et(10, 1)) is None  # a delayed call is no real-time price
    assert ParitySpot(contracts(), 9, real_time_only=False).spot(et(10, 1)) is None  # nothing else quoted at 10:01


def test_the_study_finds_spys_lag_the_spreads_and_the_cost_of_a_spread(tmp_path):
    conn = eventlog.open_log(tmp_path / "night.db")
    record(conn, et(11, 0))
    text = study.night(conn, DAY, "SPY", Session(et(11, 0)), 9, D("0.65"))
    assert "recorded (delayed): open 584.86" in text  # 15 minutes behind: 585 − 0.15 at 09:31 + ...
    assert "from the real-time options: open 585.01" in text
    assert "the recorded SPY matched the options' price 15 minutes earlier (mean gap 0.000" in text
    assert "it came about 15 minutes late" in text
    assert "$0–1         $0.020" in text  # every quote here is two cents wide
    row = next(line for line in text.splitlines() if line.startswith("  09:30"))
    cells = row.split()
    mid, far, friction = float(cells[1]), float(cells[2]), cells[3]
    assert far == pytest.approx(mid + 0.02, abs=0.006)  # a cent above the mid on each leg
    assert friction == f"{(4 * 0.65 + 2 * (far - mid) * 100) / (far * 100):.1%}"
    assert "never evidence about a strategy" in text  # SPY was delayed


def test_the_study_command_needs_a_commission_and_reads_the_config(tmp_path, write_config, capsys):
    path = write_config()
    cfg = config.load(path, "preview").config
    record(eventlog.open_log(cfg.eventlog), et(10, 0))
    assert night_study.main(["--env", "preview", "--day", "2026-11-02", "--config", str(path), "--commission", "0.65"],
                            hours=Session(et(10, 0))) == 0
    assert capsys.readouterr().out.startswith("Night study, 2026-11-02 (ET), SPY:")
    with pytest.raises(SystemExit):
        night_study.main(["--env", "preview", "--day", "2026-11-02", "--config", str(path)])  # no commission


def test_a_replay_can_take_spys_price_from_the_options(tmp_path, write_config):
    data = __import__("conftest").values(tmp_path)
    data["session"].update(entry_start="09:41", no_new_entries="09:47", flatten="09:50")
    loaded = config.load(write_config(data), "preview")
    source = eventlog.open_log(tmp_path / "night.db")
    record(source, et(10, 4))
    out = eventlog.open_log(tmp_path / "out.db")
    loop = replay.replay(loaded.config, loaded.sha256, DAY, source, out, Session(et(10, 5)), 60, 20,
                         spot_from_options=True)
    assert float(loop.market.underlying_mid()) == pytest.approx(true_spot(et(10, 4)))  # today's, not 15 minutes old
    text = report.night(out, DAY, "preview")
    assert "SPY'S PRICE DERIVED from the real-time option quotes" in text
    plain = replay.replay(loaded.config, loaded.sha256, DAY, source, eventlog.open_log(tmp_path / "plain.db"),
                          Session(et(10, 5)), 60, 20)
    assert float(plain.market.underlying_mid()) == pytest.approx(true_spot(et(10, 4) - timedelta(minutes=15)))


def test_one_line_per_night(tmp_path, write_config, capsys):
    path = write_config()
    cfg = config.load(path, "preview").config
    conn = eventlog.open_log(cfg.eventlog)
    record(conn, et(10, 30))
    assert night_study.main(["--env", "preview", "--all", "--config", str(path), "--commission", "0.65"],
                            hours=Session(et(10, 30))) == 0
    out = capsys.readouterr().out.splitlines()
    assert out[0].startswith("Recorded nights, SPY:") and out[2].startswith("  2026-11-02")
    assert "mixed/delayed" in out[2] and "15 min" in out[2] and "$0.020" in out[2]
