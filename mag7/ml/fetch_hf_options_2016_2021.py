"""Owner-approved download (19 Nov 2026): Mag 7 1-minute option bars by EXPIRY year from the public Hugging Face dataset
syncster-data/historical-market-data (data/options/1m/<SYM>/<year>.parquet): AAPL + TSLA 2016-2021, MSFT / AMZN / GOOGL /
NVDA 2021. Uses the existing guarded downloader (refuses 2026+). Then keeps rows with 0-7 calendar days to expiry,
same columns as the existing <sym>_dte0to7_<year>.parquet files, saved as <sym>_dte0to7_exp<year>.parquet."""
import sys
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, r"D:\0dte\market_data\hf_gemini\scripts")
from hf_common import RAW_DIR, download_hf_file  # noqa: E402

OUT = Path(r"D:\0dte\market_data\hf_gemini")
JOBS = [(s, y) for s in ("AAPL", "TSLA") for y in range(2016, 2022)] + [(s, 2021) for s in ("MSFT", "AMZN", "GOOGL", "NVDA")]
for sym, y in JOBS:
    raw = RAW_DIR / "options_1m" / f"{sym}_{y}.parquet"; raw.parent.mkdir(parents=True, exist_ok=True)
    if not raw.exists():
        download_hf_file(f"data/options/1m/{sym}/{y}.parquet", raw)
    t = pq.read_table(raw).to_pandas()
    et = pd.to_datetime(t.ts, utc=True).dt.tz_convert("America/New_York")
    t["d"] = et.dt.strftime("%Y-%m-%d"); t["hm"] = et.dt.strftime("%H:%M")
    t["expiry"] = t.expiry.astype(str).str[:10]
    t["dte"] = (pd.to_datetime(t.expiry) - pd.to_datetime(t.d)).dt.days
    t = t[(t.dte >= 0) & (t.dte <= 7) & (t.d < "2024-01-01")]
    cols = ["ts", "underlying", "expiry", "right", "strike", "open", "high", "low", "close", "volume", "d", "hm", "dte"]
    t[[c for c in cols if c in t.columns]].to_parquet(OUT / f"{sym.lower()}_dte0to7_exp{y}.parquet", index=False)
    print(sym, y, "raw MB", round(raw.stat().st_size / 1e6), "| 0-7 DTE rows", len(t), "| trade dates", t.d.min(), "..", t.d.max(), flush=True)
