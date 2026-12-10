#!/bin/bash
set -euo pipefail
# LW section 15 safety checks on scrambled outcomes: B1 + B2 columns shuffled (C-tree must fail), effect planted on B0 inputs only (both must fail),
# truncation test with later FOMC dates cut, then the real-run script rehearsed on noise
cd ~/mm/ag_work; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain4.log; echo "== start $(date -u)" > $L
$PY lw_train_train2_v1.py planted_shuf_b12 folds B2 >> $L 2>&1; cp lw_out/oof_planted_folds_B0.parquet lw_out/oof_planted_shuf_b12_folds_B0.parquet; echo "== shuf_b12 done $(date -u)" >> $L
$PY lw_gates_train2_v1.py planted_shuf_b12 >> $L 2>&1
$PY lw_train_train2_v1.py planted_b0 folds B0 B1 B2 >> $L 2>&1; echo "== planted_b0 done $(date -u)" >> $L
$PY lw_gates_train2_v1.py planted_b0 >> $L 2>&1
$PY lw_dry_train2_v1.py trunc >> $L 2>&1; echo "== trunc done $(date -u)" >> $L
bash lw_chain3_real.sh noise >> $L 2>&1; echo "CHAIN4_END $(date -u)" >> $L
