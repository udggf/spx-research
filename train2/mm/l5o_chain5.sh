#!/usr/bin/env bash
# Takes over from chain 4 while v3 is running: when v3 ends -> OPT-1 unless a v3 policy is a MONEY RESULT -> then v2.
# (Chain 4's test "no trade type passes 0.60" was too narrow: v1 showed trade types can pass 0.60 for structural reasons while
#  every policy loses money. The owner's condition is "if the minute run fails".)
cd ~/mm || exit 1
LOG=~/mm/out/L5O_ALL/chain.log
FLOW=~/mm/in/options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet
PY=~/mm/venv/bin/python
echo "$(date -u '+%F %T') chain 5 took over from chain 4; waiting for v3 to end" >> "$LOG"
while pgrep -f "[s]tage5_L5O_minute_all_v3.py" > /dev/null; do sleep 30; done
echo "$(date -u '+%F %T') v3 ended (summary present: $([ -f ~/mm/out/L5O_ALL/L5OA_summary_v3.json ] && echo yes || echo NO))" >> "$LOG"
V3=$($PY -I -c "
import json, os
f = os.path.expanduser('~/mm/out/L5O_ALL/L5OA_summary_v3.json')
if not os.path.exists(f):
    print('MISSING')
else:
    j = json.load(open(f)); v = list(j.get('verdict', {}).values()) + list(j.get('singles_only', {}).get('verdict', {}).values())
    print('MONEY' if any(x == 'money result' for x in v) else 'FAIL')
")
echo "$(date -u '+%F %T') v3 by the money verdict rule: $V3" >> "$LOG"
if [ "$V3" != "MONEY" ]; then
  mkdir -p ~/mm/out/OPT1
  echo "$(date -u '+%F %T') starting OPT-1 (which indicator at which timeframe)" >> "$LOG"
  sha256sum ~/mm/PREREG_STAGE6_OPT1_indicator-timeframe-map_v1.md ~/mm/stage6_OPT1_indicator_timeframe_v1.py >> "$LOG"
  nice -n 5 $PY -I ~/mm/stage6_OPT1_indicator_timeframe_v1.py ~/mm "$FLOW" ~/mm/in/opra_0dte ~/mm/out/OPT1 > ~/mm/out/OPT1/OPT1.log 2>&1
  echo "$(date -u '+%F %T') OPT-1 finished with exit code $?" >> "$LOG"
else
  echo "$(date -u '+%F %T') v3 has a money result: OPT-1 not run" >> "$LOG"
fi
mkdir -p ~/mm/out/L5O_M1
echo "$(date -u '+%F %T') starting v2 (every minute, 69 inputs)" >> "$LOG"
sha256sum ~/mm/PREREG_STAGE5_L5O_v2_every-minute.md ~/mm/stage5_L5O_minute_v2.py >> "$LOG"
nice -n 5 $PY -I ~/mm/stage5_L5O_minute_v2.py ~/mm "$FLOW" ~/mm/in/opra_0dte ~/mm/out/L5O_M1 > ~/mm/out/L5O_M1/L5OM.log 2>&1
echo "$(date -u '+%F %T') v2 finished with exit code $?" >> "$LOG"
echo "$(date -u '+%F %T') ALL DONE" >> "$LOG"
