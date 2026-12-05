#!/usr/bin/env python3
"""Ask Gemini Pro one question (train2). Key ~/.gemini_key, never printed. Usage: ask_gemini.py NAME < prompt.txt  -> ~/gemini/out/NAME.md
Cost counted from the returned token usage at the list price (USD per million: input 2, output 12; doubled above 200k input) and added to ~/gemini/budget.json; refuses past cap_usd."""
import json, os, stat, sys, time, urllib.error, urllib.request
H = os.path.expanduser("~/gemini"); KF = os.path.expanduser("~/.gemini_key"); assert stat.S_IMODE(os.stat(KF).st_mode) & 0o077 == 0
K = open(KF).read().strip(); name = sys.argv[1]; model = sys.argv[2] if len(sys.argv) > 2 else "gemini-3.1-pro-preview"; prompt = sys.stdin.read().strip(); assert prompt
bf = os.path.join(H, "budget.json"); B = json.load(open(bf)); assert B["used_usd"] + 1.5 <= B["cap_usd"], f"cap reached: {B}"
body = dict(contents=[dict(role="user", parts=[dict(text=prompt)])], generationConfig=dict(maxOutputTokens=60000, thinkingConfig=dict(thinkingLevel="high")))
for a in range(5):
    try:
        r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent", data=json.dumps(body).encode(), headers={"x-goog-api-key": K, "Content-Type": "application/json"}); j = json.load(urllib.request.urlopen(r, timeout=1200)); break
    except urllib.error.HTTPError as e:
        m = e.read()[:300].decode(errors="replace").replace(K, "<key>")
        if e.code in (429, 503): time.sleep(30 * (a + 1)); continue
        sys.exit(f"HTTP {e.code}: {m}")
else: sys.exit("no answer after 5 tries")
c = j["candidates"][0]; t = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought")); u = j.get("usageMetadata", {}); i, o = u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
usd = (i * 2 + o * 12) / 1e6 * (2 if i > 200000 else 1); B = json.load(open(bf)); B["used_usd"] = round(B["used_usd"] + usd, 4); json.dump(B, open(bf, "w")); open(os.path.join(H, "out", name + ".md"), "w").write(t)
print("GEMINI_END", c.get("finishReason"), len(t), "characters | tokens in", i, "out", o, "| cost about US$%.2f | total %s" % (usd, B))
