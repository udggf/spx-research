#!/usr/bin/env python3
"""PREREG_2026-12-04_learned-wick-check-and-reentry_v1.md, section 8 steps 1-2 (count-only dry run + truncation test). NO outcome.
Modes: dry   -> lw_out/lw_dry_v1.json (rows, NaN shares, push moments, N6 coverage and power, planted-effect c, FOMC dates)
       trunc -> lw_out/lw_trunc_v1.json (500 rows recomputed on data cut at the decision minute; must be identical)"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
import lw_features_train2_v1 as LF
OUT = LF.OUT; MODE = sys.argv[1] if len(sys.argv) > 1 else "dry"; SEED = 20261204
FOLDS = [(1, 20181101, 20191231), (2, 20200101, 20201231), (3, 20220101, 20221231), (4, 20230101, 20231231), (5, 20240101, 20241231), (6, 20250101, 20251119)]
COLS = json.load(open(os.path.join(OUT, "lw_columns.json")))


def fold_of(di):
    f = np.zeros(len(di), int)
    for k, a, b in FOLDS: f[(di >= a) & (di <= b)] = k
    return f


if MODE == "dry":
    rep = {"rows": {}, "nan_by_block_fold": {}}
    for sym in LF.SYMS:
        F = pd.read_parquet(os.path.join(OUT, f"feat_{sym}.parquet")); F["fold"] = fold_of(F["di"].to_numpy())
        rep["rows"][sym] = {str(k): int(v) for k, v in F["fold"].value_counts().sort_index().items()}
        rep["nan_by_block_fold"][sym] = {blk: {str(k): round(float(g[COLS[blk]].isna().mean().mean()), 4) for k, g in F.groupby("fold")} for blk in ("B0", "B1", "B2")}
        if sym == "SPY": FS = F
    pm = LC.push_moments("SPY"); rep["spy_push_moments"] = int(len(pm)); assert len(pm) == 27070, len(pm)
    j = pm.merge(FS[["di", "m"]].assign(has=1), on=["di", "m"], how="left"); rep["push_with_feature_row"] = int(j["has"].fillna(0).sum())
    g6 = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); net = g6["result_c"] - 9.0
    key6 = pd.MultiIndex.from_arrays([g6["date"], (np.minimum(g6["tm"], 925) // 5) * 5]); have = key6.isin(pd.MultiIndex.from_arrays([FS["di"], FS["m"]]))
    on_grid = g6["tm"].isin(LF.DEC).to_numpy() & have; scored = (g6["tm"] >= 590).to_numpy() & have
    rep["n6"] = {"n": int(len(g6)), "share_scored": round(float(scored.mean()), 4), "share_on_grid": round(float(on_grid.mean()), 4),
                 "sd_result_c": round(float(net.std()), 2), "detectable_gap_c": round(float(2.5 * net.std() * np.sqrt(1 / 136 + 1 / 771)), 2)}
    x = pm.merge(FS[["di", "m", "b2_m5_0_uw", "b2_m5_0_lw"]], on=["di", "m"]); ag = np.where(x["s"] > 0, x["b2_m5_0_uw"], x["b2_m5_0_lw"]); ot = np.where(x["s"] > 0, x["b2_m5_0_lw"], x["b2_m5_0_uw"])
    shares = {round(c, 2): float(((ag >= c) & (ag > ot)).mean()) for c in np.arange(0.20, 0.601, 0.05)}
    rep["planted_c_shares"] = {str(k): round(v, 4) for k, v in shares.items()}; rep["planted_c"] = min(shares, key=lambda c: abs(shares[c] - 0.17))
    rep["fomc_dates_in_range"] = sorted(d for d in LF.FOMC if 20181101 <= d <= 20251119)
    rep["mirror_check"] = json.load(open(os.path.join(OUT, "feat_report.json"))).get("mirror_check")
    json.dump(rep, open(os.path.join(OUT, "lw_dry_v1.json"), "w"), indent=1, default=str); print(json.dumps({k: rep[k] for k in ("spy_push_moments", "push_with_feature_row", "n6", "planted_c", "planted_c_shares", "mirror_check")}, indent=1)); print("LW_DRY_END")


FOMC_ALL = set(LF.FOMC)


def one(args):
    sym, d, mm = args; LF.FOMC = {x for x in FOMC_ALL if x <= d}                                   # decision day itself is published in advance; later dates cut (recheck m3)
    r = LC.data(sym); cut = r[(r["di"] < d) | ((r["di"] == d) & (r["m"] <= mm))].copy()
    dly = pd.read_parquet(os.path.join(OUT, f"daily_{sym}.parquet")); dly = dly[dly["di"] < d]
    vix = LF.VIX[LF.VIX["di"] < d]                                                               # FOMC dates after d are cut above
    G, SQ = LF.build(sym, r=cut, daily=dly, vix=vix, with_seq=True); gi = np.where((G["di"].to_numpy() == d) & (G["m"].to_numpy() == mm))[0][0]; g = G.iloc[[gi]]
    F = pd.read_parquet(os.path.join(OUT, f"feat_{sym}.parquet"), filters=[("di", "==", d), ("m", "==", mm)])
    cols = COLS["B0"] + COLS["B1"] + COLS["B2"]; a = g[cols].to_numpy(float)[0]; b = F[cols].to_numpy(float)[0]
    bad = [c for c, x, y in zip(cols, a, b) if not ((np.isnan(x) and np.isnan(y)) or (abs(x - y) <= 1e-5 * max(1.0, abs(y))))]
    FI = pd.read_parquet(os.path.join(OUT, f"feat_{sym}.parquet"), columns=["di", "m"]); fi = np.where((FI["di"].to_numpy() == d) & (FI["m"].to_numpy() == mm))[0][0]
    s_full = np.load(os.path.join(OUT, f"seq_{sym}.npy"), mmap_mode="r")[fi].astype(np.float32); s_cut = SQ[gi].astype(np.float32)
    if not np.allclose(s_full, s_cut, atol=1e-3): bad.append("SEQUENCE")
    return [sym, int(d), int(mm), bad[:10], len(bad)]


if MODE == "trunc":
    rng = np.random.default_rng(SEED); picks = []
    allrows = pd.concat([pd.read_parquet(os.path.join(OUT, f"feat_{s}.parquet"), columns=["di", "m", "era"]).assign(sym=s) for s in LF.SYMS], ignore_index=True)
    for i in rng.choice(len(allrows), 300, replace=False): q = allrows.iloc[i]; picks.append((q["sym"], int(q["di"]), int(q["m"])))
    spy = allrows[allrows["sym"] == "SPY"]
    targ = [spy[spy["m"] == 590], spy[(spy["m"] - 570) % 60 == 0], spy[(spy["m"] - 570) % 15 == 0]]
    first = spy.groupby("era")["di"].transform("min") == spy["di"]; targ.append(spy[first])
    for s in ("AAPL", "NVDA", "AMZN", "GOOGL", "TSLA"):                                       # days just after a split
        dr = json.load(open(os.path.join(OUT, "daily_report.json")))[s]["split_fixes"]
        a = allrows[allrows["sym"] == s]
        for d0, _, _ in dr:
            nxt = a[a["di"] > d0]["di"].min()
            if pd.notna(nxt): targ.append(a[a["di"] == nxt])
    g6 = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); n6 = g6[g6["tm"].isin(LF.DEC)][["date", "tm"]].rename(columns={"date": "di", "tm": "m"}).assign(sym="SPY")
    pool_t = pd.concat([t[["sym", "di", "m"]] for t in targ] + [n6], ignore_index=True).drop_duplicates()
    for i in rng.choice(len(pool_t), min(200, len(pool_t)), replace=False): q = pool_t.iloc[i]; picks.append((q["sym"], int(q["di"]), int(q["m"])))
    with Pool(3) as p: res = p.map(one, picks)
    mism = [x for x in res if x[4] > 0]
    out = {"fomc_cut": True, "checked": len(res), "mismatched_rows": len(mism), "first": mism[:20]}
    json.dump(out, open(os.path.join(OUT, "lw_trunc_v1.json"), "w"), indent=1); print(json.dumps(out)[:2000]); print("LW_TRUNC_END")
