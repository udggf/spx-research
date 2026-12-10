"""Hourly check that the new-rule live pilot works as written (owner 7 Dec 2026: "make sure it functions as expected"). READ-ONLY.
VPS: ~/crypto_lab/venv/bin/python check_pilot_hourly.py [hours=1]
Checks, for the windows of the last N hours:
  1. one decision per 15-minute window, made about 5 s before the open; no errors in the recorder's log
  2. each model's cap = floor((p_side - 0.0175 - 0.03) * 100) / 100, never above 0.60; "clears" = best ask <= cap; an order exactly when one
     clears (and the two do not clear opposite sides), on the clearing side, limit = the larger clearing cap
  3. every order decision has its ledger row; a fill never above its limit; no order the vault or exchange refused (status ERROR)
  4. each settled result agrees with the exchange's result and with shares - paid - fee (won) or - paid - fee (lost)
  4b. the markets' rules text is unchanged from the copy saved on 8 Dec, and no window was skipped for rule wording
  5. Discord has seen every final row (and every settled one as settled); the services are running."""
import csv, datetime, glob, json, math, os, re, subprocess, sys, time
import httpx

R = "/home/weatherbot/crypto_lab"; H = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
now = time.time(); lo = now - H * 3600; tz = datetime.timezone(datetime.timedelta(hours=10)); bad = []
hm = lambda t: datetime.datetime.fromtimestamp(t, tz).strftime("%H:%M")  # noqa: E731

# 1. decisions and log
D = []
for f in sorted(glob.glob(f"{R}/data/newrule_paper/decisions_*.jsonl"))[-2:]:
    for ln in open(f):
        try: r = json.loads(ln)
        except ValueError: continue
        if lo <= r.get("t0", 0) <= now + 60: D.append(r)
wins = sorted({r["t0"] for r in D}); want = [t for t in range(int(lo // 900 + 1) * 900, int(now) + 1, 900)]
miss = [hm(t) for t in want if t not in wins]
if miss: bad.append(f"no decision for window(s) {', '.join(miss)}")
late = [f"{r['coin']} {hm(r['t0'])} at {r.get('t_feat')} s" for r in D if r.get("t_feat") is not None and not -6.5 <= float(r["t_feat"]) <= -2.5]
if late: bad.append("decision timing off: " + "; ".join(late[:4]))
log = open(f"{R}/logs/newrule_paper.log", errors="replace").read().splitlines()[-2000:]
first = lo - 900; yr = datetime.datetime.now(datetime.timezone.utc).year; start = 0          # only lines written in the checked hours
for i, l in enumerate(log):
    m = re.match(r"(\d\d)-(\d\d) (\d\d):(\d\d)Z feat", l)
    if m and datetime.datetime(yr, *map(int, m.groups()), tzinfo=datetime.timezone.utc).timestamp() >= first: start = i; break
else: start = len(log)
errs = [l for l in log[start:] if re.search(r"error|Traceback|refus", l, re.I)]
if errs: bad.append(f"{len(errs)} error line(s) in the recorder log tail, last: {errs[-1][:160]}")

# 2. order rule recomputed from the recorded chances and books
n_dec = n_ord = 0
for r in D:
    o = r.get("order")
    if not o or "models" not in o: continue            # decisions of rules before v1.8 (dry run) are not checked
    n_dec += 1; ok = []
    voters = (("S1-base", "side2", "p2_side"), ("M2", "side3", "p3_side")) + ((("M3", "side4", "p4_side"),) if o["models"].get("M3", {}).get("vote") else ())   # v1.14
    for name, sk, pk in voters:
        asks = r["books"][r[sk]]["asks"]; cap = min(math.floor((r[pk] - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60)
        m = o["models"][name]
        if abs(m["cap"] - cap) > 1e-9 or m["side"] != r[sk]: bad.append(f"{r['coin']} {hm(r['t0'])} {name}: cap {m['cap']} recorded, {cap} recomputed")
        clears = bool(asks) and asks[0][0] <= cap + 1e-9
        if clears != m["ok"]: bad.append(f"{r['coin']} {hm(r['t0'])} {name}: clears {m['ok']} recorded, {clears} recomputed")
        if clears: ok.append((r[sk], cap))
    should = bool(ok) and len({s for s, _ in ok}) == 1
    if should != bool(o.get("side")): bad.append(f"{r['coin']} {hm(r['t0'])}: order {'missing' if should else 'sent though it should not be'}")
    if should:
        n_ord += 1; side, lim = ok[0][0], max(c for _, c in ok)
        if o["side"] != side or abs(o["cap"] - lim) > 1e-9: bad.append(f"{r['coin']} {hm(r['t0'])}: order {o['side']} {o['cap']}, rule says {side} {lim}")

# 3. ledger rows for the orders; fills within the limit
L = [x for x in csv.DictReader(open(f"{R}/data/newrule_live/intents.csv")) if x["mode"] == "live"]
key = {(int(x["t0"]), x["coin"]): x for x in L}
for r in D:
    o = r.get("order") or {}
    if o.get("side") and o.get("mode") == "live" and (r["t0"], r["coin"]) not in key and r["t0"] < now - 30: bad.append(f"{r['coin']} {hm(r['t0'])}: order decided, no ledger row")
for x in L:
    if x["fill_avg"] not in ("", None) and float(x["fill_avg"]) > float(x["limit"]) + 1e-9: bad.append(f"{x['coin']} {hm(int(x['t0']))}: filled {x['fill_avg']} above limit {x['limit']}")
    if x["status"] == "ERROR" and int(x["t0"]) >= lo: bad.append(f"{x['coin']} {hm(int(x['t0']))}: order not sent, " + next((v for v in x.values() if isinstance(v, str) and "Error" in v), "")[:120])

# 4. settled results against the exchange
c = httpx.Client(timeout=8.0)
for x in L:
    if x["pnl"] in ("", None) or int(x["t0"]) < lo - 3600: continue
    try:
        m = c.get(f"https://gamma-api.polymarket.com/markets/{x['market_id']}").json(); op = json.loads(m.get("outcomePrices") or "[]")
        if len(op) == 2 and op[0] in ("0", "1") and int(op[0] == "1") != int(x["outcome_up"]): bad.append(f"{x['coin']} {hm(int(x['t0']))}: booked up={x['outcome_up']}, exchange {op}")
    except Exception as e: bad.append(f"{x['coin']} {hm(int(x['t0']))}: exchange read failed {type(e).__name__}")
    won = (int(x["outcome_up"]) == 1) == (x["side"] == "UP"); exp = (float(x["fill_shares"]) if won else 0) - float(x["fill_usd"]) - float(x["fee"] or 0)
    if abs(exp - float(x["pnl"])) > 0.01: bad.append(f"{x['coin']} {hm(int(x['t0']))}: pnl {x['pnl']}, expected {exp:.4f}")
for x in L:
    if x["pnl"] in ("", None) and x["status"] in ("FILLED", "PARTIAL") and int(x["t0"]) + 900 + 600 < now: bad.append(f"{x['coin']} {hm(int(x['t0']))}: not settled 10 min after the close")

# 4b. the markets' rules text: any change from the copy saved on 8 Dec (settlement source, tie rule, averaging) is a problem, and so is
#     any window the pilot skipped because the wording check failed (the pilot then goes quiet instead of trading)
skipped = [f"{r['coin']} {hm(r['t0'])}" for r in D if str(r.get("skip", "")).startswith("rule wording")]
if skipped: bad.append("pilot skipped for rule wording: " + ", ".join(skipped[:6]))
REF = f"{R}/data/health/rules_ref.json"; ref = json.load(open(REF)) if os.path.exists(REF) else {}; t_now = int(now // 900 * 900)
for coin in ("BTC", "ETH", "SOL", "XRP"):
    try:
        ev = c.get("https://gamma-api.polymarket.com/events", params={"slug": f"{coin.lower()}-updown-15m-{t_now}"}).json()
        m = ev[0]["markets"][0]; txt = " ".join((m.get("description") or "").split()) + " | " + str(m.get("resolutionSource")) + " | " + str(m.get("outcomes"))
        if coin not in ref: ref[coin] = txt; json.dump(ref, open(REF, "w"), indent=1)      # first run: save today's text as the reference
        elif txt != ref[coin]: bad.append(f"{coin} rules text CHANGED from the saved copy: {txt[:200]}")
    except Exception as e: bad.append(f"{coin} rules text could not be read: {type(e).__name__}")

# 5. Discord and services
st = json.load(open(f"{R}/data/health/discord_state.json")).get("live_seen", {})
for x in L:
    k = f"{x['t0']}:{x['coin']}"
    if x["status"] in ("", "PENDING", "SENT") or int(x["t0"]) < 1796639400: continue
    if k not in st: bad.append(f"Discord has not posted {x['coin']} {hm(int(x['t0']))}")
    elif x["pnl"] not in ("", None) and st[k] != "settled" and int(x["t0"]) + 900 + 120 < now: bad.append(f"Discord has not posted the result of {x['coin']} {hm(int(x['t0']))}")
dl = open(f"{R}/logs/discord.log", errors="replace").read().splitlines()[-200:]
fails = [l for l in dl if "FAILED" in l or "error" in l.lower()]
if fails: bad.append(f"Discord log: {fails[-1][:140]}")
for u in ("ct-newrule", "ct-discord", "ct-discordbot", "ct-newrule-after"):
    s = subprocess.run(["systemctl", "--user", "is-active", u], capture_output=True, text=True).stdout.strip()
    if s != "active": bad.append(f"{u} is {s}")
s = subprocess.run(["systemctl", "is-active", "polymarket-signer"], capture_output=True, text=True).stdout.strip()
if s != "active": bad.append(f"vault is {s}")
if os.path.exists(f"{R}/data/newrule_live/HALT"): bad.append("HALT: " + open(f"{R}/data/newrule_live/HALT").read().strip())

# 6. edge-loss alarm (Page's Bernoulli CUSUM, 58% working edge against 50% dead; alarm at 2.0, about one false alarm a month at 25 bets a day;
#    research/NOTE_2026-12-08_carbon-loss-minimisation-read_v1.md). Monitoring only: it changes nothing in the pilot.
cs = 0.0; ef = f"{R}/data/newrule_live/EDGE_ALARM_FROM"; ea_from = int(open(ef).read().strip() or 0) if os.path.exists(ef) else 0   # as live_exec v1.13
for x in sorted((x for x in L if x["pnl"] not in ("", None) and int(x["t0"]) > ea_from), key=lambda x: (int(x["t0"]), x["coin"])):
    cs = max(0.0, cs + (math.log(0.50 / 0.58) if float(x["pnl"]) > 0 else math.log(0.50 / 0.42)))
if cs >= 2.0: bad.append(f"edge-loss alarm: CUSUM {cs:.2f} >= 2.0 (results look like no edge; owner's call)")
print(f"CHECK last {H:g} h: {len(wins)} windows, {n_dec} coin decisions, {n_ord} orders by the rule; edge alarm {cs:.2f} / 2.0; {'ALL OK' if not bad else str(len(bad)) + ' PROBLEM(S)'}")
for b in bad: print("  PROBLEM:", b)
