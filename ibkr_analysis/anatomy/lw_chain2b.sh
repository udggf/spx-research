#!/bin/bash
set -euo pipefail
# after chain 2 (no real outcome is read): truncation test with FOMC dates cut, then the real-run script rehearsed on scrambled outcomes
cd ~/mm/ag_work; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"; L=lw_out/chain2b.log; echo "== waiting $(date -u)" > $L
while pgrep -f "[l]w_chain2.sh" > /dev/null; do sleep 60; done
grep -q CHAIN2_END lw_out/chain2.log || { echo "CHAIN2 DID NOT FINISH" >> $L; exit 1; }
$PY lw_dry_train2_v1.py trunc >> $L 2>&1; echo "== trunc done $(date -u)" >> $L
bash lw_chain3_real.sh noise >> $L 2>&1; echo "CHAIN2B_END $(date -u)" >> $L
