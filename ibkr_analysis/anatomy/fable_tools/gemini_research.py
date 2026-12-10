#!/usr/bin/env python3
"""Gemini Deep Research from the command line (train2). Key: ~/.gemini_key (mode 600), never printed.
Usage: gemini_research.py NAME < prompt.txt     Starts the report, waits for it, saves ~/gemini/out/NAME.md
Spending guard: each report is counted at US$3 (Google's estimate is $1 - 3); refuses when the total would pass cap_usd in ~/gemini/budget.json."""
import json, os, stat, sys, time, urllib.error, urllib.request
H = os.path.expanduser("~/gemini"); os.makedirs(os.path.join(H, "out"), exist_ok=True); KF = os.path.expanduser("~/.gemini_key"); assert stat.S_IMODE(os.stat(KF).st_mode) & 0o077 == 0
K = open(KF).read().strip(); BASE = "https://generativelanguage.googleapis.com/v1beta/interactions"; name = sys.argv[1]; prompt = sys.stdin.read().strip(); assert prompt
bf = os.path.join(H, "budget.json"); B = json.load(open(bf)) if os.path.exists(bf) else {"cap_usd": 13, "used_usd": 0}; assert B["used_usd"] + 3 <= B["cap_usd"], f"cap reached: {B}"


def call(url, data=None):
    for a in range(6):
        try:
            r = urllib.request.Request(url, data=None if data is None else json.dumps(data).encode(), headers={"x-goog-api-key": K, "Api-Revision": "2026-05-20", "Content-Type": "application/json"})
            return json.load(urllib.request.urlopen(r, timeout=120))
        except urllib.error.HTTPError as e:
            m = e.read()[:400].decode(errors="replace").replace(K, "<key>")
            if e.code in (429, 500, 502, 503, 504) and data is None: time.sleep(15 * (a + 1)); continue          # only reading is retried, never starting
            sys.exit(f"HTTP {e.code}: {m}")
        except (urllib.error.URLError, TimeoutError):
            if data is not None: sys.exit("no answer when starting; check before trying again")
            time.sleep(15 * (a + 1))
    sys.exit("no answer")


j = call(BASE, dict(input=prompt, agent="deep-research-preview-04-2026", background=True)); i = j["id"]; B["used_usd"] += 3; json.dump(B, open(bf, "w")); open(os.path.join(H, "out", name + ".id"), "w").write(i); print("started", name, flush=True); t0 = time.time()
while time.time() - t0 < 5400:
    time.sleep(20); j = call(f"{BASE}/{i}")
    if j.get("status") in ("completed", "failed", "cancelled"): break
txt = "\n".join(c["text"] for s in j.get("steps") or [] if s.get("type") == "model_output" for c in s.get("content") or [] if c.get("type") == "text")
open(os.path.join(H, "out", name + ".md"), "w").write(txt); json.dump(j.get("usage") or {}, open(os.path.join(H, "out", name + ".usage.json"), "w")); print("GEMINI_END", j.get("status"), len(txt), "characters", round(time.time() - t0), "s", json.dumps(j.get("usage") or {})[:300])
