import json
from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path
from decimal import Decimal as D

import pytest

import replay
import shadow
from adapters.broker import Batch
from adapters.replay import ReplayError, batches, load_night
from core import config, eventlog, report
from core.clock import ET
from core.decision import agent, profile
from core.market_hours import Hours
from test_decision import ENTER
from test_shadow import CODE, SPY, FakeSource, Hours10, armed, et, night  # noqa: F401 (night is a fixture)

DAY = date(2026, 11, 2)
HOLD = json.dumps({**ENTER, "action": "hold", "enter": None})


def entry_at_0948():
    obj = json.loads(json.dumps(ENTER))
    obj["enter"]["exit_plan"]["time_exit"] = "09:48"
    return json.dumps(obj)


def record_shadow_night(night, answers=None, source=None):
    """A live shadow night through the fakes; returns the config and its event log."""
    path, profile_path, clock = night
    armed(path, clock)
    clock.set(et(9, 35))
    backend = None if answers is None else (lambda prof: agent.ScriptedBackend(list(answers), clock))
    shadow.run("preview", path, clock, Hours10(), lambda cfg: source or FakeSource(clock), backend, CODE, profile_path)
    loaded = config.load(path, "preview")
    return loaded, eventlog.open_log(loaded.config.eventlog)


def run_replay(loaded, source, tmp_path, name, **kw):
    out = eventlog.open_log(tmp_path / f"{name}.db")
    loop = replay.replay(loaded.config, loaded.sha256, DAY, source, out, Hours10(), 60, 20, **kw)
    return loop, out


def test_a_recorded_night_reads_back_in_arrival_order(night):
    _, source = record_shadow_night(night)
    rec = load_night(source, DAY, "SPY")
    assert rec.underlying_con_id == SPY and len(rec.contracts) == 22 and not rec.delayed
    assert rec.first == datetime(2026, 11, 2, 9, 35, 1, tzinfo=ET)
    times = [at for at, _ in batches(source, DAY)]
    assert times == sorted(times) and len(times) == len(set(times))
    assert sum(len(b) for _, b in batches(source, DAY)) == rec.quote_rows


def test_rule_only_replay_runs_the_night_and_reports_it(night, tmp_path):
    loaded, source = record_shadow_night(night)
    loop, out = run_replay(loaded, source, tmp_path, "rule")
    assert loop.session.state.value == "off"
    text = report.night(out, DAY, "preview")
    assert "decisions by rule only; fills simulated at the far side" in text
    assert "pre_open → trading: entry start" in text and "final state: off; clean; 0 trades" in text
    assert "closed trades 0; net P&L +0 USD" in text


def test_replaying_logged_answers_reproduces_the_shadow_night(night, tmp_path):
    loaded, source = record_shadow_night(night, answers=[entry_at_0948()] + [HOLD] * 50)
    live = source.execute("SELECT entry_price, exit_price, exit_reason, pnl_usd FROM trades").fetchall()
    backend = agent.ReplayBackend(source, DAY, "preview", replay.MATCH_SECONDS)
    prof = profile.Profile("replay", backend.model, "", backend.prompt_version, 1, "omit", 60, 20,
                           profile.Prices(D(0), D(0), D(0), D(0)))
    loop, out = run_replay(loaded, source, tmp_path, "answers", backend=backend, agent_profile=prof,
                           mode="logged agent answers")
    again = out.execute("SELECT entry_price, exit_price, exit_reason, pnl_usd FROM trades").fetchall()
    assert again == live == [("0.32", "0.29", "time exit 09:48", "-9.00")]
    statuses = {r[0] for r in out.execute("SELECT status FROM agent_calls WHERE source = 'agent'")}
    assert statuses == {"ok"}  # every replayed decision found its logged answer
    text = report.night(out, DAY, "preview")
    assert "p1 agent: 3 × call_debit_spread buy 585C/sell 586C" in text and "-9.00 USD (simulated)" in text
    assert "Rule baseline, in shadow" in text and "were hold or stand aside" in text
    assert "gross wins 0 USD, gross losses 9.00 USD; profit factor 0.00" in text


def replay_logged(loaded, source, tmp_path, name):
    backend = agent.ReplayBackend(source, DAY, "preview", replay.MATCH_SECONDS)
    prof = profile.Profile("replay", backend.model, "", backend.prompt_version, 1, "omit", 60, 20,
                           profile.Prices(D(0), D(0), D(0), D(0)))
    return run_replay(loaded, source, tmp_path, name, backend=backend, agent_profile=prof,
                      mode="logged agent answers")


def agent_times(conn):
    return [(datetime.fromisoformat(r[0]), r[1]) for r in conn.execute(
        "SELECT decided_at, status FROM agent_calls WHERE source = 'agent' ORDER BY id")]


class SlowTicks(FakeSource):
    """A live night whose loop takes 20 ms beyond each one-second wait, so its decisions fall off whole seconds."""

    def wait(self, seconds):
        batch = super().wait(seconds)
        self.clock.advance(timedelta(milliseconds=20))
        return batch


def test_a_replay_decides_when_live_did_and_never_before(night, tmp_path):
    # Review R18: replay used to decide every interval from its own last decision on whole-second ticks, so it
    # fell further behind the live times until no logged answer was within reach, and it could use an answer
    # logged up to 2 s after its own decision (lookahead).
    loaded, source = record_shadow_night(night, answers=[HOLD] * 100, source=SlowTicks(night[2]))
    live = agent_times(source)
    assert len(live) > 10 and any(at.microsecond for at, _ in live)
    loop, out = replay_logged(loaded, source, tmp_path, "slow")
    again = agent_times(out)
    assert len(again) == len(live)
    for (was, _), (now, status) in zip(live, again):
        assert status == "ok" and timedelta(0) <= now - was < timedelta(seconds=1)
    assert not [d for _, k, d in eventlog.events_for(out, DAY, "preview") if k == "agent_failures"]


def test_a_replay_acts_on_an_answer_only_after_its_live_latency(night, tmp_path):
    loaded, source = record_shadow_night(night, answers=[entry_at_0948()] + [HOLD] * 50)
    first, requested = source.execute("SELECT id, requested_at FROM agent_calls WHERE source = 'agent'"
                                      " ORDER BY id LIMIT 1").fetchone()
    took = timedelta(seconds=5)  # as if the model took 5 s to answer live: this test's log only, so its guard goes
    source.execute("DROP TRIGGER agent_calls_no_update")
    source.execute("UPDATE agent_calls SET answered_at = ? WHERE id = ?",
                   ((datetime.fromisoformat(requested) + took).isoformat(), first))
    source.commit()
    loop, out = replay_logged(loaded, source, tmp_path, "latency")
    call_id, decided = out.execute("SELECT id, decided_at FROM agent_calls WHERE source = 'agent'"
                                   " ORDER BY id LIMIT 1").fetchone()
    entry = out.execute("SELECT at FROM gate_decisions WHERE agent_call_id = ? AND kind = 'entry'",
                        (call_id,)).fetchone()
    assert datetime.fromisoformat(entry[0]) - datetime.fromisoformat(decided) >= took
    text = report.night(out, DAY, "preview")
    assert "answers arrive after their logged latency" in text


def test_a_night_live_would_not_arm_is_replayed_as_no_session(night, tmp_path):
    # Review R21: replay passed every pre-open check, so it traded nights live would refuse to arm
    loaded, source = record_shadow_night(night, answers=[entry_at_0948()] + [HOLD] * 50)
    Path(loaded.config.events.calendar).write_text("complete_through: 2026-10-31\nevents: []\n")
    loop, out = replay_logged(loaded, source, tmp_path, "calendar")
    assert out.execute("SELECT COUNT(*) FROM trades").fetchone()[0] == 0
    text = report.night(out, DAY, "preview")
    assert "live would not arm this night: the event calendar is complete through 2026-10-31" in text
    assert "pre_open → no_session" in text


class EarlyClose:
    def hours(self, day):
        return Hours(et(9, 30), et(9, 55))  # an early close: the 09:50 flatten is not 11 min before it


def test_an_early_close_live_would_refuse_is_no_session_in_replay(night, tmp_path):
    loaded, source = record_shadow_night(night, answers=[entry_at_0948()] + [HOLD] * 50)
    out = eventlog.open_log(tmp_path / "early.db")
    replay.replay(loaded.config, loaded.sha256, DAY, source, out, EarlyClose(), 60, 20)
    text = report.night(out, DAY, "preview")
    assert "flatten 09:50 ET is not 11 min before the 09:55 ET close on 2026-11-02" in text
    assert "pre_open → no_session" in text


class DelayedSource(FakeSource):
    def wait(self, seconds):
        batch = super().wait(seconds)
        return Batch([replace(q, data_type=3) for q in batch.quotes], [])


def test_a_delayed_night_is_replayed_as_real_time_and_labelled(night, tmp_path):
    path, _, clock = night
    loaded, source = record_shadow_night(night, source=DelayedSource(clock))
    states = [d for _, k, d in eventlog.events_for(source, DAY, "preview") if k == "state"]
    assert "market data is not real-time" in states[0]  # live: no session on delayed data
    assert load_night(source, DAY, "SPY").delayed
    loop, out = run_replay(loaded, source, tmp_path, "delayed")
    text = report.night(out, DAY, "preview")
    assert "DELAYED NIGHT: quotes about 15 minutes behind the market" in text
    assert "pre_open → trading: entry start" in text


def test_nothing_recorded_cannot_be_replayed(tmp_path):
    conn = eventlog.open_log(tmp_path / "empty.db")
    with pytest.raises(ReplayError, match="no SPY options expiring 2026-11-02 were recorded"):
        load_night(conn, DAY, "SPY")


def test_main_needs_logged_answers_or_a_mode(night, tmp_path, capsys, monkeypatch):
    path, profile_path, _ = night
    loaded, source = record_shadow_night(night)
    monkeypatch.setattr(replay, "PROFILE", profile_path)
    monkeypatch.setattr(replay, "Xnys", Hours10)
    code = replay.main(["--env", "preview", "--day", "2026-11-02", "--config", str(path)])
    assert code == 1 and "holds no agent answers" in capsys.readouterr().err
    out_path = tmp_path / "out.db"
    code = replay.main(["--env", "preview", "--day", "2026-11-02", "--config", str(path), "--rule-only",
                        "--out", str(out_path)])
    printed = capsys.readouterr().out
    assert code == 0 and printed.startswith("Night 2026-11-02 ET") and f"Replay log: {out_path}" in printed
