#!/usr/bin/env python3
"""Talk to Claude Fable 5.2 from train2, one conversation ("thread") at a time, with a hard dollar cap.

Usage (on train2):
  ~/fable/venv/bin/python ~/fable/ask_fable.py THREAD [--file PATH ...] [--effort high] [--estimate] < prompt.txt
    THREAD   a short name; the conversation is kept in ~/fable/threads/THREAD.json and continues on the next call
    --file   attach a text file (only from ~/mm/ag_work/n6_docs/ or ~/fable/attach/, at most 400 KB each)
    --estimate  count the input tokens and show the projected cost; send nothing
Key: read from ~/.anthropic_key (never printed, never logged). Cap: ~/fable/budget.json {"cap_usd": N}; a call that could pass
the cap is refused. Every call is logged in ~/fable/ledger.csv (tokens and dollars, no content). Replies are saved in ~/fable/out/.
Model claude-fable-5-2, thinking always on (effort controls depth), server-side refusal fallback on ("default")."""
import argparse, csv, datetime, json, os, sys
import anthropic

H = os.path.expanduser("~"); F = os.path.join(H, "fable")
ALLOWED = [os.path.join(H, "mm", "ag_work", "n6_docs"), os.path.join(F, "attach")]
RATE = {"in": 8.0, "out": 40.0, "cache_read": 0.20, "cache_write": 10.0}       # $ per million tokens, Fable 5.2
OUT_GUESS = 60000                                                                # output tokens assumed when checking the cap
SYSTEM = ("You are an independent senior quantitative researcher and machine-learning engineer reviewing research designs for "
          "short-horizon trading on liquid US index products. Be concrete and critical. Say plainly when something will not work "
          "or cannot be tested honestly. Prefer specific definitions, numbers and failure modes over general advice. "
          "Write in plain words; keep answers as short as the question allows.")

ap = argparse.ArgumentParser(); ap.add_argument("thread"); ap.add_argument("--file", action="append", default=[])
ap.add_argument("--effort", default="high", choices=["low", "medium", "high", "xhigh", "max"]); ap.add_argument("--estimate", action="store_true"); ap.add_argument("--max-tokens", type=int, default=128000)
a = ap.parse_args()
assert a.thread.replace("_", "").replace("-", "").isalnum(), "thread name: letters, digits, - and _ only"
prompt = sys.stdin.read().strip(); assert prompt, "empty prompt on stdin"

blocks = []
for p in a.file:
    rp = os.path.realpath(os.path.expanduser(p))
    assert any(rp.startswith(os.path.realpath(r) + os.sep) for r in ALLOWED), "attachment outside the allowed folders: " + p
    assert os.path.getsize(rp) <= 400_000, "attachment over 400 KB: " + p
    blocks.append({"type": "text", "text": "<file name=\"%s\">\n%s\n</file>" % (os.path.basename(rp), open(rp, encoding="utf-8", errors="replace").read())})
blocks.append({"type": "text", "text": prompt})

tp = os.path.join(F, "threads", a.thread + ".json")
th = json.load(open(tp)) if os.path.exists(tp) else {"messages": []}
msgs = th["messages"] + [{"role": "user", "content": blocks}]

key = open(os.path.join(H, ".anthropic_key")).read().strip()
client = anthropic.Anthropic(api_key=key, timeout=1800.0); del key

cap = json.load(open(os.path.join(F, "budget.json")))["cap_usd"]
lp = os.path.join(F, "ledger.csv")
spent = sum(float(r["usd"]) for r in csv.DictReader(open(lp))) if os.path.exists(lp) else 0.0
n_in = client.messages.count_tokens(model="claude-fable-5-2", system=SYSTEM, messages=msgs).input_tokens
worst = (n_in * RATE["cache_write"] + OUT_GUESS * RATE["out"]) / 1e6
print("[fable] thread %s | input %d tokens | this call up to about $%.2f | spent $%.2f of $%.2f cap" % (a.thread, n_in, worst, spent, cap), flush=True)
if a.estimate: sys.exit(0)
if spent + worst > cap: sys.exit("[fable] REFUSED: this call could pass the cap. Raise cap_usd in ~/fable/budget.json only on the owner's word.")

texts, parts = [], 0
while True:                                                                     # auto-continue when a reply hits the output limit (owner: no limit)
    with client.beta.messages.stream(model="claude-fable-5-2", max_tokens=a.max_tokens, system=SYSTEM, messages=msgs,
                                     cache_control={"type": "ephemeral"}, output_config={"effort": a.effort},
                                     betas=["server-side-fallback-2026-07-01"], fallbacks="default") as st:
        msg = st.get_final_message()
    parts += 1
    u = msg.usage; cw = u.cache_creation_input_tokens or 0; cr = u.cache_read_input_tokens or 0
    usd = (u.input_tokens * RATE["in"] + u.output_tokens * RATE["out"] + cr * RATE["cache_read"] + cw * RATE["cache_write"]) / 1e6
    new = not os.path.exists(lp)
    with open(lp, "a", newline="") as fh:
        w = csv.writer(fh)
        if new: w.writerow(["utc", "thread", "model", "effort", "input", "cache_write", "cache_read", "output", "stop", "usd"])
        w.writerow([datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S"), a.thread, msg.model, a.effort, u.input_tokens, cw, cr, u.output_tokens, msg.stop_reason, "%.4f" % usd])
    spent += usd; texts.append("\n".join(b.text for b in msg.content if b.type == "text"))
    if msg.stop_reason != "max_tokens" or parts >= 3: break
    if spent + worst > cap: texts.append("[fable] stopped: continuing could pass the cap"); break
    msgs = msgs + [{"role": "assistant", "content": msg.to_dict()["content"]}, {"role": "user", "content": [{"type": "text", "text": "Continue exactly where you stopped."}]}]
    print("[fable] reply hit the output limit; continuing (part %d)" % (parts + 1), flush=True)
text = "\n".join(texts)
if msg.stop_reason == "refusal":
    text = "[refused: %s]\n%s" % (getattr(msg.stop_details, "category", None), text)
else:                                                                           # keep the conversation only when it completed
    th["messages"] = msgs + [{"role": "assistant", "content": msg.to_dict()["content"]}]
    tmp = tp + ".tmp"; json.dump(th, open(tmp, "w")); os.replace(tmp, tp)
k = sum(1 for m in th["messages"] if m["role"] == "assistant")
op = os.path.join(F, "out", "%s_%02d.md" % (a.thread, k)); open(op, "w").write(text)
print(text); print("\n[fable] %s | stop %s | in %d (+%d cache write, %d cache read) out %d | $%.4f | total $%.2f of $%.2f | saved %s"
      % (msg.model, msg.stop_reason, u.input_tokens, cw, cr, u.output_tokens, usd, spent, cap, op))
