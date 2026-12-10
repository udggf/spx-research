#!/usr/bin/env python3
"""PREREG_2026-12-06_lotto-tickets_v1.md: cheap same-day SPY tickets (1-5 cents) at 10:00 / 13:00, bought at the minute's HIGH, sold at a 10x / 20x limit or the
15:50-15:59 low, by day type. Option bars START-labelled (bar sm covers sm..sm+1); SPY bars END-labelled (bar m ends at m). Build 2022-2023, check 2024 - 19 Nov 2025.
Writes lotto/lotto_tickets_v1.csv and lotto/lotto_result_v1.json."""
import os, sys, json, time
import numpy as np, pandas as pd, pyarrow.dataset as pads
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
OUT = os.path.join(HERE, "lotto"); os.makedirs(OUT, exist_ok=True); P = lambda *a: print(*a, flush=True); T00 = time.time()  # noqa: E731
B0, B1, C0, C1 = 20220110, 20231229, 20240102, 20251119; TIMES, MULTS, COMM = (600, 780), (10, 20), 0.65
spy = L.load_rth("SPY", cols=("open", "close"), first="2022-01", last="2025-11"); spy["di"] = L.date_int(spy["date"])
spy = spy[HO.keep(spy["di"].to_numpy()) & (spy["di"] >= B0) & (spy["di"] <= C1)]; HO.refuse(spy["di"].to_numpy(), "lotto bars")
DAYS = sorted(spy["di"].unique()); CL = spy.set_index(["di", "m"])["close"]; OP = spy.set_index(["di", "m"])["open"]
LASTM = spy.groupby("di")["m"].max().to_dict(); DCLOSE = spy.groupby("di")["close"].last()
PREVC = {int(b): float(DCLOSE[a]) for a, b in zip(DAYS[:-1], DAYS[1:])}                                              # no 2021 file is opened: the first day has no gap value
VX = pd.read_csv(os.path.join(L.MM, "oos", "VIX_History_ext.csv")); VX["di"] = pd.to_datetime(VX["DATE"], format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(np.int64)
VX = VX.drop_duplicates("di").sort_values("di").set_index("di")["CLOSE"]
CAL = json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json"))); FOMC = {int(x.replace("-", "")) for x in CAL["fomc"]}
PL = json.load(open(os.path.expanduser("~/dipq/plan.json"))); SIG = sorted({int(v["date"].replace("-", "")) for v in PL.values() if v["fund"] == "SPY"})
DIPNEXT = {int(DAYS[DAYS.index(s) + 1]) for s in SIG if s in DAYS and DAYS.index(s) + 1 < len(DAYS)}


def flags(d):
    o1 = OP.get((d, 571), np.nan); pc = PREVC.get(d, np.nan); v = VX[VX.index < d]
    return {"ALL": True, "FOMC": d in FOMC, "VIX25": bool(len(v) and v.iloc[-1] >= 25), "GAP": bool(np.isfinite(o1) and np.isfinite(pc) and abs(o1 / pc - 1) >= 0.01),
            "DIPNEXT": d in DIPNEXT}


# FAST (owner 6 Dec: "we can predict volatility, why not use it on those tickets"): today's realised movement from the 09:31 close to T, at least 1.5 x its median at
# the same T over the previous 20 sessions (known at T; module 1-3's switch definition with a fixed 1.5 multiple)
PIV = spy.pivot(index="di", columns="m", values="close").reindex(index=DAYS, columns=range(571, 961)).ffill(axis=1).to_numpy(float)
LR2 = np.nan_to_num(np.diff(np.log(PIV), axis=1) ** 2); RVM = np.concatenate([np.full((len(DAYS), 1), np.nan), np.sqrt(np.cumsum(LR2, axis=1))], axis=1)
DIX = {int(d): i for i, d in enumerate(DAYS)}


def fast(d, T):
    i = DIX[d]; j = T - 571
    if i < 20: return False
    ref = np.nanmedian(RVM[i - 20:i, j]); return bool(np.isfinite(ref) and ref > 0 and RVM[i, j] >= 1.5 * ref)


DS = {y: pads.dataset(os.path.join(L.MM, "in", "hf_spy_options", f"hf_spy_options_{y}.parquet")) for y in (2022, 2023, 2024, 2025)}
rows, la_bad, la_n = [], 0, 0; rng = np.random.default_rng(9)
for d in DAYS:
    dd = pd.Timestamp(str(d)).date(); tb = DS[dd.year].to_table(columns=["ts", "right", "strike", "high", "low", "close"], filter=pads.field("expiry") == dd).to_pandas()
    if not len(tb): continue
    ny = tb["ts"].dt.tz_convert("America/New_York"); tb = tb[(ny.dt.date == dd).to_numpy()].copy(); ny = ny[tb.index]
    tb["sm"] = (ny.dt.hour * 60 + ny.dt.minute).to_numpy(); tb = tb.sort_values("sm"); lm = int(LASTM[d]); fl = flags(d)
    for T in TIMES:
        if T >= lm: continue
        spot = CL.get((d, T), np.nan)
        if not np.isfinite(spot): continue
        for R in ("C", "P"):
            g = tb[tb["right"] == R]

            def pick(gg):
                rec_ = gg[(gg["sm"] >= T - 10) & (gg["sm"] <= T - 1)].groupby("strike")["close"].last()      # bars ending by T
                rec_ = rec_[(rec_ >= 0.01) & (rec_ <= 0.05)]; rec_ = rec_[rec_.index > spot] if R == "C" else rec_[rec_.index < spot]
                return None if not len(rec_) else float(rec_.index.min() if R == "C" else rec_.index.max())
            K = pick(g)
            if np.random.default_rng(d * 10 + T // 60).random() < 0.05:                                  # look-ahead test on about 5% of tickets: bars from T on removed
                la_n += 1; la_bad += int(pick(g[g["sm"] <= T - 1]) != K)
            if K is None: continue
            c = g[g["strike"] == K]; e = c[(c["sm"] >= T) & (c["sm"] <= T + 4)]
            if not len(e): continue
            esm = int(e["sm"].iloc[0]); entry = float(e["high"].iloc[0]); later = c[c["sm"] > esm]
            mx = float(later["high"].max() / entry) if len(later) else 0.0
            late = c[(c["sm"] >= lm - 10) & (c["sm"] <= lm - 1)]
            for m_ in MULTS:
                if mx >= m_: sale, sold, hit = m_ * entry, True, True
                elif len(late): sale, sold, hit = float(late["low"].iloc[-1]), True, False
                else: sale, sold, hit = 0.0, False, False
                usd = 100.0 * (sale - entry) - COMM - (COMM if sold else 0.0); cost = 100.0 * entry + COMM
                rows.append(dict(date=d, T=T, right=R, K=K, spot=spot, entry=entry, m=m_, hit=hit, sale=sale, usd=usd, cost=cost, max_mult=mx, FAST=fast(d, T), **fl))
X = pd.DataFrame(rows); X.to_csv(os.path.join(OUT, "lotto_tickets_v1.csv"), index=False); assert la_bad == 0, f"look-ahead test failed on {la_bad}"
P(f"[lotto] tickets {len(X) // 2}, days {X['date'].nunique()}, look-ahead test {la_n} checked 0 changed [{time.time() - T00:.0f}s]")


def cellstats(x, n=4000, seed=81):
    if not len(x): return {"days": 0}
    g = x.groupby("date"); du = g["usd"].sum(); dc = g["cost"].sum(); days = du.index.to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); tot = du.to_numpy()[i].sum(1)
    t = float(du.sum())
    return {"days": int(len(days)), "tickets": int(len(x)), "hits": int(x["hit"].sum()), "hit_days": int(x[x["hit"]]["date"].nunique()),
            "total_usd": t, "total_cost": float(dc.sum()), "ret_per_dollar": t / float(dc.sum()), "boot_share_positive": float((tot > 0).mean()),
            "best_day_usd": float(du.max()), "median_entry": float(x["entry"].median())}


B = X[(X["date"] >= B0) & (X["date"] <= B1)]; C = X[(X["date"] >= C0) & (X["date"] <= C1)]
out = {"tickets_build": int(len(B) // 2), "tickets_check": int(len(C) // 2), "hit_table_build": {}, "build": {}, "check": {}}
for T in TIMES:
    b = B[(B["T"] == T) & (B["m"] == 10)]; out["hit_table_build"][str(T)] = {f">={k}x": float((b["max_mult"] >= k).mean()) for k in (2, 5, 10, 20, 50, 100)}
for T in TIMES:
    for m_ in MULTS:
        for dt_ in ("ALL", "FOMC", "VIX25", "GAP", "DIPNEXT", "FAST"):
            out["build"][f"T{T}_m{m_}_{dt_}"] = cellstats(B[(B["T"] == T) & (B["m"] == m_) & B[dt_]])
ok = [k for k, v in out["build"].items() if v.get("days", 0) >= 15]
best = max(ok, key=lambda k: out["build"][k]["ret_per_dollar"]); out["chosen"] = best
T_, m_, dt_ = int(best.split("_")[0][1:]), int(best.split("_")[1][1:]), best.split("_")[2]
cc = C[(C["T"] == T_) & (C["m"] == m_) & C[dt_]]; out["check"][best] = cellstats(cc)
out["check"]["by_year"] = {str(y): cellstats(g) for y, g in cc.groupby(cc["date"] // 10000)}
c = out["check"][best]; out["PASS"] = bool(c.get("ret_per_dollar", -1) > 0 and c.get("hit_days", 0) >= 2)
json.dump(out, open(os.path.join(OUT, "lotto_result_v1.json"), "w"), indent=1, default=float); P(json.dumps({k: out[k] for k in ("chosen", "PASS")}, default=float))
