#!/bin/bash
# overnight queue after the real wick run: round numbers; interaction controls (scrambled outcomes); the real interaction test once the audit allows it
# (file lw_out/WX_RUN_ALLOWED); then the report-only combined rehearsal of the first test
cd ~/mm/ag_work || exit 1; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain8.log; echo "== waiting $(date -u)" > $L; unset LW_SMOKE
step() { echo "== $1 rc=$2 $(date -u)" >> $L; }
while pgrep -f "[l]w_chain6.sh" > /dev/null; do sleep 30; done
$PY rn_run_train2_v1.py > lw_out/rn.log 2>&1; step "round numbers" $?
for m in planted_x planted_b0; do
  $PY wx_train_train2_v1.py $m avg A J >> $L 2>&1; step "wx $m trained" $?; $PY wx_gates_train2_v1.py $m avg >> $L 2>&1; step "wx $m gates" $?
done
echo "== controls finished, waiting for the audit's permission $(date -u)" >> $L
until [ -f lw_out/WX_RUN_ALLOWED ] || [ -f lw_out/WX_RUN_REFUSED ]; do sleep 60; done
if [ -f lw_out/WX_RUN_ALLOWED ]; then
  for l in avg path; do $PY wx_train_train2_v1.py real $l A J >> $L 2>&1; step "wx real $l trained" $?; $PY wx_gates_train2_v1.py real $l >> $L 2>&1; step "wx real $l gates" $?; done
fi
$PY lw_train_train2_v1.py planted_x folds B1 B2 >> $L 2>&1; step "first test planted_x" $?; $PY lw_gates_train2_v1.py planted_x >> $L 2>&1
echo "CHAIN8_END $(date -u)" >> $L
