#!/usr/bin/env python3
"""PREREG_2026-12-08_big-tech-vote-on-priced-options_v1.md: filed busy-hour calls / RSI-down puts split by the pool-8 small vote. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hov_train2_v1 as O
RES = os.path.join(HERE, "btp_result_v1.json")


def cell(X, col):
    x = X[np.isfinite(X[col])]
    if not len(x): return dict(n=0)
    return dict(n=int(len(x)), ret=round(float(x[col].mean()), 2), win=round(float((x[col] > 0).mean() * 100)), score=round(H.score(x[col].to_numpy(), x.d.to_numpy()), 2) if len(x) >= 20 else None, per={p: (int((x.per == p).sum()), round(float(x[col][x.per == p].mean()), 1)) for p in sorted(x.per.unique())})


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T = pd.read_csv(os.path.join(HERE, "bho_trades_v1.csv")); HO.refuse(T.d.to_numpy(), "big tech on options"); CUTS = json.load(open(os.path.join(HERE, "hov_result_v1.json")))["cuts_build"]; T["small"] = 0.0; T["have"] = False
    cb, cq = CUTS["biggest 7 stocks minus SPY, last hour"], CUTS["QQQ minus SPY, last hour"]
    for p in ("check", "build"):
        lo, hi = (20190102, 20201222) if p == "check" else (20220110, 20251119); m = ((T.d >= lo) & (T.d <= hi)).to_numpy(); D = T.loc[m, ["d", "t"]].drop_duplicates().sort_values(["d", "t"]).reset_index(drop=True)
        h1, op = O.measures(D, V.PERIODS[p]); D["big7"] = np.mean([h1[s] for s in O.BIG], axis=0) - h1["SPY"]; D["qqq"] = h1["QQQ"] - h1["SPY"]
        D["s"] = 0.5 * (D.big7 > cb[1]) - 0.25 * (D.big7 < cb[0]) - 0.25 * (D.qqq < cq[0]); D["ok"] = np.isfinite(D.big7) & np.isfinite(D.qqq); J = T.loc[m, ["d", "t"]].merge(D, on=["d", "t"], how="left"); T.loc[m, "small"] = J.s.to_numpy(); T.loc[m, "have"] = J.ok.to_numpy()
    out = dict(rows=int(len(T)), with_stock_bars=int(T.have.sum())); E_ = 1e-9
    for cp, nm, good in (("C", "calls", 1), ("P", "puts", -1)):
        X = T[T.cp == cp]; s = X.small.to_numpy(); G = {"all": X, "small > 0": X[s > E_], "small = 0": X[abs(s) <= E_], "small < 0": X[s < -E_], "small >= 0": X[s >= -E_], "small <= 0": X[s <= E_], "2019 on, all": X[X.d >= 20190101]}
        out[nm] = {k: dict(ITM=cell(g, "ITM"), ATM=cell(g, "ATM")) for k, g in G.items()}
        for k in G: print("%-5s %-12s ITM %s | ATM %s" % (nm, k, out[nm][k]["ITM"], {a: out[nm][k]["ATM"].get(a) for a in ("n", "ret", "score")}))
    c, pu = out["calls"], out["puts"]; dc = c["small >= 0"]["ITM"]["ret"] - c["small < 0"]["ITM"]["ret"]; dp = pu["small <= 0"]["ITM"]["ret"] - pu["small > 0"]["ITM"]["ret"]
    out["reading"] = dict(calls_gap=round(dc, 2), puts_gap=round(dp, 2), word="CARRIES INTO OPTIONS" if dc >= 3 and dp >= 3 else "ONE SIDE" if dc >= 3 or dp >= 3 else "SHARES ONLY"); print("READING", out["reading"])
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
