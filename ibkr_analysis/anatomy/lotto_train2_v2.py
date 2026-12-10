#!/usr/bin/env python3
"""PREREG_2026-12-06_lotto-tickets_v1.md (+ Amendments 1-2): cheap same-day SPY tickets (1-5 cents) at 10:00 / 13:00, bought at the minute's HIGH, sold at a 10x / 20x
limit only when a later bar TRADES THROUGH it (high >= target + 1 cent, whole cents), otherwise at the low of the last bar of the session's final 10 minutes, by day type.
Option bars START-labelled (bar sm covers sm..sm+1); SPY bars END-labelled. Build 2022-2023, check 2024 - 19 Nov 2025. Writes lotto/lotto_*_v2.*"""
import os, sys, json, time
import numpy as np, pandas as pd, pyarrow.dataset as pads
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
OUT = os.path.join(HERE, "lotto"); os.makedirs(OUT, exist_ok=True); P = lambda *a: print(*a, flush=True); T00 = time.time()  # noqa: E731
B0, B1, C0, C1 = 20220110, 20231229, 20240102, 20251119; TIMES, MULTS, COMM = (600, 780), (10, 20), 0.65
HALF = {20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703}                                      # review 3: 13:00 closes in range
spy = L.load_rth("SPY", cols=("open", "close"), first="2022-01", last="2025-11"); spy["di"] = L.date_int(spy["date"])
spy = spy[HO.keep(spy["di"].to_numpy()) & (spy["di"] >= B0) & (spy["di"] <= C1)]; HO.refuse(spy["di"].to_numpy(), "lotto bars")
spy = spy[~(spy["di"].isin(HALF) & (spy["m"] > 780))]                                                             # no post-close bars on half days
DAYS = sorted(int(x) for x in spy["di"].unique()); CL = spy.set_index(["di", "m"])["close"]; OP = spy.set_index(["di", "m"])["open"]
LASTM = {d: (780 if d in HALF else 960) for d in DAYS}; DCLOSE = spy.groupby("di")["close"].last()
assert all(int(spy[spy["di"] == d]["m"].max()) >= LASTM[d] - 1 for d in DAYS[:50]), "session end missing"
PREVC = {int(b): float(DCLOSE[a]) for a, b in zip(DAYS[:-1], DAYS[1:])}                                            # no 2021 file is opened: the first day has no gap value
VX = pd.read_csv(os.path.join(L.MM, "oos", "VIX_History_ext.csv")); VX["di"] = pd.to_datetime(VX["DATE"], format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(np.int64)
VX = VX.drop_duplicates("di").sort_values("di").set_index("di")["CLOSE"]
CAL = json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json"))); FOMC = {int(x.replace("-", "")) for x in CAL["fomc"]} - {20250822}   # review 1: Jackson Hole
assert len([x for x in FOMC if 20220101 <= x <= 20251231]) == 32, "FOMC decision days 2022-2025 are not 32"
PL = json.load(open(os.path.expanduser("~/dipq/plan.json"))); SIG = sorted({int(v["date"].replace("-", "")) for v in PL.values() if v["fund"] == "SPY"})
DIPNEXT = {int(DAYS[DAYS.index(s) + 1]) for s in SIG if s in DAYS and DAYS.index(s) + 1 < len(DAYS)}
PIV = spy.pivot(index="di", columns="m", values="close").reindex(index=DAYS, columns=range(571, 961)).ffill(axis=1).to_numpy(float)
LR2 = np.nan_to_num(np.diff(np.log(PIV), axis=1) ** 2); RVM = np.concatenate([np.full((len(DAYS), 1), np.nan), np.sqrt(np.cumsum(LR2, axis=1))], axis=1)
DIX = {d: i for i, d in enumerate(DAYS)}


def fast(d, T):
    i = DIX[d]; j = T - 571
    if i < 20: return False
    ref = np.nanmedian(RVM[i - 20:i, j]); return bool(np.isfinite(ref) and ref > 0 and RVM[i, j] >= 1.5 * ref)


def flags(d, T):
    o1 = OP.get((d, 571), np.nan); pc = PREVC.get(d, np.nan); v = VX[VX.index < d]
    return {"ALL": True, "FOMC": d in FOMC, "VIX25": bool(len(v) and v.iloc[-1] >= 25), "GAP": bool(np.isfinite(o1) and np.isfinite(pc) and abs(o1 / pc - 1) >= 0.01),
            "DIPNEXT": d in DIPNEXT, "FAST": fast(d, T)}


def pick(gg, T, spot, R):
    """Strike: OTM, nearest the money, last trade 1-5 whole cents in the bars starting T-10 .. T-1 (ending by T)."""
    rec = gg[(gg["sm"] >= T - 10) & (gg["sm"] <= T - 1)].groupby("strike")["cc"].last(); rec = rec[(rec >= 1) & (rec <= 5)]
    rec = rec[rec.index > spot] if R == "C" else rec[rec.index < spot]
    return None if not len(rec) else float(rec.index.min() if R == "C" else rec.index.max())


DS = {y: pads.dataset(os.path.join(L.MM, "in", "hf_spy_options", f"hf_spy_options_{y}.parquet")) for y in (2022, 2023, 2024, 2025)}
rows, miss, hits_dump, la_bad, la_n = [], [], [], 0, 0; rng = np.random.default_rng(9)
for d in DAYS:
    dd = pd.Timestamp(str(d)).date(); tb = DS[dd.year].to_table(columns=["ts", "right", "strike", "high", "low", "close", "volume"], filter=pads.field("expiry") == dd).to_pandas()
    if not len(tb): continue
    ny = tb["ts"].dt.tz_convert("America/New_York"); tb = tb[(ny.dt.date == dd).to_numpy()].copy(); ny = ny[tb.index]
    tb["sm"] = (ny.dt.hour * 60 + ny.dt.minute).to_numpy(); lm = LASTM[d]; tb = tb[tb["sm"] <= lm - 1].sort_values("sm", kind="stable")   # review 2: nothing after the close
    for c_ in ("high", "low", "close"): tb[c_[0] + "c"] = np.round(tb[c_].to_numpy(float) * 100).astype(int)                        # whole cents (review 2, 5)
    tb = tb.rename(columns={"hc": "hc", "lc": "lc", "cc": "cc"})
    for T in TIMES:
        if T >= lm: continue
        spot = CL.get((d, T), np.nan)
        if not np.isfinite(spot): continue
        fl = flags(d, T)
        for R in ("C", "P"):
            g = tb[tb["right"] == R]; K = pick(g, T, spot, R)
            # review 4: a test that can fail - every bar from T on gets random 1-5 cent prices and fake strikes are added at minute T; the pick must not change
            la_n += 1; fake = g.copy(); late_ = fake["sm"] >= T; fake.loc[late_, "cc"] = rng.integers(1, 6, int(late_.sum()))
            extra = pd.DataFrame({"right": R, "strike": spot + (np.arange(1, 6) * 0.37 if R == "C" else -np.arange(1, 6) * 0.37), "sm": T, "cc": rng.integers(1, 6, 5)})
            la_bad += int(pick(pd.concat([fake, extra], ignore_index=True), T, spot, R) != K)
            if K is None: continue
            c = g[g["strike"] == K]; e = c[(c["sm"] >= T) & (c["sm"] <= T + 4)]
            if not len(e): miss.append(dict(date=d, T=T, right=R, **fl)); continue
            esm = int(e["sm"].iloc[0]); assert T <= esm <= T + 4; ec = int(e["hc"].iloc[0]); entry = ec / 100.0
            later = c[(c["sm"] > esm) & (c["sm"] <= lm - 1)]; mxc = int(later["hc"].max()) if len(later) else 0
            late = c[(c["sm"] >= lm - 10) & (c["sm"] <= lm - 1)]
            for m_ in MULTS:
                hit = mxc >= m_ * ec + 1; touch = mxc >= m_ * ec                                                  # trade-through (registered) and touch (reported)
                if hit:
                    sale, sold = m_ * entry, True; hb = later[later["hc"] >= m_ * ec + 1].iloc[0]
                    hits_dump.append(dict(date=d, T=T, right=R, K=K, m=m_, entry=entry, hit_sm=int(hb["sm"]), hit_high=float(hb["high"]), hit_close=float(hb["close"]),
                                          hit_volume=float(hb["volume"]), spy_at_hit=float(CL.get((d, int(hb["sm"]) + 1), np.nan))))
                elif len(late): sale, sold = float(late["lc"].iloc[-1]) / 100.0, True
                else: sale, sold = 0.0, False
                usd = 100.0 * (sale - entry) - COMM - (COMM if sold else 0.0); cost = 100.0 * entry + COMM
                rows.append(dict(date=d, T=T, right=R, K=K, spot=spot, entry=entry, m=m_, hit=hit, touch=touch, sale=sale, usd=usd, cost=cost, max_mult=mxc / max(ec, 1), **fl))
assert la_bad == 0, f"look-ahead test failed on {la_bad} of {la_n}"                                                     # before anything is written (review 4)
X = pd.DataFrame(rows); X.to_csv(os.path.join(OUT, "lotto_tickets_v2.csv"), index=False); pd.DataFrame(hits_dump).to_csv(os.path.join(OUT, "lotto_hits_v2.csv"), index=False)
MS = pd.DataFrame(miss); P(f"[lotto v2] tickets {len(X) // 2}, days {X['date'].nunique()}, picked strikes with no entry print {len(MS)}, look-ahead test {la_n} changed 0 [{time.time() - T00:.0f}s]")


def cellstats(x, n=4000, seed=81):
    if not len(x): return {"days": 0}
    g = x.groupby("date"); du = g["usd"].sum(); dc = g["cost"].sum(); days = du.index.to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); tot = du.to_numpy()[i].sum(1); t = float(du.sum())
    return {"days": int(len(days)), "tickets": int(len(x)), "hits": int(x["hit"].sum()), "hit_days": int(x[x["hit"]]["date"].nunique()), "touch_hits": int(x["touch"].sum()),
            "total_usd": t, "total_cost": float(dc.sum()), "ret_per_dollar": t / float(dc.sum()), "boot_share_positive": float((tot > 0).mean()),
            "best_day_usd": float(du.max()), "best_day_share": float(du.max() / t) if t > 0 else None, "total_without_best_day": t - float(du.max()),
            "median_entry": float(x["entry"].median())}


def misses(sub, T, dt_):
    return int(((sub["T"] == T) & sub[dt_]).sum()) if len(sub) else 0


B = X[(X["date"] >= B0) & (X["date"] <= B1)]; C = X[(X["date"] >= C0) & (X["date"] <= C1)]
MB = MS[(MS["date"] >= B0) & (MS["date"] <= B1)] if len(MS) else MS; MC = MS[(MS["date"] >= C0) & (MS["date"] <= C1)] if len(MS) else MS
out = {"tickets_build": int(len(B) // 2), "tickets_check": int(len(C) // 2), "hit_table_build": {}, "build": {}, "check": {}}
for T in TIMES:
    b = B[(B["T"] == T) & (B["m"] == 10)]; out["hit_table_build"][str(T)] = {f">={k}x": float((b["max_mult"] >= k).mean()) for k in (2, 5, 10, 20, 50, 100)}
DT = ("ALL", "FOMC", "VIX25", "GAP", "DIPNEXT", "FAST")
for T in TIMES:
    for m_ in MULTS:
        for dt_ in DT:
            s = cellstats(B[(B["T"] == T) & (B["m"] == m_) & B[dt_]]); s["no_entry_print"] = misses(MB, T, dt_); out["build"][f"T{T}_m{m_}_{dt_}"] = s
ok = [k for k, v in out["build"].items() if v.get("days", 0) >= 15]
best = max(ok, key=lambda k: out["build"][k]["ret_per_dollar"]); out["chosen"] = best
T_, m_, dt_ = int(best.split("_")[0][1:]), int(best.split("_")[1][1:]), best.split("_")[2]
cc = C[(C["T"] == T_) & (C["m"] == m_) & C[dt_]]; out["check"][best] = cellstats(cc); out["check"][best]["no_entry_print"] = misses(MC, T_, dt_)
out["check"]["by_year"] = {str(y): cellstats(g) for y, g in cc.groupby(cc["date"] // 10000)}
c = out["check"][best]; out["PASS"] = bool(c.get("ret_per_dollar", -1) > 0 and c.get("hit_days", 0) >= 2)
json.dump(out, open(os.path.join(OUT, "lotto_result_v2.json"), "w"), indent=1, default=float); P(json.dumps({k: out[k] for k in ("chosen", "PASS")}, default=float))
