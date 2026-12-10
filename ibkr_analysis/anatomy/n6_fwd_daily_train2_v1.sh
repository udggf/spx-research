#!/bin/bash
# Plan N6 forward record, nightly run on train2. In cron since 3 Dec 2026 (owner "sure"): 40 22,23 * * 1-5 UTC, after the A17 bar fetch (12 22,23).
# Runs after the A17 job has stored the day's SPY bars (that job is unchanged). A second run on the same day changes nothing:
# a stored session is never rescored. Free data only, about a minute at low priority.
cd "$HOME/mm/ag_work" || exit 1
PY="$HOME/mm/venv/bin/python"
{
  echo "== $(date -u '+%F %T') UTC"
  if nice -n 10 "$PY" n6_fwd_prep_train2_v1.py SPY > n6_fwd/prep.log 2>&1; then
    if nice -n 10 "$PY" -W ignore n6_fwd_score_train2_v1.py forward; then nice -n 10 "$PY" n6_fwd_slices_train2_v1.py || echo "SLICES FAILED (ledger fine)"; else echo "SCORE FAILED"; fi
  else
    echo "PREP FAILED or no forward day yet (see n6_fwd/prep.log): no ledger written on this run"
  fi
  nice -n 10 "$PY" -W ignore jump_fwd_train2_v1.py forward || echo "JC FAILED"   # 15-minute jump continuation (prereg 3 Dec 2026, forward only)
} >> n6_fwd/daily.log 2>&1
