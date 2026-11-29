"""Price paths for the exit simulator (owner, 18 Nov 2026: 'I will exit when the pattern turns against me; when, where and what
time to sell also matters'). For every contract and day: the last traded price in each 15-minute window (grid time = window END),
so a position can be followed from entry to expiry. Bars are stamped at bar START. 2018-2023 only; 2024 locked.
Usage: build_paths.py <year>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent; ROOT = HERE.parent
y = int(sys.argv[1]); assert 2018 <= y <= 2023
a = pd.read_parquet(ROOT / f"hf_dte15_{y}.parquet", columns=["d", "m", "expiry", "strike", "right", "close", "volume"])
b = pd.read_parquet(ROOT / f"hf_0dte_{y}.parquet", columns=["d", "hm", "strike", "right", "close", "volume", "high", "low"])
b["m"] = b.hm.str[:2].astype(int) * 60 + b.hm.str[3:].astype(int); b["expiry"] = b.d
# keep expiry-day rows only for contracts that could have been bought earlier (strikes that appear in the 1-5 day file)
keys = a[["expiry", "strike", "right"]].drop_duplicates()
b = b.merge(keys, on=["expiry", "strike", "right"], how="inner")
z = pd.concat([a, b[["d", "m", "expiry", "strike", "right", "close", "volume"]]], ignore_index=True)
assert z.d.max() < "2024-01-01"
z = z[(z.m >= 570) & (z.m < 960)]
z["T"] = (((z.m - 570) // 15) + 1) * 15 + 570                                   # 585 (09:45) ... 960 (16:00): the END of the 15-minute window
z = z.sort_values(["d", "expiry", "strike", "right", "m"])
g = z.groupby(["d", "expiry", "strike", "right", "T"], sort=False).agg(px=("close", "last"), vol=("volume", "sum"), last_m=("m", "last")).reset_index()
g["px"] = g.px.astype("float32"); g["vol"] = g.vol.astype("float32"); g["T"] = g["T"].astype("int16"); g["last_m"] = g.last_m.astype("int16")
g.to_parquet(HERE / f"paths_{y}.parquet", index=False)
print(y, "minute rows", len(z), "-> 15-minute points", len(g), "| contracts", g[["expiry", "strike", "right"]].drop_duplicates().shape[0], "| days", g.d.nunique(), "| last day", g.d.max(), flush=True)
