"""Measure the bot's own code path (no model, no network) and the size of what the agent is sent.

    python tools/timing.py

Runs on the simulated market and broker from the tests; touches no account and no API.
"""
import json, statistics, sys, tempfile, time as systime
from datetime import datetime, timedelta, time
from decimal import Decimal as D
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]
import yaml
from conftest import values
import test_engine as te
from adapters.broker import OptionContract, Quote
from core import gate
from core.decision import bundle, validate, contract

tmp = Path(tempfile.mkdtemp())
def write_config(data=None, text=None, name="preview.yaml"):
    p = tmp / name; p.write_text(yaml.safe_dump(data or values(tmp))); return p

# --- prompt size: a realistic night: ±4.5 band (strikes 581–589: 9 strikes × call+put), 30 one-minute bars, 1 position
h = te.Harness(tmp, write_config, answers=[te.enter()] + [te.HOLD] * 10)
te.start(h)
for m in range(30):
    h.clock.set(te.et(10, m)); h.quotes(585.0 + m * 0.01, te.BOOK)
quotes = {(s, r): (0.30, 0.32) for s in range(582, 590) for r in "CP"}
h.clock.set(te.et(10, 30)); h.quotes(585.3, quotes)
ctx = h.loop._context(te.et(10, 30))
snap = bundle.snapshot(te.et(10, 30), h.cfg, h.market, 30, h.book.positions.values(), None,
                       bundle.SessionView("trading", 1, D(0), D(0)))
user = bundle.render(snap)
prompt = (ROOT / "agent/prompts/v1.md").read_text()
box = h.loop.system[1]
answer = te.enter()
def tokens(s): return round(len(s) / 4)  # rough: about 4 characters a token for English and JSON
print(f"PROMPT  instructions {len(prompt):,} chars ≈ {tokens(prompt):,} tokens; box {len(box):,} ≈ {tokens(box):,}; "
      f"snapshot {len(user):,} ≈ {tokens(user):,} (options {len(snap['options'])}, bars {len(snap['bars'])}); "
      f"answer ≈ {tokens(answer):,} tokens")

# --- timings
def timed(fn, n):
    out = []
    for _ in range(n):
        t0 = systime.perf_counter(); fn(); out.append((systime.perf_counter() - t0) * 1000)
    return statistics.median(out), max(out)

intent = gate.EntryIntent("SPY", "call_debit_spread", (gate.Leg("C", D("585"), "buy"), gate.Leg("C", D("586"), "sell")),
                          D("0.32"), D("0.32"), 3, 100, gate.ExitPlan(D("0.16"), D("0.6"), time(15, 0)), True)
state = h.loop._state(te.et(10, 30))
print("GATE    all 20 checks: median %.3f ms, worst %.3f ms" % timed(lambda: gate.evaluate(intent, state, h.cfg), 2000))
print("CHECK   validate an answer: median %.3f ms, worst %.3f ms" % timed(lambda: validate.check(answer, ctx), 2000))
print("BUNDLE  build and render a snapshot: median %.3f ms, worst %.3f ms" % timed(
    lambda: bundle.render(bundle.snapshot(te.et(10, 30), h.cfg, h.market, 30, h.book.positions.values(), None,
                                          bundle.SessionView("trading", 1, D(0), D(0)))), 500))

# a whole decision without the model: snapshot → (instant answer) → validate → size → gate → order (simulated)
def one_decision():
    hh = te.Harness(Path(tempfile.mkdtemp()), write_config, answers=[te.enter()])
    hh.loop.start(te.et(9, 35), te.GOOD); hh.clock.set(te.et(9, 41)); hh.quotes(585.12, te.BOOK)
    t0 = systime.perf_counter(); hh.loop.tick(te.et(9, 41)); dt = (systime.perf_counter() - t0) * 1000
    assert hh.book.positions
    return dt
runs = [one_decision() for _ in range(40)]
print("DECIDE  one interval, answer to simulated fill (incl. event-log writes): median %.2f ms, worst %.2f ms"
      % (statistics.median(runs), max(runs)))

# a conditional entry: from the quote that crosses the trigger to the fill
def one_trigger():
    trig = {"when": "above", "price": 585.5, "until": "11:00"}
    hh = te.Harness(Path(tempfile.mkdtemp()), write_config, answers=[te.enter(trigger=trig, max_entry_price=0.40)])
    te.start(hh)
    hh.clock.set(te.et(9, 45))
    qs = [Quote(te.SPY, None, 585.49, 585.51, 1, 1, None, None, 1),
          Quote(5851, None, 0.55, 0.57, 1, 1, None, None, 1), Quote(5861, None, 0.19, 0.20, 1, 1, None, None, 1)]
    t0 = systime.perf_counter(); hh.loop.on_quotes(qs, te.et(9, 45)); dt = (systime.perf_counter() - t0) * 1000
    assert hh.book.positions
    return dt
runs = [one_trigger() for _ in range(40)]
print("TRIGGER quote crossing the trigger to simulated fill: median %.2f ms, worst %.2f ms"
      % (statistics.median(runs), max(runs)))

# the order manager building and handing a bracket to the (simulated) broker
def one_bracket():
    hh = te.Harness(Path(tempfile.mkdtemp()), write_config, answers=[te.enter()], broker=True)
    hh.loop.start(te.et(9, 35), te.GOOD); hh.clock.set(te.et(9, 41)); hh.quotes(585.12, te.BOOK)
    t0 = systime.perf_counter(); hh.loop.tick(te.et(9, 41)); dt = (systime.perf_counter() - t0) * 1000
    assert hh.book.working
    return dt
runs = [one_bracket() for _ in range(40)]
print("ORDERS  answer to bracket handed to the broker (4 orders, logged): median %.2f ms, worst %.2f ms"
      % (statistics.median(runs), max(runs)))
