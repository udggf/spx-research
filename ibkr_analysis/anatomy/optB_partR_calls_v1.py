"""OPT-B Part R: the 65-day candle support (Part O "SMA65 bull") as a 5-day SPY call trade, priced on end-of-day option quotes
(PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part R). Laptop.
python -I optB_partR_calls_v1.py <anatomy dir> <option parquet>
"""
import contextlib
import io
import json
import os
import runpy
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); COMM = 0.007   # $0.70 a contract a side, per share
P = lambda *a: print(*a, flush=True)  # noqa: E731
argv0 = sys.argv; sys.argv = ["x", A]
with contextlib.redirect_stdout(io.StringIO()):
    G = runpy.run_path(os.path.join(A, "optB_partOPQ_books_v1.py"))
sys.argv = argv0
d, c, ac, lv = G["d"], G["c"], G["ac"], G["LINES"]["SMA65"]
sig = G["o_events"](lv, "bull"); plain = G["o_events"](lv, "bull", False) & ~sig
side = np.nan_to_num(ac > lv, nan=0).astype(bool)
ix = {x: i for i, x in enumerate(d)}
lo_i, hi_i = int(np.argmax(d >= "2016-01-04")), int(np.where(d <= "2025-12-23")[0][-1])


def pick(mask, every=1):
    out, last = [], -10
    for t in np.flatnonzero(mask):
        if lo_i <= t <= hi_i and t >= last + 5:
            out.append(t); last = t
    return out[::every]


EV = pick(sig); PL = pick(plain); BS = pick(side, 5)
need = sorted(set(d[t] for t in EV + PL + BS) | set(d[t + 5] for t in EV + PL + BS))
P(f"signal trades {len(EV)} | plain-touch trades {len(PL)} | same-side baseline trades {len(BS)} | dates to load {len(need)}")
dset = ds.dataset(OPT, format="parquet")
Q = dset.to_table(columns=["date", "expiry", "strike", "right", "bid", "ask", "delta"], filter=(ds.field("right") == "call") & ds.field("date").isin(need)).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]
P(f"call quotes loaded: {len(Q):,} rows on {Q.date.nunique()} dates")
Q = Q.set_index(["date", "expiry", "strike"]).sort_index()


def trade(t, mult):
    dt, dx = d[t], d[t + 5]; spot = c[t]
    try:
        day = Q.loc[dt]
    except KeyError:
        return None
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(dt)).days >= 21)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]
    ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid) & (ch.bid >= 0)]
    if not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - mult * spot))])
    if abs(K - mult * spot) > 2.0:
        return None
    ea = float(ch.loc[K, "ask"])
    try:
        xb = float(Q.loc[(dx, ex, K), "bid"])
    except KeyError:
        return None
    if not np.isfinite(xb) or xb < 0:
        return None
    r = (xb - ea - 2 * COMM) / ea
    return dict(date=dt, exit=dx, expiry=ex, K=K, ask=ea, bid_exit=xb, r=r, usd=100 * (xb - ea) - 1.40, share=ac[t + 5] / ac[t] - 1 - 0.009 / c[t], delta=float(ch.loc[K, "delta"]))


RES = {}
for arm, mult in (("ITM1 (0.99 x close)", 0.99), ("ATM", 1.0)):
    RES[arm] = {}
    P(f"\n=== {arm}")
    for grp, lst in (("SIGNAL candle at SMA65", EV), ("plain touch", PL), ("same-side baseline", BS)):
        T = pd.DataFrame([x for x in (trade(t, mult) for t in lst) if x])
        if grp.startswith("SIGNAL"):
            T.to_csv(os.path.join(OUTD, f"optB_partR_trades_{'itm1' if mult < 1 else 'atm'}_v1.csv"), index=False)
        RES[arm][grp] = {}
        for nm, a, b in (("2016-2019", "2016-01-01", "2019-12-31"), ("2020-2025", "2020-01-01", "2025-12-31"), ("all", "2016-01-01", "2025-12-31")):
            g = T[(T.date >= a) & (T.date <= b)] if len(T) else T
            if not len(g):
                RES[arm][grp][nm] = dict(n=0); continue
            s = dict(n=int(len(g)), win=round(float((g.r > 0).mean() * 100), 1), mean=round(float(g.r.mean() * 100), 2), median=round(float(g.r.median() * 100), 2),
                     worst=round(float(g.r.min() * 100), 1), usd=round(float(g.usd.mean()), 1), shares=round(float(g.share.mean() * 100), 3), skipped=int(len([1 for t in lst if a <= d[t] <= b]) - len(g)))
            RES[arm][grp][nm] = s
            P(f"   {grp:24s} {nm}: n {s['n']:3d} (skipped {s['skipped']}) | winners {s['win']:5.1f}% | mean {s['mean']:+7.2f}% of premium | median {s['median']:+7.2f}% | worst {s['worst']:+6.1f}% | ${s['usd']:+7.1f} a contract | shares same days {s['shares']:+.2f}%")
    sg, pl_, bs_ = RES[arm]["SIGNAL candle at SMA65"], RES[arm]["plain touch"], RES[arm]["same-side baseline"]
    ok = all(sg[p].get("n", 0) >= 10 and sg[p]["mean"] > 0 and sg[p]["mean"] > pl_[p].get("mean", -1e9) and sg[p]["mean"] > bs_[p].get("mean", -1e9) for p in ("2016-2019", "2020-2025"))
    RES[arm]["passes"] = bool(ok); P(f"   READING (fixed): passes = {ok}")
    T = pd.read_csv(os.path.join(OUTD, f"optB_partR_trades_{'itm1' if mult < 1 else 'atm'}_v1.csv"))
    for f in (0.10, 0.25):
        eq, pk, dd = 1.0, 1.0, 0.0
        for r in T.r.values:
            eq *= 1 + f * r; pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
        P(f"   $10,000 with {int(f * 100)}% of the account in premium a trade, 2016-2025: ends ${10000 * eq:,.0f}, largest drop (trade ends) {dd * 100:.0f}%")
        RES[arm][f"path_{int(f * 100)}"] = dict(end=round(10000 * eq), drop=round(dd * 100, 1))

# data check: end-of-day quotes vs our OPRA 15:59 quotes on the dip-buy call trades
EXP = dict(x.split("=") for x in open(os.path.join(os.environ.get("SPX", ""), "expiry_map.txt")).read().strip().split(";")) if os.environ.get("SPX") else {}
B = pd.read_csv(os.path.join(A, "B_calls_out_v1", "B_calls_trades_v1.csv")); B = B[(B.arm == "ITM1") & (B.usable == 1) & (B.entry_date <= "2023-12-31")]
rows = []
for x in B.itertuples():
    ex = EXP.get(x.entry_date)
    if not ex:
        continue
    try:
        q = dset.to_table(columns=["bid", "ask"], filter=(ds.field("right") == "call") & (ds.field("date") == x.entry_date) & (ds.field("expiry") == ex) & (ds.field("strike") == float(x.K))).to_pandas()
    except Exception:
        continue
    if len(q):
        rows.append((x.entry_date, x.entry_ask, float(q.ask.iloc[0]), float(q.bid.iloc[0])))
if rows:
    R = pd.DataFrame(rows, columns=["date", "opra_ask_1559", "eod_ask", "eod_bid"]); R["diff"] = R.eod_ask - R.opra_ask_1559
    P(f"\nDATA CHECK ({len(R)} dip-buy call entries 2016-2023): end-of-day ask minus OPRA 15:59 ask: median {R['diff'].median():+.3f}, mean {R['diff'].mean():+.3f}, "
      f"middle 80% {R['diff'].quantile(0.1):+.3f} .. {R['diff'].quantile(0.9):+.3f} dollars; end-of-day spread median {(R.eod_ask - R.eod_bid).median():.3f}")
    RES["data_check"] = dict(n=int(len(R)), median_diff=round(float(R["diff"].median()), 3), p10=round(float(R["diff"].quantile(0.1)), 3), p90=round(float(R["diff"].quantile(0.9)), 3))
json.dump(RES, open(os.path.join(OUTD, "optB_partR_result_v1.json"), "w"), indent=1)
P("\ndone")
