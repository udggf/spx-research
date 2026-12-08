"""Export the order-book snapshots the WN3 forward money score needs (PREREG_2026-11-19_wn3-forward-money-score.md):
same-day markets of the 9 stations, local 01:00-01:10 / 04:00-04:10 / 06:00-06:10 / 08:00-08:10 on the target date, 15 Nov on.
Run on the VPS from /root/weatherbot with .venv/bin/python -I; one short read-only connection; writes /tmp/wn3m/*.csv."""
import os, sys, time
sys.path.insert(0, "/root/weatherbot")
from src.storage.db import get_connection

OFF = {"EGLC": 0, "KATL": -5, "KLGA": -5, "KMIA": -5, "KAUS": -6, "KDAL": -6, "KHOU": -6, "KORD": -6, "WSSS": 8}   # Nov - Dec offsets
case = "case m.station_id " + " ".join(f"when '{s}' then {o}" for s, o in OFF.items()) + " end"
os.makedirs("/tmp/wn3m", exist_ok=True)
t = time.time(); c = get_connection(read_only=True)
c.execute(f"""copy (select m.market_id, m.station_id, m.target_date, m.bucket_label, m.lower_bound, m.upper_bound, m.unit,
       o.captured_at, o.best_bid_yes, o.best_ask_yes, o.midpoint_yes
  from orderbook_snapshots o join polymarket_markets m using (market_id)
 where o.captured_at >= timestamp '2026-11-14' and m.target_date >= date '2026-11-15' and m.station_id in ({",".join(f"'{s}'" for s in OFF)})
   and minute(o.captured_at) <= 10
   and hour(o.captured_at + to_hours({case})) in (1, 4, 6, 8)
   and cast(o.captured_at + to_hours({case}) as date) = m.target_date) to '/tmp/wn3m/books.csv' (header)""")
c.execute("copy (select * from polymarket_markets where target_date >= date '2026-11-15') to '/tmp/wn3m/markets.csv' (header)")
c.close(); print("held", round(time.time() - t, 1), "s")
