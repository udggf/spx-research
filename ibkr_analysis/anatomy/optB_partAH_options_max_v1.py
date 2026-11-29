"""OPT-B Part AH: SPY options dip-buy - contract, version and size (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AH). Laptop.
python -I -X utf8 optB_partAH_options_max_v1.py <anatomy dir> <option parquet>
"""
import json
import os
import sys

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); COMM_O = 0.007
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
ent = sorted(set(d[i] for v in TT for i, _ in TT[v])); allx = set(d[x] for v in TT for _, x in TT[v])
# load calls for entry days, exit days, and every day up to 50 calendar days after an entry (to find the expiry-day close if needed)
dd = pd.to_datetime(pd.Series(d)); need = set(ent) | allx
for e in ent:
    k = int(np.where(d == e)[0][0]); need |= set(d[k:k + 40])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"],
                                               filter=(ds.field("right") == "call") & ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]; Q = Q.set_index(["date", "expiry", "strike"]).sort_index()
qdates = set(Q.index.get_level_values(0).unique())
P("trades: " + ", ".join(f"{v} {len(x)}" for v, x in TT.items()) + f" | call quotes {len(Q):,} on {len(qdates)} dates")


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
    if xd > ex:                                                     # expiry before the dip-buy exit: sell on the expiry day's close
        cand = [z for z in d[i + 1:x + 1] if z <= ex]
        if not cand:
            return None
        xd = cand[-1]; how = "expiry"
    try:
        xb = float(Q.loc[(xd, ex, K), "bid"])
    except KeyError:
        return None
    if not np.isfinite(xb):
        return None
    return dict(signal=dt, exit=xd, how=how, expiry=ex, K=K, ask=ea, bid=xb, r=(xb - ea - 2 * COMM_O) / ea)


def path(r, f):
    eq, pk, dd_ = 1.0, 1.0, 0.0
    for x in r:
        eq *= 1 + f * x; pk = max(pk, eq); dd_ = max(dd_, 1 - eq / pk)
    return round(10000 * eq), round(dd_ * 100, 1)


MULT, MIND = (0.97, 0.99, 1.00, 1.01, 1.02), (7, 14, 21, 45)
HALF = (("Discovery 2014-2019", "2014-01-01", "2019-12-31"), ("Validation 2020-2025", "2020-01-01", "2025-12-31"), ("All 2014-2025", "2014-01-01", "2025-12-31"))
RES, CELLS = {}, {}
for v in VER:
    for m in MULT:
        for md in MIND:
            key = f"{v} | {m:.2f} x | >={md}d"
            T = pd.DataFrame([p for p in (price(i, x, m, md) for i, x in TT[v]) if p])
            CELLS[key] = T; RES[key] = {}
            for nm, a, b in HALF:
                g = T[(T.signal >= a) & (T.signal <= b)]
                s = dict(n=int(len(g)), mean=round(float(g.r.mean() * 100), 2) if len(g) else None, win=round(float((g.r > 0).mean() * 100), 1) if len(g) else None,
                         worst=round(float(g.r.min() * 100), 1) if len(g) else None, expiry_exits=int((g.how == "expiry").sum()))
                for f in (0.10, 0.25, 0.50):
                    s[f"end_{int(f * 100)}"], s[f"drop_{int(f * 100)}"] = path(g.r.values, f)
                RES[key][nm] = s
P("\nGRID: account end at 10% of equity in premium a trade (largest drop) | mean on premium | n")
for v in VER:
    P(f"\n  {v}")
    for m in MULT:
        for md in MIND:
            key = f"{v} | {m:.2f} x | >={md}d"; r = RES[key]
            P(f"   {m:.2f} x >={md:2d}d | " + " | ".join(f"{nm.split()[0][:4]} ${r[nm]['end_10']:>7,} ({r[nm]['drop_10']:4.1f}%) mean {r[nm]['mean'] if r[nm]['mean'] is not None else float('nan'):+6.2f}% n {r[nm]['n']:3d}"
                                                    for nm, _, _ in HALF[:2]) + f" | expiry exits {r['All 2014-2025']['expiry_exits']}")
REF = "v1.1 | 0.99 x | >=21d"; ref = RES[REF]["Validation 2020-2025"]
P(f"\nREFERENCE {REF}: Validation end ${ref['end_10']:,} drop {ref['drop_10']}%")
CHOSEN = {}
for v in VER:
    keys = [k for k in RES if k.startswith(v + " |") and RES[k]["Discovery 2014-2019"]["n"] >= 30]
    ch = max(keys, key=lambda k: RES[k]["Discovery 2014-2019"]["end_10"]); CHOSEN[v] = ch
    val = sorted(keys, key=lambda k: -RES[k]["Validation 2020-2025"]["end_10"]); rank = val.index(ch) + 1
    r = RES[ch]["Validation 2020-2025"]; beats = r["end_10"] > ref["end_10"] and r["drop_10"] <= 1.25 * ref["drop_10"]
    RES[ch]["verdict"] = dict(chosen_for=v, validation_rank=f"{rank}/{len(keys)}", beats_reference=bool(beats))
    P(f"CHOSEN for {v} on Discovery: {ch} (Discovery end ${RES[ch]['Discovery 2014-2019']['end_10']:,}) -> Validation end ${r['end_10']:,} drop {r['drop_10']}%"
      f" | Validation rank {rank}/{len(keys)} | BEATS REFERENCE: {beats}")
P("\nSIZING (owner's choice): account $10,000, share of equity in premium a trade")
for key in dict.fromkeys([REF] + list(CHOSEN.values())):
    P(f"  {key}")
    for nm, _, _ in HALF:
        r = RES[key][nm]
        P(f"     {nm:22s} n {r['n']:3d} winners {r['win']}% worst {r['worst']}% | 10%: ${r['end_10']:,} (drop {r['drop_10']}%) | 25%: ${r['end_25']:,} (drop {r['drop_25']}%) | 50%: ${r['end_50']:,} (drop {r['drop_50']}%)")
for key, T in CELLS.items():
    if key in CHOSEN.values() or key == REF:
        T.to_csv(os.path.join(OUTD, "optB_partAH_trades_" + key.replace(" | ", "_").replace(" ", "").replace(">=", "min") + "_v1.csv"), index=False)
json.dump(dict(cells=RES, chosen=CHOSEN, reference=REF), open(os.path.join(OUTD, "optB_partAH_result_v1.json"), "w"), indent=1)
P("\ndone")
