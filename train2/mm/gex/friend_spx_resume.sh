#!/bin/bash
# resume the SPX pull after the 26 Nov 15:41 UTC network stop (same plan, same shared ledger, cap 110)
cd ~/mm/gex
nice -n 10 ~/mm/venv/bin/python -I -W ignore friend_spx_pull_v1.py friend_spx --from 2025-11-03 --to 2026-10-30 --cap 110 > friend_spx/run_latest3.out 2>&1
nice -n 10 ~/mm/venv/bin/python -I -W ignore friend_spx_pull_v1.py friend_spx --from 2023-04-03 --to 2025-10-31 --cap 110 > friend_spx/run_2023_25c.out 2>&1
echo "ALL DONE $(date -u)" >> friend_spx/run_2023_25c.out
