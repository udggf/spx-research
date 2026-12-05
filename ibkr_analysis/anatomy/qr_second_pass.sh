#!/bin/bash
# waits for the first download (process id in $1), then fetches the events it missed
cd ~/mm/ag_work || exit 1
while kill -0 "$1" 2>/dev/null; do sleep 30; done
nice -n 10 ~/mm/venv/bin/python -W ignore qr_download_train2_v1.py > qr_out/dl2.log 2>&1
echo DL2_END >> qr_out/dl2.log; echo "Download finished. Claude is testing." > qr_out/STATUS.txt
