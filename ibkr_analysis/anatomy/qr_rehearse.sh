#!/bin/bash
cd ~/mm/ag_work; while pgrep -f "qr_lookahead_train2_v[1].py" >/dev/null; do sleep 10; done
PY=~/mm/venv/bin/python; $PY -W ignore qr_lateprint_train2_v1.py > qr_out/lateprint.log 2>&1
for k in noise planted dayflip planted60 sealedtest; do nice -n 8 $PY -W ignore qr_test_train2_v1.py $k > qr_out/log_$k.txt 2>&1; done; echo QR_REHEARSE_END > qr_out/rehearse.done
