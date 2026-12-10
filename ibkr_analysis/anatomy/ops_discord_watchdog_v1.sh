#!/bin/bash
# Hourly VPS watchdog for the two crypto Discord bots only (owner 9 Dec 2026: "monitor discord bot, if major error intervene, check hourly").
# Runs on the VPS so it works while the laptop is off. Restarts ct-discord / ct-discordbot with their saved commands if not active; touches
# nothing else (not the live pilot, not the signer, not the weather services). Log: ~/crypto_lab/logs/ops_watchdog.log
export XDG_RUNTIME_DIR=/run/user/$(id -u)
F=/home/weatherbot/crypto_lab/ops_unit_cmds_20261209.txt; LOG=/home/weatherbot/crypto_lab/logs/ops_watchdog.log
for u in ct-discord ct-discordbot; do
  if [ "$(systemctl --user is-active $u 2>/dev/null)" != "active" ]; then
    cmd=$(awk -F'\t' -v u=$u '$1 == u {print $2}' $F | sed -E 's#^/usr/bin/bash -c ##; s/ +$//')
    systemctl --user reset-failed $u 2>/dev/null
    systemd-run --user --unit $u /usr/bin/bash -c "$cmd" >/dev/null 2>&1; sleep 20
    echo "$(TZ=Australia/Brisbane date '+%d %b %H:%M') $u was not active; restarted; now $(systemctl --user is-active $u)" >> $LOG
  fi
done
