#!/bin/bash
# THE OWNER'S SWITCH for the new-rule pilot (four coins: BTC, ETH, SOL, XRP; real-ask rule). Run by the owner only. Claude never runs this.
# Before running, in /home/weatherbot/crypto_lab/pilot.env:
#   1. add newrule to the list that is there now:  CRYPTO_LIVE_STRATEGIES=headstart,newrule
#      (headstart is already named; it stays stopped by its own rule-text check. Do not add any other name.)
#   2. check the three money lines, which BOTH pilots read: CRYPTO_PILOT_STAKE_USDC (at least 3; one order per coin per window, so up to
#      four orders of this size at once), CRYPTO_PILOT_DAILY_STOP_USDC and CRYPTO_PILOT_TOTAL_STOP_USDC. Money in open bets counts as lost
#      until it settles: with a stake of 3, a stop of 10 lets three orders be open together and blocks the fourth.
#      Each pilot counts its own stops (ledger data/newrule_live), so the two pilots' stops add up if head start ever trades again.
#   3. CRYPTO_PILOT_HOURS_UTC, if present, limits this pilot's hours too.
# Stop at once:   touch /home/weatherbot/crypto_lab/data/newrule_live/HALT   (this script will not remove that file: remove it yourself to trade again)
# Back to dry run: systemctl --user stop ct-newrule, then start it again without the settings file (see LEDGER.md, 7 Dec 2026).
set -u
export XDG_RUNTIME_DIR=/run/user/$(id -u); R=/home/weatherbot/crypto_lab; L=$R/logs/newrule_paper.log
grep -q '^CRYPTO_LIVE_STRATEGIES=.*newrule' $R/pilot.env || { echo "pilot.env does not name newrule in CRYPTO_LIVE_STRATEGIES: nothing changed"; exit 1; }
grep -q '^CRYPTO_LIVE_ENABLED=true' $R/pilot.env || { echo "pilot.env does not have CRYPTO_LIVE_ENABLED=true: nothing changed"; exit 1; }
[ -e "$R/data/newrule_live/HALT" ] && { echo "stop file data/newrule_live/HALT is present: remove it yourself if you mean to trade; nothing changed"; exit 1; }
echo "These settings will be used for REAL orders on BTC, ETH, SOL and XRP (up to four orders of the stake at once):"
grep -E '^CRYPTO_(LIVE_STRATEGIES|PILOT_(STAKE|DAILY_STOP|TOTAL_STOP)_USDC|PILOT_HOURS_UTC)=' $R/pilot.env
read -r -p "Type GO to start the new-rule pilot with real orders, anything else to leave it as it is: " ans
[ "$ans" = "GO" ] || { echo "nothing changed"; exit 1; }
echo "waiting for a quiet part of the 15-minute window..."
while :; do s=$(( $(date +%s) % 900 )); [ "$s" -ge 120 ] && [ "$s" -le 720 ] && break; sleep 5; done
n=$(wc -l < "$L")
systemctl --user stop ct-newrule; systemctl --user reset-failed ct-newrule 2>/dev/null
systemd-run --user --unit ct-newrule -p EnvironmentFile=$R/pilot.env /usr/bin/bash -c "cd $R/pkg_nr1 && exec nice -n 5 ../venv/bin/python -u -W ignore newrule_paper.py --model-dir $R/model_newrule --out $R/data/newrule_paper --until 2027-03-01T00:00:00 >> $L 2>&1"
for i in $(seq 30); do sleep 2; tail -n +$((n + 1)) "$L" | grep -q "order path:" && break; done   # only lines written by THIS start
echo "unit: $(systemctl --user is-active ct-newrule)"
tail -n +$((n + 1)) "$L" | grep -E "newrule_paper_v|order path:" || echo "no 'order path' line yet after 60 s: check $L before assuming anything"
echo "If the line above says 'dry run (...)', no real order will be sent: the reason is in the brackets."
