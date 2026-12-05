#!/bin/bash
cd ~/mm/ag_work; for k in noise planted; do nice -n 5 ~/mm/venv/bin/python -W ignore va_test_train2_v1.py $k > va_out/log_$k.txt 2>&1; done; echo done > va_out/rehearse.done
