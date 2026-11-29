"""HF options data audit, step 1: schema, timestamps, 0DTE coverage (2024 file and the 2014 sample). Read-only."""
import sys
import pyarrow.parquet as pq
import pyarrow.compute as pc
import pyarrow as pa
import pandas as pd

for path in (r"D:\0dte\market_data\hf_spy_options_2024.parquet", r"D:\0dte\market_data\hf_spy_options_2014_sample.parquet"):
    pf = pq.ParquetFile(path)
    print("=" * 20, path)
    print(pf.schema_arrow)
    print("rows", pf.metadata.num_rows, "row groups", pf.metadata.num_row_groups)
    print("file metadata:", {k.decode(): v.decode()[:200] for k, v in (pf.schema_arrow.metadata or {}).items() if k != b"pandas"})
    t = pf.read_row_group(0).slice(0, 5).to_pandas()
    print(t.to_string())

t = pq.read_table(r"D:\0dte\market_data\hf_spy_options_2024.parquet")
print("columns", t.column_names)
df = t.to_pandas()
del t
print(df.dtypes)
print("ts range", df.ts.min(), df.ts.max())
ts = pd.to_datetime(df.ts, utc=True) if not str(df.ts.dtype).startswith("datetime") else df.ts
if getattr(ts.dt, "tz", None) is None:
    print("ts is tz-naive")
    ts_et_if_utc = ts.dt.tz_localize("UTC").dt.tz_convert("America/New_York")
else:
    ts_et_if_utc = ts.dt.tz_convert("America/New_York")
df["et"] = ts_et_if_utc
df["d"] = df.et.dt.strftime("%Y-%m-%d"); df["hm"] = df.et.dt.strftime("%H:%M")
print("seconds values:", df.et.dt.second.value_counts().head(3).to_dict())
print("first/last bar time of day (if ts is UTC, in ET):", df.hm.min(), df.hm.max())
print("rows by ET hour:", df.et.dt.hour.value_counts().sort_index().to_dict())
exp = pd.to_datetime(df.expiry).dt.strftime("%Y-%m-%d") if not str(df.expiry.dtype).startswith("object") else df.expiry.astype(str).str[:10]
df["exp"] = exp
z = df[df.exp == df.d]
print("0DTE rows", len(z), "days", z.d.nunique(), "of", df.d.nunique(), "trading days")
print("underlying values:", df.underlying.unique()[:5] if "underlying" in df else None)
print("right values:", df.right.unique(), "strike sample:", sorted(df.strike.unique())[:5], sorted(df.strike.unique())[-5:])
print("volume==0 share:", float((df.volume == 0).mean()), "; null close:", int(df.close.isna().sum()))
print("0DTE: share of bars with volume 0:", float((z.volume == 0).mean()))
day = z[z.d == "2024-01-02"]
print("2024-01-02 0DTE strikes", day.strike.nunique(), "contracts", day.groupby(["strike", "right"]).ngroups, "bars per contract: max", day.groupby(["strike", "right"]).size().max(), "median", day.groupby(["strike", "right"]).size().median())
k = day.groupby(["strike", "right"]).volume.sum().sort_values(ascending=False).head(4)
print("busiest contracts 2024-01-02:\n", k)
(st, rt) = k.index[0]
one = day[(day.strike == st) & (day.right == rt)].sort_values("et")
print(one[["et", "open", "high", "low", "close", "volume"]].head(8).to_string())
print(one[["et", "open", "high", "low", "close", "volume"]].tail(4).to_string())
z.drop(columns=["et"]).to_parquet(r"D:\0dte\two_tier\hf_0dte_2024.parquet", index=False)
print("saved 0DTE subset")
