#!/bin/bash
# DIA forward paper record, daily run on train2 (cron, after the SPY job has refreshed the VIX file): fetch -> DIA decision rows -> record.
# Free data only. A second run on the same day does nothing unless the record is behind the bar store.
cd "$HOME/mm/ag_work" || exit 1
PY="$HOME/mm/venv/bin/python"
{
  echo "== $(date -u '+%F %T') UTC"
  nice -n 10 "$PY" -I -B -W ignore dia_fetch_bars_train2_v1.py; rc=$?
  behind=$("$PY" -I -c "
import pandas as pd, os
s = int(pd.read_parquet('dia_fwd/yahoo_DIA_1m.parquet', columns=['date'])['date'].max().replace('-', ''))
p = 'dia_fwd/dia_days.csv'
print(int(s >= 20261208 and ((not os.path.exists(p)) or int(pd.read_csv(p)['d'].max()) < s)))" 2>/dev/null || echo 1)
  if [ "$rc" -eq 0 ] || { [ "$rc" -eq 3 ] && [ "$behind" = "1" ]; }; then
    if nice -n 10 "$PY" -I dia_forward_prep_train2_v1.py > dia_fwd/prep.log 2>&1; then
      nice -n 10 "$PY" -I -B -W ignore dia_fwd_record_train2_v1.py record || echo "RECORD FAILED"
    else
      echo "PREP FAILED (see dia_fwd/prep.log): nothing recorded on this run"
    fi
  elif [ "$rc" -ne 3 ]; then
    echo "FETCH FAILED (exit $rc)"
  fi
} >> dia_fwd/daily.log 2>&1
