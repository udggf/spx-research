#!/bin/bash
set -euo pipefail
# LW rehearsal chain 1 (no real outcome is read): sequences, truncation test, N2 epoch timing, noise rehearsal (trees, folds + walk-forward), noise gates
cd ~/mm/ag_work || exit 1; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain1.log
echo "== start $(date -u)" > $L
$PY lw_features_train2_v1.py --seq >> $L 2>&1 && echo "== seq done $(date -u)" >> $L
$PY lw_dry_train2_v1.py trunc >> $L 2>&1 && echo "== trunc done $(date -u)" >> $L
$PY lw_net_train2_v1.py noise folds N2 --time-epoch >> $L 2>&1; echo "== epoch timed $(date -u)" >> $L
$PY lw_train_train2_v1.py noise folds B0 B1 B2 >> $L 2>&1 && echo "== noise folds done $(date -u)" >> $L
$PY lw_train_train2_v1.py noise wf B0 B1 B2 >> $L 2>&1 && echo "== noise wf done $(date -u)" >> $L
$PY lw_gates_train2_v1.py noise >> $L 2>&1 && echo "== noise gates done $(date -u)" >> $L
echo "CHAIN1_END $(date -u)" >> $L
