#!/bin/sh
# usage: ./run_cn.sh <label> <workers> <logname>
cd ~/mm/conf_v1
L="$1"; N="$2"; LOG="$3"
i=0
while [ $i -lt $N ]; do
  nice -n 10 ~/mm/venv/bin/python -u conf_nulls_v1.py work "$L" $i $N > "${LOG}_w$i.log" 2>&1 &
  i=$((i+1))
done
wait
~/mm/venv/bin/python -u conf_nulls_v1.py combine "$L" > "${LOG}_RESULT.txt" 2>&1
