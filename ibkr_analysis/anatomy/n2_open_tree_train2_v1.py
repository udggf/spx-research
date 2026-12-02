#!/usr/bin/env python3
"""Opening the tree (`n2_open_tree_train2_v1.py`), owner 3 Dec 2026: "open it ... what rules features it learnt".
Descriptive only: refits the N2 configuration (five-minute decisions, 110 inputs) on the fold with test year 2025, exactly as the gate
did (the fit script is executed up to its stage switch, nothing in it is changed), then reports
  1. which inputs carry the gain, by action and by family;
  2. the first tree of the most-traded action as readable rules;
  3. for the top inputs: what the model predicts in each fifth of the input, what really happened in training, and what happened in 2025;
  4. the profile of the rows it traded in 2025.
No new variant, no gate, no reserved year. Run with N1_XMKT=1 N1_OUT=n2_open_out."""
import json, os, sys, time
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "n1_fit_train2_v1.py"), encoding="utf-8").read()
cut = src.index('if STAGE in ("null", "backnull"):')
sys.argv = [sys.argv[0], "open"]
exec(compile(src[:cut], "n1_fit_train2_v1.py", "exec"), globals())   # data, fit_block, simulate, stats, FOLDS: the gate code itself

CTX = ["b15p", "b30p", "b60p", "b240p", "bdp", "htf_dn", "htf_up", "slp1", "slp5", "slp15", "slp30", "rsi15", "rsi60", "d_rsi", "macd15", "macd60", "speed3", "accel3_10",
       "pat1_b", "pat1_s", "pat15_b", "pat15_s", "pat60_b", "pat60_s", "fail_up15", "fail_dn15", "mid_hold1", "mid_hold5", "d_stack", "h1_slp", "h1_vs_ma", "d_push", "d_ltail", "d_utail",
       "h4_push", "h4_ltail", "h4_utail", "h1_flip", "n0_1h", "n0_4h", "dist_sup15", "dist_res15", "bw5", "vix", "vix_c5", "gap", "tod_sin", "tod_cos"]
M1 = ["m1_body", "m1_utail", "m1_ltail", "m1_body_vs_med", "m1_vol", "m1_b1pos", "m1_b5pos", "m1_rsi6", "m1_macd", "m1_vs_vwap", "m1_vs_ma20", "m1_range"]
M5 = ["m5_body", "m5_utail", "m5_ltail", "m5_vol", "m5_b5pos_dup", "m5_b15roll", "m5_b30roll_dup", "m5_rsi6", "m5_macd", "m5_move5"]
XS = ["SPY", "QQQ", "IWM", "DIA", "VXX", "TLT", "HYG", "GLD", "SMH", "XLF", "XLE", "NVDA", "AAPL", "MSFT"]
XM = ["x_%s_%s" % (s, k) for s in XS for k in ("r5", "r30", "open")]
ALLN = CTX + M1 + M5 + (XM if XRAW.shape[1] == 112 else []); assert len(ALLN) == XRAW.shape[1], (len(ALLN), XRAW.shape)
NAMES = [ALLN[i] for i in KEEP_COLS]


def fam(n):
    if n.startswith("x_"): return "other markets: " + n.split("_")[1]
    if n.startswith("m1_"): return "last 1-minute bar"
    if n.startswith("m5_"): return "last 5-minute bar"
    if n in ("b15p", "b30p", "b60p", "b240p", "bdp", "htf_dn", "htf_up", "bw5", "dist_sup15", "dist_res15"): return "band position / stretch"
    if n.startswith("slp") or n in ("speed3", "accel3_10", "rsi15", "rsi60", "macd15", "macd60"): return "intraday momentum"
    if n.startswith("pat") or n.startswith("fail") or n.startswith("mid_hold"): return "candle patterns / failures"
    if n in ("vix", "vix_c5", "gap", "d_rsi", "d_stack", "d_push", "d_ltail", "d_utail"): return "daily context (VIX, gap, daily candle)"
    if n in ("tod_sin", "tod_cos"): return "time of day"
    return "hourly / 4-hour context"


F = FOLDS[3]; m_tr = block(F["tr"][0], F["tr"][1], drop_tail=5); m_st = block(F["st"][0], F["st"][1], drop_tail=F["st_drop"])
pc, info, models, its = fit_block(m_tr, m_st, Y, "open 2025")
P("[open] fit facts: %s" % {k: info[k] for k in ("train_rows", "min_child_samples", "trees_median_by_action", "fewest_days_in_a_leaf")})
rows = np.where((dt >= F["te"][0]) & (dt <= F["te"][1]) & (sym == SPY) & ROWOK)[0]
pred = pc(rows); T, _ = simulate(rows, pred, Y, EXM, use_bar=True)
P("[open] 2025 trades reproduced: %s" % {k: stats(T)[k] for k in ("trades", "mean_c", "action_share_pct")})

# 1. gain by input
G = np.zeros((8, len(NAMES)))
for (si, a), bst in models.items():
    g = bst.feature_importance(importance_type="gain", iteration=int(its[si, a])); G[a] += g / max(g.sum(), 1e-12) / len(SEEDS)
out = {"fit": info, "gain_pct": {}, "family_pct": {}}
for a in list(range(8)) + [-1]:
    g = G[a] if a >= 0 else G.mean(axis=0); nm = ACT[a] if a >= 0 else "ALL ACTIONS"
    o = np.argsort(-g)[:12]; out["gain_pct"][nm] = [(NAMES[i], round(100 * float(g[i]), 1)) for i in o]
    fs = pd.Series(g, index=[fam(n) for n in NAMES]).groupby(level=0).sum().sort_values(ascending=False)
    xm = fs[[k for k in fs.index if k.startswith("other markets")]].sum(); fs2 = fs[[k for k in fs.index if not k.startswith("other markets")]]; fs2["other markets (all 14)"] = xm
    out["family_pct"][nm] = {k: round(100 * float(v), 1) for k, v in fs2.sort_values(ascending=False).items()}
    P("\n[open] %s  trees(median) %s" % (nm, "" if a < 0 else int(np.median(its[:, a]))))
    P("   top inputs (share of gain %%): %s" % out["gain_pct"][nm])
    P("   by family: %s" % out["family_pct"][nm])
    if a < 0: P("   other markets by symbol: %s" % {k.split(": ")[1]: round(100 * float(v), 1) for k, v in fs.items() if k.startswith("other markets")})

# 2. the first tree of the most traded action, as rules (leaf = cents at a day of median volatility, before the 0.03 shrinkage is undone)
a_top = int(T["action"].value_counts().index[0]) if len(T) else 5
tree = models[(0, a_top)].dump_model()["tree_info"][0]["tree_structure"]


def walk(n, depth=0):
    pad = "   " * depth
    if "leaf_value" in n:
        P("%s-> leaf %+.2f (rows %d)" % (pad, n["leaf_value"] / PARAMS["learning_rate"], n.get("leaf_count", 0))); return
    P("%sif %s <= %.3f:" % (pad, NAMES[n["split_feature"]], n["threshold"])); walk(n["left_child"], depth + 1)
    P("%selse:" % pad); walk(n["right_child"], depth + 1)


P("\n[open] first tree of %s (seed %d); leaf = cents at median volatility if this tree stood alone:" % (ACT[a_top], SEEDS[0])); walk(tree)

# 3. top inputs of the most traded action: predicted, realised in training, realised in 2025, by fifth of the input (training fifths)
med = info["median_dec_vol_train"]; u = vol / med; X = XRAW.copy()
for c in DAY_COLS: X[:, c] = np.searchsorted(np.array(info["terciles"][int(c)]), XRAW[:, c]).astype(np.float32)
X = X[:, KEEP_COLS]; Z = np.clip(Y / u[:, None], -info["cap_vol_units"], info["cap_vol_units"])
tr_rows = np.where(m_tr)[0]; rs = np.random.default_rng(1).choice(tr_rows, min(300000, len(tr_rows)), replace=False)
ptr = pc(rs)[:, a_top] / u[rs]; pte = pred[:, a_top] / u[rows]
out["fifths"] = {}
P("\n[open] %s: by fifth of each top input (volatility units = cents at a median day). predicted | realised in training | realised in 2025" % ACT[a_top])
for i in np.argsort(-G[a_top])[:8]:
    q = np.unique(np.quantile(X[rs, i], [0.2, 0.4, 0.6, 0.8])); btr = np.searchsorted(q, X[rs, i]); bte = np.searchsorted(q, X[rows, i]); lines = []
    for b in range(len(q) + 1):
        mt = btr == b; me = bte == b
        lines.append((round(float(ptr[mt].mean()), 2) if mt.any() else None, round(float(Z[rs[mt], a_top].mean()), 2) if mt.any() else None, round(float(Z[rows[me], a_top].mean()), 2) if me.any() else None, int(me.sum())))
    out["fifths"][NAMES[i]] = {"cuts": [round(float(v), 3) for v in q], "low_to_high": lines}
    P("   %-14s cuts %s" % (NAMES[i], [round(float(v), 2) for v in q]))
    P("        predicted  %s" % [l[0] for l in lines]); P("        train real %s" % [l[1] for l in lines]); P("        2025 real  %s  (rows %s)" % ([l[2] for l in lines], [l[3] for l in lines]))

# 4. profile of the traded rows in 2025: where the traded rows sit among all 2025 rows, for the top inputs of all actions
if len(T):
    key = pd.Series(np.arange(len(rows)), index=pd.MultiIndex.from_arrays([dt[rows], tm[rows]])); ti = key.reindex(pd.MultiIndex.from_arrays([T["date"], T["tm"]])).to_numpy().astype(int)
    P("\n[open] profile of the %d rows traded in 2025: median of the traded rows, and its percentile among all 2025 rows" % len(T)); out["profile"] = {}
    for i in np.argsort(-G.mean(axis=0))[:14]:
        v = float(np.median(X[rows[ti], i])); pct = float((X[rows, i] <= v).mean() * 100); out["profile"][NAMES[i]] = [round(v, 3), round(pct)]
        P("   %-14s median %8.3f  percentile %3.0f" % (NAMES[i], v, pct))
    hh = (T["tm"] // 60).value_counts().sort_index(); P("   trades by hour (New York): %s" % hh.to_dict())
json.dump(out, open(os.path.join(OUT, "n2_open_results_v1.json"), "w"), indent=1, default=str)
P("OPEN_END [%.0fs]" % (time.time() - T0))
