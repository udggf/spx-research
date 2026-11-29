#!/usr/bin/env bash
# After the 30-minute test (v1): v3 (every minute, all inputs); if v3 fails -> OPT-1 (indicator x timeframe study); then v2 (69 inputs).
cd ~/mm || exit 1
mkdir -p ~/mm/out/L5O_ALL ~/mm/out/L5O_M1 ~/mm/out/OPT1
LOG=~/mm/out/L5O_ALL/chain.log
FLOW=~/mm/in/options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet
PY=~/mm/venv/bin/python
echo "$(date -u '+%F %T') chain 4 started; waiting for the 30-minute test to finish" >> "$LOG"
while ! grep -q "test finished\|NOT started" ~/mm/out/L5O/chain.log 2>/dev/null; do sleep 30; done
if grep -q "NOT started" ~/mm/out/L5O/chain.log; then
  echo "$(date -u '+%F %T') the download was incomplete: nothing more started" >> "$LOG"; exit 1
fi
N=$(ls ~/mm/in/opra_0dte/*.parquet 2>/dev/null | wc -l)
echo "$(date -u '+%F %T') starting v3 (every minute, all inputs) on $N days" >> "$LOG"
sha256sum ~/mm/PREREG_STAGE5_L5O_v3_every-minute-all-inputs.md ~/mm/stage5_L5O_minute_all_v3.py >> "$LOG"
nice -n 5 $PY -I ~/mm/stage5_L5O_minute_all_v3.py ~/mm "$FLOW" ~/mm/in/opra_0dte ~/mm/out/L5O_ALL > ~/mm/out/L5O_ALL/L5OA.log 2>&1
echo "$(date -u '+%F %T') v3 finished with exit code $?" >> "$LOG"
V3=$($PY -I -c "
import json, os
f = os.path.expanduser('~/mm/out/L5O_ALL/L5OA_summary_v3.json')
if not os.path.exists(f):
    print('MISSING')
else:
    j = json.load(open(f)); v = list(j.get('verdict', {}).values()) + list(j.get('singles_only', {}).get('verdict', {}).values())
    print('FAIL' if (len(j.get('passed', [])) == 0 and all(x == 'no edge shown' for x in v)) else 'PASS')
")
echo "$(date -u '+%F %T') v3 result by the written rule: $V3" >> "$LOG"
if [ "$V3" != "PASS" ]; then
  echo "$(date -u '+%F %T') starting OPT-1 (which indicator at which timeframe)" >> "$LOG"
  sha256sum ~/mm/PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md ~/mm/stage6_OPT1_indicator_timeframe_v1.py >> "$LOG"
  nice -n 5 $PY -I ~/mm/stage6_OPT1_indicator_timeframe_v1.py ~/mm "$FLOW" ~/mm/in/opra_0dte ~/mm/out/OPT1 > ~/mm/out/OPT1/OPT1.log 2>&1
  echo "$(date -u '+%F %T') OPT-1 finished with exit code $?" >> "$LOG"
else
  echo "$(date -u '+%F %T') v3 passed: OPT-1 not run (the owner asked for it only if the minute run fails)" >> "$LOG"
fi
echo "$(date -u '+%F %T') starting v2 (every minute, 69 inputs)" >> "$LOG"
sha256sum ~/mm/PREREG_STAGE5_L5O_v2_every-minute.md ~/mm/stage5_L5O_minute_v2.py >> "$LOG"
nice -n 5 $PY -I ~/mm/stage5_L5O_minute_v2.py ~/mm "$FLOW" ~/mm/in/opra_0dte ~/mm/out/L5O_M1 > ~/mm/out/L5O_M1/L5OM.log 2>&1
echo "$(date -u '+%F %T') v2 finished with exit code $?" >> "$LOG"
echo "$(date -u '+%F %T') ALL DONE" >> "$LOG"
