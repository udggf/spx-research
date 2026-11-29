"""OPT-B Part AY (descriptive): what price to pay / ask for the fear-dip calls - spread size and returns by fill price. Laptop."""
import os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds
A, OPT = sys.argv[1], sys.argv[2]
src = open(os.path.join(A, "optB_partAX_far_otm_v1.py"), encoding="utf-8").read().split("need = set()")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; G = {}; exec(compile(src, "ax", "exec"), G); sys.argv = argv0
d, c, SIGS, trades = G["d"], G["c"], G["SIGS"], G["trades"]
T = trades(SIGS["F"], "X4", "2014-01-02", "2025-12-23")
need = set(); [need.update(d[i:k + 1]) for i, k in T]
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index()
def q(z, e, K):
    try:
        r = Q.loc[(z, e, K)]; r = r.iloc[0] if isinstance(r, pd.DataFrame) else r; return float(r.bid), float(r.ask)
    except KeyError:
        return np.nan, np.nan
rows = []
for lab, m, md in (("5% OTM >=30d", 1.05, 30), ("ATM >=7d", 1.00, 7)):
    for i, k in T:
        day = Q.loc[d[i]]; exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= md); ex = exps[0]
        ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid)]; K = float(ch.index.values[np.argmin(np.abs(ch.index.values - m * c[i]))])
        b0, a0 = q(d[i], ex, K); b1, a1 = q(d[k], ex, K)
        if not all(np.isfinite([b0, a0, b1, a1])):
            continue
        rows.append(dict(c=lab, sig=d[i], spot=c[i], K=K, b0=b0, a0=a0, b1=b1, a1=a1))
D = pd.DataFrame(rows); D["m0"] = (D.b0 + D.a0) / 2; D["m1"] = (D.b1 + D.a1) / 2
D["spr0"] = (D.a0 - D.b0) / D.m0 * 100; D["spr1"] = (D.a1 - D.b1) / D.m1 * 100
for lab, g in D.groupby("c"):
    print(f"\n{lab}: {len(g)} fear-dip trades | premium at entry (mid) ${g.m0.median()*100:,.0f} a contract (median; range ${g.m0.min()*100:,.0f}-${g.m0.max()*100:,.0f}) | "
          f"spread at entry {g.spr0.median():.1f}% of mid (median; worst {g.spr0.max():.1f}%), at exit {g.spr1.median():.1f}% ({g.a0.sub(g.b0).median():.2f} / {g.a1.sub(g.b1).median():.2f} $ a share)")
    print("   fill (share of the half-spread given up each side, 0 = mid, 1 = buy at ask / sell at bid) -> mean a trade | winners | without 2 best")
    for f in (0.0, 0.25, 0.5, 0.75, 1.0, 1.5):
        pin = g.m0 + f * (g.a0 - g.b0) / 2; pout = g.m1 - f * (g.a1 - g.b1) / 2
        r = (pout - pin - 0.014) / pin; wo = np.sort(r.values)[:-2]
        print(f"   {f:4.2f}: {r.mean()*100:+6.1f}% | {(r>0).mean()*100:3.0f}% | {wo.mean()*100:+6.1f}%")
    # how much over the ask could be paid and still break even (mean)
    for extra in (0.05, 0.10, 0.20):
        pin = g.a0 * (1 + extra); r = (g.b1 - pin - 0.014) / pin
        print(f"   paying {int(extra*100)}% ABOVE the ask (selling at the bid): mean {r.mean()*100:+.1f}%")
D.to_csv(os.path.join(A, "optB_out_v1", "optB_partAY_fills_v1.csv"), index=False)
