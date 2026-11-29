"""OPT-B Part AC: bond market (IEF) at the v1.1 dip, losers vs winners (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AC).
train2: ~/mm/venv/bin/python -I optB_partAC_bonds_v1.py <spy_ief_daily_adj.csv> <gemini_trades_v11_close_v1.csv> <out json>
"""
import json
import math
import sys

import numpy as np
import pandas as pd

F, TR, OUT = sys.argv[1:4]
P = lambda *a: print(*a, flush=True)  # noqa: E731
X = pd.read_csv(F); X["date"] = X.date.astype(str).str[:10]; X = X.set_index("date")
rs, ri = X.SPY.pct_change(), X.IEF.pct_change()
FE = pd.DataFrame({"ief_ret_1d": ri, "ief_ret_5d": X.IEF / X.IEF.shift(5) - 1, "corr20": rs.rolling(20).corr(ri),
                   "spy_minus_ief_5d": (X.SPY / X.SPY.shift(5) - 1) - (X.IEF / X.IEF.shift(5) - 1)})
T = pd.read_csv(TR); T = T[(T.signal >= "2002-09-01") & (T.signal <= "2023-12-29")].copy()
T = T.join(FE, on="signal"); T["loser"] = T.raw <= 0; T["half"] = np.where(T.signal <= "2012-12-31", "Discovery", "Validation")
P(f"trades: Discovery {int((T.half == 'Discovery').sum())} (losers {int(T[T.half == 'Discovery'].loser.sum())}), Validation {int((T.half == 'Validation').sum())} (losers {int(T[T.half == 'Validation'].loser.sum())}); missing features {int(T[list(FE)].isna().any(axis=1).sum())}")


def mwu(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); n1, n2 = len(x), len(y); allv = np.concatenate([x, y]); rk = pd.Series(allv).rank().values
    U1 = rk[:n1].sum() - n1 * (n1 + 1) / 2; r = 2 * U1 / (n1 * n2) - 1; _, cnt = np.unique(allv, return_counts=True); N = n1 + n2
    sig = math.sqrt(n1 * n2 / 12 * ((N + 1) - (cnt ** 3 - cnt).sum() / (N * (N - 1)))); z = (U1 - n1 * n2 / 2) / sig
    return r, math.erfc(abs(z) / math.sqrt(2))


RES = {}
for f in FE:
    Z = T.dropna(subset=[f]); out = {}
    for hf in ("Discovery", "Validation"):
        H = Z[Z.half == hf]; L, W = H[H.loser][f], H[~H.loser][f]; r, p = mwu(L, W)
        out[hf] = dict(n=len(H), los=len(L), los_med=float(L.median()), win_med=float(W.median()), r=round(r, 3), p=round(p, 3), sign=float(np.sign(L.median() - W.median())))
    D = Z[Z.half == "Discovery"]; sg = out["Discovery"]["sign"]
    cut = float(np.percentile(D[f], 75 if sg > 0 else 25))
    for hf in out:
        H = Z[Z.half == hf]; tl = H[H[f] >= cut] if sg > 0 else H[H[f] <= cut]
        out[hf].update(tail_n=len(tl), tail_los=int(tl.loser.sum()), tail_rate=round(float(tl.loser.mean()), 3) if len(tl) else None)
    cons = sg != 0 and out["Validation"]["sign"] == sg and all(out[h]["tail_rate"] is not None and out[h]["tail_rate"] >= 0.40 and out[h]["tail_los"] >= 5 for h in out)
    out.update(side=(">=" if sg > 0 else "<=") + f" {cut:.4f}", consistent=bool(cons)); RES[f] = out
    for hf in ("Discovery", "Validation"):
        q = out[hf]
        P(f"   {f:18s} {hf:10s} n {q['n']:3d} (losers {q['los']:2d}) | median L {q['los_med']:+.4f} W {q['win_med']:+.4f} | r {q['r']:+.2f} p {q['p']:.3f}"
          f" | tail {out['side']}: {q['tail_los']}/{q['tail_n']} losers ({(q['tail_rate'] or 0) * 100:.0f}%)")
    P(f"   {'':18s} -> CONSISTENT: {cons}")
json.dump(RES, open(OUT, "w"), indent=1)
P("done")
