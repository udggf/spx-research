"""FREE cost check only: open interest ('statistics') for a SUBSET of SPY contracts on one day (expiring within 7 days, strikes within
5% of SPY), to see how much cheaper a near-the-money pull would be. No data bought. Key loaded by the reviewed loader, never printed.
train2: ~/mm/venv/bin/python -I oi_cost_check_subset_v1.py"""
import os, sys
import pandas as pd, pyarrow.parquet as pq, pyarrow.compute as pc
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "fwdQ"))
import fwd_realquotes_v1 as base  # noqa: E402
import databento as db  # noqa: E402

DAY = "2026-10-29"; SPOT = None
t = pq.read_table(os.path.expanduser(f"~/mm/in/owner_spy_chain_20251103_20261030/options/{DAY}.parquet"), columns=["symbol", "bid_px_00", "ask_px_00"])
syms = pd.Series(pc.unique(t["symbol"]).to_pylist())
exp = pd.to_datetime("20" + syms.str[6:12], format="%Y%m%d"); K = syms.str[13:21].astype(int) / 1000
spot = 0.0
# SPY level that day from the near at-the-money parity: median strike of the most quoted same-day contracts is close enough for a 5% band
same = syms[(exp == pd.Timestamp(DAY))]; spot = float(pd.Series(same.str[13:21].astype(int) / 1000).median())
pick = syms[(exp >= pd.Timestamp(DAY)) & (exp <= pd.Timestamp(DAY) + pd.Timedelta(days=7)) & ((K / spot - 1).abs() <= 0.05)].tolist()
print(f"{DAY}: {len(syms)} contracts listed, subset {len(pick)} (spot ~{spot:.0f})")
c = db.Historical(base.load_key())
cost = c.metadata.get_cost(dataset="OPRA.PILLAR", symbols=pick, stype_in="raw_symbol", schema="statistics", start=DAY, end="2026-10-30")
print(f"subset statistics cost for one day: US${float(cost):.4f} (full chain that day: US$0.63)")
