"""Corrected input file after the independent audit (18 Nov 2026):
 - REMOVED vi_1d_open_gap: before the VIX1D index launched (Apr 2023) Cboe's back-filled rows have open = close, so that
   'opening gap' was really the same day's closing move (a look-ahead). Confirmed: 222 flat rows, 2022-05..2023-03.
 - ADDED option-smile inputs (research lead: curvature / skew of the same-day smile relates to the volatility premium), from prices
   already in the data at the decision time: wing price over at-the-money price for calls and puts, curvature, skew."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
ex = pd.read_parquet(HERE / "gx" / "extra_2018_2023.parquet").drop(columns=["vi_1d_open_gap"])
m = pd.read_parquet(HERE / "ml_2018_2023.parquet", columns=["night", "T", "right", "c_in", "in_w1", "in_w2", "in_w3"])
c = m[m.right == "C"].set_index(["night", "T"]); p = m[m.right == "P"].set_index(["night", "T"])
j = c.join(p, lsuffix="_c", rsuffix="_p", how="inner")
s = pd.DataFrame(index=j.index)
s["sm_callwing2"] = j.in_w2_c / j.c_in_c; s["sm_putwing2"] = j.in_w2_p / j.c_in_p
s["sm_curv2"] = (j.in_w2_c + j.in_w2_p) / (j.c_in_c + j.c_in_p); s["sm_curv3"] = (j.in_w3_c + j.in_w3_p) / (j.c_in_c + j.c_in_p)
s["sm_skew2"] = np.log(j.in_w2_p / j.in_w2_c); s["sm_skew1"] = np.log(j.in_w1_p / j.in_w1_c)
out = ex.merge(s.replace([np.inf, -np.inf], np.nan).astype("float32").reset_index(), on=["night", "T"], how="left")
assert "vi_1d_open_gap" not in out.columns and out.night.max() <= "2023-12-31"
(HERE / "clean").mkdir(exist_ok=True); out.to_parquet(HERE / "clean" / "extra_2018_2023.parquet", index=False)
print("saved", out.shape, "| smile coverage", round(float(out.sm_curv2.notna().mean()), 3), "| columns starting vi_:", [c for c in out.columns if c.startswith("vi_")])
