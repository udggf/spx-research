# SPY open interest, 2022-09-12 .. 2025-10-31 (friend Databento account, pulled 26 Nov 2026)
- Source: OPRA.PILLAR, schema statistics (all stat types the feed returned; open interest = stat_type 9, quantity = contracts).
- Contracts: SPY options expiring within 7 days of the day, strikes within 5% of the 09:30 open, and traded that day
  in the 1-minute trade bars (~/mm/in/hf_spy_options).
- One file per trading day: YYYY-MM-DD.parquet, 789 days, cost US$20.96 (ledger ~/mm/gex/friend_spend.json).
- Column spot_open = SPY 09:30 open (lockbox build, minute 570).
- Time stamps:
  - before Apr 2023: one open-interest record per contract, stamped 09:31 ET;
  - from Apr 2023: stamped 06:30 ET.
- Script: ~/mm/gex/friend_oi_pull_v1.py. Logs: pull.log, run2.out.
