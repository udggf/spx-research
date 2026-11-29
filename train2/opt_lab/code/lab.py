"""The Strategy Lab: the bot's nights, strategies and results in your browser, with its everyday commands as buttons.

    python lab.py               # opens http://127.0.0.1:8765 in your browser
    python lab.py --port 8800 --no-browser

It listens on this computer only (127.0.0.1): nothing on your network or the internet can reach it. Every request to
its data or its buttons must carry the key in the page it served, so another website open in your browser cannot use
it either. It reads the bot's files and runs only the fixed list of commands in core/lab.py, none of which can send an
order. Close this window, or press Ctrl+C, to stop it.
"""
from __future__ import annotations

import argparse
import json
import secrets
import sys
import webbrowser
from datetime import date
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from core import lab  # noqa: E402

PAGE = ROOT / "web" / "lab.html"


def make_handler(s: lab.Settings, jobs: lab.Jobs, token: str, port: int, recorder: lab.Recorder | None = None):
    recorder = recorder or lab.Recorder(s.root)
    hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args) -> None:  # the console stays quiet; the page shows what happens
            pass

        def _send(self, code: int, body: bytes, kind: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", kind)
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def _json(self, value, code: int = 200) -> None:
            self._send(code, json.dumps(value).encode("utf-8"), "application/json; charset=utf-8")

        def _allowed(self, api: bool) -> bool:
            if self.headers.get("Host") not in hosts:  # another name pointed at this computer: refused
                self._json({"error": "this page is served to this computer only"}, 403)
                return False
            if api and not secrets.compare_digest(self.headers.get("X-Lab-Key", ""), token):
                self._json({"error": "missing or wrong key: reload the page"}, 403)
                return False
            return True

        def do_GET(self) -> None:
            url = urlparse(self.path)
            if url.path in ("/", "/index.html"):
                if self._allowed(api=False):
                    page = PAGE.read_text("utf-8").replace("__LAB_KEY__", token)
                    self._send(200, page.encode("utf-8"), "text/html; charset=utf-8")
                return
            if not url.path.startswith("/api/") or not self._allowed(api=True):
                if not url.path.startswith("/api/"):
                    self._json({"error": "not found"}, 404)
                return
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            try:
                if url.path == "/api/today":
                    self._json(lab.today(s))
                elif url.path == "/api/nights":
                    self._json(lab.nights(s))
                elif url.path == "/api/night":
                    self._json(lab.night_detail(s, date.fromisoformat(q.get("day", "")), q.get("candidate")))
                elif url.path == "/api/bench":
                    self._json(lab.bench_results(s))
                elif url.path == "/api/actions":
                    self._json([a.__dict__ for a in lab.ACTIONS])
                elif url.path == "/api/recording":
                    self._json(lab.recording(s, launched=recorder.alive()))
                elif url.path == "/api/job":
                    self._json(jobs.status(int(q.get("since", "0") or 0)))
                else:
                    self._json({"error": "not found"}, 404)
            except Exception as exc:  # the page shows what failed; the Lab keeps running
                self._json({"error": f"{type(exc).__name__}: {exc}"}, 500)

        def do_POST(self) -> None:
            url = urlparse(self.path)
            if not self._allowed(api=True):
                return
            try:
                length = min(int(self.headers.get("Content-Length", "0") or 0), 4096)
                body = json.loads(self.rfile.read(length) or b"{}")
                if url.path == "/api/run":
                    action = str(body.get("action", ""))
                    cmd = lab.command(s, action, str(body.get("value", "") or ""))
                    if any(a.id == action and a.detached for a in lab.ACTIONS):  # the recorder: its own window
                        recorder.start(cmd, lab.recording(s, launched=recorder.alive())["busy"])
                        self._json(lab.recording(s, launched=recorder.alive()))
                    else:
                        jobs.start(action, cmd)
                        self._json(jobs.status())
                elif url.path == "/api/stop":
                    jobs.stop()
                    self._json(jobs.status())
                else:
                    self._json({"error": "not found"}, 404)
            except lab.Refused as exc:
                self._json({"error": str(exc)}, 400)
            except Exception as exc:
                self._json({"error": f"{type(exc).__name__}: {exc}"}, 500)

    return Handler


def serve(port: int, s: lab.Settings, token: str | None = None) -> ThreadingHTTPServer:
    handler = make_handler(s, lab.Jobs(ROOT), token or secrets.token_urlsafe(24), port)
    return ThreadingHTTPServer(("127.0.0.1", port), handler)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="The Strategy Lab, in your browser, on this computer only.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--env", default="preview")
    parser.add_argument("--no-browser", action="store_true", help="do not open the browser")
    args = parser.parse_args(argv)
    server = serve(args.port, lab.settings(ROOT, args.env))
    url = f"http://127.0.0.1:{args.port}/"
    print(f"The Strategy Lab is at {url} (this computer only). Close this window or press Ctrl+C to stop it.")
    if not args.no_browser:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
