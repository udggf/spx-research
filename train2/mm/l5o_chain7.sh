#!/usr/bin/env bash
# Chain 7 (24 Nov 2026): L5-O v4 (hold while it runs). Check mode on the real files first; the full run only if the check passes.
cd ~/mm || exit 1
LOG=~/mm/out/L5O_ALL/chain.log
FLOW=~/mm/in/options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet
PY=~/mm/venv/bin/python
SEL=~/mm/out/OPT1/OPT1_selection_v1.csv
mkdir -p ~/mm/out/L5O_V4
echo "$(date -u '+%F %T') chain 7: L5-O v4 check mode (real files, no fit)" >> "$LOG"
sha256sum ~/mm/PREREG_STAGE5_L5O_v4_hold-while-it-runs.md ~/mm/stage5_L5O_v4_hold_while_it_runs.py "$SEL" >> "$LOG"
L5O_MODE=check nice -n 5 $PY -I ~/mm/stage5_L5O_v4_hold_while_it_runs.py ~/mm "$FLOW" ~/mm/in/opra_0dte ~/mm/out/L5O_V4 "$SEL" > ~/mm/out/L5O_V4/check.log 2>&1
RC=$?
if [ $RC -eq 0 ] && grep -q "check mode: stopping before any fit" ~/mm/out/L5O_V4/check.log; then
  echo "$(date -u '+%F %T') v4 check passed; starting the full run" >> "$LOG"
  nice -n 5 $PY -I ~/mm/stage5_L5O_v4_hold_while_it_runs.py ~/mm "$FLOW" ~/mm/in/opra_0dte ~/mm/out/L5O_V4 "$SEL" > ~/mm/out/L5O_V4/L5OV4.log 2>&1
  echo "$(date -u '+%F %T') L5-O v4 finished with exit code $?" >> "$LOG"
else
  echo "$(date -u '+%F %T') v4 check FAILED (exit $RC); full run not started" >> "$LOG"
fi
echo "$(date -u '+%F %T') CHAIN 7 DONE" >> "$LOG"
