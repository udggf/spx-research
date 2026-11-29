"""OPT-B Part AZ (descriptive): one-year results on a $5,000 account, whole SPY contracts, real quotes 2014-2025. Laptop."""
import os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds
A, OPT = sys.argv[1], sys.argv[2]
src = open(os.path.join(A, "optB_partAX_far_otm_v1.py"), encoding="utf-8").read().split("need = set()")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; G = {}; exec(compile(src, "ax", "exec"), G); sys.argv = argv0
d, c, SIGS, trades = G["d"], G["c"], G["SIGS"], G["trades"]
LINES = {"Fear dip: 5% OTM >=30d, 5 days": ("F", "X4", 1.05, 30), "Deep dip: 2% OTM >=7d, normal exit": ("D", "X0", 1.02, 7),
         "Ordinary v1.2: ATM >=7d, normal exit": ("v1.2", "X0", 1.00, 7)}
TT = {k: trades(SIGS[s], r, "2014-01-02", "2025-12-23") for k, (s, r, m, md) in LINES.items()}
need = set(); [need.update(d[i:k + 1]) for v in TT.values() for i, k in v]
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))
def px(i, k, m, md):
    if d[i] not in qd: return None
    day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= md)
    if not exps: return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - m * c[i]))]); a = float(np.atleast_1d(ch.loc[K, "ask"])[0])
    kk = k if d[k] <= ex else max(j for j in range(i + 1, k + 1) if d[j] <= ex)
    try: b = float(np.atleast_1d(Q.loc[(d[kk], ex, K), "bid"])[0])
    except KeyError: return None
    return (d[i], a, b) if np.isfinite(b) else None
TR = {}
for k, (s_, r_, m_, md_) in LINES.items():
    TR[k] = [p for p in (px(i, kk, m_, md_) for i, kk in TT[k]) if p]
TR["Fear + deep together"] = sorted(TR["Fear dip: 5% OTM >=30d, 5 days"] + TR["Deep dip: 2% OTM >=7d, normal exit"])
def year(rows, f, start=5000.0):
    eq = start; n = 0; skip = 0; low = start
    for _, a, b in rows:
        nc = int(eq * f // (a * 100))
        if nc < 1: skip += 1; continue
        eq += nc * (b - a - 0.014) * 100; n += 1; low = min(low, eq)
    return eq, n, skip, low
for lab, rows in TR.items():
    r = np.array([(b - a - 0.014) / a for _, a, b in rows]); yrs = sorted({s[:4] for s, _, _ in rows})
    print(f"\n{lab}: {len(rows)} trades 2014-2025 ({len(rows)/12:.1f} a year) | win rate {np.mean(r>0)*100:.0f}% | average {r.mean()*100:+.0f}% a trade (median {np.median(r)*100:+.0f}%) | "
          f"median cost of 1 contract ${np.median([a for _, a, _ in rows])*100:,.0f}")
    for f in (0.10, 0.25):
        ends = {}; skipped = 0
        for y in range(2014, 2026):
            e, nn, sk, low = year([x for x in rows if x[0][:4] == str(y)], f); ends[y] = e; skipped += sk
        v = np.array(list(ends.values()))
        print(f"   {int(f*100)}% of the account a trade, each year starting at $5,000: average end ${v.mean():,.0f} ({(v.mean()/5000-1)*100:+.0f}%) | middle ${np.median(v):,.0f} | "
              f"worst ${v.min():,.0f} | best ${v.max():,.0f} | years up {int((v>5000).sum())}/12, flat (no trade) {int((v==5000).sum())} | trades skipped (could not afford 1 contract) {skipped}")
        print("      " + " ".join(f"{y}: ${e:,.0f}" for y, e in ends.items()))
