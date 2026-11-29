"""Look-ahead check on my own pipeline: truncate the data at several dates and confirm that every
indicator, signal and completed trade before the cut is unchanged. Writes verify_causality.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import verify_core as v  # noqa: E402

BASE = Path(__file__).parent
y, x, df, divs, att = v.load_data()
full = v.Ctx(df)
indF = v.Ind(full.P)
out = {}
for cut in ("2008-10-10", "2020-03-16", "2024-08-05", "2026-04-01"):
    dft = df[df["date"] <= cut].reset_index(drop=True)
    t = v.Ctx(dft)
    indT = v.Ind(t.P)
    n = len(dft)
    res = {"rows": n}
    res["P_maxabs"] = float(np.max(np.abs(t.P - full.P[:n])))
    for k in (2, 4, 5, 7):
        res[f"rsi{k}_maxabs"] = float(np.nanmax(np.abs(indT.rsi[k] - indF.rsi[k][:n])))
    res["sma200_maxabs"] = float(np.nanmax(np.abs(indT.sma200 - indF.sma200[:n])))
    for rule in ("book", "D1", "D2", "D3", "D4"):
        sT = v.signals(indT, rule)
        sF = v.signals(indF, rule)[:n]
        res[f"{rule}_signal_mismatch"] = int((sT != sF).sum())
        a = "2016-01-01" if cut > "2016" else "1994-01-01"
        i0, i1 = t.idx_range(a, cut)
        simT = v.simulate(i0, i1, sT, v.exit_spec(indT, rule))
        simF = v.simulate(i0, len(df) - 1, v.signals(indF, rule), v.exit_spec(indF, rule))
        doneF = [tr for tr in simF["trades"] if tr[1] <= i1]
        res[f"{rule}_trades_equal_before_cut"] = simT["trades"] == doneF
    out[cut] = res
(BASE / "verify_causality.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))

# zero-change days in P / close
pc = np.r_[np.nan, full.close[:-1]]
print("zero close change days:", int(np.sum(full.close[1:] == full.close[:-1])),
      "by era yahoo<=2000:", int(np.sum((full.close[1:] == full.close[:-1]) & (full.dates[1:].year <= 2000))))
