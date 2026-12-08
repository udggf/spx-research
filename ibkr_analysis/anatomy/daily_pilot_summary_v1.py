"""Daily Discord summary of the crypto pilot (owner 8 Dec 2026: "give daily summary each day on whether its working fine"). READ-ONLY on the pilot.
VPS cron 23:37 UTC (09:37 AEST): ~/crypto_lab/venv/bin/python ~/crypto_lab/daily_pilot_summary.py [--print]
Runs the 24-hour check (check_pilot_hourly.py 24) and adds the last 24 h of live trades and the totals since the start. Never prints the webhook."""
import csv, datetime, subprocess, sys, time
import httpx

R = "/home/weatherbot/crypto_lab"; now = time.time(); tz = datetime.timezone(datetime.timedelta(hours=10))
def check(hours):  # noqa: E302
    c = subprocess.run([f"{R}/venv/bin/python", f"{R}/check_pilot_hourly.py", str(hours)], capture_output=True, text=True, timeout=600)
    return c, [x for x in c.stdout.strip().splitlines() if x.strip()] or [f"check did not run (exit {c.returncode}): {c.stderr.strip()[-200:]}"]
_, lines24 = check(24)                                   # counts for the day
chk, lines = check(3)                                    # problems: only what is still happening (owner 8 Dec: "if its things in past not present dont show it")
ok = "ALL OK" in lines[-1] and chk.returncode == 0
unit = subprocess.run(["systemctl", "--user", "is-active", "ct-newrule"], capture_output=True, text=True).stdout.strip()

L = [x for x in csv.DictReader(open(f"{R}/data/newrule_live/intents.csv")) if x["mode"] == "live" and x["pnl"] not in ("", None)]
day = [x for x in L if int(x["t0"]) >= now - 86400]
def line(rows):  # noqa: E302
    if not rows: return "no settled trades"
    pnl = sum(float(x["pnl"]) for x in rows); won = sum(float(x["pnl"]) > 0 for x in rows)
    return f"{len(rows)} trades, {won} won ({won / len(rows):.0%}), {pnl:+.2f} USD"

ck = next((x for x in lines if x.startswith("CHECK")), "CHECK line missing")
head = next((x for x in lines24 if x.startswith("CHECK")), "CHECK line missing").split(";")[0].replace("CHECK last 24 h: ", "")
alarm = next((p.strip() for p in ck.split(";") if "edge alarm" in p), "edge alarm not read")
probs = []
for p in " ".join(lines).split("PROBLEM:")[1:]:
    p = p.strip().split(";")[0]; where, _, why = p.partition(": ")
    probs.append(f"  - {where}: {why.split('SAFE_PASSAGE_BLOCKED: ')[-1].split(' (')[0].strip(chr(39) + ')')[:100]}")
start = datetime.datetime.fromtimestamp(min((int(x["t0"]) for x in L), default=now), tz)
msg = "\n".join([
    f"**Crypto pilot status report, {datetime.datetime.fromtimestamp(now, tz):%a %d %b %H:%M} AEST: {'WORKING FINE' if ok and unit == 'active' else 'NEEDS A LOOK'}**",
    f"- running: {'yes' if unit == 'active' else 'NO (' + unit + ')'}",
    f"- last 24 h: {head}",
    f"- {alarm} (halts by itself at 2.0)",
    f"- problems now (last 3 h): {'none' if ok else str(len(probs))}", *probs[:6],
    f"- trades settled, last 24 h: {line(day)}",
    f"- since live start ({start:%d %b}): {line(L)} (ledger fee 0.07; the exchange charges less)",
    "- total stop -30 USD halts the pilot by itself",
])
if "--print" in sys.argv: print(msg); sys.exit(0)
try:
    r = httpx.post(open(f"{R}/discord_webhook.txt").read().strip(), json={"content": msg[:1990]}, timeout=20)
    print(f"{datetime.datetime.now(tz):%Y-%m-%d %H:%M} posted, HTTP {r.status_code}, {'ok' if ok else 'needs a look'}")
except Exception as e:  # noqa: BLE001  never print the exception text: it can hold the webhook address
    print(f"{datetime.datetime.now(tz):%Y-%m-%d %H:%M} post failed: {type(e).__name__}")
