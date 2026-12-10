#!/bin/bash
set -euo pipefail
# LW rehearsal chain 2 (no real outcome is read): planted-effect rehearsal (trees B0 / B1 / B2, shuffled B2; nets 1 seed), gates
cd ~/mm/ag_work || exit 1; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain2.log
while pgrep -f lw_chain1.sh > /dev/null; do sleep 60; done
echo "== start $(date -u)" > $L
$PY lw_train_train2_v1.py planted folds B0 B1 B2 >> $L 2>&1 && echo "== planted trees done $(date -u)" >> $L
$PY lw_train_train2_v1.py planted_shuf folds B2 >> $L 2>&1 && echo "== shuffled B2 done $(date -u)" >> $L
for r in B0 B1; do cp lw_out/oof_planted_folds_$r.parquet lw_out/oof_planted_shuf_folds_$r.parquet; done
$PY lw_net_train2_v1.py planted folds N0 --seeds 1 >> $L 2>&1 && $PY lw_net_train2_v1.py planted folds N2 --seeds 1 >> $L 2>&1 && echo "== planted nets done $(date -u)" >> $L
$PY lw_net_train2_v1.py planted_shuf folds N2 --seeds 1 >> $L 2>&1 && cp lw_out/oof_planted_folds_N0.parquet lw_out/oof_planted_shuf_folds_N0.parquet && echo "== shuffled N2 done $(date -u)" >> $L
$PY lw_gates_train2_v1.py planted >> $L 2>&1; $PY lw_gates_train2_v1.py planted_shuf >> $L 2>&1; echo "CHAIN2_END $(date -u)" >> $L
