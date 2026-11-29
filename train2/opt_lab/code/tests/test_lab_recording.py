"""One click to record (owner, 2 November): the Lab's recording card, its recorder window and weeknight switch."""
import json
import socket
import threading
import urllib.request
from datetime import datetime
from pathlib import Path

import pytest

import lab as server
from conftest import values
from core import eventlog, lab
from core.clock import ET

ROOT = Path(__file__).resolve().parent.parent
DAY = (2026, 11, 2)


def at(h, m, s=0):
    return datetime(*DAY, h, m, s, tzinfo=ET)


@pytest.fixture
def setup(tmp_path, write_config):
    data = values(tmp_path)
    path = write_config(data)
    return lab.Settings(tmp_path, "preview", path, tmp_path / "bench.yaml"), Path(data["eventlog"])


def log(path, *events, quote_at=None):
    conn = eventlog.open_log(path)
    for when, kind, detail in events:
        eventlog.append_recorder_event(conn, when, kind, detail)
    if quote_at is not None:
        eventlog.append_quote_rows(conn, [(eventlog.micros(quote_at), None, 5851, 1.0, 1.1, 5, 5, None, None, 1, None)])
        conn.commit()
    conn.close()


def test_no_recording_yet_and_nothing_written(setup):
    s, path = setup
    r = lab.recording(s, at(6, 0))
    assert (r["state"], r["busy"], r["record_from"]) == ("idle", None, "07:30") and not path.exists()
    assert lab.recording(s, at(6, 0), launched=True)["state"] == "starting"


def test_waiting_recording_finished_and_problem(setup):
    s, path = setup
    log(path, (at(6, 1), "started", "preview, SPY"))
    waiting = lab.recording(s, at(7, 0))
    assert waiting["state"] == "waiting" and "07:30" in waiting["text"] and waiting["busy"] is None
    log(path, (at(7, 30), "subscribed", "31 contracts"), quote_at=at(9, 59, 30))
    live = lab.recording(s, at(10, 0))
    assert live["state"] == "recording" and "09:59:30" in live["text"] and "refuse a second" in live["busy"]
    quiet = lab.recording(s, at(10, 30))  # no quote for half an hour, no stop: its window was closed
    assert quiet["state"] == "silent" and "30 minutes" in quiet["text"] and quiet["busy"] is None
    log(path, (at(16, 0), "stopped", "rows 4859405"))
    assert lab.recording(s, at(16, 5))["state"] == "done"
    log(path, (at(16, 10), "started", "preview, SPY"), (at(16, 11), "failed", "RecorderError: after the close"))
    problem = lab.recording(s, at(16, 12))
    assert problem["state"] == "problem" and "after the close" in problem["text"]


def test_yesterdays_recording_is_not_tonights(setup):
    s, path = setup
    log(path, (datetime(2026, 10, 30, 6, 0, tzinfo=ET), "started", "x"),
        (datetime(2026, 10, 30, 16, 0, tzinfo=ET), "stopped", "x"))
    assert lab.recording(s, at(6, 0))["state"] == "idle"


def test_the_gateway_is_tried_only_on_this_computer(setup):
    s, _ = setup
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen(1)
    try:
        gw = lab.config.Gateway("127.0.0.1", listener.getsockname()[1], 1, 2, 3, None)
        assert lab._gateway(gw) == {"port": gw.port, "answering": True}
    finally:
        listener.close()
    assert lab._gateway(lab.config.Gateway("127.0.0.1", gw.port, 1, 2, 3, None))["answering"] is False
    assert lab._gateway(lab.config.Gateway("gateway.test", 4002, 1, 2, 3, None))["answering"] is None  # not tried
    assert lab.recording(s, at(6, 0))["gateway"]["answering"] is None  # the test config's gateway is not local


def test_the_recorder_commands(setup, monkeypatch):
    s, _ = setup
    assert lab.command(s, "record_now")[1:] == ["record.py", "--env", "preview"]
    with pytest.raises(lab.Refused, match="Windows Task Scheduler"):
        lab.command(s, "record_auto_on")
    monkeypatch.setattr(lab, "_windows", lambda: True)
    assert lab.command(s, "record_now") == ["cmd", "/c", str(s.root / "Record.cmd"), "preview"]
    assert lab.command(s, "record_auto_off")[-4:] == ["-Do", "off", "-Environment", "preview"]
    assert lab.command(s, "record_auto_status")[:6] == ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass",
                                                       "-File", "tools/record_task.ps1"]
    assert (ROOT / "Record.cmd").exists() and (ROOT / "tools" / "record_task.ps1").exists()


class FakeProcess:
    def __init__(self):
        self.code = None

    def poll(self):
        return self.code


def test_one_recorder_at_a_time_in_its_own_session(tmp_path):
    started = []

    def popen(cmd, **kwargs):
        started.append((cmd, kwargs))
        return FakeProcess()
    rec = lab.Recorder(tmp_path, popen)
    with pytest.raises(lab.Refused, match="recording now"):
        rec.start(["x"], "a recorder is recording now")
    rec.start(["record"], None)
    assert started[0][1]["start_new_session"] and rec.alive()  # outlives the Lab (Windows: its own console)
    with pytest.raises(lab.Refused, match="still running"):
        rec.start(["record"], None)
    rec.process.code = 0
    rec.start(["record"], None)
    assert len(started) == 2


def test_the_server_starts_the_recorder_and_shows_it(setup):
    s, path = setup
    started = []

    class Fake(lab.Recorder):
        def __init__(self):
            super().__init__(s.root, lambda cmd, **kw: started.append(cmd) or FakeProcess())
    rec = Fake()
    httpd = server.serve(0, s, token="k")
    port = httpd.server_address[1]
    httpd.RequestHandlerClass = server.make_handler(s, lab.Jobs(ROOT), "k", port, rec)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    try:
        def call(path, body=None):
            req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", headers={"X-Lab-Key": "k"},
                                         data=None if body is None else json.dumps(body).encode(),
                                         method="GET" if body is None else "POST")
            with urllib.request.urlopen(req) as r:
                return json.loads(r.read())
        assert call("/api/recording")["state"] in ("idle", "done", "waiting", "silent", "recording", "problem")
        after = call("/api/run", {"action": "record_now", "value": ""})
        assert started and started[0][1:] == ["record.py", "--env", "preview"] and after["launched"]
        assert any(a["id"] == "record_now" and a["detached"] for a in call("/api/actions"))
    finally:
        httpd.shutdown()
        httpd.server_close()
