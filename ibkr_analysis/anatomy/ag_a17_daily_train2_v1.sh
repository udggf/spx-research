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
  behind=$("$PY" -I -c "import pandas as pd, os; s = pd.read_parquet('a17_fwd/yahoo_SPY_1m.parquet', columns=['date'])['date'].max().replace('-', ''); print(int(any((not os.path.exists(p)) or str(pd.read_csv(p)['date_int'].max()) < s for p in ('a17_fwd/a17_forward_days.csv', 'a17_fwd/a17s_forward_days.csv', 'a17_fwd/a17ts_forward_days.csv', 'a17_fwd/a17tq_forward_days.csv', 'a17_fwd/a17ctl_forward_days.csv'))))" 2>/dev/null || echo 1)
  if [ "$rc" -eq 0 ] || { [ "$rc" -eq 3 ] && [ "$behind" = "1" ]; }; then
    nice -n 10 "$PY" -I ag_a17_forward_prep_train2_v1.py SPY > a17_fwd/prep.log 2>&1 || echo "PREP FAILED (see a17_fwd/prep.log)"
    nice -n 10 "$PY" -I -W ignore ag_a17_forward_score_train2_v1.py || echo "SCORE FAILED"
    # A17b (2 Dec 2026): the second book, arm S, on the same feature file. Arm T's step above is unchanged and runs first.
    nice -n 10 "$PY" -I -W ignore ag_a17b_forward_score_s_train2_v1.py || echo "SCORE S FAILED"
    # A17c (2 Dec 2026): books TS (SPY-only tree) and TQ (tree with the bar sequences)
    nice -n 10 "$PY" -I -W ignore ag_a17c_forward_score_gaps_train2_v1.py || echo "SCORE TS/TQ FAILED"
    # A17d (2 Dec 2026): the no-model benchmark (plain reversal rule); a control only
    nice -n 10 "$PY" -I -W ignore ag_a17d_control_reversal_train2_v1.py || echo "CONTROL FAILED"
  elif [ "$rc" -ne 3 ]; then
    echo "FETCH FAILED (exit $rc)"
  fi
} >> a17_fwd/daily.log 2>&1
