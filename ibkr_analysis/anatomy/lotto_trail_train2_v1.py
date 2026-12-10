#!/usr/bin/env python3
"""PREREG_2026-12-06_lotto-trailing-exit_v1.md: trailing exits (arm at A x entry traded through, sell at the next bar's LOW once a close falls g below the peak) on
the lottery tickets of lotto_train2_v2.py. Option bars START-labelled (bar sm covers sm..sm+1), whole cents. Writes lotto/trail_result_v1.json."""
import os, sys, json, time
import numpy as np, pandas as pd, pyarrow.dataset as pads
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
OUT = os.path.join(HERE, "lotto"); P = lambda *a: print(*a, flush=True); T00 = time.time()  # noqa: E731
B0, B1, C0, C1, COMM = 20220110, 20231229, 20240102, 20251119, 0.65
HALF = {20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703}
TK = pd.read_csv(os.path.join(OUT, "lotto_tickets_v2.csv")); TK = TK[TK["m"] == 10].drop(columns=["m", "hit", "touch", "sale", "usd"]).reset_index(drop=True)
HO.refuse(TK["date"].to_numpy(), "trail"); assert HO.keep(TK["date"].to_numpy()).all() and not TK.duplicated(["date", "T", "right"]).any()   # review 6
DS = {y: pads.dataset(os.path.join(L.MM, "in", "hf_spy_options", f"hf_spy_options_{y}.parquet")) for y in (2022, 2023, 2024, 2025)}
RULES = [(2, 30), (2, 50), (3, 30), (3, 50)]; recs, miss = [], 0                                                  # review 2: g in whole percent
for d, td in TK.groupby("date"):
    dd = pd.Timestamp(str(d)).date(); lm = 780 if d in HALF else 960
    tb = DS[dd.year].to_table(columns=["ts", "right", "strike", "high", "low", "close", "volume"], filter=pads.field("expiry") == dd).to_pandas()
    ny = tb["ts"].dt.tz_convert("America/New_York"); tb = tb[(ny.dt.date == dd).to_numpy()].copy(); ny = ny[tb.index]
    tb["sm"] = (ny.dt.hour * 60 + ny.dt.minute).to_numpy(); tb = tb[tb["sm"] <= lm - 1].sort_values("sm", kind="stable")
    assert not tb.duplicated(["right", "strike", "sm"]).any()                                                       # review 4
    for c_ in ("high", "low", "close"): tb[c_[0] + "c"] = np.round(tb[c_].to_numpy(float) * 100).astype(int)
    for _, t in td.iterrows():
        c = tb[(tb["right"] == t["right"]) & (np.isclose(tb["strike"], t["K"]))]; T = int(t["T"]); ec = int(round(t["entry"] * 100))
        e = c[(c["sm"] >= T) & (c["sm"] <= T + 4)]
        if not len(e) or int(e["hc"].iloc[0]) != ec: miss += 1; continue                                              # the entry bar is found again
        esm = int(e["sm"].iloc[0]); later = c[c["sm"] > esm]; sm, hc, lc, cc, vol = (later[k].to_numpy() for k in ("sm", "hc", "lc", "cc", "volume"))
        late = c[(c["sm"] >= lm - 10) & (c["sm"] <= lm - 1)]; late_c = int(late["lc"].iloc[-1]) if len(late) else None
        for A, G in RULES:
            armed, peak, sale_c, how, single, alt_c = False, 0, None, "late", False, None
            for i in range(len(sm)):
                if not armed and hc[i] >= A * ec + 1: armed = True
                if armed:
                    peak = max(peak, hc[i])
                    if 100 * cc[i] <= (100 - G) * peak:                                                    # decided at this bar's close (whole numbers, review 2)
                        nxt = [j for j in range(i + 1, len(sm)) if sm[i] < sm[j] <= sm[i] + 15]               # a later trade bar starting within 14 minutes of the decision
                        if nxt:
                            j = nxt[0]; sale_c, how = int(lc[j]), "trail"                                   # the next trade bar's LOW
                            single = bool(hc[j] == lc[j] or vol[j] <= 1)                                    # review 5: a fill on a single print, reported
                            if single:
                                nx2 = [k_ for k_ in range(j + 1, len(sm)) if sm[k_] <= sm[j] + 15]; alt_c = int(lc[nx2[0]]) if nx2 else (late_c if late_c is not None else 0)
                        break
            if sale_c is None:
                if late_c is not None: sale_c, how = late_c, ("armed_late" if armed else "late")
                else: sale_c, how = 0, ("armed_zero" if armed else "zero")
            sold = sale_c > 0; usd = (sale_c - ec) - COMM - (COMM if sold else 0.0); cost = ec + COMM
            ac = alt_c if single else sale_c; usd_alt = (ac - ec) - COMM - (COMM if ac > 0 else 0.0)
            recs.append(dict(t.to_dict(), A=A, g=G / 100.0, sale=sale_c / 100.0, how=how, usd=usd, cost=cost, single_print_fill=single, usd_single_print_next_low=usd_alt))
        hit2 = len(hc) and hc.max() >= 2 * ec + 1; s2 = 2 * ec if hit2 else (late_c if late_c is not None else 0)          # reference: fixed 2x (as the diagnostic)
        recs.append(dict(t.to_dict(), A=0, g=0, sale=s2 / 100.0, how="fixed2x", usd=(s2 - ec) - COMM - (COMM if s2 > 0 else 0.0), cost=ec + COMM))
        sb = int(hc.max()) if len(hc) else 0                                                                          # review 1: the hindsight best-price bound
        recs.append(dict(t.to_dict(), A=-1, g=0, sale=sb / 100.0, how="hindsight_best", usd=(sb - ec) - COMM - (COMM if sb > 0 else 0.0), cost=ec + COMM))
assert miss == 0, f"{miss} entry bars not found again"                                                                  # review 3: enforced before anything is written
X = pd.DataFrame(recs); X.to_csv(os.path.join(OUT, "trail_tickets_v1.csv"), index=False)
P(f"[trail] tickets {X[['date', 'T', 'right']].drop_duplicates().shape[0]}, entry bar not found again {miss} [{time.time() - T00:.0f}s]")


def cellstats(x, n=4000, seed=83):
    if not len(x): return {"days": 0}
    g = x.groupby("date"); du = g["usd"].sum(); dc = g["cost"].sum(); days = du.index.to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); tot = du.to_numpy()[i].sum(1); t = float(du.sum())
    return {"days": int(len(days)), "tickets": int(len(x)), "trail_sales": int((x["how"] == "trail").sum()), "trail_days": int(x[x["how"] == "trail"]["date"].nunique()),
            "total_usd": t, "ret_per_dollar": t / float(dc.sum()), "boot_share_positive": float((tot > 0).mean()), "best_day_usd": float(du.max()), "without_best_day": t - float(du.max()),
            "single_print_fills": int(x["single_print_fill"].fillna(False).astype(bool).sum()) if "single_print_fill" in x else 0,
            "ret_if_single_prints_sold_at_next_low": float(x["usd_single_print_next_low"].fillna(x["usd"]).sum() / dc.sum()) if "usd_single_print_next_low" in x else None}


DT = ("ALL", "FOMC", "VIX25", "GAP", "DIPNEXT", "FAST"); B = X[(X["date"] >= B0) & (X["date"] <= B1)]; C = X[(X["date"] >= C0) & (X["date"] <= C1)]
out = {"entry_not_found": miss, "build": {}, "check": {}, "reference_fixed2x": {}}
for A, G in RULES:                                                                                             # G in whole percent (Amendment 1)
    for T in (600, 780):
        for dt_ in DT: out["build"][f"A{A}_g{G}_T{T}_{dt_}"] = cellstats(B[(B["A"] == A) & np.isclose(B["g"], G / 100.0) & (B["T"] == T) & B[dt_]])
out["reference_hindsight_best"] = {}
for T in (600, 780):
    for dt_ in DT:
        out["reference_fixed2x"][f"T{T}_{dt_}"] = {"build": cellstats(B[(B["A"] == 0) & (B["T"] == T) & B[dt_]]), "check": cellstats(C[(C["A"] == 0) & (C["T"] == T) & C[dt_]])}
        out["reference_hindsight_best"][f"T{T}_{dt_}"] = {"build": cellstats(B[(B["A"] == -1) & (B["T"] == T) & B[dt_]]), "check": cellstats(C[(C["A"] == -1) & (C["T"] == T) & C[dt_]])}
ok = [k for k, v in out["build"].items() if v.get("days", 0) >= 15]; best = max(ok, key=lambda k: out["build"][k]["ret_per_dollar"]); out["chosen"] = best
p = best.split("_"); A_, g_, T_, dt_ = int(p[0][1:]), int(p[1][1:]) / 100.0, int(p[2][1:]), p[3]
cc = C[(C["A"] == A_) & np.isclose(C["g"], g_) & (C["T"] == T_) & C[dt_]]; out["check"][best] = cellstats(cc)
out["check"]["by_year"] = {str(y): cellstats(gg) for y, gg in cc.groupby(cc["date"] // 10000)}
c = out["check"][best]; out["PASS"] = bool(c.get("ret_per_dollar", -1) > 0 and c.get("trail_days", 0) >= 2)
json.dump(out, open(os.path.join(OUT, "trail_result_v1.json"), "w"), indent=1, default=float); P(json.dumps({k: out[k] for k in ("chosen", "PASS")}, default=float))
