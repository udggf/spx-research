"""Write CSV inputs for hf_pipeline.py (the 0dte venv has no parquet reader): stock bars Dec 2021 - Dec 2024 and the 0DTE subsets."""
import pandas as pd

s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet")
s["et"] = s.ts.dt.tz_convert("America/New_York")
s = s[(s.et >= "2021-12-01") & (s.et < "2025-01-01")]
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["hm"] = s.et.dt.strftime("%H:%M")
s = s[(s.hm >= "09:30") & (s.hm < "16:00")]
s[["d", "hm", "open", "high", "low", "close"]].to_csv(r"D:\0dte\two_tier\hf_stock_2021q4_2024.csv", index=False)
print("stock rows", len(s), s.d.min(), s.d.max())
for y in (2022, 2023, 2024):
    z = pd.read_parquet(rf"D:\0dte\two_tier\hf_0dte_{y}.parquet", columns=["d", "hm", "strike", "right", "close"])
    z = z[(z.hm >= "09:55") & (z.hm <= "15:35")]
    assert z.d.max() <= f"{y}-12-31"
    z.to_csv(rf"D:\0dte\two_tier\hf_0dte_{y}.csv", index=False)
    print(y, "rows", len(z), "days", z.d.nunique())
