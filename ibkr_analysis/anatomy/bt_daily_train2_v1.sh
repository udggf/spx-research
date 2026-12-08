#!/bin/bash
# Big-tech vote forward rows (reading R5), daily run on train2 after the hourly-card and busy-hour jobs: fetch free bars -> record new sessions. Paper, shares, no orders.
cd "$HOME/mm/ag_work" || exit 1
PY="$HOME/mm/venv/bin/python"
{
  echo "== $(date -u '+%F %T') UTC"
  nice -n 10 "$PY" -I -B -W ignore bt_fetch_bars_train2_v1.py || echo "FETCH HAD A FAILURE (the record step still runs on what is stored)"
  nice -n 10 "$PY" -I -B -W ignore bt_fwd_record_train2_v1.py record || echo "RECORD FAILED"
} >> bt_fwd/daily.log 2>&1
