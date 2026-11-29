import subprocess
from datetime import date, datetime

import pytest

import arm
from conftest import values
from core import config, eventlog, release
from core.clock import ET, ManualClock
from core.market_hours import Xnys

RELEASE = release.Release(tag="v-test", commit="a" * 40)
XNYS = Xnys()


def _arm(write_config, moment, data=None, env="preview"):
    path = write_config(data)
    return path, arm.arm(env, path, ManualClock(moment), XNYS, lambda: RELEASE)


def _records(tmp_path, day):
    return eventlog.armings(eventlog.open_log(tmp_path / "eventlog.db"), day, "preview")


def test_arms_before_the_session_and_records_it(write_config, tmp_path):
    path, record = _arm(write_config, datetime(2026, 11, 2, 5, 0, tzinfo=ET))
    assert record.session_date == date(2026, 11, 2)
    assert record.release == "v-test"
    assert record.config_sha256 == config.file_sha256(path)
    assert _records(tmp_path, date(2026, 11, 2)) == [record]


@pytest.mark.parametrize(
    ("moment", "reason"),
    [
        (datetime(2026, 11, 26, 5, 0, tzinfo=ET), "not a trading session"),  # Thanksgiving
        (datetime(2026, 10, 31, 5, 0, tzinfo=ET), "not a trading session"),  # Saturday
        (datetime(2026, 11, 27, 5, 0, tzinfo=ET), "before the 13:00 ET close"),  # early close
        (datetime(2026, 12, 24, 5, 0, tzinfo=ET), "before the 13:00 ET close"),  # early close
        (datetime(2026, 11, 2, 9, 41, tzinfo=ET), "too late"),  # entries have started
    ],
)
def test_refuses_and_records_nothing(write_config, tmp_path, moment, reason):
    with pytest.raises(arm.NotArmed, match=reason):
        _arm(write_config, moment)
    assert not (tmp_path / "eventlog.db").exists() or _records(tmp_path, moment.date()) == []


def test_refuses_entry_before_the_open(write_config, tmp_path):
    data = values(tmp_path)
    data["session"]["entry_start"] = "09:15"
    with pytest.raises(arm.NotArmed, match="before the 09:30 ET open"):
        _arm(write_config, datetime(2026, 11, 2, 5, 0, tzinfo=ET), data)


def test_refuses_flatten_inside_the_margin(write_config, tmp_path):
    data = values(tmp_path)
    data["session"].update(flatten="15:50", flatten_margin_minutes=11)  # 16:01 is past the 16:00 close
    with pytest.raises(arm.NotArmed, match="not 11 min before"):
        _arm(write_config, datetime(2026, 11, 2, 5, 0, tzinfo=ET), data)


def test_refuses_an_invalid_config(write_config, tmp_path):
    data = values(tmp_path)
    data["gate"]["daily_loss_stop"] = None
    with pytest.raises(arm.NotArmed, match="gate.daily_loss_stop: missing"):
        _arm(write_config, datetime(2026, 11, 2, 5, 0, tzinfo=ET), data)
    assert not (tmp_path / "eventlog.db").exists()


def test_refuses_the_wrong_environment(write_config):
    with pytest.raises(arm.NotArmed, match="this is the 'prod' config"):
        _arm(write_config, datetime(2026, 11, 2, 5, 0, tzinfo=ET), env="prod")


def test_rearming_appends(write_config, tmp_path):
    _arm(write_config, datetime(2026, 11, 2, 5, 0, tzinfo=ET))
    _arm(write_config, datetime(2026, 11, 2, 6, 0, tzinfo=ET))
    assert len(_records(tmp_path, date(2026, 11, 2))) == 2


def _git(repo, *args):
    subprocess.run(
        ["git", "-c", "user.name=test", "-c", "user.email=test@example.invalid", *args],
        cwd=repo, check=True, capture_output=True,
    )


@pytest.fixture
def repo(tmp_path):
    path = tmp_path / "repo"
    path.mkdir()
    _git(path, "init", "-q")
    (path / "code.py").write_text("x = 1\n")
    _git(path, "add", "code.py")
    _git(path, "commit", "-q", "-m", "one")
    return path


def test_release_needs_a_tag(repo):
    with pytest.raises(release.ReleaseError, match="not a tagged release"):
        release.current(repo)
    _git(repo, "tag", "v-test")
    assert release.current(repo).tag == "v-test"


def test_release_needs_a_clean_checkout(repo):
    _git(repo, "tag", "v-test")
    (repo / "code.py").write_text("x = 2\n")
    with pytest.raises(release.ReleaseError, match="uncommitted"):
        release.current(repo)


def test_release_refuses_untracked_files(repo):
    _git(repo, "tag", "v-test")
    (repo / "extra.py").write_text("y = 1\n")
    with pytest.raises(release.ReleaseError, match="untracked"):
        release.current(repo)


def test_release_needs_git(tmp_path):
    with pytest.raises(release.ReleaseError, match="not a git checkout"):
        release.current(tmp_path)


def test_the_code_fingerprint_follows_the_program_files_only(repo, tmp_path):
    # the bench reuses a night only for the same code (review R19), and a note is not code
    clean = release.fingerprint(repo)
    (repo / "code.py").write_text("x = 2\n")
    edited = release.fingerprint(repo)
    (repo / "code.py").write_text("x = 3\n")
    assert len({clean, edited, release.fingerprint(repo)}) == 3  # each edit, committed or not, is other code
    (repo / "code.py").write_text("x = 1\n")
    (repo / "core").mkdir()
    (repo / "core" / "new.py").write_text("y = 1\n")  # an untracked program file counts
    assert release.fingerprint(repo) != clean
    (repo / "core" / "new.py").unlink()
    (repo / "NOTES.md").write_text("a note\n")
    _git(repo, "add", "NOTES.md")
    _git(repo, "commit", "-q", "-m", "a note")
    assert release.fingerprint(repo) == clean  # a document, even committed, is not code
    (repo / "lab.py").write_text("shows results\n")
    (repo / "core").mkdir(exist_ok=True)
    (repo / "core" / "lab.py").write_text("reads results\n")
    assert release.fingerprint(repo) == clean  # the Strategy Lab only reads results: no night is run again for it
    (repo / "bench.py").write_text("the bench's command line\n")
    (repo / "core" / "bench_report.py").write_text("shows the bench's results\n")
    assert release.fingerprint(repo) == clean  # nor for the bench's reports and command line (owner, 3 November)
    nowhere = tmp_path / "nowhere"
    nowhere.mkdir()
    assert release.fingerprint(nowhere) == "unknown"  # not a checkout: matches nothing


def test_untagged_release_is_refused_after_the_config(write_config):
    def untagged():
        raise release.ReleaseError("HEAD is not a tagged release; tag it before arming")
    with pytest.raises(arm.NotArmed, match="not a tagged release"):
        arm.arm("preview", write_config(), ManualClock(datetime(2026, 11, 2, 5, 0, tzinfo=ET)), XNYS, untagged)


def test_cli_reports_config_problems_with_exit_1(write_config, capsys):
    path = write_config(text="mode: preview\n")
    assert arm.main(["--env", "preview", "--config", str(path)]) == 1
    err = capsys.readouterr().err
    assert "NOT ARMED (preview)" in err
    assert "gate: missing" in err  # the config is checked before the release



def test_a_gateway_restart_inside_the_session_refuses_arming(write_config, tmp_path):
    data = values(tmp_path)
    data["gateway"]["daily_restart"] = "11:30"
    with pytest.raises(arm.NotArmed, match="daily restart at 11:30 ET falls inside the 09:30–16:00 ET session"):
        _arm(write_config, datetime(2026, 11, 2, 5, 0, tzinfo=ET), data)
    assert _records(tmp_path, date(2026, 11, 2)) == []



def test_check_warns_of_a_gateway_restart_a_clock_change_could_move_into_the_session(write_config, tmp_path):
    # Review R23: IBC reads its restart time in the gateway computer's clock, which may not follow US clock changes
    profile = tmp_path / "profile.yaml"
    profile.write_text("bar_seconds: 60\nbars_lookback: 20\n")
    moment = ManualClock(datetime(2026, 11, 2, 5, 0, tzinfo=ET))
    near = values(tmp_path)
    near["gateway"]["daily_restart"] = "16:40"  # outside the session today, inside it an hour earlier
    ok, lines = arm.check("preview", write_config(near), profile, moment, XNYS, lambda: RELEASE)
    assert ok and lines[-1].startswith("2026-11-02: WARNING: the gateway's daily restart at 16:40 ET is within an hour")
    assert "Keep that computer on America/New_York" in lines[-1]
    ok, lines = arm.check("preview", write_config(), profile, moment, XNYS, lambda: RELEASE)  # 23:45: far away
    assert ok and "WARNING" not in "\n".join(lines)


def test_check_lists_what_is_missing_and_arms_nothing(write_config, tmp_path, capsys):
    data = values(tmp_path)
    data["gate"]["daily_loss_stop"] = None
    path = write_config(data)
    assert arm.main(["--env", "preview", "--config", str(path), "--check"]) == 1
    out = capsys.readouterr().out
    assert "gate.daily_loss_stop: missing" in out and "model: missing" in out
    assert not (tmp_path / "eventlog.db").exists()  # nothing recorded


def test_check_passes_a_complete_config_with_rule_only_profile(write_config, tmp_path, capsys):
    import yaml
    profile = tmp_path / "profile.yaml"
    raw = yaml.safe_load((arm.ROOT / "agent" / "profile.yaml").read_text())
    raw.update(bar_seconds=60, bars_lookback=30)
    profile.write_text(yaml.safe_dump(raw))
    ok, lines = arm.check("preview", write_config(), profile, ManualClock(datetime(2026, 11, 2, 5, 0, tzinfo=ET)),
                          XNYS, lambda: RELEASE)
    assert ok and lines[0].endswith("complete") and "--rule-only can run" in lines[1]
    assert "release: v-test (aaaaaaaaaaaa)" in lines
    assert "arming now would be for the US session of 2026-11-02 (it is 05:00 ET, Mon 20:00 Brisbane)" in lines
    assert lines[-1].startswith("2026-11-02: the session's times, the event calendar and the gateway restart allow")


def test_check_lists_everything_arming_would_refuse_at_once(write_config, tmp_path):
    """Review R11: --check said "complete" while arming refused; now it is the same checks, all at once."""
    data = values(tmp_path)
    (tmp_path / "events.yaml").write_text("complete_through: null\nevents: []\n")
    path = write_config(data)

    def untagged():
        raise release.ReleaseError("HEAD is not a tagged release; tag it before arming")
    ok, lines = arm.check("preview", path, arm.ROOT / "agent" / "profile.yaml",
                          ManualClock(datetime(2026, 11, 2, 5, 0, tzinfo=ET)), XNYS, untagged)
    assert not ok
    assert "release: HEAD is not a tagged release; tag it before arming" in lines
    assert any(l.startswith("2026-11-02: the event calendar is complete through no date") for l in lines)
    assert not (tmp_path / "eventlog.db").exists()  # nothing recorded


def test_check_shows_the_bots_fund_and_tonights_limits_and_writes_nothing(write_config, tmp_path):
    profile = tmp_path / "profile.yaml"
    profile.write_text("bar_seconds: 60\nbars_lookback: 20\n")
    data = values(tmp_path)
    data["gate"].update(trading_capital_usd=65, max_loss_per_trade_fraction=0.7, daily_loss_stop_fraction=0.5)
    ok, lines = arm.check("preview", write_config(data), profile, ManualClock(datetime(2026, 11, 2, 5, 0, tzinfo=ET)),
                          XNYS, lambda: RELEASE)
    assert ok
    for kind in ("trading night", "shadow night"):
        assert (f"2026-11-02: {kind}: the bot's fund 65 USD (start 65 from 2026-01-02, 0 closed trades +0 USD, "
                "commissions 0); tonight: max loss per trade 45.50 USD, daily loss stop 32.50 USD") in lines
    assert not (tmp_path / "eventlog.db").exists()  # nothing recorded
