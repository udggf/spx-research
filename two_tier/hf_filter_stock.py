"""Guardrail: cut D:/0dte/market_data/hf_spy_stock_1m.parquet to rows before 2026-01-15 (end of the discovery nights).
Rows on or after the cut are never loaded (parquet filter push-down); the file is rewritten in place."""
import os
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

P = r"D:\0dte\market_data\hf_spy_stock_1m.parquet"
md = pq.read_metadata(P); sch = pq.read_schema(P)
print("before: rows", md.num_rows)
cut = pa.scalar(pd.Timestamp("2026-01-15", tz="UTC").to_pydatetime(), type=sch.field("ts").type)
t = pq.read_table(P, filters=[("ts", "<", cut)])
tmp = P + ".tmp"
pq.write_table(t, tmp); n = t.num_rows
mm = (t["ts"][0].as_py(), t["ts"][n - 1].as_py())
del t
os.replace(tmp, P)
print("after: rows", n, "first", mm[0], "last row in file order", mm[1], "| max ts in file:", max(pq.read_metadata(P).row_group(i).column(0).statistics.max for i in range(pq.read_metadata(P).num_row_groups)))
