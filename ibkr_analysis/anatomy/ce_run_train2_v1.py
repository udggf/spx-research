#!/usr/bin/env python3
"""PREREG_2026-12-05_n6-cheap-option-filter_v1.md. One run, N6 trades already seen."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
R = pd.read_csv(os.path.join(HERE, "n6_out", "n6_option_reprice_trades_v1.csv")); G = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv"))
assert (R["date"].to_numpy() == G["date"].to_numpy()).all() and (R["tm"].to_numpy() == G["tm"].to_numpy()).all(); R["fold"] = G["fold"].to_numpy(); R["score_c"] = G["score_c"].to_numpy()
px = LC.Px(LC.data("SPY")); U = px.U(15)
R["u15"] = [U[px.row[d], t - 571] if d in px.row and 0 <= t - 571 < U.shape[1] else np.nan for d, t in zip(R["date"], R["tm"])]
R = R[R["priced"] & R["u15"].notna() & (R["opt_in"] > 0)].copy(); T = np.where(R["dte"] == 0, np.maximum(960 - R["tm"], 20), np.maximum(960 - R["tm"], 20) + 390)
R["edge"] = 0.8 * R["u15"] / ((R["opt_in"] * (1 - np.sqrt((T - 15) / T)) + 0.01 + 0.014) / 0.5); R["yr"] = R["date"] // 10000
blk = {}
for y, g in R.groupby("yr"):
    for i, d in enumerate(np.sort(px.days[(px.days // 10000) == y])): blk[int(d)] = (y, i // 5)
ids = sorted(set(blk.values())); ix = {b: i for i, b in enumerate(ids)}; ys = np.array([b[0] for b in ids])


def flag(x, col):
    k = x.copy(); k["s"] = False; r = np.random.default_rng(1).random(len(k))
    for f, g in k.groupby("fold"): q = g.assign(r=r[k.index.get_indexer(g.index)]).sort_values([col, "r"]).index[: int(round(0.2 * len(g)))]; k.loc[q, "s"] = True
    return k["s"]


def run(x, val):
    sk = flag(x, "edge"); v = x[val]; m1, m0 = v[sk].mean(), v[~sk].mean(); b = np.array([ix[blk[int(d)]] for d in x["date"]]); S = np.zeros((len(ids), 2)); N = np.zeros_like(S)
    np.add.at(S, (b, sk.astype(int)), v); np.add.at(N, (b, sk.astype(int)), 1.0); rng = np.random.default_rng(20261205); ge = 0
    for _ in range(10):
        C = np.zeros((2000, len(ids)))
        for y in np.unique(ys): i = np.where(ys == y)[0]; C[:, i] = rng.multinomial(len(i), np.full(len(i), 1 / len(i)), size=2000)
        s, n = C @ S, C @ N; ok = (n > 0).all(1); d = np.where(ok, s[:, 1] / np.maximum(n[:, 1], 1) - s[:, 0] / np.maximum(n[:, 0], 1), 0.0); ge += int((d >= 0).sum())
    vl = flag(x, "u"); return {"n": int(len(x)), "skipped_mean": float(m1), "kept_mean": float(m0), "p_skipped_lower": (1 + ge) / 20001, "vpo_filtered": float(v[~sk].sum() / len(v)), "vpo_all": float(v.mean()), "vpo_skip_calm": float(v[~vl].sum() / len(v)),
            "by_year_kept_minus_all": {int(y): float(g[~sk[g.index]].mean() - g.mean()) for y, g in v.groupby(x["yr"])}}


o = {"all_priced_usd": run(R, "A_usd")}; q = R[R["quoted"] == True]; o["quoted_usd"] = run(q, "B_usd") if len(q) >= 100 else None; a = o["all_priced_usd"]  # noqa: E712
o["pass"] = bool(a["skipped_mean"] < 0 and a["p_skipped_lower"] < 0.05 and a["vpo_filtered"] > a["vpo_all"] and a["vpo_filtered"] > a["vpo_skip_calm"])
json.dump(o, open(os.path.join(HERE, "wm_out", "ce_results_v1.json"), "w"), indent=1); print(json.dumps(o, indent=1)); print("CE_END")
