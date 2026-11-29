"""Write the 12 L3f inputs at every C2 decision row (inputs only, no outcomes): the single source of truth for the C2f full test.
C2 rows are built verbatim as in stage3_fastgate_v1.py. Also checks the module against stage3_L3F_fastgate_v1.py's inline code.
python -I build_C2f_inputs_v1.py <mm dir> <flow extract> <out parquet>
"""
import os
import sys

import numpy as np
import pandas as pd

MM, FLOW, OUTP = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402
from antigravity_replay.market_data import load_market_world  # noqa: E402
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402

YEARS = [str(y) for y in range(2016, 2024)]
W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
base = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", "base", f"{y}.parquet"), columns=["date", "minute", "B_ffill"]) for y in YEARS])
base["date"] = base["date"].astype(str)
keyset = set(zip(base.date, base.minute.astype(int)))
ff = set(zip(base.loc[base.B_ffill == 1, "date"], base.loc[base.B_ffill == 1, "minute"].astype(int)))
early = set(NYSE_EARLY_CLOSES)
rows = []
for t in range(W.start_idx, W.n):
    d = str(W.dates[t])
    if not W.is_full_day[t] or t == 0:
        continue
    for m in ([599, 689] if d in early else [599, 689, 779, 869]):
        if (d, m) in keyset and (d, m) not in ff and (d, m + 1) not in ff:
            rows.append((d, m))
E = pd.DataFrame(rows, columns=["date", "minute"])
fs = FlowState(FLOW)
X = fs.feats(E.date.values, E.minute.values - 570)
out = pd.concat([E, pd.DataFrame(X, columns=FLOW_COLS)], axis=1)
assert len(out) == 7996, len(out)
miss = out[FLOW_COLS].isna().mean()
print(f"C2 rows {len(out):,}; missing share per input: {miss.round(4).to_dict()}")
out.to_parquet(OUTP, index=False)
print(f"wrote {OUTP}")
