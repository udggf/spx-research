"""Price, then (only with --download) fetch 1-second quotes (Databento OPRA.PILLAR cbbo-1s) for the EXACT option contracts
the owner traded in the tickers that worked (us_contract_days.csv), on each day the position was open.
SPY days from 2026-07-10 are the sealed 0DTE-workbench nights: skipped unless --include-sealed (owner's decision).

Run by the owner, with the Databento client installed (pip install databento) and the owner's key in DATABENTO_API_KEY.
  python get_us_quotes.py                 -> exact price only (free; nothing bought)
  python get_us_quotes.py --download      -> downloads into .\\data (billed by Databento)"""
import os
import sys

import pandas as pd
import databento as db

HERE = os.path.dirname(os.path.abspath(__file__))
S = pd.read_csv(os.path.join(HERE, "us_contract_days.csv"))
if "--include-sealed" not in sys.argv:
    S = S[~S["sealed"]]
client = db.Historical(); total = 0.0
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
for day, g in S.groupby("day"):
    kw = dict(dataset="OPRA.PILLAR", schema="cbbo-1s", stype_in="raw_symbol", symbols=sorted(g["symbol"].unique()),
              start=f"{day}T13:00:00", end=f"{day}T21:00:00")          # UTC window covering 09:30-16:00 New York
    cost = client.metadata.get_cost(**kw); total += cost
    print(f"{day}: {len(kw['symbols'])} contracts, ${cost:,.4f}", flush=True)
    if "--download" in sys.argv:
        out = os.path.join(HERE, "data", f"opra_cbbo1s_{day}.dbn.zst")
        if not os.path.exists(out):
            client.timeseries.get_range(**kw).to_file(out)
print(f"TOTAL ${total:,.2f} for {S['day'].nunique()} days, {S['symbol'].nunique()} contracts")
