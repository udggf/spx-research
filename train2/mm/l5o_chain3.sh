#!/usr/bin/env bash
# After the 30-minute test (v1): run the every-minute test with ALL inputs (v3, the owner's priority), then the 69-input one (v2).
cd ~/mm || exit 1
mkdir -p ~/mm/out/L5O_ALL ~/mm/out/L5O_M1
LOG=~/mm/out/L5O_ALL/chain.log
FLOW=~/mm/in/options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet
echo "$(date -u '+%F %T') chain 3 started; waiting for the 30-minute test to finish" >> "$LOG"
while ! grep -q "test finished\|NOT started" ~/mm/out/L5O/chain.log 2>/dev/null; do sleep 30; done
if grep -q "NOT started" ~/mm/out/L5O/chain.log; then
  echo "$(date -u '+%F %T') the download was incomplete: every-minute tests NOT started" >> "$LOG"; exit 1
fi
N=$(ls ~/mm/in/opra_0dte/*.parquet 2>/dev/null | wc -l)
echo "$(date -u '+%F %T') starting v3 (every minute, all inputs) on $N days" >> "$LOG"
sha256sum ~/mm/PREREG_STAGE5_L5O_v3_every-minute-all-inputs.md ~/mm/stage5_L5O_minute_all_v3.py >> "$LOG"
nice -n 5 ~/mm/venv/bin/python -I ~/mm/stage5_L5O_minute_all_v3.py ~/mm "$FLOW" ~/mm/in/opra_0dte ~/mm/out/L5O_ALL > ~/mm/out/L5O_ALL/L5OA.log 2>&1
echo "$(date -u '+%F %T') v3 finished with exit code $?" >> "$LOG"
echo "$(date -u '+%F %T') starting v2 (every minute, 69 inputs)" >> "$LOG"
sha256sum ~/mm/PREREG_STAGE5_L5O_v2_every-minute.md ~/mm/stage5_L5O_minute_v2.py >> "$LOG"
nice -n 5 ~/mm/venv/bin/python -I ~/mm/stage5_L5O_minute_v2.py ~/mm "$FLOW" ~/mm/in/opra_0dte ~/mm/out/L5O_M1 > ~/mm/out/L5O_M1/L5OM.log 2>&1
echo "$(date -u '+%F %T') v2 finished with exit code $?" >> "$LOG"
