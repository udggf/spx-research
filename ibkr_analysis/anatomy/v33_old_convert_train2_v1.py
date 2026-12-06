#!/usr/bin/env python3
"""PREREG_2026-12-06_v3.3-candidate-2016-2018_v1.md, data step: spy_1m_2016_2023_panel.parquet (START-labelled m) -> moomoo-format monthly files
(time_key = END of the bar = m + 1). par/: 20 Nov 2018 - 31 Dec 2020 (parity with v2's moomoo build); old/: Jan 2016 - Nov 2018. Nothing from 2021 is written."""
import os
import pandas as pd
W = os.path.expanduser("~/mm/ag_work/v33_old")
p = pd.read_parquet(os.path.expanduser("~/mm/in/spy_1m_2016_2023_panel.parquet"))
p = p[(p["d"] <= "2020-12-31")]
me = p["m"] + 1; p["time_key"] = p["d"] + " " + (me // 60).astype(int).map("{:02d}".format) + ":" + (me % 60).astype(int).map("{:02d}".format) + ":00"
for sub, lo, hi in (("par", "2018-11-20", "2020-12-31"), ("old", "2016-01-01", "2018-11-30")):
    d = os.path.join(W, sub, "SPY"); os.makedirs(d, exist_ok=True); x = p[(p["d"] >= lo) & (p["d"] <= hi)]
    for ym, g in x.groupby(x["d"].str[:7]):
        g[["time_key", "open", "high", "low", "close", "volume"]].reset_index(drop=True).to_parquet(os.path.join(d, ym + ".parquet"), index=False)
    print(sub, x["d"].min(), x["d"].max(), x["d"].nunique(), "days", flush=True)
