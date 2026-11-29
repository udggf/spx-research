#!/usr/bin/env bash
# Waits for the option-quote download to end, checks it, then runs the pre-registered L5-O test. No key, no network.
cd ~/mm || exit 1
mkdir -p ~/mm/out/L5O
LOG=~/mm/out/L5O/chain.log
echo "$(date -u '+%F %T') chain started; waiting for the download (pid 720225)" >> "$LOG"
while kill -0 720225 2>/dev/null; do sleep 30; done
N=$(ls ~/mm/in/opra_0dte/*.parquet 2>/dev/null | wc -l)
E=$(grep -c ERROR ~/mm/in/opra_0dte/download.log)
echo "$(date -u '+%F %T') download ended: $N of 1207 days on disk, $E errors; last line: $(tail -1 ~/mm/in/opra_0dte/download.log | cut -c1-160)" >> "$LOG"
if [ "$N" -lt 1195 ]; then
  echo "$(date -u '+%F %T') fewer than 1195 days: test NOT started (re-run the download, then start the test by hand)" >> "$LOG"
  exit 1
fi
sha256sum ~/mm/PREREG_STAGE5_L5O_options-model-chooses_v1.md ~/mm/stage5_L5O_options_v1.py >> "$LOG"
nice -n 5 ~/mm/venv/bin/python -I ~/mm/stage5_L5O_options_v1.py ~/mm ~/mm/in/options_flow_5m_spy_qqq_iwm_2015_2023_v1.parquet ~/mm/in/opra_0dte ~/mm/out/L5O > ~/mm/out/L5O/L5O.log 2>&1
echo "$(date -u '+%F %T') test finished with exit code $?" >> "$LOG"
