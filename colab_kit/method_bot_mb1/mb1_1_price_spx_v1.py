"""train2: price MB1.1's 2025-26 trades (the rule's own trades, market data only) with same-day SPXW options from ~/mm/gex/friend_spx.
ATM by put-call parity at entry minute t+1; buy at the ask in t+1, sell at the bid of the latest quote at or before the exit minute (NaN bid = 0)."""
import os
import numpy as np, pandas as pd
H = os.path.expanduser("~"); T = pd.read_csv("mb1_1_test_trades.csv"); out = []
for d, g in T.groupby("date"):
    f = f"{H}/mm/gex/friend_spx/{d}.cbbo.parquet"
    if not os.path.exists(f): continue
    q = pd.read_parquet(f, columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]); sy = q.symbol.astype(str); exp = d[2:4] + d[5:7] + d[8:10]
    q = q[(sy.str[:4] == "SPXW") & (sy.str[6:12] == exp)]; sy = q.symbol.astype(str)
    ny = pd.to_datetime(q.ts_recv).dt.tz_convert("America/New_York")
    q = pd.DataFrame(dict(minute=(ny.dt.hour * 60 + ny.dt.minute).values, right=sy.str[12].values, K=sy.str[13:].astype(int).values / 1000,
                          bid=q.bid_px_00.astype(float).values, ask=q.ask_px_00.astype(float).values)).groupby(["right", "K", "minute"]).last().reset_index()
    for r in g.itertuples():
        m0 = r.t + 1; q1 = q[q.minute == m0]; c = q1[q1.right == "C"].set_index("K"); p = q1[q1.right == "P"].set_index("K")
        j = pd.concat([((c.bid + c.ask) / 2).rename("C"), ((p.bid + p.ask) / 2).rename("P")], axis=1, join="inner").dropna()
        if not len(j): continue
        k0 = (j.C - j.P).abs().idxmin(); S0 = k0 + j.loc[k0, "C"] - j.loc[k0, "P"]; ks = np.array(sorted(set(c.index) & set(p.index))); K = ks[np.argmin(np.abs(ks - S0))]
        s = q[(q.right == ("C" if r.side > 0 else "P")) & (q.K == K)].set_index("minute").sort_index()
        if m0 not in s.index or not s.loc[m0, "ask"] > 0: continue
        x = s[s.index <= r.exit_minute]; bid = max(np.nan_to_num(float(x.bid.iloc[-1])), 0.0)
        out.append(dict(date=d, t=r.t, side=r.side, K=K, ask=float(s.loc[m0, "ask"]), bid_exit=bid, ret=(bid / float(s.loc[m0, "ask"]) - 1) * 100, spy_move=r.spy_move))
R = pd.DataFrame(out); R.to_csv("mb1_1_priced.csv", index=False)
print(f"priced {len(R)} of {len(T)} trades | mean option return {R.ret.mean():+.1f}% median {R.ret.median():+.1f}% winners {np.mean(R.ret > 0):.0%} | "
      f"$100 a trade: total ${R.ret.sum():+.0f} | calls {R[R.side > 0].ret.mean():+.1f}% puts {R[R.side < 0].ret.mean():+.1f}%")
