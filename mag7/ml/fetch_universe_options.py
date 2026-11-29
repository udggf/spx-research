"""Owner-approved download (19 Nov 2026): option files (expiry years 2021-2023) for the 178-ticker universe
(PREREG_2026-11-19_earnings-runup-broad.md). Guarded downloader refuses 2026+; nothing from 2024 is requested."""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, r"D:\0dte\market_data\hf_gemini\scripts")
from hf_common import RAW_DIR, download_hf_file  # noqa: E402

sizes = json.load(open("D:/0dte/mag7/data/hf_options_all_sizes.json"))
U = pd.read_csv("D:/0dte/mag7/data/universe_200.csv")
d = RAW_DIR / "options_1m"; d.mkdir(parents=True, exist_ok=True)
done = fail = 0
for t in U.ticker:
    for y in ("2021", "2022", "2023"):
        if not sizes[t].get(y):
            continue
        p = d / f"{t}_{y}.parquet"
        if p.exists():
            continue
        try:
            download_hf_file(f"data/options/1m/{t}/{y}.parquet", p); done += 1
        except Exception as e:  # noqa: BLE001
            fail += 1; print("FAIL", t, y, str(e)[:80], flush=True)
    print("ticker done", t, "| files so far", done, flush=True)
print("downloaded", done, "failed", fail)
