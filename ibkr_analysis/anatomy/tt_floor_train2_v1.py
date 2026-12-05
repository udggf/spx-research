#!/usr/bin/env python3
"""PREREG_2026-12-05_third-test-floor-ceiling_v1.md (+ Amendment 1 after the Qwen / Kimi audits): the owner's third test of a floor / ceiling
the day built itself, SPY stage. SPY 1-minute bars END-labelled (j = m - 571); 5-minute candle q ends at e = 575 + 5q (bars e-4..e).
Ceilings are found as floors of the mirrored day (o,h,l,c) -> (-o,-l,-h,-c); every return is computed on RAW closes with the trade's side.
Writes tt_out/tt_trades.parquet and tt_out/tt_result.json. TT_PLANT=1: a price-path plant (real third-visit A entries get +0.3 sd in the trade's
direction over the next 30 minutes, on a copy of the closes) to check that the whole outcome chain finds it."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import lw_common as LC
OUT = os.path.join(HERE, "tt_out"); os.makedirs(OUT, exist_ok=True); PLANT = os.environ.get("TT_PLANT") == "1"
r = LC.data("SPY").sort_values(["di", "m"]).reset_index(drop=True)
r = r[((r["di"] >= 20190101) & (r["di"] <= 20201231)) | ((r["di"] >= 20220110) & (r["di"] <= 20251119))]; r = r[HO.keep(r["di"].to_numpy())]
if r.duplicated(["di", "m"]).any(): raise RuntimeError("duplicate bars")
px = LC.Px(r); C, H, L = px.CM, px.HM, px.LM
O = r.pivot(index="di", columns="m", values="open").reindex(index=px.days, columns=range(571, 961)).to_numpy(float)
FIRST_FLOOR, LAST_ENTRY, HOLDS, END = 585, 900, (15, 30, 60), 960


def candles(o, h, l, c):
    out = []
    for q in range(78):
        j0, j1 = 5 * q, 5 * q + 4; sl = slice(j0, j1 + 1)
        out.append((575 + 5 * q, o[j0], h[sl].max(), l[sl].min(), c[j1]) if all(np.isfinite(a[sl]).all() for a in (o, h, l, c)) else None)
    return out


def after_level(K, l, h, F, tol, est):
    """Departure (a 5-minute close above F + tol after est), then the first 1-minute touch within the band; returns (touch, gap_through) or (None, None)."""
    dep = next((k[0] for k in K if k is not None and k[0] > est and k[4] > F + tol), None)
    if dep is None: return None, None
    for m in range(dep + 1, LAST_ENTRY + 1):
        lo, hi = l[m - 571], h[m - 571]
        if np.isfinite(lo) and lo <= F + tol: return m, bool(hi < F - tol)
    return None, None


def detect(o, h, l, c):
    """Floors of one (possibly mirrored) day, causal. Every complete candle is a candidate test of its own low; it is a test once a close within the
    next 2 candles is above its close (the rebound). Two tests >= 3 candles apart with lows within tol make a floor if the later one held
    (its close above the earlier level - tol). Returns third-visit and first-touch events."""
    K = candles(o, h, l, c); tests, cands, floors, singles = [], [], [], []
    for q, k in enumerate(K):
        if k is None: continue
        e, ko, kh, kl, kc = k; seen = [x for x in K[:q + 1] if x is not None]
        tol = 0.5 * float(np.mean([x[2] - x[3] for x in seen])) if len(seen) >= 3 else None
        for cd in list(cands):
            cq, clow, cclose = cd
            if q - cq > 2: cands.remove(cd); continue
            if kc <= cclose: continue
            cands.remove(cd)
            if tol is None: tests.append((clow, cq, e, cclose)); continue                 # Amendment 3: a test is confirmed by the rebound alone; tol only for matching
            mates = [u for u in tests if abs(u[0] - clow) <= tol and cq - u[1] >= 3]
            if mates:
                prior = min(u[0] for u in mates); F = min(prior, clow)
                if cclose > prior - tol and not any(abs(f[0] - F) <= tol for f in floors): floors.append((F, e, tol))
            elif not any(abs(s[0] - clow) <= tol for s in singles) and not any(abs(f[0] - clow) <= tol for f in floors):
                singles.append((clow, e, tol))
            tests.append((clow, cq, e, cclose))
        cands.append((q, kl, kc))
    out = []
    for kind, lst in (("third", floors), ("first", singles)):
        for F, est, tol in lst:
            if est < FIRST_FLOOR or est > LAST_ENTRY: continue
            touch, gap = after_level(K, l, h, F, tol, est)
            if touch is None: continue
            B = B15 = B20 = brk = None
            for k in K:                                                                 # B: first candle ending at/after the touch closing up above F
                if k is None or k[0] < touch or k[0] > LAST_ENTRY: continue
                if k[4] > F and k[4] > k[1]:
                    body, wick = k[4] - k[1], min(k[1], k[4]) - k[3]; B = k[0]; B15 = B if wick >= 1.5 * body else None; B20 = B if wick >= 2.0 * body else None; break
            for k in K:                                                                 # break: independent scan, within 30 minutes of the touch
                if k is None or k[0] < touch or k[0] > min(touch + 30, LAST_ENTRY): continue
                if k[4] < F - tol: brk = k[0]; break
            out.append(dict(kind=kind, level=F, tol=tol, est_at=est, touch=touch, A=None if gap else touch, B=B, B15=B15, B20=B20, brk=brk, gap=gap))
    thirds = {e["touch"] for e in out if e["kind"] == "third" and e["A"] is not None}
    out = [e for e in out if e["kind"] == "third" or (e["touch"] not in thirds and not any(abs(F - e["level"]) <= max(tf, e["tol"]) and est <= e["touch"] for F, est, tf in floors))]   # Amendment 2: a control touch is dropped once a floor exists at that level by then (causal), and never equals a primary trade
    return out, K


def outcome(craw, Km, entry, side, F, tol, hold, stop=True):
    """Return in the trade's direction (bp, raw closes); stop = a 5-minute close beyond the level (mirrored candles), the entry candle included."""
    if entry is None or entry >= END: return None
    end = min(entry + hold, END)
    if stop:
        for k in Km:
            if k is None or k[0] < entry or k[0] > end: continue
            if k[4] < F - tol: end = k[0]; break
    a, b = craw[entry - 571], craw[end - 571]
    return side * (b / a - 1.0) * 1e4 if np.isfinite(a) and np.isfinite(b) else None


def mirror(o, h, l, c, side): return (o, h, l, c) if side > 0 else (-o, -l, -h, -c)


rng = np.random.default_rng(20261205)
if PLANT:                                                                         # Amendment 2: plant a smooth path on o, h, l, c (+0.3 sd = 7 bp over 30 minutes after each real third-visit A entry, carried on), then rerun the whole chain
    O2, H2, L2, C2 = O.copy(), H.copy(), L.copy(), C.copy(); PLANTED = set()
    for d in px.days:
        k = px.row[d]
        if True:
        cand = [(e["A"], side) for side in (1, -1) for e in detect(*mirror(O[k], H[k], L[k], C[k], side))[0] if e["kind"] == "third" and e["A"] is not None]
        for side in ([min(cand)[1]] if cand else []):                                 # Amendment 4: one planted trade a day (the first third-visit A), so plants never overlap
            for e in [(min(cand)[0], side)]:
                if True:
                    j = e[0] - 571; PLANTED.add((int(d), side, int(e[0]))); ramp = np.ones(390); ramp[j + 1:j + 31] = 1 + side * 7e-4 * np.arange(1, 31)[: len(ramp[j + 1:j + 31])] / 30; ramp[j + 31:] = 1 + side * 7e-4
                    for Z in (O2, H2, L2, C2): Z[k] = Z[k] * ramp
    O, H, L, C = O2, H2, L2, C2
events = {}
for d in px.days:
    k = px.row[d]; o, h, l, c = O[k], H[k], L[k], C[k]
    for side in (1, -1):
        ev, Km = detect(*mirror(o, h, l, c, side)); events[(d, side)] = (ev, Km)
rows = []
for d in px.days:
    k = px.row[d]; craw = C[k]
    for side in (1, -1):
        ev, Km = events[(d, side)]
        for e in ev:
            rec = dict(di=int(d), side=side, kind=e["kind"], est_at=e["est_at"], touch=e["touch"], gap=e["gap"], level=float(side * e["level"]), tol=float(e["tol"]),
                       A=e["A"], B=e["B"], B15=e["B15"], B20=e["B20"], brk=e["brk"])
            for nm in ("A", "B", "B15", "B20"):
                for hd in HOLDS: rec[f"{nm}_{hd}"] = outcome(craw, Km, e[nm], side, e["level"], e["tol"], hd)
            rec["A_30_nostop"] = outcome(craw, Km, e["A"], side, e["level"], e["tol"], 30, stop=False)
            rec["brk_30"] = outcome(craw, Km, e["brk"], -side, -np.inf, 0.0, 30, stop=False) if e["brk"] is not None else None
            rm = int(rng.integers(FIRST_FLOOR, LAST_ENTRY + 1)); rec["rand_m"] = rm
            rec["rand_30"] = outcome(craw, Km, rm, side, e["level"], e["tol"], 30); rec["rand_30_nostop"] = outcome(craw, Km, rm, side, e["level"], e["tol"], 30, stop=False)
            rows.append(rec)
T = pd.DataFrame(rows); T["year"] = T["di"] // 10000; T["period"] = np.where(T["year"] <= 2020, "2019_2020", "2022_2025")

# look-ahead: every entry of every event recomputed with all prices after that entry spoiled; the same event (kind, est_at, level) must give the same entry
la_bad, la_n = 0, 0
if not PLANT:
    for t in T.itertuples():
        for nm in ("A", "B", "B15", "B20", "brk"):
            ent = getattr(t, nm)
            if ent is None or (isinstance(ent, float) and np.isnan(ent)): continue
            ent = int(ent); k = px.row[t.di]; o, h, l, c = O[k].copy(), H[k].copy(), L[k].copy(), C[k].copy()
            for z in (o, h, l, c): z[ent - 571 + 1:] = np.nan
            ev2, _ = detect(*mirror(o, h, l, c, t.side))
            hit = [e for e in ev2 if e["kind"] == t.kind and e["est_at"] == t.est_at and abs(t.side * e["level"] - t.level) < 1e-9 and e[nm] == ent]
            la_n += 1; la_bad += int(not hit)
    if la_bad: raise RuntimeError(f"look-ahead failed on {la_bad} of {la_n}")
if PLANT: T["planted"] = [(int(a), int(b), int(c)) in PLANTED if c == c else False for a, b, c in zip(T["di"], T["side"], T["A"].astype(float).fillna(-1))]
T.to_parquet(os.path.join(OUT, "tt_trades_plant.parquet" if PLANT else "tt_trades.parquet"))


def st(x, days):
    s = pd.DataFrame(dict(x=pd.to_numeric(pd.Series(x), errors="coerce"), d=days)).dropna(); g = s.groupby("d")["x"]; sm, cn = g.sum().to_numpy(), g.count().to_numpy()
    if not len(sm): return {"n": 0}
    i = np.random.default_rng(7).integers(0, len(sm), (5000, len(sm))); bt = sm[i].sum(1) / cn[i].sum(1)
    return {"n": int(len(s)), "mean_bp": float(s["x"].mean()), "lb5": float(np.percentile(bt, 5)), "win": float((s["x"] > 0).mean())}


P = T[(T["kind"] == "third") & T["A"].notna()]; F_ = T[(T["kind"] == "first") & T["A"].notna()]
res = {"mode": "plant" if PLANT else "real", "days": int(T["di"].nunique()), "lookahead": [la_bad, la_n], "third_visits": int(len(P)), "first_touch_events": int(len(F_)),
       "gap_through_skipped": int(T["gap"].fillna(False).sum()),
       "primary_A30": st(P["A_30"], P["di"].to_numpy()),
       "by_period": {p: st(g["A_30"], g["di"].to_numpy()) for p, g in P.groupby("period")},
       "by_side": {("floor_call" if s > 0 else "ceiling_put"): st(g["A_30"], g["di"].to_numpy()) for s, g in P.groupby("side")},
       "control_first_touch_A30": st(F_["A_30"], F_["di"].to_numpy()),
       "control_random_30": st(P["rand_30"], P["di"].to_numpy()), "control_random_30_nostop": st(P["rand_30_nostop"], P["di"].to_numpy()),
       "A30_no_stop": st(P["A_30_nostop"], P["di"].to_numpy()),
       "shown": {f"{nm}_{hd}": st(P[f"{nm}_{hd}"], P["di"].to_numpy()) for nm in ("A", "B", "B15", "B20") for hd in HOLDS},
       "break_trade_30": st(P["brk_30"], P["di"].to_numpy())}
a = res["primary_A30"]; pp = res["by_period"]
res["pass"] = bool(a.get("n", 0) >= 100 and a["mean_bp"] >= 4 and a["lb5"] > 0 and a["mean_bp"] - res["control_first_touch_A30"].get("mean_bp", 99) >= 3
                   and a["mean_bp"] - res["control_random_30"].get("mean_bp", 99) >= 3 and all(pp.get(p, {}).get("mean_bp", -1) > 0 for p in ("2019_2020", "2022_2025")))
json.dump(res, open(os.path.join(OUT, "tt_plant.json" if PLANT else "tt_result.json"), "w"), indent=1)
print("written", res["mode"], "| days", res["days"], "| third visits", len(P), "| first touches", len(F_), "| look-ahead", la_bad, "of", la_n, flush=True)
