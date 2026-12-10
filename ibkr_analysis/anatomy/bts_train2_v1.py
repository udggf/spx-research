#!/usr/bin/env python3
"""PREREG_2026-12-08_big-tech-put-lead-stress-checks_v1.md: six checks on the filed RSI-down puts split by the big-tech vote. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import hov_train2_v1 as O
RES = os.path.join(HERE, "bts_result_v1.json")

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T = pd.read_csv(os.path.join(HERE, "bho_trades_v1.csv")); T = T[(T.cp == "P") & (T.d >= 20190101) & np.isfinite(T.ITM)].reset_index(drop=True); HO.refuse(T.d.to_numpy(), "big tech stress")
    CUTS = json.load(open(os.path.join(HERE, "hov_result_v1.json")))["cuts_build"]; cb, cq = CUTS["biggest 7 stocks minus SPY, last hour"], CUTS["QQQ minus SPY, last hour"]; FOMC = {int(x.replace("-", "")) for x in json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json")))["fomc"]}
    for c in ("spy", "qqq") + tuple("s_" + s for s in O.BIG): T[c] = np.nan
    for p in ("check", "build"):
        lo, hi = (20190102, 20201222) if p == "check" else (20220110, 20251119); m = ((T.d >= lo) & (T.d <= hi)).to_numpy(); D = T.loc[m, ["d", "t"]].drop_duplicates().sort_values(["d", "t"]).reset_index(drop=True); h1, op = O.measures(D, V.PERIODS[p])
        D["spy"] = h1["SPY"]; D["qqq"] = h1["QQQ"] - h1["SPY"]
        for s in O.BIG: D["s_" + s] = h1[s]
        J = T.loc[m, ["d", "t"]].merge(D, on=["d", "t"], how="left")
        for c in D.columns[2:]: T.loc[m, c] = J[c].to_numpy()
    T = T[np.isfinite(T.qqq) & np.isfinite(T[["s_" + s for s in O.BIG]]).all(axis=1)].reset_index(drop=True); r = T.ITM.to_numpy(); y = (T.d // 10000).to_numpy()
    def big(leave=None): return np.mean([T["s_" + s].to_numpy() for s in O.BIG if s != leave], axis=0) - T.spy.to_numpy()
    def small(b, lo=cb[0]): return 0.5 * (b > cb[1]) - 0.25 * (b < lo) - 0.25 * (T.qqq.to_numpy() < cq[0])
    def gap(s, m=None):
        m = np.ones(len(r), bool) if m is None else m; a, b = r[m & (s < -1e-9)], r[m & (s >= -1e-9)]; return float(a.mean() - b.mean()) if len(a) and len(b) else float("nan")
    b7 = big(); s0 = small(b7); G = gap(s0); out = dict(puts=int(len(T)), lagging=int((s0 < -1e-9).sum()), G=round(G, 2), mean_lagging=round(float(r[s0 < -1e-9].mean()), 2), mean_rest=round(float(r[s0 >= -1e-9].mean()), 2))
    rng = np.random.default_rng(20261208); per = T.per.to_numpy(); idx = [np.where(per == p)[0] for p in np.unique(per)]; cnt = 0
    for _ in range(10000):
        s = s0.copy()
        for ix in idx: s[ix] = s0[rng.permutation(ix)]
        cnt += gap(s) >= G
    p = (cnt + 1) / 10001; out["1_chance"] = dict(p=round(p, 4), beyond_one_look=bool(p <= 0.05), beyond_the_search=bool(p <= 0.05 / 14))
    q = np.quantile(b7, [1 / 3, 2 / 3]); dose = [round(float(r[b7 < q[0]].mean()), 2), round(float(r[(b7 >= q[0]) & (b7 <= q[1])].mean()), 2), round(float(r[b7 > q[1]].mean()), 2)]; out["2_dose"] = dict(most_lagging=dose[0], middle=dose[1], most_leading=dose[2], n=[int((b7 < q[0]).sum()), int(((b7 >= q[0]) & (b7 <= q[1])).sum()), int((b7 > q[1]).sum())], passes=bool(dose[0] > dose[1] > dose[2]))
    loo = {s: round(gap(small(big(s))), 2) for s in O.BIG}; out["3_one_stock"] = dict(gaps=loo, passes=bool(all(v > 0 and v >= G / 2 for v in loo.values())))
    nf = ~np.isin(T.d.to_numpy(), list(FOMC)); gf = gap(s0, nf); out["4_fed"] = dict(fed_day_puts=int((~nf).sum()), gap_without=round(gf, 2), mean_lagging_without=round(float(r[nf & (s0 < -1e-9)].mean()), 2), passes=bool(gf > 0 and gf >= G / 2))
    gh, gd = gap(small(b7, cb[0] / 2)), gap(small(b7, cb[0] * 2)); out["5_cut"] = dict(half=round(gh, 2), double=round(gd, 2), n_half=int((small(b7, cb[0] / 2) < -1e-9).sum()), n_double=int((small(b7, cb[0] * 2) < -1e-9).sum()), passes=bool(gh > 0 and gd > 0))
    yr = {}
    for Y in range(2019, 2026):
        m = y == Y; a, b = int((m & (s0 < -1e-9)).sum()), int((m & (s0 >= -1e-9)).sum())
        if a >= 8 and b >= 8: yr[Y] = (a, b, round(gap(s0, m), 1))
    pos = sum(v[2] > 0 for v in yr.values()); out["6_years"] = dict(years=yr, positive=int(pos), counted=len(yr), passes=bool(len(yr) >= 3 and pos >= len(yr) - 1))
    ok = all(out[k]["passes"] for k in ("2_dose", "3_one_stock", "4_fed", "5_cut", "6_years")) and out["1_chance"]["beyond_one_look"]; out["reading"] = ("SURVIVES THE STRESS" + (", BEYOND THE SEARCH" if out["1_chance"]["beyond_the_search"] else ", not beyond the search")) if ok else "FAILED: " + ", ".join(k for k in ("2_dose", "3_one_stock", "4_fed", "5_cut", "6_years") if not out[k]["passes"]) + ("" if out["1_chance"]["beyond_one_look"] else ", 1_chance")
    for k, v in out.items(): print(k, v)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
