"""Cut a downloaded SPY option year file (expiry years 2018-2021 only) to same-day-expiry rows, then delete the big raw file."""
import os
import sys
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

y = int(sys.argv[1]); assert 2018 <= y <= 2021
raw = rf"D:\0dte\market_data\hf_raw\spy_options_{y}.parquet"; out = rf"D:\0dte\two_tier\hf_0dte_{y}.parquet"
pf = pq.ParquetFile(raw); parts = []
for i in range(pf.metadata.num_row_groups):
    t = pf.read_row_group(i)
    parts.append(t.filter(pc.equal(pc.cast(t["ts"], pa.date32()), t["expiry"])))
z = pa.concat_tables(parts).to_pandas(); del parts, pf
z["et"] = z.ts.dt.tz_convert("America/New_York"); z["d"] = z.et.dt.strftime("%Y-%m-%d"); z["hm"] = z.et.dt.strftime("%H:%M"); z["exp"] = z.d
assert z.d.max() <= f"{y}-12-31"
z.drop(columns=["et"]).to_parquet(out, index=False); os.remove(raw)
print(y, "0DTE rows", len(z), "days", z.d.nunique(), "by weekday", pd.to_datetime(pd.Series(sorted(z.d.unique()))).dt.day_name().value_counts().to_dict())
