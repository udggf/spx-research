#!/bin/bash
# resume both SPX parts after the SPY rerun (friend_spy_after.sh) ends; same shared ledger and US$110 cap
cd ~/mm/gex || exit 1
while pgrep -f friend_spy_after.sh > /dev/null; do sleep 60; done
PY="nice -n 10 $HOME/mm/venv/bin/python -I -W ignore"
$PY friend_spx_pull_v1.py friend_spx --from 2025-11-03 --to 2026-10-30 --cap 110 > friend_spx/run_latest2.out 2>&1
$PY friend_spx_pull_v1.py friend_spx --from 2023-04-03 --to 2025-10-31 --cap 110 > friend_spx/run_2023_25b.out 2>&1
echo "ALL DONE $(date -u)" >> friend_spx/run_2023_25b.out
