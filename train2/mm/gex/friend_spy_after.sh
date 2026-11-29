#!/bin/bash
# rerun the SPY open-interest part once the running chain (friend_pull_all_v1.sh) has finished; same shared ledger and cap
cd ~/mm/gex || exit 1
while pgrep -f friend_pull_all_v1.sh > /dev/null; do sleep 60; done
nice -n 10 $HOME/mm/venv/bin/python -I -W ignore friend_oi_pull_v1.py friend_oi --cap 110 > friend_oi/run2.out 2>&1
echo "SPY DONE $(date -u)" >> friend_oi/run2.out
