"""Owner 7 Dec: "how failed in the backtest". How the 574 either-model trades lost: counts, runs, bad windows and days, and what the pilot's stops
($3 stake, $10 a day, $10 in total; a new order is blocked once loss + 3 would pass 10) would have done. Descriptive. train2 ~/mm/crypto1s."""
import json
import numpy as np
import pandas as pd

fee = lambda p: 0.07 * p * (1 - p)  # noqa: E731
T = pd.DataFrame(json.load(open("/home/replay/mm/crypto1s/exit_trades_v1.json"))).sort_values(["t0", "coin"]).reset_index(drop=True)
T["ret"] = T.win / (T.ask + fee(T.ask)) - 1; T["usd"] = 3 * T.ret; T["day"] = pd.to_datetime(T.t0 + 36000, unit="s").dt.strftime("%d %b")   # AEST day
print(f"trades {len(T)}: won {int(T.win.sum())}, lost {int((1 - T.win).sum())} ({1 - T.win.mean():.1%}); a win pays {T[T.win == 1].ret.mean():+.2f} a stake on average, a loss -1.00")
run = (T.win == 0).astype(int); g = run.groupby((run == 0).cumsum()).sum(); print("losing runs (trades in a row):", dict(g[g > 0].value_counts().sort_index()))
pw = T.groupby("t0").agg(n=("win", "size"), lost=("win", lambda x: int((1 - x).sum())), ret=("ret", "sum"))
print("windows with a trade:", len(pw), "| windows where 2 or more coins lost together:", int((pw.lost >= 2).sum()), "| 3 or more:", int((pw.lost >= 3).sum()), "| all 4:", int((pw.lost >= 4).sum()), "| worst window", round(float(pw.ret.min()), 2), "stakes")
d = T.groupby("day", sort=False).agg(n=("win", "size"), won=("win", "sum"), stakes=("ret", "sum")); d["usd"] = 3 * d.stakes
print("days (AEST):", len(d), "| down days:", int((d.stakes < 0).sum()), "|", "; ".join(f"{k} {int(r.n)} trades {int(r.won)} won {r.stakes:+.1f}" for k, r in d[d.stakes < 0].iterrows()))
print("by coin, share lost:", {k: f"{1 - v:.1%}" for k, v in T.groupby("coin").win.mean().items()}, "| by model that cleared:", {k: f"{1 - v:.1%} of {n}" for (k, v), n in zip(T.groupby("by").win.mean().items(), T.groupby("by").size())})
# the pilot's stops: a new order is blocked when (loss so far) + 3 > 10, i.e. once the running result is below -7
hit = []; kept = 0.0
for k, G in T.groupby("day", sort=False):
    cum = 0.0; stopped = None
    for i, r in enumerate(G.itertuples()):
        if cum < -7 + 1e-9: stopped = i; break
        cum += r.usd
    kept += cum; hit.append((k, stopped, len(G), round(cum, 2), round(float(G.usd.sum()), 2)))
h = [x for x in hit if x[1] is not None]
print(f"DAILY stop $10 at a $3 stake: hit on {len(h)} of {len(hit)} days:", "; ".join(f"{k} after {s} of {n} trades (day ended {c:+.2f}, unstopped {u:+.2f})" for k, s, n, c, u in h))
print(f"   total with the daily stop ${kept:+.2f} against ${T.usd.sum():+.2f} without")
res = []
for k in T.day.unique():
    G = T[T.index >= T.index[T.day == k][0]]; cum = np.cumsum(G.usd.values); j = np.where(cum < -7)[0]
    res.append((k, None if len(j) == 0 else int(j[0]) + 1, None if len(j) == 0 else round((G.t0.values[j[0]] - G.t0.values[0]) / 3600, 1)))
dead = [x for x in res if x[1] is not None]
print(f"TOTAL stop $10: starting on each of the {len(res)} days, the budget ran out from {len(dead)} of them:", "; ".join(f"{k}: after {n} trades ({hh} h)" for k, n, hh in dead))
cum = np.cumsum(T.usd.values); print(f"deepest fall from a peak at $3: ${float((np.maximum.accumulate(np.r_[0, cum]) - np.r_[0, cum]).max()):.2f}; lowest point below the starting balance: ${float(min(cum.min(), 0)):.2f}")
