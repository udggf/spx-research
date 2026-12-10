#!/usr/bin/env python3
"""PREREG_2026-12-06_candle-no-confirmation-split_v1.md: split the entry-scorecard v2 candidates into no-confirmation vs confirmed candle entries. Description only."""
import json, numpy as np, pandas as pd
FZ = json.load(open("fr_out/scorecard2_frozen.json")); out = {}


def share(x, seed=31):
    x = x[x["ft"] != 0]
    if len(x) < 20: return {"n": int(len(x)), "insufficient": True}
    g = x.assign(w=(x.ft > 0).astype(float)).groupby("di")["w"]; sm, cn = g.sum().to_numpy(), g.count().to_numpy()
    bi = np.random.default_rng(seed).integers(0, len(sm), (4000, len(sm))); bt = sm[bi].sum(1) / cn[bi].sum(1)
    return {"n": int(len(x)), "days": int(len(sm)), "right_way": float(sm.sum() / cn.sum()), "lo95": float(np.percentile(bt, 2.5)), "hi95": float(np.percentile(bt, 97.5))}


def moves(x): return {"f5_bp": float(x["f5"].mean()), "f15_bp": float(x["f15"].mean()), "n_moves": int(x["f15"].notna().sum())}


def paired(a, b, seed=32):
    da = a[a.ft != 0].assign(w=lambda z: (z.ft > 0).astype(float)).groupby("di")["w"].mean(); db = b[b.ft != 0].assign(w=lambda z: (z.ft > 0).astype(float)).groupby("di")["w"].mean()
    jj = da.index.intersection(db.index); dd = (da[jj] - db[jj]).to_numpy()
    if len(dd) < 10: return {"days": int(len(dd)), "insufficient": True}
    bi = np.random.default_rng(seed).integers(0, len(dd), (4000, len(dd))); bm = dd[bi].mean(1)
    return {"days": int(len(dd)), "mean": float(dd.mean()), "lo95": float(np.percentile(bm, 2.5)), "hi95": float(np.percentile(bm, 97.5))}


for per in ("fit", "judge"):
    A = pd.read_parquet(f"fr_out/score2_{per}.parquet")
    X = (A[FZ["lines"]].to_numpy(float) - np.array(FZ["mu"])) / np.array(FZ["sd"]); A["p"] = 1 / (1 + np.exp(-(X @ np.array(FZ["coef"]) + FZ["intercept"])))
    A["top"] = A["p"] >= FZ["cut_top_third"]
    turn = A["v_turn"] == 1; other_eng = (A["v_turn"] == 0) & (A["v_pull"] == 0) & (A["v_cont"] == 0) & (A["meng"] == 1)
    G = {"no_confirmation": A[(turn & (A["s2"] == 0)) | other_eng], "confirmed": A[turn & (A["s2"] > 0)], "other": A[~(turn | other_eng)]}
    W = {"morning": lambda z: z[z.m <= 690], "rest": lambda z: z[z.m > 690], "all": lambda z: z}
    o = {}
    for wn, wf in W.items():
        for gn, g in G.items():
            for sn, s in (("all", g), ("top_third", g[g.top])):
                z = wf(s); o[f"{wn}|{gn}|{sn}"] = {**share(z), **moves(z)}
        for sn in ("all", "top_third"):
            a, b = wf(G["no_confirmation"]), wf(G["confirmed"])
            if sn == "top_third": a, b = a[a.top], b[b.top]
            o[f"{wn}|noconf_minus_conf|{sn}"] = paired(a, b)
    o["counts"] = {gn: int(len(g)) for gn, g in G.items()}; out[per] = o
fz = "fit 2019-2020", "judged 2022-01-10..2025-11-19"
json.dump(out, open("fr_out/candle_noconf_split_v1.json", "w"), indent=1, default=float)
for per, lab in zip(("fit", "judge"), fz):
    print("==", lab, out[per]["counts"])
    for k, v in out[per].items():
        if k == "counts": continue
        if "minus" in k: print(f"  {k:40s} diff {v.get('mean', float('nan')):+.3f} [{v.get('lo95', float('nan')):+.3f},{v.get('hi95', float('nan')):+.3f}] days {v.get('days')}")
        else: print(f"  {k:40s} n {v.get('n')} right {v.get('right_way', float('nan')):.3f} [{v.get('lo95', float('nan')):.3f},{v.get('hi95', float('nan')):.3f}] f5 {v['f5_bp']:+.2f} f15 {v['f15_bp']:+.2f} bp")
