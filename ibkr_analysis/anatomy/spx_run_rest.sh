#!/bin/bash
# train2 ~/spxopt/run_rest.sh (25 Nov 2026): replaces start_when_key.sh after pull A hit many 504 timeouts at 6 workers.
#   A: up to 3 more passes over the missing dip-buy days with 2 workers (days on disk are skipped), cap US$2 per pass;
#   B: the whole SPX/SPXW chain at the close 2014-2025 with 3 workers, cap US$25 (nothing downloaded if the estimate is above).
# Owner budget: US$30 in all. A so far ~US$0.5.
cd ~/spxopt
for pass in 1 2 3; do
  miss=$(~/mm/venv/bin/python -I -c "import json,os;p=json.load(open('spx_plan_v1.json'))['plan'];print(sum(not os.path.exists('data/%s.parquet'%x['date']) for x in p))")
  echo "$(date -u +%FT%TZ) A pass $pass: $miss days missing" >> watcher.log
  [ "$miss" = "0" ] && break
  nice -n 10 ~/mm/venv/bin/python -I databento_opra_spx_dipbuy_v1.py --plan spx_plan_v1.json --out-dir data --download --confirm-spend --max-usd 2 --sample 2 --workers 2 >> data/download.log 2>&1
  echo "$(date -u +%FT%TZ) A pass $pass ended (exit $?)" >> watcher.log
done
echo "$(date -u +%FT%TZ) starting B (whole chain at the close)" >> watcher.log
nice -n 10 ~/mm/venv/bin/python -I databento_opra_spx_chain_v1.py --gspc ~/fwdD/hist/GSPC.json --out-dir chain --download --confirm-spend --max-usd 25 --workers 3 > chain/download.log 2>&1
echo "$(date -u +%FT%TZ) B ended (exit $?)" >> watcher.log
