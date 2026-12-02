#!/bin/sh
# Design N3, amendment 2: six new shuffles of the one-minute null run (seeds 101-106), the fixed reading, the gate once if CHANCE,
# then ten new shuffles of the five-minute cross-market null run (seeds 201-210; they decide nothing). Order chosen for the clock only.
cd $HOME/mm/ag_work; PY=$HOME/mm/venv/bin/python; echo "AM2_START $(date -u +%FT%TZ)" > n3_out/am2_chain.log
for s in 101 102 103 104 105 106; do
  mkdir -p n3_null_s$s
  N1_NULL_SEED=$s N1_DS=ag_n1m_dataset.npz N1_OUT=n3_null_s$s N1_MCS=7500 N1_XMKT=1 N1_XMKT_FILE=ag_n1m_xmkt.npz nice -n 12 $PY n1_fit_train2_v1.py null > n3_null_s$s/null.log 2>&1
  echo "n3 shuffle $s done $(date -u +%T): $(grep -c "STAGE 0" n3_null_s$s/null.log)" >> n3_out/am2_chain.log
done
nice -n 12 $PY n3_am2_verdict_train2_v1.py > n3_out/am2_verdict.log 2>&1; tail -1 n3_out/am2_verdict.log >> n3_out/am2_chain.log
if grep -q '"verdict": "CHANCE"' n3_out/amendment2_verdict.json 2>/dev/null; then
  N1_DS=ag_n1m_dataset.npz N1_OUT=n3_out N1_MCS=7500 N1_XMKT=1 N1_XMKT_FILE=ag_n1m_xmkt.npz nice -n 19 $PY n1_fit_train2_v1.py gate > n3_out/gate_am2.log 2>&1
  echo "gate done $(date -u +%T)" >> n3_out/am2_chain.log
fi
echo "AM2_DECIDED $(date -u +%FT%TZ)" >> n3_out/am2_chain.log
for s in 201 202 203 204 205 206 207 208 209 210; do
  mkdir -p n2_null_s$s
  N1_NULL_SEED=$s N1_OUT=n2_null_s$s N1_XMKT=1 nice -n 19 $PY n1_fit_train2_v1.py null > n2_null_s$s/null.log 2>&1
done
nice -n 19 $PY n3_am2_verdict_train2_v1.py > n3_out/am2_verdict_final.log 2>&1
echo "AM2_CHAIN_END $(date -u +%FT%TZ)" >> n3_out/am2_chain.log
