"""Cycle 29 addendum (descriptive, written AFTER the result; 2 Dec 2026): the same computation saved per session, plus
(1) a t that treats signal days within 5 sessions of each other as ONE episode, (2) F1 without each year, (3) the F1 dollars per signal.
No rule is changed. train2: nice -n 10 ~/mm/venv/bin/python cycle29_addendum_v1.py"""
import json, os
from multiprocessing import Pool
import numpy as np, pandas as pd
import cycle29_dipdays_0dte_1dte_v1 as C

if __name__ == "__main__":
    with Pool(4) as p: R = p.map(C.one, C.DAYS, chunksize=8)
    R = pd.DataFrame(R).set_index("date"); prev = {v: k for k, v in C.NEXT.items()}; f1 = {}
    for x in R.index:
        d = prev.get(x)
        if d is None or d not in R.index or not np.isfinite(R.loc[d].get("f1_ask", np.nan)): continue
        b = R.loc[x, "exp_bids"].get(float(R.loc[d, "f1_K"]))
        if b is not None: f1[x] = (b - R.loc[d, "f1_ask"] - C.COMM) / R.loc[d, "f1_ask"] * 100
    R["f1"] = pd.Series(f1); R["f1_prem"] = pd.Series({x: R.loc[prev[x], "f1_ask"] for x in f1})
    P = json.load(open(os.path.join(C.H, "dipq", "plan.json"))); S = {v["date"]: v["tg"] for v in P.values() if v["fund"] == "SPY"}
    R["tg"] = [S.get(prev.get(x)) for x in R.index]; R["i"] = range(len(R))
    R.drop(columns=["exp_bids"]).to_csv("cycle29_sessions_v1.csv")
    g = R[R.tg.notna()].copy(); g["ep"] = (g.i.diff().fillna(99) > 5).cumsum()
    for f in ("f1", "f2", "f3"):
        a = pd.to_numeric(g[f], errors="coerce").dropna(); ep = g.ep.reindex(a.index)
        dv = (a - a.mean()).groupby(ep).sum(); se = np.sqrt((dv ** 2).sum()) / len(a)
        print(f"{f}: n {len(a)}, episodes {ep.nunique()}, mean {a.mean():+.1f}%, plain t {a.mean() / (a.std(ddof=1) / np.sqrt(len(a))):+.2f}, episode-clustered t {a.mean() / se:+.2f}, "
              f"episode means > 0: {(a.groupby(ep).mean() > 0).mean():.0%}, first-of-episode only: n {int((~ep.duplicated()).sum())} mean {a[~ep.duplicated()].mean():+.1f}%")
    a = pd.to_numeric(g.f1, errors="coerce").dropna()
    print("F1 leaving one year out:", {y: round(float(a[a.index.str[:4] != y].mean()), 1) for y in sorted(set(a.index.str[:4]))})
    print(f"F1 quartiles of return: {np.percentile(a, [10, 25, 50, 75, 90]).round(0).tolist()}; worst run of losses in a row: "
          f"{max(len(list(v)) for k, v in __import__('itertools').groupby(a < 0) if k)}; share of total gain from the best 5 trades: {a.nlargest(5).sum() / a.sum():.0%}")
    usd = a / 100 * g.f1_prem.reindex(a.index) * 100
    print(f"F1 per SPX contract: median premium ${g.f1_prem.median() * 100:,.0f}, mean P&L ${usd.mean():+,.0f} a signal, total ${usd.sum():+,.0f} over {len(a)} signals ({len(a) / 4.57:.1f} a year)")
