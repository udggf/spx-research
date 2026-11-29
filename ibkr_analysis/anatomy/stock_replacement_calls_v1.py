"""Dip-buy stock-replacement calls (PREREG_2026-11-25_stock-replacement-calls_v1.md), SPY EOD option quotes. Laptop.
py -3.14 -I -X utf8 stock_replacement_calls_v1.py <anatomy dir> <spy option parquet>
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007; COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_gemini_dip_filter_v1.py"), encoding="utf-8").read().split("LINES = (")[0]
argv0 = sys.argv; sys.argv = ["x", A]; G = {}; exec(compile(src, "gemini_prep", "exec"), G); sys.argv = argv0
d, c, ac, book, two, skip12, ex5 = G["d"], G["c"], G["ac"], G["book"], G["two"], G["skip12"], G["ex5"]
VER = {"v1.1": book & ~two, "v1.2": book & ~two & ~skip12}


def trades(mask, lo="2014-01-02", hi="2025-12-23"):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); pos, T = None, []
    for t in range(t0, len(d)):
        done = False
        if pos is not None and t > pos and ex5[t]:
            T.append((pos, t)); pos = None; done = True
        if pos is None and not done and t <= t1 and mask[t]:
            pos = t
        if pos is None and t > t1:
            break
    return T


TT = {v: trades(m) for v, m in VER.items()}
need = sorted({d[i] for v in TT for i, _ in TT[v]} | {d[x] for v in TT for _, x in TT[v]})
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"],
                                               filter=(ds.field("right") == "call") & ds.field("date").isin(need)).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index()
qd = set(Q.index.get_level_values(0).unique())
P("trades: " + ", ".join(f"{v} {len(x)}" for v, x in TT.items()) + f" | call quotes {len(Q):,}")


def one(Qx, i, x, mult, mind):
    dt, spot = d[i], c[i]
    if dt not in qd:
        return None
    day = Qx.loc[dt]
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(dt)).days >= mind)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid) & (ch.bid >= 0)]
    if not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - mult * spot))])
    if abs(K - mult * spot) > max(2.0, 0.006 * spot):
        return None
    ea = ch.loc[K, "ask"]; ea = float(ea.iloc[0]) if isinstance(ea, pd.Series) else float(ea)
    try:
        xb = Qx.loc[(d[x], ex, K), "bid"]; xb = float(xb.iloc[0]) if isinstance(xb, pd.Series) else float(xb)
    except KeyError:
        return None
    if not np.isfinite(xb):
        return None
    pnl = xb - ea - 2 * CO; move = c[x] - c[i]
    return dict(signal=dt, exit=d[x], K=K, expiry=ex, ask=ea, bid=xb, r=pnl / ea, pnl=pnl, move=move,
                tv=(ea - max(spot - K, 0.0)) / spot * 100, share=ac[x] / ac[i] - 1 - COMM / c[i])


def path(r, f):
    eq, pk, dd_ = 1.0, 1.0, 0.0
    for v in r:
        eq *= max(1 + f * v, 0.0); pk = max(pk, eq); dd_ = max(dd_, 1 - eq / pk) if pk > 0 else 1.0
    return round(10000 * eq), round(dd_ * 100, 1)


def kelly(r):
    fs = np.arange(0.0, 1.0, 0.01); return round(float(fs[int(np.argmax([np.log(np.maximum(1 + f * r, 1e-9)).mean() for f in fs]))]), 2) if len(r) else None


HALF = (("2014-19", "2014-01-01", "2019-12-31"), ("2020-25", "2020-01-01", "2025-12-31"), ("all", "2014-01-01", "2025-12-31"))
RES = {}; ALLT = []
P("\ncell: per half n | mean net on premium | winners | time value at entry (% spot) | capture of the share move | account $10k at 10/25/50% (drop) | growth-max share")
for v in VER:
    for m in (0.93, 0.95, 0.97):
        for md in (21, 45, 90):
            key = f"{v} | {m:.2f} x | >={md}d"
            T = pd.DataFrame([p for p in (one(Q, i, x, m, md) for i, x in TT[v]) if p]); RES[key] = {}
            if not len(T):
                P(f"   {key}: no trades"); continue
            ALLT.append(T.assign(cell=key))
            for nm, a, b in HALF:
                g = T[(T.signal >= a) & (T.signal <= b)]; rr = g.r.values
                s = dict(n=int(len(g)), mean=round(float(rr.mean() * 100), 2), win=round(float((rr > 0).mean() * 100), 1), tv=round(float(g.tv.mean()), 2),
                         capture=round(float(g.pnl.mean() / g.move.mean()), 2) if g.move.mean() != 0 else None, kelly=kelly(rr),
                         shares_mean=round(float(g.share.mean() * 100), 2))
                for f in (0.10, 0.25, 0.50):
                    s[f"end_{int(f * 100)}"], s[f"drop_{int(f * 100)}"] = path(rr, f)
                RES[key][nm] = s
            wo = T.assign(y=T.signal.str[:4]).groupby("y", group_keys=False).apply(lambda g: g.sort_values("r").iloc[:-2] if len(g) > 2 else g.iloc[:0], include_groups=False)
            RES[key]["mean_wo2best"] = round(float(wo.r.mean() * 100), 2)
            a, b = RES[key]["2014-19"], RES[key]["2020-25"]
            RES[key]["pass"] = bool(a["n"] >= 30 and b["n"] >= 30 and a["mean"] > 0 and b["mean"] > 0 and RES[key]["mean_wo2best"] > 0)
            P(f"   {key:22s} " + " | ".join(f"{nm}: n {s['n']:3d} {s['mean']:+6.2f}% w {s['win']:4.1f}% tv {s['tv']:.2f}% cap {s['capture']} "
                                            f"${s['end_10']:,}/{s['end_25']:,}/{s['end_50']:,} ({s['drop_10']}/{s['drop_25']}/{s['drop_50']}%) k {s['kelly']}"
                                            for nm, s in ((n_, RES[key][n_]) for n_ in ("2014-19", "2020-25")))
              + f" | wo2best {RES[key]['mean_wo2best']:+.2f}% | shares {a['shares_mean']:+.2f}/{b['shares_mean']:+.2f}% | PASS {RES[key]['pass']}")
P(f"\nPRIMARY v1.2 | 0.95 x | >=45d on SPY: PASS = {RES['v1.2 | 0.95 x | >=45d'].get('pass')}")
P("other cells passing on SPY: " + (", ".join(k for k, r in RES.items() if r.get("pass") and k != "v1.2 | 0.95 x | >=45d") or "none"))
pd.concat(ALLT).to_csv(os.path.join(OUTD, "stock_replacement_spy_trades_v1.csv"), index=False)
json.dump(RES, open(os.path.join(OUTD, "stock_replacement_spy_result_v1.json"), "w"), indent=1)
P("done")
