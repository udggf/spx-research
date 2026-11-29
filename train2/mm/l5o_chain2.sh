#!/usr/bin/env bash
# Runs the every-minute test (L5-O v2) after the 30-minute test (L5-O v1) has finished. No key, no network.
cd ~/mm || exit 1
mkdir -p ~/mm/out/L5O_M1
LOG=~/mm/out/L5O_M1/chain.log
echo "$(date -u '+%F %T') chain 2 started; waiting for the 30-minute test to finish" >> "$LOG"
while ! grep -q "test finished\|NOT started" ~/mm/out/L5O/chain.log 2>/dev/null; do sleep 30; done
if grep -q "NOT started" ~/mm/out/L5O/chain.log; then
  echo "$(date -u '+%F %T') the download was incomplete: every-minute test NOT started" >> "$LOG"; exit 1
fi
N=$(ls ~/mm/in/opra_0dte/*.parquet 2>/dev/null | wc -l)
echo "$(date -u '+%F %T') starting the every-minute test on $N days" >> "$LOG"
sha256sum ~/mm/PREREG_STAGE5_L5O_v2_every-minute.md ~/mm/stage5_L5O_minute_v2.py >> "$LOG"
nice -n 5 ~/mm/venv/bin/python -I ~/mm/stage5_L5O_minute_v2.py ~/mm ~/mm/in/options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet ~/mm/in/opra_0dte ~/mm/out/L5O_M1 > ~/mm/out/L5O_M1/L5OM.log 2>&1
echo "$(date -u '+%F %T') every-minute test finished with exit code $?" >> "$LOG"
