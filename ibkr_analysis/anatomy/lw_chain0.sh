#!/bin/bash
set -euo pipefail
# LW rebuild after the audit fixes (no real outcome is read): daily table, features + sequences (real and closes-only), dry, PX dry, then chains 1 and 2
cd ~/mm/ag_work; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain0.log
echo "== start $(date -u)" > $L
rm -f lw_out/oof_* lw_out/gates_* lw_out/lw_trunc_v1.json lw_out/net_epoch_time_*.json
$PY lw_daily_closes_train2_v1.py >> $L 2>&1; echo "== daily done $(date -u)" >> $L
$PY lw_features_train2_v1.py > lw_out/feat.log 2>&1 & p1=$!
$PY lw_features_train2_v1.py --co > lw_out/feat_co.log 2>&1 & p2=$!
wait $p1; wait $p2; tail -n 2 lw_out/feat.log lw_out/feat_co.log >> $L; echo "== features done $(date -u)" >> $L
$PY lw_features_train2_v1.py --seq > lw_out/seq.log 2>&1 & p1=$!
$PY lw_features_train2_v1.py --seq --co > lw_out/seq_co.log 2>&1 & p2=$!
wait $p1; wait $p2; echo "== sequences done $(date -u)" >> $L
$PY lw_dry_train2_v1.py dry > lw_out/log_dry.txt 2>&1; echo "== dry done $(date -u)" >> $L
$PY px_train2_v1.py dry > lw_out/log_px_dry.txt 2>&1; echo "== px dry done $(date -u)" >> $L
echo "CHAIN0_END $(date -u)" >> $L
bash lw_chain1.sh
bash lw_chain2.sh
