#!/usr/bin/env python3
"""PREREG_2026-12-05_third-test-floor-ceiling_v1.md: the owner's third test of a floor / ceiling the day built itself, SPY stage.
SPY 1-minute bars END-labelled (j = m - 571); 5-minute candle q ends at e = 575 + 5q (bars e-4..e). Ceilings = floors of the mirrored day.
Writes tt_out/tt_trades.parquet and tt_out/tt_result.json. TT_PLANT=1: +0.3 sd added to primary trades only (stats rehearsal)."""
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
FIRST_FLOOR, LAST_ENTRY, HOLDS = 585, 900, (15, 30, 60)


def candles(o, h, l, c):
    out = []
    for q in range(78):
        j0, j1 = 5 * q, 5 * q + 4; sl = slice(j0, j1 + 1)
        if all(np.isfinite(a[sl]).all() for a in (o, h, l, c)): out.append((575 + 5 * q, o[j0], h[sl].max(), l[sl].min(), c[j1]))
        else: out.append(None)
    return out


def detect(o, h, l, c):
    """Floors of one day (causal): returns events dict(kind, level, tol, est_at, touch_m, A, B, B15, B20, brk) for third visits, and first-touch events."""
    K = candles(o, h, l, c); tests, cands, floors, singles, ev, ft = [], [], [], [], [], []
    for q, k in enumerate(K):
        if k is None: continue
        e, ko, kh, kl, kc = k; seen = [x for x in K[:q + 1] if x is not None]
        if len(seen) < 3: continue
        tol = 0.5 * float(np.mean([x[2] - x[3] for x in seen]))
        for cd in list(cands):                                                       # rebound confirmation within the next 2 candles
            cq, clow, cclose = cd
            if q - cq > 2: cands.remove(cd); continue
            if kc > cclose:
                cands.remove(cd); t = (clow, cq, e, tol); tests.append(t)
                mates = [u for u in tests[:-1] if abs(u[0] - clow) <= tol and cq - u[1] >= 3]
                if mates and not any(abs(f[0] - min([clow] + [u[0] for u in mates])) <= tol for f in floors):
                    floors.append((min([clow] + [u[0] for u in mates]), e, tol))
                elif not mates: singles.append((clow, e, tol))
        prev = [K[q - 1], K[q - 2]]
        if all(p is not None for p in prev) and kl <= min(p[3] for p in prev): cands.append((q, kl, kc))
    for F, est, tol in floors: ev.append(("third", F, tol, est))
    for F, est, tol in singles: ev.append(("first", F, tol, est))
    out = []
    for kind, F, tol, est in ev:
        if est < FIRST_FLOOR: continue
        touch = next((m for m in range(est + 1, LAST_ENTRY + 1) if np.isfinite(l[m - 571]) and l[m - 571] <= F + tol), None)
        if touch is None: continue
        if kind == "first" and touch - est < 15: continue                             # the level must have been left (3 candles) before a first-touch control counts
        B = B15 = B20 = brk = None
        for k in K:
            if k is None or k[0] < touch or k[0] > LAST_ENTRY + 5: continue
            e, ko, kh, kl, kc = k
            if kc < F - tol: brk = e; break
            if B is None and kc > F and kc > ko:
                body = kc - ko; wick = min(ko, kc) - kl; B = e
                if wick >= 1.5 * body: B15 = e
                if wick >= 2.0 * body: B20 = e
                break
        out.append(dict(kind=kind, level=F, tol=tol, est_at=est, touch=touch, A=touch, B=B, B15=B15, B20=B20, brk=brk))
    return out


def outcome(c, K, entry, side, level, tol, hold, stop=True):
    """SPY move in the trade's direction (bp) from the close of bar `entry`; stop = a 5-minute close beyond the level (mirrored side)."""
    if entry is None or entry > 959: return None, None
    end = min(entry + hold, 959)
    if stop:
        for k in K:
            if k is None or k[0] <= entry or k[0] > end: continue
            if (k[4] < level - tol) if side > 0 else (-k[4] < level - tol): end = k[0]; break
    a, b = c[entry - 571], c[end - 571]
    if not (np.isfinite(a) and np.isfinite(b)): return None, None
    return side * (b / a - 1.0) * 1e4, end


rows, rng = [], np.random.default_rng(20261205)
for d in px.days:
    k = px.row[d]; o, h, l, c = O[k], H[k], L[k], C[k]
    for side, (oo, hh, ll, cc) in ((1, (o, h, l, c)), (-1, (-o, -l, -h, -c))):
        Km = candles(oo, hh, ll, cc)
        for ev in detect(oo, hh, ll, cc):
            rec = dict(di=int(d), side=side, **{x: ev[x] for x in ("kind", "est_at", "touch", "B", "B15", "B20", "brk")}, level=float(side * ev["level"]), tol=float(ev["tol"]))
            for nm in ("A", "B", "B15", "B20"):
                for hd in HOLDS: rec[f"{nm}_{hd}"] = outcome(cc, Km, ev[nm], 1, ev["level"], ev["tol"], hd)[0] if ev[nm] is not None else None
            rec["A_30_nostop"] = outcome(cc, Km, ev["A"], 1, ev["level"], ev["tol"], 30, stop=False)[0]
            rec["brk_30"] = (-(cc[min(ev["brk"] + 30, 959) - 571] / cc[ev["brk"] - 571] - 1.0) * 1e4) if ev["brk"] is not None else None
            rec["rand_m"] = int(rng.integers(585, LAST_ENTRY + 1)); rec["rand_30"] = side * (c[min(rec["rand_m"] + 30, 959) - 571] / c[rec["rand_m"] - 571] - 1.0) * 1e4
            rows.append(rec)
T = pd.DataFrame(rows); T["year"] = T["di"] // 10000; T["period"] = np.where(T["year"] <= 2020, "2019_2020", "2022_2025")

# look-ahead: every third-visit entry recomputed with prices after the entry minute spoiled
la_bad, la_n = 0, 0
for t in T[T["kind"] == "third"].itertuples():
    k = px.row[t.di]; o, h, l, c = O[k].copy(), H[k].copy(), L[k].copy(), C[k].copy()
    for z in (o, h, l, c): z[t.touch - 571 + 1:] = np.nan
    if t.side < 0: o, h, l, c = -o, -l, -h, -c
    hit = [e for e in detect(o, h, l, c) if e["kind"] == "third" and e["A"] == t.touch and abs(e["level"] - t.side * t.level) < 1e-9]
    la_n += 1; la_bad += int(not hit)
if la_bad: raise RuntimeError(f"look-ahead failed on {la_bad} of {la_n}")
P = T[T["kind"] == "third"].copy()
if PLANT: P["A_30"] = P["A_30"] + 0.3 * P["A_30"].std()
T.to_parquet(os.path.join(OUT, "tt_trades_plant.parquet" if PLANT else "tt_trades.parquet"))


def st(x, days):
    s = pd.DataFrame(dict(x=x, d=days)).dropna(); g = s.groupby("d")["x"]; sm, cn = g.sum().to_numpy(), g.count().to_numpy()
    if not len(sm): return {"n": 0}
    i = np.random.default_rng(7).integers(0, len(sm), (5000, len(sm))); bt = sm[i].sum(1) / cn[i].sum(1)
    return {"n": int(len(s)), "mean_bp": float(s["x"].mean()), "lb5": float(np.percentile(bt, 5)), "win": float((s["x"] > 0).mean())}


F_ = T[T["kind"] == "first"]
res = {"mode": "plant" if PLANT else "real", "days": int(T["di"].nunique()), "lookahead": [la_bad, la_n], "third_visits": int(len(P)), "first_touch_events": int(len(F_)),
       "primary_A30": st(P["A_30"].to_numpy(), P["di"].to_numpy()),
       "by_period": {p: st(g["A_30"].to_numpy(), g["di"].to_numpy()) for p, g in P.groupby("period")},
       "by_side": {("floor_call" if s > 0 else "ceiling_put"): st(g["A_30"].to_numpy(), g["di"].to_numpy()) for s, g in P.groupby("side")},
       "control_first_touch_A30": st(F_["A_30"].to_numpy(), F_["di"].to_numpy()),
       "control_random_30": st(P["rand_30"].to_numpy(), P["di"].to_numpy()), "A30_no_stop": st(P["A_30_nostop"].to_numpy(), P["di"].to_numpy()),
       "shown": {f"{nm}_{hd}": st(P[f"{nm}_{hd}"].astype(float).to_numpy(), P["di"].to_numpy()) for nm in ("A", "B", "B15", "B20") for hd in HOLDS},
       "break_trade_30": st(P["brk_30"].astype(float).to_numpy(), P["di"].to_numpy()),
       "stop_share_A30": None}
a = res["primary_A30"]; pp = res["by_period"]
res["pass"] = bool(a.get("n", 0) >= 100 and a["mean_bp"] >= 4 and a["lb5"] > 0 and a["mean_bp"] - res["control_first_touch_A30"].get("mean_bp", 99) >= 3
                   and a["mean_bp"] - res["control_random_30"].get("mean_bp", 99) >= 3 and all(pp.get(p, {}).get("mean_bp", -1) > 0 for p in ("2019_2020", "2022_2025")))
json.dump(res, open(os.path.join(OUT, "tt_plant.json" if PLANT else "tt_result.json"), "w"), indent=1)
print("written", res["mode"], "| days", res["days"], "| third visits", len(P), "| first touches", len(F_), "| look-ahead", la_bad, "of", la_n, flush=True)
