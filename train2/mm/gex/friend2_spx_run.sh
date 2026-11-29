#!/bin/sh
# Owner approved in session c51d1380, 27 Nov 2026 ~22:25 AEST ("Approbal granted", estimate ~US$15). Hard cap US$18 on the friend2 ledger.
cd ~/mm/gex
nice -n 10 ~/mm/venv/bin/python -I -W ignore friend2_spx_pull_v1.py ~/mm/gex/friend2_spx --from 2026-10-30 --to 2026-11-25 --cap 18 > friend2_spx/run_recent.out 2>&1
nice -n 10 ~/mm/venv/bin/python -I -W ignore friend2_spx_pull_v1.py ~/mm/gex/friend2_spx --from 2022-05-02 --to 2023-03-31 --cap 18 > friend2_spx/run_2022.out 2>&1
echo "ALL DONE $(date -u)" >> friend2_spx/run_2022.out
