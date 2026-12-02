#!/bin/bash
# Cycle A17 daily run on train2 (cron, after the New York close): fetch -> forward features -> score + ledger.
# Free data only, about two minutes of CPU at low priority. A second run on the same day does nothing (fetch exit code 3).
cd "$HOME/mm/ag_work" || exit 1
PY="$HOME/mm/venv/bin/python"
{
  echo "== $(date -u '+%F %T') UTC"
  nice -n 10 "$PY" -I ag_a17_fetch_bars_train2_v1.py; rc=$?
  # rc 0 = a new day was stored; rc 3 = nothing new. On rc 3 the build still runs if the ledger is behind the bar store
  # (a failed build on the earlier run would otherwise wait for the next trading day). Fix of 2 Dec 2026 (Antigravity review, point 5).
  behind=$("$PY" -I -c "import pandas as pd, os; s = pd.read_parquet('a17_fwd/yahoo_SPY_1m.parquet', columns=['date'])['date'].max().replace('-', ''); p = 'a17_fwd/a17_forward_days.csv'; print(int((not os.path.exists(p)) or str(pd.read_csv(p)['date_int'].max()) < s))" 2>/dev/null || echo 1)
  if [ "$rc" -eq 0 ] || { [ "$rc" -eq 3 ] && [ "$behind" = "1" ]; }; then
    nice -n 10 "$PY" -I ag_a17_forward_prep_train2_v1.py SPY > a17_fwd/prep.log 2>&1 || echo "PREP FAILED (see a17_fwd/prep.log)"
    nice -n 10 "$PY" -I -W ignore ag_a17_forward_score_train2_v1.py || echo "SCORE FAILED"
  elif [ "$rc" -ne 3 ]; then
    echo "FETCH FAILED (exit $rc)"
  fi
} >> a17_fwd/daily.log 2>&1
