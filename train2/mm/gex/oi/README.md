# SPY open interest, 2025-11-03 .. 2026-10-30 (owner Databento account, bought earlier)
- Source: OPRA.PILLAR statistics, SPY band within 7 days, strikes within 5% of the open.
- One file per day; column spot_open = SPY 09:30 open; records stamped 06:30 ET.
- Script: ~/mm/gex/spy_oi_pull_v1.py.
- Used by spy_gex_intraday_v1.py and gex_multiyear_v1.py.
