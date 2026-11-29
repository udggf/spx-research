"""The Strategy Lab (lab.py, core/lab.py): read-only data, a fixed list of commands, this computer only."""
import json
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import date, datetime
from pathlib import Path

import pytest
import yaml

import lab as server
from conftest import values
from core import config, lab
from core.clock import ET

ROOT = Path(__file__).resolve().parent.parent


@pytest.fixture(scope="module")
def benched(tmp_path_factory):
    """Three recorded test nights, and the bench run on them: the files the Lab reads."""
    import bench as bench_cli
    import test_bench as tb
    root = tmp_path_factory.mktemp("lab")

    def write_config(data=None, text=None, name="preview.yaml"):
        path = root / name
        path.write_text(text if text is not None else yaml.safe_dump(data or values(root), sort_keys=False))
        return path
    cfg_path, data = tb.record_nights(root, write_config, tb.DAYS[:3])
    spec = tb.spec_file(root, cfg_path, data, [tb.FLAT, tb.BREAKOUT], development=3, evaluation=0)
    assert bench_cli.main(["--spec", str(spec), "--set", "development"], now=datetime(2026, 11, 10, tzinfo=ET),
                          hours=tb.ShortHours()) == 0
    return lab.Settings(ROOT, "preview", cfg_path, spec)


def test_today_shows_the_fund_the_last_night_and_the_bench(benched):
    t = lab.today(benched, datetime(2026, 11, 10, 9, 0, tzinfo=ET))
    assert t["config"] == "complete" and t["now_brisbane"] == "Wed 11 Nov 00:00"
    assert t["fund"]["balance"] == 9876.5 and t["fund"]["max_loss"] == 123.45 and t["fund"]["usable"]
    assert t["last_night"]["day"] == "2026-11-04" and t["last_night"]["kind"] == "recorded only"
    assert t["bench"]["nights"]["count"] == 3 and t["bench"]["split"] == {"development": 3, "evaluation": 0}
    assert t["paper"] == {"nights": 0, "trades": 0}


def test_today_gives_the_next_session_with_the_owners_times(benched):
    """The page's time rail: the exchange's hours (early closes included) and the owner's own times, nothing else."""
    from dataclasses import replace
    from datetime import time as clock_time
    cfg = config.load(benched.config_path, "preview").config
    own = {k: f"{getattr(cfg.session, k):%H:%M}" for k in ("entry_start", "no_new_entries", "flatten")}
    t = lab.today(benched, datetime(2026, 11, 10, 9, 0, tzinfo=ET))  # a Tuesday morning: today's session
    assert t["session"] == {"day": "2026-11-10", "open": "09:30", "close": "16:00", **own, "refused": []}
    assert lab.today(benched, datetime(2026, 11, 13, 16, 5, tzinfo=ET))["session"]["day"] == "2026-11-16"  # Fri, closed
    late = replace(cfg, session=replace(cfg.session, flatten=clock_time(15, 45), flatten_margin_minutes=11))
    friday = lab._session(late, datetime(2026, 11, 27, 8, 0, tzinfo=ET))  # after Thanksgiving: a 13:00 close
    assert (friday["close"], friday["flatten"]) == ("13:00", "15:45")  # the owner's time, never moved
    assert friday["refused"] == ["flatten 15:45 ET is not 11 min before the 13:00 ET close on 2026-11-27"]  # sits out
    assert lab._session(late, datetime(2026, 11, 10, 8, 0, tzinfo=ET))["refused"] == []  # a full day: it runs


def test_the_bench_night_by_night_matches_the_bench_report(benched):
    b = lab.bench_results(benched)
    flat, breakout = b["candidates"]
    assert flat["curves"]["development"]["totals"]["ending_balance"] == 2000
    dev = breakout["curves"]["development"]
    assert [n["balance"] for n in dev["nights"]] == [2039.5, 2079.0, 2118.5]  # the bench printed the same
    assert dev["totals"]["trades"] == 3 and dev["totals"]["commissions"] == 39
    assert "evaluation" not in breakout["curves"]


def test_nights_and_one_night_with_its_trades(benched):
    n = lab.nights(benched)
    assert [d["day"] for d in n["days"]] == ["2026-11-02", "2026-11-03", "2026-11-04"]
    assert n["days"][1]["results"]["breakout"] == {"net": 39.5, "trades": 1}
    night = lab.night_detail(benched, date(2026, 11, 3), "breakout")
    assert night["spy"][0][0] == "09:30" and len(night["trades"]) == 1
    assert night["trades"][0]["pnl"] == 52.5 and night["final"].startswith("off; clean")


def test_only_the_listed_commands_with_checked_values(benched, monkeypatch):
    py = sys.executable
    assert lab.command(benched, "check") == [py, "arm.py", "--env", "preview", "--check"]
    assert lab.command(benched, "bench_development")[-2:] == ["--set", "development"]
    assert lab.command(benched, "study_night", "2026-11-03")[3:6] == ["preview", "--day", "2026-11-03"]
    assert lab.command(benched, "check_download", "20251101")[-1].endswith("20251101/spy")
    for action, value, why in (("run", "", "no action"), ("study_night", "2026-11-03; del *", "YYYY-MM-DD"),
                               ("check_download", "../../Windows", "letters, digits")):
        with pytest.raises(lab.Refused, match=why):
            lab.command(benched, action, value)
    monkeypatch.setattr(lab, "_windows", lambda: True)  # every action's command, the Windows-only ones included
    assert not {"run.py", "paper_check.py", "shadow.py"} & {part for a in lab.ACTIONS
                                                           for part in lab.command(benched, a.id, "2026-11-03"
                                                           if a.needs == "day" else "")}


def test_one_job_at_a_time_with_its_output(tmp_path):
    jobs = lab.Jobs(tmp_path)
    jobs.start("slow", [sys.executable, "-c", "import time; print('one'); time.sleep(1); print('two')"])
    with pytest.raises(lab.Refused, match="still running"):
        jobs.start("again", [sys.executable, "-c", "print(1)"])
    for _ in range(50):
        if not jobs.status()["running"]:
            break
        time.sleep(0.1)
    s = jobs.status()
    assert s["exit_code"] == 0 and s["lines"] == ["one", "two"] and jobs.status(since=1)["lines"] == ["two"]


def test_the_server_answers_this_computer_and_this_page_only(benched):
    httpd = server.serve(0, benched, token="k3y")
    port = httpd.server_address[1]
    httpd.RequestHandlerClass = server.make_handler(benched, lab.Jobs(ROOT), "k3y", port)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"

    def get(path, headers=None):
        req = urllib.request.Request(base + path, headers=headers or {})
        try:
            with urllib.request.urlopen(req) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()
    try:
        assert httpd.server_address[0] == "127.0.0.1"
        status, page = get("/")
        assert status == 200 and 'const KEY = "k3y"' in page
        for word in ("Setups tonight", "Offered", "Taken", "Skipped by AI", "Not asked", "Answer refused"):
            assert word in page
        assert get("/api/today")[0] == 403  # no key: another site in the browser cannot read it
        assert get("/api/today", {"X-Lab-Key": "k3y", "Host": f"evil.example:{port}"})[0] == 403
        status, body = get("/api/today", {"X-Lab-Key": "k3y"})
        assert status == 200 and json.loads(body)["fund"]["balance"] == 9876.5
        req = urllib.request.Request(base + "/api/run", data=b'{"action": "rm", "value": ""}', method="POST",
                                     headers={"X-Lab-Key": "k3y"})
        with pytest.raises(urllib.error.HTTPError) as err:
            urllib.request.urlopen(req)
        assert err.value.code == 400 and "no action" in err.value.read().decode()
    finally:
        httpd.shutdown()
        httpd.server_close()
