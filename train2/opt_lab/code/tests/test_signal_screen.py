"""The quick signal screen (owner, 3 November 2026): each setup's signals on SPY alone, no options, no costs."""
import sys
from datetime import datetime
from pathlib import Path

import bench as bench_cli
from core.clock import ET
from test_bench import BREAKOUT, DAYS, FLAT, ShortHours, record_nights, spec_file

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import signal_screen  # noqa: E402


def test_the_screen_measures_spy_after_each_signal(tmp_path, write_config, capsys):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    spec = spec_file(tmp_path, cfg_path, data, [FLAT, BREAKOUT])
    assert signal_screen.main(["--spec", str(spec)], hours=ShortHours()) == 1  # no split yet
    assert "run bench.py --split once first" in capsys.readouterr().err
    bench_cli.main(["--spec", str(spec), "--split"], now=datetime(2026, 11, 10, tzinfo=ET), hours=ShortHours())
    capsys.readouterr()
    assert signal_screen.main(["--spec", str(spec)], hours=ShortHours()) == 0
    out = capsys.readouterr().out
    assert "Signals on SPY alone, 2 development nights" in out
    assert "flat: 0 signals on 2 nights" in out  # never trades
    assert "breakout: 2 signals on 2 nights (2 up, 0 down)" in out
    assert "how often: 21.0 signals a month (21 nights), a signal on 100% of nights, the longest stretch without one 0" \
           " nights" in out
    assert "flat: 0 signals on 2 nights" in out and "the longest stretch without one 2 nights" in out
    assert "after   5m: avg +" in out and "right way 100%" in out  # SPY kept rising after each upside break
    assert "TOO FEW SIGNALS" in out
    assert "halves at exit: first 1 signals" in out  # each half of the nights shown on its own


def test_only_development_nights_and_no_premium_or_agents(tmp_path, write_config, capsys):
    cfg_path, data = record_nights(tmp_path, write_config, DAYS[:3])
    condor = {"name": "condor", "bar_seconds": 60, "bars_lookback": 20, "bench_structures": ["iron_condor"],
              "rule": {"name": "premium_selling", "premium_selling": {
                  "entry_at": "09:35", "structure": "iron_condor", "short_distance": 1, "wing_width": 2,
                  "min_credit": 0.1, "stop_multiple": 2, "target_fraction": 0.5, "time_exit": "09:45"}}}
    spec = spec_file(tmp_path, cfg_path, data, [FLAT, condor])
    bench_cli.main(["--spec", str(spec), "--split"], now=datetime(2026, 11, 10, tzinfo=ET), hours=ShortHours())
    capsys.readouterr()
    assert signal_screen.main(["--spec", str(spec), "--only", "condor"], hours=ShortHours()) == 1
    assert "sells premium (not screened)" in capsys.readouterr().err
    import pytest
    with pytest.raises(SystemExit):  # sealed nights are refused: a look at them is a counted trial, through the bench
        signal_screen.main(["--spec", str(spec), "--set", "evaluation"], hours=ShortHours())


def test_the_random_comparison_keeps_times_directions_and_holds():
    from datetime import date, datetime as dt, timedelta
    from decimal import Decimal as D
    from core.eventlog import Bar
    nights = [date(2026, 11, 2), date(2026, 11, 3)]
    cache = {}
    for n, d in enumerate(nights):  # every night SPY rises a cent a minute from 09:30
        start = dt(d.year, d.month, d.day, 9, 30, tzinfo=ET)
        cache[d] = [Bar(d, 1, start + timedelta(minutes=m), D(585) + D(m) / 100, D(585) + D(m) / 100,
                        D(585) + D(m) / 100, D(585) + D(m) / 100, 1, 1) for m in range(60)]
    s = signal_screen.Screen("x")
    at = dt(2026, 11, 2, 9, 40, tzinfo=ET)
    s.signals = [signal_screen.Signal(nights[0], at, 1, {"exit": D("0.10")}, 600)]  # +0.10 over 10 minutes
    average, share = signal_screen.random_comparison(s, cache, nights, 60, sets=50)
    assert round(average, 6) == 0.10 and share == 1.0  # any night does as well: no edge beyond the drift
    s.signals[0].moves["exit"] = D("0.30")
    assert signal_screen.random_comparison(s, cache, nights, 60, sets=50)[1] == 0.0  # beats every random set
