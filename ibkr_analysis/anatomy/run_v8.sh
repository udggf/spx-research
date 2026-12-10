#!/bin/sh
cd ~/mm/conf_v1
nice -n 10 ~/mm/venv/bin/python -u confluence_v8_eval.py cycle8_preds.csv choose > v8_laptop_choose.log 2>&1
