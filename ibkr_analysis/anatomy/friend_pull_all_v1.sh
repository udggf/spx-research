#!/bin/bash
# Owner 26 Nov 2026 (session c51d1380): "Yes, full plan, cap US$110" (friend agreed). One shared ledger ~/mm/gex/friend_spend.json.
# Order: 1 SPY open interest (Sep 2022 - Oct 2025) -> 3 SPX latest year (Nov 2025 - Oct 2026) -> 2 SPX Apr 2023 - Oct 2025. Stops at the cap.
cd ~/mm/gex || exit 1
PY="nice -n 10 $HOME/mm/venv/bin/python -I -W ignore"
$PY friend_oi_pull_v1.py friend_oi --cap 110 > friend_oi/run.out 2>&1
$PY friend_spx_pull_v1.py friend_spx --from 2025-11-03 --to 2026-10-30 --cap 110 > friend_spx/run_latest.out 2>&1
$PY friend_spx_pull_v1.py friend_spx --from 2023-04-03 --to 2025-10-31 --cap 110 > friend_spx/run_2023_25.out 2>&1
echo "ALL DONE $(date -u)" >> friend_spx/run_2023_25.out
