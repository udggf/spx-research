#!/bin/bash
cd ~/mm/ag_work; PY=~/mm/venv/bin/python; rm -f va_out/rehearse.done va_out/va_noise.json va_out/va_planted.json
nice -n 5 $PY -W ignore va_build_train2_v1.py > va_out_build.log 2>&1 && VA_TRUNC=1 nice -n 5 $PY -W ignore va_build_train2_v1.py > va_out_trunc.log 2>&1 && for k in noise planted; do nice -n 5 $PY -W ignore va_test_train2_v1.py $k > va_out/log_$k.txt 2>&1; done; echo done > va_out/rehearse.done
