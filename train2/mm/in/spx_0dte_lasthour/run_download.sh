#!/bin/bash
# SPX same-day last-hour quotes: owner approved about US$0.99 on 25 Nov 2026 ("ok"); hard cap below. Finished days are skipped.
cd ~/mm
exec nice -n 10 ./venv/bin/python -I databento_opra_spx_0dte_lasthour_v1.py --plan in/spx_0dte_lasthour/spx_0dte_lasthour_plan_v1.json --out-dir in/spx_0dte_lasthour --download --confirm-spend --max-usd 1.45 --workers 4
