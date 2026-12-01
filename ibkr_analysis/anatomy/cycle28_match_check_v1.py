"""Cycle 28 matching check (LOCAL ONLY, aggregates only): does the owner's fill line up with the quote of the contract at his entry minute?
For clock offsets of -120..+120 minutes, the median |fill - mid| / fill and the share of fills inside [bid, ask] widened by 10% of the fill,
per source. If timestamps are right, the error is smallest at offset 0 (or +-1 for the quote-stamp convention)."""
import sys, os, numpy as np, pandas as pd
sys.argv = [sys.argv[0], "--coverage"]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cycle28_owner_entries_exit_v1.py")).read().split("# ---- SPY 1-minute closes")[0]
exec(src)
OFF = [-120, -60, -30, -10, -5, -2, -1, 0, 1, 2, 5, 10, 30, 60, 120]; acc = {(s, o): [] for s in ("IBKR", "moomoo") for o in OFF}
for d, g in P[P.root0 != "SPY"].groupby("date"):
    f = next((os.path.join(QD, s, f"{d}.cbbo.parquet") for s in ("friend_spx", "friend2_spx") if os.path.exists(os.path.join(QD, s, f"{d}.cbbo.parquet"))), None)
    if f is None: continue
    Q = pd.read_parquet(f, columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]); Q["symbol"] = Q.symbol.astype(str)
    Q["qm"] = (Q.ts_recv.dt.tz_convert(NY).dt.hour * 60 + Q.ts_recv.dt.tz_convert(NY).dt.minute).astype(int)
    G = {s: x.set_index("qm") for s, x in Q.groupby("symbol")}
    for _, r in g.iterrows():
        q = next((G[k] for k in (f"{root:<6}{r.exp}{r.cp}{int(round(r.strike * 1000)):08d}" for root in r.roots) if k in G), None)
        if q is None: continue
        for o in OFF:
            mm = int(np.floor(r.m)) + o
            if mm not in q.index: acc[(r.src, o)].append((np.nan, np.nan)); continue
            b, a = float(np.nan_to_num(q.bid_px_00[mm], nan=0.0)), float(q.ask_px_00[mm])
            mid = (b + a) / 2; tol = 0.10 * r.p_in
            acc[(r.src, o)].append((abs(r.p_in - mid) / r.p_in, float(b - tol <= r.p_in <= a + tol)))
for s in ("IBKR", "moomoo"):
    print(s)
    for o in OFF:
        x = np.array(acc[(s, o)], float)
        if len(x): print(f"  offset {o:+4d} min: n {np.isfinite(x[:, 0]).sum():4d}  median |fill-mid|/fill {np.nanmedian(x[:, 0]):.1%}  inside(+-10%) {np.nanmean(x[:, 1]):.0%}")
