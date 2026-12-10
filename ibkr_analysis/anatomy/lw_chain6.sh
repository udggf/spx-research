#!/bin/bash
# LW: after chain 4, recompute every rehearsal's gates with the current code, then start the ONE real run. The preflight inside lw_chain3_real.sh
# blocks it if any rehearsal failed or is older than the code; the permission file is removed if it never started.
cd ~/mm/ag_work || exit 1; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain6.log; echo "== waiting $(date -u)" > $L
while pgrep -f "[l]w_chain4.sh" > /dev/null; do sleep 30; done
grep -q CHAIN4_END lw_out/chain4.log || { echo "STOPPED: chain 4 did not finish $(date -u)" >> $L; exit 1; }
for m in noise planted planted_shuf planted_shuf_b12 planted_b0; do $PY lw_gates_train2_v1.py $m > lw_out/regate_$m.log 2>&1 || { echo "STOPPED: gates $m failed" >> $L; exit 1; }; done
echo "== gates recomputed $(date -u)" >> $L
date -u > lw_out/REAL_RUN_ALLOWED
bash lw_chain3_real.sh real >> $L 2>&1; rc=$?
[ -f lw_out/REAL_RUN_STARTED ] || rm -f lw_out/REAL_RUN_ALLOWED
echo "CHAIN6_END rc=$rc started=$([ -f lw_out/REAL_RUN_STARTED ] && echo yes || echo no) $(date -u)" >> $L
