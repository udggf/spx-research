#!/bin/bash
# Overnight health check of the crypto Discord bots and the live pilot (owner 9 Dec 2026: "monitor discord bot, if major error intervene,
# check hourly"). READ-ONLY: prints status lines; restarts nothing. URLs are masked and only exception type names are printed.
# VPS: bash ~/crypto_lab/ops_overnight_check_v1.sh
R=/home/weatherbot/crypto_lab; L=$R/logs
echo "time $(TZ=Australia/Brisbane date '+%d %b %H:%M') AEST"
for u in ct-discord ct-discordbot ct-newrule ct-newrule-late ct-newrule-after ct-book5m1h ct-health ct-inwindow ct-liqrec; do
  echo "unit $u $(systemctl --user is-active $u 2>/dev/null)"
done
pgrep -f signer_daemon.py >/dev/null && echo "signer running" || echo "signer NOT RUNNING"
f=$(ls -t $R/data/newrule_paper/decisions_*.jsonl 2>/dev/null | head -1)
[ -n "$f" ] && echo "decisions last written $(( ($(date +%s) - $(stat -c %Y "$f")) / 60 )) min ago" || echo "decisions file MISSING"
for g in discord.log discord_listen.log newrule_paper.log health_monitor.out; do
  [ -f $L/$g ] || { echo "log $g missing"; continue; }
  age=$(( ($(date +%s) - $(stat -c %Y $L/$g)) / 60 ))
  n=$(find $L/$g -mmin -65 >/dev/null 2>&1 && tail -n 400 $L/$g | grep -c -E "Traceback|Error|Exception")
  last=$(tail -n 400 $L/$g | grep -o -E "[A-Za-z_.]*(Error|Exception)\b" | tail -1)
  echo "log $g written ${age} min ago, error-ish lines in last 400: $n ${last:+(last: $last)}"
done
python3 - <<'EOF'
import csv, time, datetime as D
from zoneinfo import ZoneInfo
A = ZoneInfo("Australia/Brisbane"); t0 = D.datetime.now(A).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
rows = [r for r in csv.DictReader(open("/home/weatherbot/crypto_lab/data/newrule_live/intents.csv")) if r.get("mode") == "live" and float(r["t0"]) >= t0]
st = {}
for r in rows: st[r["status"]] = st.get(r["status"], 0) + 1
done = [r for r in rows if r["status"] in ("FILLED", "PARTIAL") and r["pnl"] != ""]
pnl = sum(float(r["pnl"]) for r in done); won = sum(float(r["pnl"]) > 0 for r in done)
last = max((float(r["t0"]) for r in rows), default=None)
print(f"today orders {len(rows)} {st}; settled {len(done)} won {won} P&L {pnl:+.2f}; last order "
      + (D.datetime.fromtimestamp(last, A).strftime('%H:%M') if last else "none"))
EOF
df -h / | tail -1 | awk '{print "disk used " $5}'
