"""tools/feed_check.py: a quick, read-only look at the live feed that writes nothing."""
import sys
from datetime import datetime
from pathlib import Path

from adapters.broker import Batch, Quote
from conftest import values
from core.clock import ET, ManualClock
from test_recorder import SPY, FakeMarketData, _spy

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import feed_check  # noqa: E402


def _option(con_id, bid, ask):
    return Quote(con_id=con_id, broker_time=None, bid=bid, ask=ask, bid_size=10.0, ask_size=10.0, last=None,
                 last_size=None, data_type=1)


def _run(write_config, tmp_path, script, args=("--client-id", "3", "--seconds", "2", "--strikes", "1")):
    clock = ManualClock(datetime(2026, 11, 2, 7, 40, tzinfo=ET))
    source = FakeMarketData(clock, script)
    path = write_config(values(tmp_path))
    code = feed_check.main(["--env", "preview", "--config", str(path), *args], source_for=lambda cfg: source,
                           clock=clock)
    return code, source


def test_it_shows_what_arrived_and_leaves_nothing_subscribed(write_config, tmp_path, capsys):
    call, put = 10_000 + 585 * 10 + 1, 10_000 + 585 * 10 + 2
    script = [Batch([_spy(585.0, 585.02)], ["2104: Market data farm connection is OK:hfarm"]),
              Batch([_option(call, 1.10, 1.14), _option(put, 1.05, 1.09)], []), Batch([_option(call, 1.11, 1.15)], [])]
    code, source = _run(write_config, tmp_path, script)
    out = capsys.readouterr().out
    assert code == 0 and source.subscribed == set() and source.closed
    assert "Connected to a paper account at 07:40 ET (22:40 Brisbane)" in out
    assert "SPY:  bid 585  ask 585.02  last -  1 updates  real-time" in out
    assert "  585 C    bid 1.11  ask 1.15  last -  2 updates  real-time" in out
    assert "  585 P    bid 1.05  ask 1.09  last -  1 updates  real-time" in out
    assert "2104: Market data farm connection is OK:hfarm" in out and "Nothing was recorded" in out
    assert not (tmp_path / "eventlog.db").exists()  # it writes nothing


def test_quiet_options_outside_their_hours_are_explained(write_config, tmp_path, capsys):
    code, _ = _run(write_config, tmp_path, [Batch([_spy(585.0, 585.02)], [])])
    out = capsys.readouterr().out
    assert code == 0 and "585 C    nothing arrived" in out and "No option quote arrived" in out


def test_it_will_not_use_the_recorders_client_id(write_config, tmp_path, capsys):
    code, source = _run(write_config, tmp_path, [], args=("--client-id", "7", "--seconds", "2", "--strikes", "1"))  # the test config's engine ID
    assert code == 1 and not source.connected and "is the recorder's" in capsys.readouterr().out
