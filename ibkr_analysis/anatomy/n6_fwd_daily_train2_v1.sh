#!/bin/bash
# Plan N6 forward record, nightly run on train2 (NOT in cron until the forward code has been audited).
# Runs after the A17 job has stored the day's SPY bars (that job is unchanged). A second run on the same day changes nothing:
# a stored session is never rescored. Free data only, about a minute at low priority.
cd "$HOME/mm/ag_work" || exit 1
PY="$HOME/mm/venv/bin/python"
{
  echo "== $(date -u '+%F %T') UTC"
  if nice -n 10 "$PY" n6_fwd_prep_train2_v1.py SPY > n6_fwd/prep.log 2>&1; then
    nice -n 10 "$PY" -W ignore n6_fwd_score_train2_v1.py forward || echo "SCORE FAILED"
  else
    echo "PREP FAILED or no forward day yet (see n6_fwd/prep.log): no ledger written on this run"
  fi
} >> n6_fwd/daily.log 2>&1
