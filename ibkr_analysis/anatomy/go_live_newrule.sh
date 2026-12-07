#!/bin/bash
# THE OWNER'S SWITCH for the new-rule model pilot. Run by the owner only. Claude never runs this.
# Before running: in /home/weatherbot/crypto_lab/pilot.env add newrule to the list, e.g.  CRYPTO_LIVE_STRATEGIES=headstart,newrule
# The file must also hold CRYPTO_LIVE_ENABLED=true (it does since the head-start pilot) and the stake / daily stop / total stop:
# CRYPTO_PILOT_STAKE_USDC, CRYPTO_PILOT_DAILY_STOP_USDC, CRYPTO_PILOT_TOTAL_STOP_USDC. Stake must be at least 3.25 (5 shares at up to 0.65).
# NOTE: the stops are counted per pilot (own ledger data/newrule_live). If the head-start pilot also trades, the two stops add up.
# Stop at once:   touch /home/weatherbot/crypto_lab/data/newrule_live/HALT   (this script will not remove that file: remove it yourself to trade again)
# Back to dry run: systemctl --user stop ct-newrule, then start it again without the settings file (see LEDGER.md, 7 Dec 2026).
set -u
export XDG_RUNTIME_DIR=/run/user/$(id -u); R=/home/weatherbot/crypto_lab; L=$R/logs/newrule_paper.log
grep -q '^CRYPTO_LIVE_STRATEGIES=.*newrule' $R/pilot.env || { echo "pilot.env does not name newrule in CRYPTO_LIVE_STRATEGIES: nothing changed"; exit 1; }
grep -q '^CRYPTO_LIVE_ENABLED=true' $R/pilot.env || { echo "pilot.env does not have CRYPTO_LIVE_ENABLED=true: nothing changed"; exit 1; }
[ -e "$R/data/newrule_live/HALT" ] && { echo "stop file data/newrule_live/HALT is present: remove it yourself if you mean to trade; nothing changed"; exit 1; }
grep -E '^CRYPTO_(LIVE_STRATEGIES|PILOT_(STAKE|DAILY_STOP|TOTAL_STOP)_USDC)=' $R/pilot.env
echo "waiting for a quiet part of the 15-minute window..."
while :; do s=$(( $(date +%s) % 900 )); [ "$s" -ge 120 ] && [ "$s" -le 720 ] && break; sleep 5; done
n=$(wc -l < "$L")
systemctl --user stop ct-newrule; systemctl --user reset-failed ct-newrule 2>/dev/null
systemd-run --user --unit ct-newrule -p EnvironmentFile=$R/pilot.env /usr/bin/bash -c "cd $R/pkg_nr1 && exec nice -n 5 ../venv/bin/python -u -W ignore newrule_paper.py --model-dir $R/model_newrule --out $R/data/newrule_paper --until 2027-03-01T00:00:00 >> $L 2>&1"
for i in $(seq 30); do sleep 2; tail -n +$((n + 1)) "$L" | grep -q "order path:" && break; done   # only lines written by THIS start
echo "unit: $(systemctl --user is-active ct-newrule)"
tail -n +$((n + 1)) "$L" | grep "order path:" || echo "no 'order path' line yet after 60 s: check $L before assuming anything"
