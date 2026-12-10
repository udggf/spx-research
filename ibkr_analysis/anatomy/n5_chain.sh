#!/bin/sh
# Design N5: null run, then the gate only if the null passed.
cd $HOME/mm/ag_work; mkdir -p n5_out; PY=$HOME/mm/venv/bin/python
export N1_XMKT=1 N1_OUT=n5_out
echo "N5_START $(date -u +%FT%TZ)" > n5_out/chain.log
nice -n 12 $PY n5_fit_train2_v1.py null > n5_out/null.log 2>&1 && nice -n 12 $PY n5_fit_train2_v1.py gate > n5_out/gate.log 2>&1
echo "N5_CHAIN_END $(date -u +%FT%TZ)" >> n5_out/chain.log
