"""PREREG_2026-11-19_gex-layer2-straddle-fly.md. Read-only; 2018-2023 only."""
from pathlib import Path

import numpy as np
import pandas as pd

import sys; sys.path.insert(0, str(Path(__file__).parent))
from l2common import score  # noqa: E402

HERE = Path(__file__).parent; ROOT = HERE.parent; FEE, SL, T0 = 0.65, 0.01, 600
s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(s.m >= 570) & (s.m < 960)]; s["night"] = s.et.dt.strftime("%Y-%m-%d")
nb = s.groupby("night").size(); SP = s.set_index(["night", "m"]).close.to_dict(); CL = s.sort_values("m").groupby("night").close.last().to_dict()

rows = []; miss = 0
for y in range(2018, 2024):
    b = pd.read_parquet(ROOT / f"hf_0dte_{y}.parquet", columns=["d", "hm", "strike", "right", "close", "exp"])
    b = b[b.exp.astype(str).str[:10] == b.d]; assert b.d.max() < "2024-01-01"
    b["m"] = b.hm.str[:2].astype(int) * 60 + b.hm.str[3:].astype(int)
    x = b[(b.m >= T0 - 5) & (b.m < T0)].sort_values("m"); px = x.groupby(["d", "strike", "right"]).close.last().to_dict()
    for d in sorted(b.d.unique()):
        if nb.get(d, 0) < 380 or (d, T0 - 1) not in SP:
            continue
        S = SP[(d, T0 - 1)]; K = float(round(S)); c, p = px.get((d, K, "C")), px.get((d, K, "P"))
        if not c or not p:
            miss += 1; continue
        mv = CL[d] - K; intr = abs(mv)
        strad = ((intr - SL) * 100 - FEE if intr >= 0.05 else 0.0) - ((c + p + 2 * SL) * 100 + 2 * FEE)
        r = dict(night=d, S=S, K=K, strad_cost=(c + p + 2 * SL) * 100 + 2 * FEE, strad=strad)
        for w in (3.0, 5.0):
            wc, wp = px.get((d, K + w, "C")), px.get((d, K - w, "P"))
            if wc and wp:
                cr = (c - SL) + (p - SL) - (wc + SL) - (wp + SL)
                close_cost = (2 * FEE + 2.0) if intr >= 0.05 else 0.0
                r[f"fly{int(w)}"] = (cr - min(w, intr)) * 100 - 4 * FEE - close_cost
                r[f"fly{int(w)}_risk"] = (w - cr) * 100 + 4 * FEE + 2 * FEE + 2.0
        rows.append(r)
P = pd.DataFrame(rows)
g = pd.read_parquet(HERE / "gx" / "extra_2018_2023.parquet", columns=["night", "gx_net_open"]).drop_duplicates("night")
P = P.merge(g, on="night"); P = P[P.gx_net_open.notna()]; P["SHORT"] = P.gx_net_open < 0

out = [f"days with prices and gamma {len(P)} (short {int(P.SHORT.sum())}); days skipped for a missing ATM price {miss}",
       f"straddle cost at 10:00: median ${P.strad_cost.median():.0f} a contract (2023 median ${P.strad_cost[P.night >= '2023'].median():.0f})"]
okA, la = score(P[P.SHORT].rename(columns={"strad": "usd"}), "A  BUY straddle on short-gamma days", 2); out += la
F = P[~P.SHORT].dropna(subset=["fly3"])
okB, lb = score(F.rename(columns={"fly3": "usd"}), "B  SELL $3 iron fly on long-gamma days", 2); out += lb
out.append(f"   fly3 max risk median ${F.fly3_risk.median():.0f}")
out.append("--- beside, not second chances ---")
for lab, df, col in [("straddle, ALL days", P, "strad"), ("straddle, LONG-gamma days", P[~P.SHORT], "strad"),
                     ("$3 fly, ALL days", P.dropna(subset=["fly3"]), "fly3"), ("$3 fly, SHORT-gamma days", P[P.SHORT].dropna(subset=["fly3"]), "fly3"),
                     ("$5 fly, LONG-gamma days", P[~P.SHORT].dropna(subset=["fly5"]), "fly5")]:
    _, l = score(df.rename(columns={col: "usd"}), lab, 2); out += [l[0], l[1]]
print("\n".join(out)); (HERE / "gex_layer2.log").write_text("\n".join(out) + "\n")
P.to_parquet(HERE / "gex_layer2_trades.parquet", index=False)
