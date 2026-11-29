"""Build the S1 regular-hours 1-minute bar extract (PREREG_STAGE4_S1_single-name-flow_v1.md). NY dates <= 2023-12-31 only.
python -I build_S1_bars_v1.py <hf_gemini dir> <out parquet>"""
import sys

import pandas as pd

SRC, OUT = sys.argv[1], sys.argv[2]
MAX_DATE = "2023-12-31"
parts = []
for s in ("aapl", "tsla", "qqq"):
    d = pd.read_parquet(f"{SRC}/{s}_stock_1m_pre20251103.parquet", columns=["ts", "open", "high", "low", "close", "volume"])
    ny = d.ts.dt.tz_convert("America/New_York")
    d["date"] = ny.dt.strftime("%Y-%m-%d"); d["minute"] = (ny.dt.hour * 60 + ny.dt.minute).astype(int)
    d = d[(d.date <= MAX_DATE) & (d.date >= "2015-11-01") & (d.minute >= 570) & (d.minute <= 959)]
    d = d.drop(columns="ts").assign(symbol=s.upper()).drop_duplicates(["date", "minute"], keep="last")
    parts.append(d)
B = pd.concat(parts, ignore_index=True)
assert B.date.max() <= MAX_DATE, "SEAL"
B.to_parquet(OUT, index=False)
print(B.groupby("symbol").agg(days=("date", "nunique"), first=("date", "min"), last=("date", "max"), rows=("date", "size")))
