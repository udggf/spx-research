#!/usr/bin/env python3
"""PREREG_2026-12-06_release-fade-gamma_v1.md: fade the release-day morning move (call after a down move, put after an up move), SPXW same-day ATM, 09:37 ask ->
10:06 bid; primary = down moves with previous-session GEX > 0 and VIX > 18. Quote code from rdf_train2_v1 (reviewed). Writes rfg_result_v1.json."""
import os, sys, json
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rdf_train2_v1 as D
H = os.path.expanduser("~")
G = pd.read_csv(os.path.join(H, "mm", "in", "squeezemetrics_dix_gex.csv")); GEX = dict(zip(G.date.astype(str).str[:10], G.gex.astype(float)))
V = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_History_ext.csv")); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); VIX = dict(zip(V.d, V.CLOSE.astype(float)))
if __name__ == "__main__":
    rel = [x for x in D.DAYS[1:] if x in D.EVT["CPI"] or x in D.EVT["NFP"]]; need = sorted(set(rel) | {D.PREV[x] for x in rel})
    with Pool(4) as p: R = {r["date"]: r for r in p.map(D.one, need)}
    rows, drop = [], {}
    cnt = lambda k: drop.__setitem__(k, drop.get(k, 0) + 1)                                         # noqa: E731
    for x in rel:
        d = D.PREV[x]
        if x in D.HALF or d in D.HALF: cnt("half"); continue
        if D.np.busday_count(d, x, holidays=D.NYSE_HOL) > 1: cnt("gap"); continue
        c0, m0 = R[d].get("close"), R[x].get("morning")
        if c0 is None or m0 is None or m0 == c0: cnt("no_level_or_move"); continue
        down = m0 < c0; cp = "C" if down else "P"; tr = R[x].get("trade", {}).get(cp)
        if tr is None: cnt("no_entry"); continue
        g, v = GEX.get(d), VIX.get(d); row = dict(x=x, down=down, gex_pos=bool(g is not None and g > 0), vix18=bool(v is not None and v > 18), move_pct=(m0 / c0 - 1) * 100)
        for xn in ("X1006", "X1036"):
            b = tr[xn]; row[xn] = np.nan if b is None else (b - tr["ask"] - D.COMM) / tr["ask"] * 100
            if b is None: cnt(xn + "_no_exit")
        rows.append(row)
    T = pd.DataFrame(rows); out = dict(drops=drop, releases=int(len(T)))
    miss = [r["x"] for r in rows if GEX.get(D.PREV[r["x"]]) is None or VIX.get(D.PREV[r["x"]]) is None]; out["missing_gex_or_vix"] = miss   # review must-fix
    assert not miss, f"GEX / VIX missing for {miss}"
    for nm, m in (("PRIMARY_down_gexpos_vix18", T.down & T.gex_pos & T.vix18), ("all_fades", T.down | ~T.down), ("down_fades", T.down), ("up_fades", ~T.down),
                  ("down_gexpos", T.down & T.gex_pos), ("down_vix18", T.down & T.vix18)):
        out[nm] = {xn: D.st(T[m][xn]) for xn in ("X1006", "X1036")}; out[nm]["by_year"] = {y: [int(g.X1006.notna().sum()), round(float(g.X1006.mean()), 1)] for y, g in T[m].groupby(T[m].x.str[:4])}
    p = out["PRIMARY_down_gexpos_vix18"]["X1006"]
    out["PASS"] = bool(p.get("n", 0) >= 10 and p.get("mean", -1) > 0 and p.get("without_best_3", -1) > 0)
    json.dump(out, open(os.path.join(HERE, "rfg_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
