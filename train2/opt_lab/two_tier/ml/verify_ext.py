"""Check Gemini's extension folder (to 2026-01-14): date bounds from metadata, leftovers, and event dates against ones I know."""
import glob
import os
import pandas as pd
import pyarrow.parquet as pq

R = r"D:\0dte\market_data\hf_gemini\ext_20260114"
CUT = pd.Timestamp("2026-01-15", tz="UTC")
print("raw leftovers:", os.listdir(R + r"\raw") if os.path.isdir(R + r"\raw") else "no raw folder", "| any 2026 option file on disk:", glob.glob(r"D:\0dte\market_data\**\*2026.parquet", recursive=True))
for f in sorted(glob.glob(R + r"\*.parquet")):
    md = pq.read_metadata(f); names = [md.schema.column(i).name for i in range(md.num_columns)]; i = names.index("ts")
    mx = max(md.row_group(g).column(i).statistics.max for g in range(md.num_row_groups)); mn = min(md.row_group(g).column(i).statistics.min for g in range(md.num_row_groups))
    print(f"{os.path.basename(f)}: rows {md.num_rows}, {str(mn)[:16]} .. {str(mx)[:16]}, ok {pd.Timestamp(mx) < CUT and pd.Timestamp(mn) >= pd.Timestamp('2025-11-03', tz='UTC') or 'CHECK'}")
for f in sorted(glob.glob(R + r"\cboe_*.csv")):
    c = pd.read_csv(f); d = pd.to_datetime(c.iloc[:, 0]); print(f"{os.path.basename(f)}: rows {len(c)}, {d.min().date()} .. {d.max().date()}, ok {d.max() < pd.Timestamp('2026-01-15')}")
ev = pd.read_csv(R + r"\us_events_2025_20260114.csv"); pub = ev[ev.date.notna() & (ev.date.astype(str) != "")]
print("\nevents:", len(ev), "published", len(pub), "| max date", pub.date.max(), "| cancelled rows:", ev[~ev.index.isin(pub.index)].event.tolist())
KNOWN = {"FOMC_RATE": ["2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18", "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10"],
         "CPI": ["2025-01-15", "2025-02-12", "2025-03-12", "2025-04-10", "2025-05-13", "2025-06-11", "2025-07-15", "2025-08-12", "2025-09-11", "2025-10-24", "2025-12-18", "2026-01-13"],
         "NFP": ["2025-01-10", "2025-02-07", "2025-03-07", "2025-04-04", "2025-05-02", "2025-06-06", "2025-07-03", "2025-08-01", "2025-09-05", "2025-11-20", "2025-12-16", "2026-01-09"]}
for k, dates in KNOWN.items():
    have = set(pub[pub.event == k].date)
    print(f"{k}: mine {len(dates)}, file {len(have)}; missing from file {sorted(set(dates) - have)}; in file but not mine {sorted(have - set(dates))}")
sp = pq.read_table(R + r"\spy_0dte_202601_to_0114.parquet", columns=["d"]).to_pandas()
print("SPY Jan 2026 0DTE days:", sorted(sp.d.unique()))
