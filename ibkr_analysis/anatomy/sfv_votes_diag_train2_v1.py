#!/usr/bin/env python3
"""Description only, seen days (SPX May 2022 - Nov 2025, SPY 2019-2020): the filed in-the-money call result of each frozen UP trade
(sfi_trades_v1.csv), split by which votes fired at the signal, by the net count, and by the three votes that were dropped at the build.
Nothing is fitted. train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfv_votes_diag_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sft_train2_v1 as S
G = S.G; NAMES = G["NAMES"]; KEPT = S.kept_votes; DROPPED = [n for n in NAMES if n not in KEPT]


def votes(lo, hi, m0, m1, blo):
    dt, tm, X, X1 = G["rows_of"](G["OLD"], lo, hi, True); bars = G["load_bars"](m0, m1, blo, hi); V, F = G["compute"](dt, tm, X, X1, bars)
    D = pd.DataFrame({k: np.asarray(V[k], int) for k in NAMES}); D["d"] = dt; D["t0"] = tm; return D


V = pd.concat([votes(20220110, 20251119, "2022-01", "2025-11", 20220103), votes(20190102, 20201222, "2018-11", "2020-12", 20181101)], ignore_index=True)
T = pd.read_csv(os.path.join(HERE, "sfi_trades_v1.csv")); T["d"] = T.date.str.replace("-", "").astype(int); T = T.merge(V, on=["d", "t0"], how="left"); assert T[KEPT[0]].notna().all()
T["net"] = T[KEPT].sum(axis=1).astype(int); assert (T.net >= 2).all()
def st(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return dict(n=int(len(x)), mean=round(float(x.mean()), 1) if len(x) else None, t=round(float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))), 2) if len(x) > 4 else None)
out = {}
for per, g in T.groupby("period"):
    o = dict(all=dict(call=st(g.ITM), shares_c=st(g.spy_c)))
    o["by_net_count"] = {("2" if k == 2 else "3 or more"): dict(call=st(x.ITM), shares_c=st(x.spy_c)) for k, x in g.groupby(np.minimum(g.net, 3))}
    o["kept_vote_fired_up"] = {k: dict(yes=dict(call=st(g.ITM[g[k] > 0]), shares_c=st(g.spy_c[g[k] > 0])), no=dict(call=st(g.ITM[g[k] <= 0]), shares_c=st(g.spy_c[g[k] <= 0]))) for k in KEPT}
    o["dropped_vote"] = {k: {lab: dict(call=st(g.ITM[m]), shares_c=st(g.spy_c[m])) for lab, m in (("agrees_up", g[k] > 0), ("silent", g[k] == 0), ("says_down", g[k] < 0))} for k in DROPPED}
    combo = g[KEPT].apply(lambda r: " + ".join(k.split(" ")[0] for k in KEPT if r[k] > 0) + ("" if (r[KEPT] >= 0).all() else " (one against)"), axis=1)
    o["by_votes_that_fired"] = {k: dict(call=st(x.ITM), shares_c=st(x.spy_c)) for k, x in g.groupby(combo)}
    out[per] = o
json.dump(out, open(os.path.join(HERE, "sfv_votes_diag_result_v1.json"), "w"), indent=1); print(json.dumps(out))
