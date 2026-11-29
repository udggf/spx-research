"""Minute bars for SPY options with 1-9 calendar days left, 2018-2023 (for the intraday one-week model). Memory-safe (row group by
row group). 2024 and 2025 stay LOCKED: the 2024 file is read only through a ts < 2024-01-01 filter, for late-December 2023 trades.
Usage: extract_dte15.py <trade year> <expiry-year file> [<next expiry-year file>]"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

HERE = Path(__file__).parent
year = int(sys.argv[1]); files = sys.argv[2:]
assert 2018 <= year <= 2023
s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet", columns=["ts", "close"])
s = s[(s.ts >= pd.Timestamp(f"{year}-01-01", tz="UTC")) & (s.ts < pd.Timestamp(f"{year + 1}-01-01", tz="UTC"))].rename(columns={"close": "spot"})
assert s.ts.max() < pd.Timestamp("2024-01-01", tz="UTC")
et = s.ts.dt.tz_convert("America/New_York"); tdays = sorted(et.dt.strftime("%Y-%m-%d").unique())
allcal = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet", columns=["ts"]).ts.dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d").unique()
allcal = sorted(d for d in allcal if d < "2024-02-01"); di = {d: i for i, d in enumerate(allcal)}
lo = pa.scalar(pd.Timestamp(f"{year}-01-01", tz="UTC").to_pydatetime(), type=pa.timestamp("us", tz="UTC"))
hi = pa.scalar(pd.Timestamp(min(f"{year + 1}-01-01", "2024-01-01"), tz="UTC").to_pydatetime(), type=pa.timestamp("us", tz="UTC"))
parts = []; seen = 0
for f in files:
    pf = pq.ParquetFile(f)
    for i in range(pf.metadata.num_row_groups):
        st = pf.metadata.row_group(i).column(0).statistics
        t = pf.read_row_group(i); seen += t.num_rows
        t = t.filter(pc.and_(pc.greater_equal(t["ts"], lo), pc.less(t["ts"], hi)))          # never keeps a 2024 row
        if t.num_rows == 0:
            continue
        cal = pc.subtract(pc.cast(pc.cast(t["expiry"], pa.date32()), pa.int32()), pc.cast(pc.cast(t["ts"], pa.date32()), pa.int32()))
        t = t.filter(pc.and_(pc.greater_equal(cal, 1), pc.less_equal(cal, 9)))
        if t.num_rows == 0:
            continue
        d = t.to_pandas().merge(s, on="ts", how="inner")
        d = d[(d.strike >= d.spot * 0.97) & (d.strike <= d.spot * 1.03)]
        if len(d):
            parts.append(d.drop(columns=["underlying"], errors="ignore"))
    del pf
z = pd.concat(parts, ignore_index=True); del parts
e = z.ts.dt.tz_convert("America/New_York"); z["d"] = e.dt.strftime("%Y-%m-%d"); z["m"] = (e.dt.hour * 60 + e.dt.minute).astype("int16")
z["expiry"] = pd.to_datetime(z.expiry).dt.strftime("%Y-%m-%d")
z["bdte"] = (z.expiry.map(di) - z.d.map(di)).astype("float32")                             # trading days to expiry (holiday-aware: from the stock calendar)
z = z[(z.bdte >= 1) & (z.bdte <= 5) & (z.m >= 570) & (z.m < 975)]
assert z.d.max() <= f"{year}-12-31" and z.d.max() < "2024-01-01"
z[["d", "m", "expiry", "bdte", "strike", "right", "open", "high", "low", "close", "volume", "spot"]].to_parquet(HERE.parent / f"hf_dte15_{year}.parquet", index=False)
print(year, "rows read", seen, "kept", len(z), "days", z.d.nunique(), "| rows by trading days left", z.bdte.value_counts().sort_index().astype(int).to_dict(), "| last day", z.d.max(), flush=True)
