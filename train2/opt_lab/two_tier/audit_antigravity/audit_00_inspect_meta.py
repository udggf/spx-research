import json
import pathlib
import pyarrow.parquet as pq

tr = pathlib.Path(
    r"C:\Users\ZheZheng Xin\.gemini\antigravity\brain\314fa50c-18a3-4e75-b10d-490b98c134a9\.system_generated\logs\transcript_full.jsonl"
)
for line in tr.read_text(encoding="utf-8").splitlines():
    obj = json.loads(line)
    if obj.get("type") == "USER_INPUT" and "INDEPENDENT AUDIT" in str(obj.get("content", "")):
        print("=== USER AUDIT PROMPT ===")
        print(obj["content"])
        break

print("\n=== SCHEMAS (METADATA ONLY) ===")
files = [
    r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet",
    r"D:\0dte\two_tier\hf_0dte_2018.parquet",
    r"D:\0dte\two_tier\hf_0dte_2023.parquet",
    r"D:\0dte\two_tier\ml\ml_2018_2023.parquet",
    r"D:\0dte\two_tier\ml\ta_2018_2023.parquet",
    r"D:\0dte\two_tier\ml\vix_feat_2018_2023.parquet",
    r"D:\0dte\two_tier\ml\extra_2018_2023.parquet",
    r"D:\0dte\two_tier\ml\ev\extra_2018_2023.parquet",
    r"D:\0dte\two_tier\ml\gx\extra_2018_2023.parquet",
    r"D:\0dte\market_data\options_flow_5m_universe_pre20251103.parquet",
    r"D:\0dte\market_data\vix_daily_pre20251103.parquet",
    r"D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet",
]
for f in files:
    p = pathlib.Path(f)
    if not p.exists():
        print("MISSING:", f)
        continue
    pf = pq.ParquetFile(p)
    print(f, "| rows:", pf.metadata.num_rows, "| cols:", len(pf.schema_arrow))
    for i, field in enumerate(pf.schema_arrow):
        if i < 15 or field.name in ("ts", "d", "hm", "night", "T", "date", "right", "symbol", "ticker", "underlying"):
            print("  ", field.name, ":", field.type)
