#!/bin/bash
# overnight queue after the real wick run (chain 6): round-number test, then the combined wick x momentum rehearsal (scrambled outcomes)
cd ~/mm/ag_work || exit 1; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain7.log; echo "== waiting $(date -u)" > $L
while pgrep -f "[l]w_chain6.sh" > /dev/null; do sleep 60; done
$PY rn_run_train2_v1.py > lw_out/rn.log 2>&1; echo "== round numbers rc=$? $(date -u)" >> $L
$PY lw_train_train2_v1.py planted_x folds B1 B2 >> $L 2>&1; echo "== planted_x trained rc=$? $(date -u)" >> $L
$PY lw_gates_train2_v1.py planted_x >> $L 2>&1; echo "CHAIN7_END $(date -u)" >> $L
