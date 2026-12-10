#!/usr/bin/env python3
"""Ask a Gemini model one question (train2). Key ~/.gemini_key, never printed.
Usage: ask_gemini.py NAME MODEL LEVEL < prompt.txt    MODEL: carbon (new ideas, hard design) | neon (light checks, audits)    LEVEL: low | medium | high
Answer: ~/gemini/out/NAME.md. Cost from the returned token counts at list price, added to ~/gemini/budget.json; refuses past cap_usd."""
import json, os, stat, sys, time, urllib.error, urllib.request
H = os.path.expanduser("~/gemini"); KF = os.path.expanduser("~/.gemini_key"); assert stat.S_IMODE(os.stat(KF).st_mode) & 0o077 == 0
K = open(KF).read().strip(); name, mk, lvl = sys.argv[1], sys.argv[2], sys.argv[3]; prompt = sys.stdin.read().strip(); assert prompt and lvl in ("low", "medium", "high")
MODEL, PIN, POUT, CAP = {"carbon": ("gemini-4-carbon", 4, 20, 32768), "neon": ("gemini-4-neon", 3, 15, 65536)}[mk]
bf = os.path.join(H, "budget.json"); B = json.load(open(bf)); worst = (len(prompt) / 3 * PIN + CAP * POUT) / 1e6; assert B["used_usd"] + worst <= B["cap_usd"], f"cap reached: {B}"
body = dict(contents=[dict(role="user", parts=[dict(text=prompt)])], generationConfig=dict(maxOutputTokens=CAP, thinkingConfig=dict(thinkingLevel=lvl)))
for a in range(5):
    try:
        r = urllib.request.Request(f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent", data=json.dumps(body).encode(), headers={"x-goog-api-key": K, "Content-Type": "application/json"}); j = json.load(urllib.request.urlopen(r, timeout=1800)); break
    except urllib.error.HTTPError as e:
        m = e.read()[:300].decode(errors="replace").replace(K, "<key>")
        if e.code in (429, 503): time.sleep(30 * (a + 1)); continue
        sys.exit(f"HTTP {e.code}: {m}")
else: sys.exit("no answer after 5 tries")
c = j["candidates"][0]; t = "".join(p.get("text", "") for p in c.get("content", {}).get("parts", []) if not p.get("thought")); u = j.get("usageMetadata", {}); i, o = u.get("promptTokenCount", 0), u.get("candidatesTokenCount", 0) + u.get("thoughtsTokenCount", 0)
usd = (i * PIN + o * POUT) / 1e6; B = json.load(open(bf)); B["used_usd"] = round(B["used_usd"] + usd, 4); json.dump(B, open(bf, "w")); open(os.path.join(H, "out", name + ".md"), "w").write(t)
print("GEMINI_END", MODEL, lvl, c.get("finishReason"), len(t), "characters | tokens in", i, "out", o, "| cost US$%.2f | total %s" % (usd, B))
