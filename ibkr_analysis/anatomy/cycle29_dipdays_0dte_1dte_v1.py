"""Cycle 29 = direction B (design: CYCLE_LOG_0dte_v1.md, "Cycle 29 design"; committed BEFORE the first run). Pure market data, train2.
The dip-buy v2.0 signal days on SPY (triggers A / B / C, known at the close of day D; taken from ~/dipq/plan.json, unchanged) priced as
same-day and next-day SPX calls around the session after (X = the session after D), on real SPXW cbbo-1m quotes (May 2022 - Nov 2026).
Forms (at-the-money = the strike where call mid and put mid are closest, at the entry minute; buy at the ask, sell at the 15:55 bid;
missing / NaN / <= 0 bid = $0; $2.60 a contract round trip; no trade if there is no valid ask):
  F1 overnight next-day call: bought on D at 15:55, expiry X, sold on X at 15:55.
  F2 same-day call: bought on X at 09:36, expiry X, sold at 15:55.
  F3 next-day call, day session only: bought on X at 09:36, expiry = the session after X, sold on X at 15:55.
Control: the same form on every other session. Reading rule (a measurement): a form earns forward paper only if its signal-day mean is
> 0 with t >= 2 AND signal minus control has Welch t >= 2. Otherwise that form is closed.
Usage (train2): nice -n 10 ~/mm/venv/bin/python cycle29_dipdays_0dte_1dte_v1.py"""
import glob, json, os
from multiprocessing import Pool
import numpy as np, pandas as pd

H = os.path.expanduser("~"); NY = "America/New_York"; COMM = 0.026
FILES = {}
for sub in ("friend2_spx", "friend_spx"):                                       # friend_spx wins where both exist
    for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet")): FILES[os.path.basename(f)[:10]] = f
DAYS = sorted(FILES); NEXT = {d: DAYS[i + 1] for i, d in enumerate(DAYS[:-1])}
osi = lambda d: d[2:4] + d[5:7] + d[8:10]


def atm(Q, exp, minute):
    """(strike, call ask) of the at-the-money call for expiry `exp` at `minute`, by put-call parity, or None."""
    q = Q[(Q.exp == osi(exp)) & (Q.qm == minute)]
    if not len(q): return None
    c = q[q.cp == "C"].set_index("K"); p = q[q.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
    if not len(ks): return None
    cm = (c.bid.reindex(ks) + c.ask.reindex(ks)) / 2; pm = (p.bid.reindex(ks) + p.ask.reindex(ks)) / 2; d = (cm - pm).abs().dropna()
    if not len(d): return None
    K = d.idxmin(); a = float(c.ask[K])
    return (K, a) if np.isfinite(a) and a > 0 else None


def bid_at(Q, exp, K, minute):
    q = Q[(Q.exp == osi(exp)) & (Q.cp == "C") & (Q.K == K) & (Q.qm >= minute) & (Q.qm <= minute + 3)]
    if not len(q): return None                                                  # no quote row at all
    b = float(q.sort_values("qm").bid.iloc[0]); return b if np.isfinite(b) and b > 0 else 0.0


def one(d):
    Q = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000
    t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    # fix before any result (2 Dec 2026): some days hold SPX (AM-settled monthly) and SPXW at the same strike; keep SPXW only
    Q = Q[Q.qm.isin([576, 577, 578, 579, 955, 956, 957, 958]) & (s.str[:6].str.strip() == "SPXW")].drop_duplicates(["exp", "cp", "K", "qm"])
    out = dict(date=d); n1 = NEXT.get(d)
    for nm, exp in (("f2", d), ("f3", n1)):
        a = atm(Q, exp, 576) if exp else None
        if a:
            b = bid_at(Q, exp, a[0], 955); out[nm] = None if b is None else (b - a[1] - COMM) / a[1] * 100; out[nm + "_prem"] = a[1]
    a = atm(Q, n1, 955) if n1 else None                                         # F1 entry for tomorrow
    if a: out["f1_K"], out["f1_ask"] = a
    q = Q[(Q.exp == osi(d)) & (Q.cp == "C") & (Q.qm == 955)]                     # 15:55 bids of calls expiring today (F1 exits)
    out["exp_bids"] = {float(K): (float(b) if np.isfinite(b) and b > 0 else 0.0) for K, b in zip(q.K, q.bid)}
    return out


if __name__ == "__main__":
    with Pool(4) as p: R = p.map(one, DAYS, chunksize=8)
    R = pd.DataFrame(R).set_index("date"); prev = {v: k for k, v in NEXT.items()}
    f1 = {}
    for x in R.index:                                                           # stitch F1: bought on prev(x), sold on x
        d = prev.get(x)
        if d is None or d not in R.index or not np.isfinite(R.loc[d].get("f1_ask", np.nan)): continue
        b = R.loc[x, "exp_bids"].get(float(R.loc[d, "f1_K"]))
        if b is not None: f1[x] = (b - R.loc[d, "f1_ask"] - COMM) / R.loc[d, "f1_ask"] * 100
    R["f1"] = pd.Series(f1); R["f1_prem"] = pd.Series({x: R.loc[prev[x], "f1_ask"] for x in f1})
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); S = {v["date"]: v["tg"] for v in P.values() if v["fund"] == "SPY"}
    R["tg"] = [S.get(prev.get(x)) for x in R.index]                              # x = the session after a signal day
    sig = R[R.tg.notna()]; ctl = R[R.tg.isna()]
    print(f"sessions {len(R)} ({R.index.min()} .. {R.index.max()}); signal sessions {len(sig)} {sig.tg.value_counts().to_dict()}; by year {sig.groupby(sig.index.str[:4]).size().to_dict()}")
    res = {}
    for f, lab in (("f1", "F1 overnight next-day call (D 15:55 -> X 15:55)"), ("f2", "F2 same-day call (X 09:36 -> 15:55)"), ("f3", "F3 next-day call, day session (X 09:36 -> 15:55)")):
        a = pd.to_numeric(sig[f], errors="coerce").dropna(); b = pd.to_numeric(ctl[f], errors="coerce").dropna()
        ta = a.mean() / (a.std(ddof=1) / np.sqrt(len(a))); w = (a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
        by = {k: [int(len(v)), round(float(v.mean()), 1)] for k, v in a.groupby(sig.tg.reindex(a.index))}
        yr = {k: [int(len(v)), round(float(v.mean()), 1)] for k, v in a.groupby(a.index.str[:4])}
        res[f] = dict(signal_n=int(len(a)), signal_mean_pct=round(float(a.mean()), 1), signal_t=round(float(ta), 2), signal_win=round(float((a > 0).mean()), 2),
                      signal_median_pct=round(float(a.median()), 1), without_best_3=round(float(a.sort_values().iloc[:-3].mean()), 1), median_premium=round(float(sig[f + "_prem"].median()), 2),
                      control_n=int(len(b)), control_mean_pct=round(float(b.mean()), 1), diff_welch_t=round(float(w), 2), by_trigger=by, by_year=yr,
                      verdict="FORWARD PAPER" if a.mean() > 0 and ta >= 2 and w >= 2 else "closed in this form")
        print(lab); [print("   ", k, v) for k, v in res[f].items()]
    json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cycle29_results_v1.json"), "w"), indent=1)
