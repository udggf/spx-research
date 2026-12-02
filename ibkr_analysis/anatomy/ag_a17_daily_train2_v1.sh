#!/bin/bash
# Cycle A17 daily run on train2 (cron, after the New York close): fetch -> forward features -> score + ledger.
# Free data only, about two minutes of CPU at low priority. A second run on the same day does nothing (fetch exit code 3).
cd "$HOME/mm/ag_work" || exit 1
PY="$HOME/mm/venv/bin/python"
{
  echo "== $(date -u '+%F %T') UTC"
  nice -n 10 "$PY" -I ag_a17_fetch_bars_train2_v1.py; rc=$?
  if [ "$rc" -eq 0 ]; then
    nice -n 10 "$PY" -I ag_a17_forward_prep_train2_v1.py SPY > a17_fwd/prep.log 2>&1 || echo "PREP FAILED (see a17_fwd/prep.log)"
    nice -n 10 "$PY" -I -W ignore ag_a17_forward_score_train2_v1.py || echo "SCORE FAILED"
  elif [ "$rc" -ne 3 ]; then
    echo "FETCH FAILED (exit $rc)"
  fi
} >> a17_fwd/daily.log 2>&1
