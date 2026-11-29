#!/usr/bin/env bash
# Chain 6 (24 Nov 2026, owner: "optimisation study is more important, pause minute by minute"): run OPT-1 now.
# v3 is paused (SIGSTOP) by hand before this starts; v2 is not run. Nothing follows OPT-1 here.
cd ~/mm || exit 1
LOG=~/mm/out/L5O_ALL/chain.log
FLOW=~/mm/in/options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet
PY=~/mm/venv/bin/python
mkdir -p ~/mm/out/OPT1
echo "$(date -u '+%F %T') chain 6: starting OPT-1 now (owner's instruction; v3 paused, v2 not queued)" >> "$LOG"
sha256sum ~/mm/PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md ~/mm/stage6_OPT1_indicator_timeframe_v1.py >> "$LOG"
nice -n 5 $PY -I ~/mm/stage6_OPT1_indicator_timeframe_v1.py ~/mm "$FLOW" ~/mm/in/opra_0dte ~/mm/out/OPT1 > ~/mm/out/OPT1/OPT1.log 2>&1
echo "$(date -u '+%F %T') OPT-1 finished with exit code $?" >> "$LOG"
echo "$(date -u '+%F %T') CHAIN 6 DONE" >> "$LOG"
