#!/bin/bash
cd ~/mm/ag_work; PY=~/mm/venv/bin/python; rm -f vb_out/chain.done vb_out/vb_noise.json vb_out/vb_planted.json
for k in noise planted; do nice -n 5 $PY -W ignore vb_test_train2_v1.py $k > vb_out/log_$k.txt 2>&1; done; echo done > vb_out/chain.done
