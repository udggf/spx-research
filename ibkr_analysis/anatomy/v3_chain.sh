#!/bin/bash
cd ~/mm/ag_work; PY=~/mm/venv/bin/python; rm -f su_out/v3_chain.done su_out/v3_noise.json su_out/v3_planted.json
nice -n 5 $PY -W ignore su_build_train2_v1.py > su_out_build.log 2>&1 && nice -n 5 $PY -W ignore v3_data_train2_v1.py > v3_data.log 2>&1 && for k in noise planted; do nice -n 5 $PY -W ignore v3_test_train2_v1.py $k > su_out/v3_log_$k.txt 2>&1; done; echo done > su_out/v3_chain.done
