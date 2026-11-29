"""OPT-B Part AO: Parts AH (contract grid) and AN (big down days) rerun on real SPX option quotes (PREREG ..., Part AO). Laptop.
python -I -X utf8 optB_partAO_spx_rerun_v1.py <anatomy dir> <spx closing-quote parquet> <GSPC.json>
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A, SPXQ, GSPC = sys.argv[1], sys.argv[2], sys.argv[3]; OUTD = os.path.join(A, "optB_out_v1"); CO = 0.02; KTOL = 10.0
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAN_bigday_calls_v1.py"), encoding="utf-8").read().split("# ---- supporting check")[0]
argv0 = sys.argv; sys.argv = ["x", A, "none"]; G = {}; exec(compile(src, "partAN_prep", "exec"), G); sys.argv = argv0
d, MASKS, trades, BIG, VER = G["d"], G["MASKS"], G["trades"], G["BIG"], G["VER"]
g = json.load(open(GSPC))["chart"]["result"][0]
gd = pd.to_datetime(g["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d")
SPX = dict(zip(gd, g["indicators"]["quote"][0]["close"]))
Q = pd.read_parquet(SPXQ)
Q = Q[(Q.root == "SPXW") & (Q.right == "C")]
Q = Q[(Q.ask >= 0.05) & (Q.ask >= Q.bid) & (Q.bid >= 0)].set_index(["date", "expiry", "strike"]).sort_index()
qdates = set(Q.index.get_level_values(0).unique())
P(f"SPXW call closing quotes: {len(Q):,} on {len(qdates)} days")


def price(i, x, mult, mind):
    dt = d[i]; spot = SPX.get(dt)
    if spot is None or dt not in qdates:
        return "no_quote"
    day = Q.loc[dt]
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(dt)).days >= mind)
    if not exps:
        return "no_quote"
    ex = exps[0]; ch = day.loc[ex]
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - mult * spot))])
    if abs(K - mult * spot) > KTOL:
        return "strike_far"
    ea = float(ch.loc[K, "ask"].iloc[0]) if isinstance(ch.loc[K, "ask"], pd.Series) else float(ch.loc[K, "ask"])
    xd = d[x]; how = "rule"
    if xd > ex:
        cand = [z for z in d[i + 1:x + 1] if z <= ex]
        if not cand:
            return "no_exit_day"
        xd = cand[-1]; how = "expiry"
    try:
        xb = Q.loc[(xd, ex, K), "bid"]; xb = float(xb.iloc[0]) if isinstance(xb, pd.Series) else float(xb)
    except KeyError:
        return "no_quote"
    return dict(signal=dt, exit=xd, how=how, expiry=ex, K=K, ask=ea, bid=xb, r=(xb - ea - 2 * CO) / ea)


def path(r, f):
    eq, pk, dd_ = 1.0, 1.0, 0.0
    for x in r:
        eq *= 1 + f * x; pk = max(pk, eq); dd_ = max(dd_, 1 - eq / pk)
    return round(10000 * eq), round(dd_ * 100, 1)


def stats(T, a, b):
    gg = T[(T.signal >= a) & (T.signal <= b)] if len(T) else T
    rr = gg.r.values if len(gg) else np.array([])
    s = dict(n=int(len(rr)), mean=round(float(rr.mean() * 100), 2) if len(rr) else None, win=round(float((rr > 0).mean() * 100), 1) if len(rr) else None,
             worst=round(float(rr.min() * 100), 1) if len(rr) else None, expiry_exits=int((gg.how == "expiry").sum()) if len(gg) else 0)
    for f in (0.10, 0.25, 0.50):
        s[f"end_{int(f * 100)}"], s[f"drop_{int(f * 100)}"] = path(rr, f)
    return s


HALF = (("Discovery 2014-2019", "2014-01-01", "2019-12-31"), ("Validation 2020-2025", "2020-01-01", "2025-12-31"), ("All 2014-2025", "2014-01-01", "2025-12-31"))
DROPS = {}

# ---------- (1) Part AH grid ----------
TT = {v: trades(m, "2014-01-02", "2025-12-23") for v, m in VER.items()}
RES = {}
for v in VER:
    for m in (0.97, 0.99, 1.00, 1.01, 1.02):
        for md in (7, 14, 21, 45):
            key = f"{v} | {m:.2f} x | >={md}d"; L = [price(i, x, m, md) for i, x in TT[v]]
            T = pd.DataFrame([p for p in L if isinstance(p, dict)]); DROPS[key] = (sum(p == "no_quote" for p in L), len(L), sum(p == "strike_far" for p in L), sum(p == "no_exit_day" for p in L))
            RES[key] = {nm: stats(T, a, b) for nm, a, b in HALF}
ref_key = "v1.1 | 0.99 x | >=21d"; ref = RES[ref_key]["Validation 2020-2025"]
CHOSEN = {}
for v in VER:
    keys = [k for k in RES if k.startswith(v + " |") and RES[k]["Discovery 2014-2019"]["n"] >= 30]
    if not keys:
        P(f"   no {v} line has 30 discovery trades - no choice made"); continue
    ch = max(keys, key=lambda k: RES[k]["Discovery 2014-2019"]["end_10"]); CHOSEN[v] = ch
    val = sorted(keys, key=lambda k: -RES[k]["Validation 2020-2025"]["end_10"]); rank = val.index(ch) + 1
    r = RES[ch]["Validation 2020-2025"]; beats = r["end_10"] > ref["end_10"] and r["drop_10"] <= 1.25 * ref["drop_10"]
    RES[ch]["verdict"] = dict(validation_rank=f"{rank}/{len(keys)}", beats_reference=bool(beats))
SPY_AH = json.load(open(os.path.join(OUTD, "optB_partAH_result_v1.json")))
P("\n(1) PART AH GRID ON SPX: mean on premium per half, SPX vs SPY | account at 10% (drop) | dropped trades")
for k in RES:
    r, s = RES[k], SPY_AH["cells"].get(k, {})
    P(f"   {k:24s} " + " | ".join(f"{nm.split()[0][:4]} SPX {r[nm]['mean'] if r[nm]['mean'] is not None else float('nan'):+6.2f}% (SPY {s.get(nm, {}).get('mean') if s else None}) "
                                   f"n {r[nm]['n']} ${r[nm]['end_10']:,} ({r[nm]['drop_10']}%)" for nm, _, _ in HALF[:2]) + f" | no quote {DROPS[k][0]}/{DROPS[k][1]}, strike > 10 pts {DROPS[k][2]}, no exit day {DROPS[k][3]}")
for v, ch in CHOSEN.items():
    P(f"   CHOSEN on discovery for {v}: {ch} (SPY chose {SPY_AH['chosen'].get(v)}) -> validation rank {RES[ch]['verdict']['validation_rank']}, "
      f"BEATS REFERENCE: {RES[ch]['verdict']['beats_reference']}")

# ---------- (2) Part AN big days ----------
TTN = {k: trades(m, "2014-01-02", "2025-12-23") for k, m in MASKS.items()}
CON = (("1.00x >=7d", 1.00, 7), ("0.99x >=21d", 0.99, 21))
HALFN = (("2014-2019", "2014-01-01", "2019-12-31"), ("2020-2025", "2020-01-01", "2025-12-31"), ("all", "2014-01-01", "2025-12-31"))
RN = {}
for clab, m, md in CON:
    for k in TTN:
        key = f"{k} | {clab}"; L = [price(i, x, m, md) for i, x in TTN[k]]
        T = pd.DataFrame([p for p in L if isinstance(p, dict)]); DROPS[key] = (sum(p == "no_quote" for p in L), len(L), sum(p == "strike_far" for p in L), sum(p == "no_exit_day" for p in L))
        RN[key] = {nm: stats(T, a, b) for nm, a, b in HALFN}
SPY_AN = json.load(open(os.path.join(OUTD, "optB_partAN_result_v1.json")))
P("\n(2) PART AN ON SPX: mean on premium per half, SPX vs SPY | dropped trades")
for k in RN:
    r, s = RN[k], SPY_AN["cells"].get(k, {})
    P(f"   {k:34s} " + " | ".join(f"{h} SPX {r[h]['mean'] if r[h]['mean'] is not None else float('nan'):+6.2f}% (SPY {s.get(h, {}).get('mean') if s else None}) n {r[h]['n']}"
                                   for h, _, _ in HALFN[:2]) + f" | no quote {DROPS[k][0]}/{DROPS[k][1]}, strike > 10 pts {DROPS[k][2]}, no exit day {DROPS[k][3]}")
VERD = {}
for b in BIG:
    cnt = 0
    for v in VER:
        for clab, _, _ in CON:
            r, u = RN[f"{v} | {b} | {clab}"], RN[f"{v} | all | {clab}"]
            ok = all(r[h]["n"] >= 10 and r[h]["mean"] is not None and u[h]["mean"] is not None and r[h]["mean"] > 0 and r[h]["mean"] > u[h]["mean"] for h in ("2014-2019", "2020-2025"))
            r["candidate"] = bool(ok); cnt += ok
    VERD[b] = dict(cells=cnt, confirmed=cnt >= 3, spy_confirmed=SPY_AN["verdict"][b]["confirmed"])
    P(f"   {b}: candidate in {cnt}/4 cells, CONFIRMED on SPX: {cnt >= 3} (SPY: {VERD[b]['spy_confirmed']})")
tot_drop = sum(x[0] for x in DROPS.values()); tot = sum(x[1] for x in DROPS.values())
inc = any(x[1] and x[0] / x[1] > 0.10 for x in DROPS.values())
P(f"\nDROPPED for missing quotes: {tot_drop}/{tot} trade-contracts overall; any line above 10%: {inc} -> {'INCOMPLETE, no verdict' if inc else 'complete'}")
json.dump(dict(ah=RES, ah_chosen=CHOSEN, an=RN, an_verdict=VERD, dropped={k: list(v) for k, v in DROPS.items()}, incomplete=bool(inc)),
          open(os.path.join(OUTD, "optB_partAO_result_v1.json"), "w"), indent=1)
P("\ndone")
