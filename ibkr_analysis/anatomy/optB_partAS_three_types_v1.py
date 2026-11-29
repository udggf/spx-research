"""OPT-B Part AS: three-type dip-buy (fear / deep / ordinary), contract chosen per type. Laptop.
py -3.14 -I -X utf8 optB_partAS_three_types_v1.py <anatomy dir> <spy option parquet>"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.007; COMM = 0.009
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAN_bigday_calls_v1.py"), encoding="utf-8").read().split("# ---- supporting check")[0]
argv0 = sys.argv; sys.argv = ["x", A, "none"]; G = {}; exec(compile(src, "an", "exec"), G); sys.argv = argv0
g = G["G"]; d, c, ac, B0, ex5, VER, BIG = G["d"], G["c"], G["ac"], G["B0"], G["ex5"], G["VER"], G["BIG"]; cum = g["cum"]
V = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = pd.Series(V.CLOSE.values, index=V.date).reindex(d).values
ma20, sd20 = pd.Series(ac).rolling(20).mean().values, pd.Series(ac).rolling(20).std(ddof=0).values
BB = B0(ac < ma20 - 2 * sd20); hv = B0(vix >= 30)
F = B0(cum < 35) & hv; D = VER["v1.2"] & (BB | BIG["BG3"]) & ~hv; O = VER["v1.2"] & ~(BB | BIG["BG3"]) & ~hv
dt_ = pd.to_datetime(pd.Series(d))


def trades(lo, hi):
    t0 = int(np.argmax(d >= lo)); t1 = int(np.where(d <= hi)[0][-1]); out = []; pos = None
    for t in range(t0, len(d)):
        done = False
        if pos is not None and t > pos[0] and ex5[t]:
            out.append((pos[0], t, pos[1])); pos = None; done = True
        if pos is None and not done and t <= t1:
            ty = "F" if F[t] else "D" if D[t] else "O" if O[t] else None
            if ty:
                pos = (t, ty)
        if pos is None and t > t1:
            break
    return out


# ---- shares 1994-2026 ----
ALLT = trades("1994-01-03", "2026-11-20"); yrs = (dt_.iloc[-1] - pd.Timestamp("1994-01-03")).days / 365.25
P("SHARES 1994-2026 (one account, types in order F > D > O)")
SH = {}
for ty in ("F", "D", "O"):
    r = np.array([ac[x] / ac[i] - 1 - COMM / c[i] for i, x, t in ALLT if t == ty]); hd = np.mean([x - i for i, x, t in ALLT if t == ty])
    SH[ty] = dict(n=len(r), per_year=round(len(r) / yrs, 1), win=round(float((r > 0).mean() * 100)), mean=round(float(r.mean() * 100), 2), worst=round(float(r.min() * 100), 1), days=round(float(hd), 1))
    P(f"   {ty}: {len(r)} trades ({SH[ty]['per_year']}/yr), held {SH[ty]['days']} days | win {SH[ty]['win']}% | mean {SH[ty]['mean']:+.2f}% | worst {SH[ty]['worst']:+.1f}%")

# ---- options 2014-2025 ----
TT = trades("2014-01-02", "2025-12-23")
need = set()
for i, x, t in TT:
    need |= set(d[i:x + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))


def price(i, x, m, md):
    if d[i] not in qd:
        return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= md)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    if not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - m * c[i]))])
    if abs(K - m * c[i]) > max(2.0, 0.006 * c[i]):
        return None
    ea = float(np.atleast_1d(ch.loc[K, "ask"])[0])
    kk = x if d[x] <= ex else max(j for j in range(i + 1, x + 1) if d[j] <= ex) if any(d[j] <= ex for j in range(i + 1, x + 1)) else None
    if kk is None:
        return None
    try:
        b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
    except KeyError:
        return None
    return (b - ea - 2 * CO) / ea if np.isfinite(b) else None


def path(r, f):
    eq = pk = 1.0; dd = 0.0
    for v in r:
        eq *= max(1 + f * v, 0); pk = max(pk, eq); dd = max(dd, 1 - eq / pk)
    return eq, dd


CELLS = [(m, md) for m in (0.95, 0.97, 0.99, 1.00, 1.02) for md in (7, 14, 21)]
yrs_o = (pd.Timestamp("2025-12-23") - pd.Timestamp("2014-01-02")).days / 365.25
RES = {"shares": SH, "types": {}}; CHOSEN = {}; RET = {}
for ty in ("F", "D", "O"):
    tl = [(i, x) for i, x, t in TT if t == ty]; best = None
    P(f"\nTYPE {ty}: {len(tl)} trades 2014-2025 ({len(tl) / yrs_o:.1f}/yr)  [strike x min days: n | 2014-19 mean | 2020-25 mean | all mean, win]")
    for m, md in CELLS:
        rs = [(d[i], price(i, x, m, md)) for i, x in tl]; rs = [(s, r) for s, r in rs if r is not None]
        if not rs:
            continue
        a = np.array([r for s, r in rs if s < "2020"]); b = np.array([r for s, r in rs if s >= "2020"]); al = np.array([r for s, r in rs])
        ma, mb = (a.mean() if len(a) else np.nan), (b.mean() if len(b) else np.nan)
        score = (al.mean() if ty == "F" else min(ma, mb)) if (len(al) >= 15 if ty == "F" else (len(a) >= 5 and len(b) >= 5)) else -9
        P(f"   {m:.2f} x >={md:2d}d: n {len(al):3d} | {ma * 100:+7.1f}% ({len(a)}) | {mb * 100:+7.1f}% ({len(b)}) | {al.mean() * 100:+7.1f}% win {(al > 0).mean() * 100:3.0f}%")
        if best is None or (score, al.mean()) > (best[0], best[1]):
            best = (score, al.mean(), m, md, rs)
    _, _, m, md, rs = best; CHOSEN[ty] = (m, md); al = np.array([r for _, r in rs]); RET[ty] = rs
    fs = np.arange(0, 1, 0.01); kel = float(fs[int(np.argmax([np.log(np.maximum(1 + f * al, 1e-9)).mean() for f in fs]))])
    e5, d5 = path(al, 0.05); e10, d10 = path(al, 0.10)
    RES["types"][ty] = dict(chosen=f"{m:.2f} x >= {md} d", n=len(al), per_year=round(len(al) / yrs_o, 1), win=round(float((al > 0).mean() * 100)),
                            mean=round(float(al.mean() * 100), 1), median=round(float(np.median(al) * 100), 1), worst=round(float(al.min() * 100), 1), kelly=kel,
                            acct5=round(e5 * 1e4), dd5=round(d5 * 100, 1), acct10=round(e10 * 1e4), dd10=round(d10 * 100, 1))
    R = RES["types"][ty]
    P(f"   CHOSEN (on 2014-25) {R['chosen']}: n {R['n']} ({R['per_year']}/yr) | win {R['win']}% | mean {R['mean']:+.1f}% median {R['median']:+.1f}% worst {R['worst']:+.1f}% | growth-max share {kel:.2f} | 5%: ${R['acct5']:,} (drop {R['dd5']}%) | 10%: ${R['acct10']:,} (drop {R['dd10']}%)")

# combined book (one account, trades in time order)
for f in (0.05, 0.10):
    allr = sorted([(s, r) for ty in RET for s, r in RET[ty]]); rr = np.array([r for _, r in allr]); eq, dd = path(rr, f)
    yr = {}
    for s, r in allr:
        yr.setdefault(s[:4], []).append(r)
    ya = {y: float(np.prod([1 + f * v for v in vs]) - 1) for y, vs in yr.items()}
    RES[f"combined_{int(f * 100)}"] = dict(end=round(eq * 1e4), cagr=round((eq ** (1 / yrs_o) - 1) * 100, 1), drop=round(dd * 100, 1),
                                           years={y: round(v * 100, 1) for y, v in ya.items()})
    P(f"\nCOMBINED BOOK at {int(f * 100)}% a trade, 2014-2025: $10,000 -> ${eq * 1e4:,.0f} ({(eq ** (1 / yrs_o) - 1) * 100:+.1f}% a year), largest drop {dd * 100:.1f}% | by year: "
      + " ".join(f"{y} {v * 100:+.0f}%" for y, v in ya.items()))


# ---- 1994-2013 Black-Scholes estimate of the chosen contracts ----
def N(z):
    return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def bs(S, K, T, sig, r=0.02):
    if T <= 0:
        return max(S - K, 0.0)
    v = sig * math.sqrt(T); d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / v
    return S * N(d1) - K * math.exp(-r * T) * N(d1 - v)


P("\nOUT OF SAMPLE 1994-2013 (Black-Scholes estimate of the chosen contract, VIX as volatility, no skew)")
OLD = trades("1994-01-03", "2013-12-31")
for ty in ("F", "D", "O"):
    m, md = CHOSEN[ty]; rr = []
    for i, x, t in OLD:
        if t != ty:
            continue
        K = m * c[i]; T0 = (md + 2) / 365; el = (dt_[x] - dt_[i]).days
        p0 = bs(c[i], K, T0, vix[i] / 100) * 1.03
        if el >= md + 2:
            kk = max(j for j in range(i + 1, x + 1) if (dt_[j] - dt_[i]).days <= md + 2); p1 = max(c[kk] - K, 0) * 0.97
        else:
            p1 = bs(c[x], K, T0 - el / 365, vix[x] / 100) * 0.97
        rr.append((p1 - p0) / p0)
    rr = np.array(rr); wo = np.sort(rr)[:-2]
    RES["types"][ty]["est_1994_2013"] = dict(n=len(rr), mean=round(float(rr.mean() * 100), 1), win=round(float((rr > 0).mean() * 100)), wo2=round(float(wo.mean() * 100), 1),
                                             label="supported" if rr.mean() > 0 else "not supported out of sample")
    E = RES["types"][ty]["est_1994_2013"]
    P(f"   {ty} ({m:.2f} x >= {md} d): n {E['n']} | estimated mean {E['mean']:+.1f}% win {E['win']}% | without 2 best {E['wo2']:+.1f}% -> {E['label']}")
json.dump(RES, open(os.path.join(OUTD, "optB_partAS_result_v1.json"), "w"), indent=1)
P("done")
