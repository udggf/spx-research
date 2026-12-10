#!/bin/bash
set -euo pipefail
# after chain 4: planted wick x momentum combination (scrambled outcomes), trees B1 and B2 only (W-tree)
cd ~/mm/ag_work; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain5.log; echo "== waiting $(date -u)" > $L
while pgrep -f "[l]w_chain4.sh" > /dev/null; do sleep 60; done
$PY lw_train_train2_v1.py planted_x folds B1 B2 >> $L 2>&1; echo "== planted_x done $(date -u)" >> $L
$PY lw_gates_train2_v1.py planted_x >> $L 2>&1; echo "CHAIN5_END $(date -u)" >> $L
