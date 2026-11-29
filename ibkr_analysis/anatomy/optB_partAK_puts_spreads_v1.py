"""OPT-B Part AK: short puts and call debit spreads on the dip (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AK). Laptop.
python -I -X utf8 optB_partAK_puts_spreads_v1.py <anatomy dir> <option parquet>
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
need = set()
for v in TT:
    for i, x in TT[v]:
        need |= set(d[i:min(x + 1, i + 40)]) | {d[x]}
cols = ["date", "expiry", "strike", "right", "bid", "ask"]
Q = ds.dataset(OPT, format="parquet").to_table(columns=cols, filter=ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]
QP = Q[Q.right == "put"].set_index(["date", "expiry", "strike"]).sort_index(); QC = Q[Q.right == "call"].set_index(["date", "expiry", "strike"]).sort_index(); del Q
qd = set(QP.index.get_level_values(0).unique())
P("trades: " + ", ".join(f"{v} {len(x)}" for v, x in TT.items()) + f" | put quotes {len(QP):,}, call quotes {len(QC):,}")
ix = {x: k for k, x in enumerate(d)}


def q1(Qx, z, ex, K, col):
    try:
        v = Qx.loc[(z, ex, K), col]
    except KeyError:
        return None
    v = float(v.iloc[0]) if isinstance(v, pd.Series) else float(v)
    return v if np.isfinite(v) else None


def chain(Qx, dt, mind):
    if dt not in qd:
        return None, None
    day = Qx.loc[dt]
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(dt)).days >= mind)
    if not exps:
        return None, None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid) & (ch.bid >= 0)]
    return ex, ch


def exit_day(i, x, ex):
    if d[x] <= ex:
        return x
    cand = [k for k in range(i + 1, x + 1) if d[k] <= ex]
    return cand[-1] if cand else None


def short_put(i, x, mult, mind):
    ex, ch = chain(QP, d[i], mind)
    if ch is None or not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - mult * c[i]))])
    if abs(K - mult * c[i]) > 2.0:
        return None
    cr = float(ch.loc[K, "bid"]); k = exit_day(i, x, ex)
    if k is None or cr <= 0:
        return None
    db = q1(QP, d[k], ex, K, "ask")
    if db is None:
        db = max(K - c[k], 0.0)
    pnl = cr - db - 2 * CO
    return dict(signal=d[i], exit=d[k], K=K, credit=cr, debit=db, pnl=pnl, r_notional=pnl / K, share=ac[x] / ac[i] - 1 - COMM / c[i])


def call_spread(i, x, mind):
    ex, ch = chain(QC, d[i], mind)
    if ch is None or not len(ch):
        return None
    ks = ch.index.values
    K1 = float(ks[np.argmin(np.abs(ks - 0.99 * c[i]))]); K2 = float(ks[np.argmin(np.abs(ks - 1.02 * c[i]))])
    if abs(K1 - 0.99 * c[i]) > 2 or abs(K2 - 1.02 * c[i]) > 2 or K2 <= K1:
        return None
    deb = float(ch.loc[K1, "ask"]) - float(ch.loc[K2, "bid"]); k = exit_day(i, x, ex)
    if k is None or deb <= 0.05:
        return None
    b1, a2 = q1(QC, d[k], ex, K1, "bid"), q1(QC, d[k], ex, K2, "ask")
    if b1 is None or a2 is None:
        return None
    return dict(signal=d[i], exit=d[k], K1=K1, K2=K2, debit=deb, r=(b1 - a2 - deb - 4 * CO) / deb)       # fixed: the first run left out "- deb"


def acc(rets, f):
    eq, pk, dd = 1.0, 1.0, 0.0
    for r in rets:
        eq *= max(1 + f * r, 0.0); pk = max(pk, eq); dd = max(dd, 1 - eq / pk) if pk > 0 else 1.0
    return round(10000 * eq), round(dd * 100, 1)


HALF = (("2014-2019", "2014-01-01", "2019-12-31"), ("2020-2025", "2020-01-01", "2025-12-31"), ("all", "2014-01-01", "2025-12-31"))
RES = {"puts": {}, "spreads": {}}
P("\nSHORT PUTS (P&L as % of cash-secured notional; account at notional L x equity; shares = same trades in SPY at 100%)")
for v in VER:
    for m in (1.00, 0.99, 0.97):
        for md in (7, 21):
            T = pd.DataFrame([p for p in (short_put(i, x, m, md) for i, x in TT[v]) if p]); key = f"{v} | short put {m:.2f} x | >={md}d"; RES["puts"][key] = {}
            for nm, a, b in HALF:
                g = T[(T.signal >= a) & (T.signal <= b)]
                s = dict(n=int(len(g)), mean_pct_notional=round(float(g.r_notional.mean() * 100), 3), worst_pct_notional=round(float(g.r_notional.min() * 100), 2),
                         win=round(float((g.pnl > 0).mean() * 100), 1), mean_usd_contract=round(float(g.pnl.mean() * 100), 1))
                for L in (1, 2, 3):
                    s[f"L{L}_end"], s[f"L{L}_drop"] = acc(g.r_notional.values, L)
                s["shares_end"], s["shares_drop"] = acc(g.share.values, 1.0)
                RES["puts"][key][nm] = s
            r = RES["puts"][key]
            P(f"   {key:32s} " + " | ".join(f"{nm}: n {r[nm]['n']:3d} mean {r[nm]['mean_pct_notional']:+.3f}% win {r[nm]['win']:4.1f}% L1 ${r[nm]['L1_end']:,} ({r[nm]['L1_drop']}%) "
                                                f"L3 ${r[nm]['L3_end']:,} ({r[nm]['L3_drop']}%) shares ${r[nm]['shares_end']:,} ({r[nm]['shares_drop']}%)" for nm, _, _ in HALF[:2])
              + f" | worst {r['all']['worst_pct_notional']:+.2f}% of notional")
            ok = all(r[h]["mean_pct_notional"] > 0 and r[h]["L1_end"] > r[h]["shares_end"] for h in ("2014-2019", "2020-2025")) and r["all"]["L1_drop"] <= 1.5 * r["all"]["shares_drop"]
            r["candidate"] = bool(ok)
P("\nCALL DEBIT SPREADS 0.99 x / 1.02 x (return on debit; account at 10/25/50% of equity in debit)")
REFC = None
try:
    REFC = json.load(open(os.path.join(OUTD, "optB_partAH_result_v1.json")))["cells"]["v1.1 | 0.99 x | >=21d"]
except Exception:  # noqa: BLE001
    pass
for v in VER:
    for md in (7, 21):
        T = pd.DataFrame([p for p in (call_spread(i, x, md) for i, x in TT[v]) if p]); key = f"{v} | call spread | >={md}d"; RES["spreads"][key] = {}
        for nm, a, b in HALF:
            g = T[(T.signal >= a) & (T.signal <= b)]
            s = dict(n=int(len(g)), mean=round(float(g.r.mean() * 100), 2), median=round(float(g.r.median() * 100), 2), worst=round(float(g.r.min() * 100), 1),
                     win=round(float((g.r > 0).mean() * 100), 1))
            for f in (0.10, 0.25, 0.50):
                s[f"end_{int(f * 100)}"], s[f"drop_{int(f * 100)}"] = acc(g.r.values, f)
            fs = np.arange(0.01, 0.8, 0.01); s["kelly"] = round(float(fs[int(np.argmax([np.log(np.maximum(1 + f * g.r.values, 1e-9)).mean() for f in fs]))]), 2)
            RES["spreads"][key][nm] = s
        r = RES["spreads"][key]
        P(f"   {key:28s} " + " | ".join(f"{nm}: n {r[nm]['n']:3d} mean {r[nm]['mean']:+6.2f}% win {r[nm]['win']:4.1f}% 10% ${r[nm]['end_10']:,} ({r[nm]['drop_10']}%) "
                                            f"25% ${r[nm]['end_25']:,} ({r[nm]['drop_25']}%) Kelly {r[nm]['kelly']:.2f}" for nm, _, _ in HALF))
        if REFC:
            ok = all(r[h]["end_10"] > REFC[{"2014-2019": "Discovery 2014-2019", "2020-2025": "Validation 2020-2025"}[h]]["end_10"] for h in ("2014-2019", "2020-2025")) \
                and r["all"]["drop_10"] <= REFC["All 2014-2025"]["drop_10"]
            r["candidate"] = bool(ok)
P("\nREADING (fixed)")
for grp in ("puts", "spreads"):
    for k, r in RES[grp].items():
        P(f"   {k:34s} CANDIDATE: {r.get('candidate')}")
json.dump(RES, open(os.path.join(OUTD, "optB_partAK_result_v1.json"), "w"), indent=1)
P("\ndone")
