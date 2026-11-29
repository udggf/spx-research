"""Data sensitivities: drop the 2004-11-15 special dividend; round 2015+ dividends to 3 decimals;
run past 2026-07-09 by mistake. Writes verify_datasens.json."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import verify_core as v  # noqa: E402

BASE = Path(__file__).parent
y, x, df, divs, att = v.load_data()
out = {}


def run(dfx, periods):
    ctx = v.Ctx(dfx)
    ind = v.Ind(ctx.P)
    res = {}
    for k, (a, b) in periods.items():
        s = v.run_rule(ctx, ind, "book", a, b)["summary"]
        res[k] = {kk: s[kk] for kk in ("trades", "win_pct", "mean_pct", "median_pct", "worst_pct", "compound_pct", "E")}
    return res


out["base"] = run(df, v.PERIODS)
d2 = df.copy()
i = int(np.where(d2["date"] == pd.Timestamp("2004-11-15"))[0][0])
d2.loc[i, "div"] = 0.0
out["no_2004-11-15_special_div"] = run(d2, {"P1": v.PERIODS["P1"]})
d3 = df.copy()
d3["div"] = np.round(d3["div"], 3)
out["divs_rounded_3dp"] = run(d3, {"P3": v.PERIODS["P3"], "P4": v.PERIODS["P4"]})
# period 4 extended to the end of the ext file (if the cut at 2026-07-09 were missed)
xx = pd.read_csv(v.X_DAILY, parse_dates=["date"])
ext_all = pd.concat([df[["date", "open", "high", "low", "close", "volume", "div"]],
                     xx[xx["date"] > v.END].assign(div=0.0)], ignore_index=True)
out["P4_to_2026-11-20 (no divs after 07-09 in files)"] = run(ext_all, {"P4": ("2024-01-01", "2026-11-20")})
(BASE / "verify_datasens.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
