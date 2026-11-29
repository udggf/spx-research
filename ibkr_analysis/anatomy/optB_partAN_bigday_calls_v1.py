"""OPT-B Part AN: dip-buy calls on big down days only (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AN). Laptop.
python -I -X utf8 optB_partAN_bigday_calls_v1.py <anatomy dir> <option parquet>
SPY option quotes stand in for SPX (no SPX option file on the laptop).
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); COMM_O = 0.007; COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_gemini_dip_filter_v1.py"), encoding="utf-8").read().split("LINES = (")[0]
argv0 = sys.argv; sys.argv = ["x", A]; G = {}; exec(compile(src, "gemini_prep", "exec"), G); sys.argv = argv0
d, c, ac, book, two, skip12, ex5, above200, rtr = (G[k] for k in ("d", "c", "ac", "book", "two", "skip12", "ex5", "above200", "rtr"))
n = len(d); B0 = G["B0"]

sd20 = pd.Series(rtr).rolling(20).std().shift(1).values
r3 = ac / np.r_[np.full(3, np.nan), ac[:-3]] - 1
BIG = {"BG1": B0(rtr <= -0.010), "BG2": B0(rtr <= -0.015), "BG3": B0(rtr <= -1.5 * sd20), "BG4": B0(r3 <= -0.03)}
VER = {"v1.1": book & ~two, "v1.2": book & ~two & ~skip12}
MASKS = {}
for v, m in VER.items():
    MASKS[f"{v} | all"] = m
    for b, bm in BIG.items():
        MASKS[f"{v} | {b}"] = m & bm
MASKS["BD2 | above200 & BG2"] = above200 & BIG["BG2"]
MASKS["BD3 | above200 & BG3"] = above200 & BIG["BG3"]


def trades(mask, lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); pos, T = None, []
    for t in range(t0, n):
        done = False
        if pos is not None and t > pos and ex5[t]:
            T.append((pos, t)); pos = None; done = True
        if pos is None and not done and t <= t1 and mask[t]:
            pos = t
        if pos is None and t > t1:
            break
    return T


# ---- supporting check on shares, 1994-2026: big vs not-big signal trades (each version's own trade list) ----
PER = (("P1", "1994-01-03", "2007-12-31"), ("P2", "2008-01-01", "2015-12-31"), ("P3", "2016-01-01", "2023-12-31"), ("P4", "2024-01-01", "2026-11-20"))
SUP = {}
P("SUPPORTING CHECK (shares, 1994-2026): mean SPY return per trade, big-day signal trades vs the other trades of the same version")
for v, m in VER.items():
    T = trades(m, "1994-01-03", "2026-11-20")
    for b, bm in BIG.items():
        row = {}
        for nm, lo, hi in PER:
            big = [ac[x] / ac[i] - 1 - COMM / c[i] for i, x in T if lo <= d[i] <= hi and bm[i]]
            oth = [ac[x] / ac[i] - 1 - COMM / c[i] for i, x in T if lo <= d[i] <= hi and not bm[i]]
            row[nm] = dict(n_big=len(big), n_other=len(oth), big=round(float(np.mean(big) * 100), 3) if big else None,
                           other=round(float(np.mean(oth) * 100), 3) if oth else None)
        hi_n = sum(1 for nm, _, _ in PER if row[nm]["big"] is not None and row[nm]["other"] is not None and row[nm]["big"] > row[nm]["other"])
        row["periods_big_higher"] = hi_n; row["supports"] = hi_n >= 3; SUP[f"{v} | {b}"] = row
        P(f"   {v} {b}: " + " | ".join(f"{nm} big {row[nm]['big']}% (n {row[nm]['n_big']}) vs other {row[nm]['other']}% (n {row[nm]['n_other']})" for nm, _, _ in PER)
          + f" -> big higher in {hi_n}/4, SUPPORTS: {hi_n >= 3}")

# ---- option test 2014-2025 ----
TT = {k: trades(m, "2014-01-02", "2025-12-23") for k, m in MASKS.items()}
need = set()
for k in TT:
    for i, x in TT[k]:
        need |= set(d[i:min(x + 1, i + 40)])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"],
                                               filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index()
qdates = set(Q.index.get_level_values(0).unique())
P("\ntrades 2014-2025: " + ", ".join(f"{k} {len(x)}" for k, x in TT.items()) + f" | call quotes {len(Q):,}")


def price(i, x, mult, mind):
    dt, spot = d[i], c[i]
    if dt not in qdates:
        return None
    day = Q.loc[dt]
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(dt)).days >= mind)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid) & (ch.bid >= 0)]
    if not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - mult * spot))])
    if abs(K - mult * spot) > 2.0:
        return None
    ea = float(ch.loc[K, "ask"]); xd = d[x]; how = "rule"
    if xd > ex:
        cand = [z for z in d[i + 1:x + 1] if z <= ex]
        if not cand:
            return None
        xd = cand[-1]; how = "expiry"
    try:
        xb = Q.loc[(xd, ex, K), "bid"]; xb = float(xb.iloc[0]) if isinstance(xb, pd.Series) else float(xb)
    except KeyError:
        return None
    if not np.isfinite(xb):
        return None
    return dict(signal=dt, exit=xd, how=how, expiry=ex, K=K, ask=ea, bid=xb, day_ret=round(float(rtr[i] * 100), 2), r=(xb - ea - 2 * COMM_O) / ea)


def path(r, f):
    eq, pk, dd_ = 1.0, 1.0, 0.0
    for x in r:
        eq *= 1 + f * x; pk = max(pk, eq); dd_ = max(dd_, 1 - eq / pk)
    return round(10000 * eq), round(dd_ * 100, 1)


def kelly(r):
    if not len(r):
        return None
    fs = np.arange(0.0, 1.0, 0.01); g = [np.log(np.maximum(1 + f * r, 1e-9)).mean() for f in fs]
    return round(float(fs[int(np.argmax(g))]), 2)


HALF = (("2014-2019", "2014-01-01", "2019-12-31"), ("2020-2025", "2020-01-01", "2025-12-31"), ("all", "2014-01-01", "2025-12-31"))
CON = (("1.00x >=7d", 1.00, 7), ("0.99x >=21d", 0.99, 21))
RES, TRD = {}, []
for clab, m, md in CON:
    P(f"\n=== {clab}: per half n / mean on premium / winners / worst | account $10k at 10% / 25% / 50% (largest drop) | growth-max share")
    for k in TT:
        T = pd.DataFrame([p for p in (price(i, x, m, md) for i, x in TT[k]) if p]); key = f"{k} | {clab}"; RES[key] = {}
        if len(T):
            TRD.append(T.assign(line=key))
        for nm, a, b in HALF:
            g = T[(T.signal >= a) & (T.signal <= b)] if len(T) else T
            rr = g.r.values if len(g) else np.array([])
            s = dict(n=int(len(rr)), mean=round(float(rr.mean() * 100), 2) if len(rr) else None, median=round(float(np.median(rr) * 100), 2) if len(rr) else None,
                     win=round(float((rr > 0).mean() * 100), 1) if len(rr) else None, worst=round(float(rr.min() * 100), 1) if len(rr) else None, kelly=kelly(rr))
            for f in (0.10, 0.25, 0.50):
                s[f"end_{int(f * 100)}"], s[f"drop_{int(f * 100)}"] = path(rr, f)
            RES[key][nm] = s
        r = RES[key]
        P(f"   {k:24s} " + " | ".join(f"{nm}: n {r[nm]['n']:3d} mean {r[nm]['mean'] if r[nm]['mean'] is not None else float('nan'):+7.2f}% win {r[nm]['win'] if r[nm]['win'] is not None else float('nan'):5.1f}% "
                                         f"worst {r[nm]['worst'] if r[nm]['worst'] is not None else float('nan'):+6.1f}% | ${r[nm]['end_10']:,}/{r[nm]['end_25']:,}/{r[nm]['end_50']:,} "
                                         f"({r[nm]['drop_10']}/{r[nm]['drop_25']}/{r[nm]['drop_50']}%) k {r[nm]['kelly']}" for nm, _, _ in HALF[:2]))

P("\nREADING (fixed): CANDIDATE = mean above the unfiltered line in BOTH halves, mean > 0 in both, n >= 10 in each; CONFIRMED = candidate in >= 3 of 4 cells")
VERD = {}
for b in BIG:
    cnt = 0
    for v in VER:
        for clab, _, _ in CON:
            r, u = RES[f"{v} | {b} | {clab}"], RES[f"{v} | all | {clab}"]
            ok = all(r[h]["n"] >= 10 and r[h]["mean"] is not None and r[h]["mean"] > 0 and r[h]["mean"] > u[h]["mean"] for h in ("2014-2019", "2020-2025"))
            r["candidate"] = bool(ok); cnt += ok
            P(f"   {v} {b} {clab}: CANDIDATE {ok}")
    VERD[b] = dict(cells=cnt, confirmed=cnt >= 3, shares_support=[SUP[f"{v} | {b}"]["supports"] for v in VER])
    P(f"   -> {b}: candidate in {cnt}/4 cells, CONFIRMED: {cnt >= 3} | shares 1994-2026 support (v1.1, v1.2): {VERD[b]['shares_support']}")
if TRD:
    pd.concat(TRD).to_csv(os.path.join(OUTD, "optB_partAN_trades_v1.csv"), index=False)
json.dump(dict(cells=RES, support=SUP, verdict=VERD), open(os.path.join(OUTD, "optB_partAN_result_v1.json"), "w"), indent=1)
P("\ndone")
