#!/bin/sh
# Design N4: null run on the backward fold, then the backward fold itself (only if the null passed). Lowest priority: the nightly recorders are running.
cd $HOME/mm/ag_work; mkdir -p n4_out; PY=$HOME/mm/venv/bin/python
export N1_DS=ag_n1m_dataset.npz N1_OUT=n4_out N1_MCS=7500 N1_XMKT=1 N1_XMKT_FILE=ag_n1m_xmkt.npz
echo "N4_START $(date -u +%FT%TZ)" > n4_out/chain.log
nice -n 19 $PY n1_fit_train2_v1.py backnull > n4_out/backnull.log 2>&1 && nice -n 19 $PY n1_fit_train2_v1.py back > n4_out/back.log 2>&1
echo "N4_CHAIN_END $(date -u +%FT%TZ)" >> n4_out/chain.log
