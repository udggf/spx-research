#!/bin/bash
# Cycle A17 daily run on train2 (cron, after the New York close): fetch -> forward features -> every book's ledger.
# Free data only, under a minute of CPU at low priority. A second run on the same day does nothing unless a ledger is behind.
# Changes of 2 Dec 2026 after Antigravity's audit: the scorers run only if the feature build succeeded (so no book or the
# benchmark can get a day ahead of the others), and books TS / TQ are included only once they have a start file.
cd "$HOME/mm/ag_work" || exit 1
PY="$HOME/mm/venv/bin/python"
{
  echo "== $(date -u '+%F %T') UTC"
  nice -n 10 "$PY" -I ag_a17_fetch_bars_train2_v1.py; rc=$?
  # rc 0 = a new day was stored; rc 3 = nothing new. On rc 3 the build still runs if a started book's ledger is behind the bar store.
  behind=$("$PY" -I -c "
import pandas as pd, os
s = pd.read_parquet('a17_fwd/yahoo_SPY_1m.parquet', columns=['date'])['date'].max().replace('-', '')
books = ['a17', 'a17ctl', 'a17nc_T']   # owner 3 Dec 2026: books S, TS, TQ stopped (they lost on unseen months); T and the benchmark continue
print(int(any((not os.path.exists('a17_fwd/%s_forward_days.csv' % b)) or str(pd.read_csv('a17_fwd/%s_forward_days.csv' % b)['date_int'].max()) < s for b in books)))" 2>/dev/null || echo 1)
  if [ "$rc" -eq 0 ] || { [ "$rc" -eq 3 ] && [ "$behind" = "1" ]; }; then
    if nice -n 10 "$PY" -I ag_a17_forward_prep_train2_v1.py SPY > a17_fwd/prep.log 2>&1; then
      nice -n 10 "$PY" -I -W ignore ag_a17_forward_score_train2_v1.py || echo "SCORE T FAILED"
      # owner 3 Dec 2026: book S stopped (ledger kept, no new rows): ag_a17b_forward_score_s_train2_v1.py
      # owner 3 Dec 2026: books TS and TQ stopped (ledgers kept, no new rows): ag_a17c_forward_score_gaps_train2_v1.py
      nice -n 10 "$PY" -I -W ignore ag_a17d_control_reversal_train2_v1.py || echo "CONTROL FAILED"
      # A17e (2 Dec 2026, owner: no cap on the number of trades): the same books without the two-a-day cap, in their own ledgers
      A17E_BOOKS=T nice -n 10 "$PY" -I -W ignore ag_a17e_forward_score_nocap_train2_v1.py || echo "SCORE NO-CAP FAILED"
    else
      echo "PREP FAILED (see a17_fwd/prep.log): no ledger written on this run"
    fi
  elif [ "$rc" -ne 3 ]; then
    echo "FETCH FAILED (exit $rc)"
  fi
} >> a17_fwd/daily.log 2>&1
