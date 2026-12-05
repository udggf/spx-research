#!/bin/bash
# download, then one more pass for anything missed
cd ~/mm/ag_work || exit 1; PY="nice -n 10 $HOME/mm/venv/bin/python -W ignore"
$PY qr_download_train2_v1.py dev > qr_out/dl.log 2>&1; $PY qr_download_train2_v1.py dev > qr_out/dl2.log 2>&1; echo DL2_END >> qr_out/dl2.log
echo "Download finished. Claude is testing." > qr_out/STATUS.txt
