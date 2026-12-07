#!/bin/bash
# THE OWNER'S SWITCH for the new-rule model pilot. Run by the owner only. Claude never runs this.
# Before running: in /home/weatherbot/crypto_lab/pilot.env add newrule to the list, e.g.  CRYPTO_LIVE_STRATEGIES=newrule
# (stake / daily stop / total stop are read from the same file: CRYPTO_PILOT_STAKE_USDC, CRYPTO_PILOT_DAILY_STOP_USDC, CRYPTO_PILOT_TOTAL_STOP_USDC).
# Stop at once:   touch /home/weatherbot/crypto_lab/data/newrule_live/HALT
# Back to dry run: systemctl --user stop ct-newrule, then start it again without the settings file (see LEDGER.md, 7 Dec 2026).
set -u
export XDG_RUNTIME_DIR=/run/user/$(id -u); R=/home/weatherbot/crypto_lab
grep -q '^CRYPTO_LIVE_STRATEGIES=.*newrule' $R/pilot.env || { echo "pilot.env does not name newrule in CRYPTO_LIVE_STRATEGIES: nothing changed"; exit 1; }
grep -E '^CRYPTO_PILOT_(STAKE|DAILY_STOP|TOTAL_STOP)_USDC=' $R/pilot.env
echo "waiting for a quiet part of the 15-minute window..."
while :; do s=$(( $(date +%s) % 900 )); [ "$s" -ge 120 ] && [ "$s" -le 720 ] && break; sleep 5; done
systemctl --user stop ct-newrule; systemctl --user reset-failed ct-newrule 2>/dev/null
rm -f "$R/data/newrule_live/HALT"
systemd-run --user --unit ct-newrule -p EnvironmentFile=$R/pilot.env /usr/bin/bash -c "cd $R/pkg_nr1 && exec nice -n 5 ../venv/bin/python -u -W ignore newrule_paper.py --model-dir $R/model_newrule --out $R/data/newrule_paper --until 2027-03-01T00:00:00 >> $R/logs/newrule_paper.log 2>&1"
sleep 15
echo "unit: $(systemctl --user is-active ct-newrule)"; grep "order path:" "$R/logs/newrule_paper.log" | tail -1
