#!/bin/sh
cd ~/mm/conf_v1
for i in 0 1 2 3 4 5 6; do nice -n 10 ~/mm/venv/bin/python -u confluence_v9d_par.py work tuneSPY 2025-11-03 2026-04-30 spy $i 7 > v9d_tuneSPY_$i.log 2>&1 & done
wait
~/mm/venv/bin/python confluence_v9d_par.py combine tuneSPY 2026-02-01 > v9d_tuneSPY_RESULT.txt 2>&1
