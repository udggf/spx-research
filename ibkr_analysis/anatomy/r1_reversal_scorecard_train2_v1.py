#!/usr/bin/env python3
"""PREREG_2026-12-03_reversal-scorecard-r1-basis_v1.md (`r1_reversal_scorecard_train2_v1.py`): the owner's reversal signs as a
scorecard, scored only at push extremes. No model is fitted; every threshold is fixed in the plan. No reserved period is read."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H

P = lambda *a: print(*a, flush=True)  # noqa: E731
D = np.load(os.path.join(HERE, "ag_n1_dataset.npz")); Z = np.load(os.path.join(HERE, "ag_n6_inputs.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int); H.refuse(dt, "R1 scorecard"); assert H.keep(dt).all()
X = Z["X1"].astype(np.float64); C = D["Xctx"][:, :48].astype(np.float64); Y = D["Y_moves"].astype(np.float64); COST = 9.0
N = {n: i for i, n in enumerate(str(x) for x in Z["stage1_names"])}
b5 = X[:, N["m_b5_pos"]]; s = np.sign(b5); rsi = X[:, N["m_rsi6_5m"]]; body = X[:, N["c_body5m"]]
push = (np.abs(b5) >= 1.0) & (s * rsi >= 0.8) & (s * body > 0)
cont = np.where(s > 0, Y[:, 1], Y[:, 5]); fade = np.where(s > 0, Y[:, 5], Y[:, 1])                  # push-direction target trade; the opposite one
V = {
    "V1 volume trap (wide bars, volume at or below normal)": (X[:, N["c_range_exp3"]] >= 1.5) & (X[:, N["s_vol_tod5m"]] <= np.log1p(1.0)),
    "V2 rejection tail against the push": s * X[:, N["c_wick_asym"]] <= -0.2,
    "V3 stall (no new extreme in the last 5 bars)": np.where(s > 0, X[:, N["c_up_prog15"]], X[:, N["c_dn_prog15"]]) <= 0.0,
    "V4 deceleration": s * X[:, N["m_accel3_10"]] < 0.0,
    "V5 daily and 4-hour side against": s * X[:, N["s_htf_raw"]] < 0.0,
    "V6 reversal candle (1m or 15m)": np.where(s > 0, np.maximum(C[:, 19], C[:, 21]), np.maximum(C[:, 18], C[:, 20])) >= 1.0,
}
score = sum(v.astype(int) for v in V.values())
wk = pd.to_datetime(pd.Series(dt).astype(str)).dt.strftime("%G%V").to_numpy()


def cr1(v, g):
    v = np.asarray(v, float)
    if len(v) < 2: return float("nan")
    q = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(q)
    return float(np.sqrt((q ** 2).sum()) / len(v) * np.sqrt(G / max(G - 1, 1)))


def boot_diff(mh, ml):
    """One-sided weekly sign-flip p for H0 'high is not below low' (D = mean high - mean low)."""
    weeks = np.unique(wk[mh | ml]); wi = {w: i for i, w in enumerate(weeks)}
    def terms(m): v = cont[m]; return np.bincount([wi[w] for w in wk[m]], weights=(v - v.mean()) / m.sum(), minlength=len(weeks)), float(v.mean())
    th, a = terms(mh); tl, b = terms(ml); d = a - b
    fl = np.random.default_rng(20261203).choice([-1.0, 1.0], size=(10000, len(weeks)))
    return d, float(((fl @ (th - tl)) <= d).mean())


def block(name, m):
    out = {"push_moments": int(m.sum()), "days": int(len(np.unique(dt[m]))), "by_score": {}}
    P("\n== %s: %d push moments on %d days; push-direction trade %+.1f cents before cost (snap-back rate %.0f%%)" % (name, m.sum(), len(np.unique(dt[m])), cont[m].mean(), 100 * (cont[m] < 0).mean()))
    for lab, g in (("score 0-1 (low)", (score <= 1)), ("score 2", score == 2), ("score 3+ (high)", score >= 3)):
        mm = m & g
        if not mm.any(): continue
        out["by_score"][lab] = {"n": int(mm.sum()), "cont_c": round(float(cont[mm].mean()), 2), "se": round(cr1(cont[mm], dt[mm]), 2), "snap_pct": round(100 * float((cont[mm] < 0).mean()), 1),
                                "fade_after_cost_c": round(float(fade[mm].mean() - COST), 2), "fade_se": round(cr1(fade[mm], dt[mm]), 2)}
        r = out["by_score"][lab]; P("   %-16s n %5d | push-direction trade %+7.1f +- %5.1f cents | snap-back %4.1f%% | fade after cost %+7.1f +- %5.1f" % (lab, r["n"], r["cont_c"], r["se"], r["snap_pct"], r["fade_after_cost_c"], r["fade_se"]))
    mh, ml = m & (score >= 3), m & (score <= 1)
    if mh.any() and ml.any():
        d, p = boot_diff(mh, ml); out["D_high_minus_low_c"] = round(d, 2); out["p_one_sided"] = p; P("   D = high - low = %+.1f cents, weekly bootstrap one-sided p %.4f" % (d, p))
    return out


res = {}
look = (sym == 0) & push & (dt <= 20201231); chk = (sym == 0) & push & (dt >= 20220110) & (dt <= 20241231); y25 = (sym == 0) & push & (dt >= 20250101) & (dt <= 20251119)
res["look_2019_2020"] = block("LOOK 2019-2020 (SPY)", look); res["check_2022_2024"] = block("CHECK 2022-2024 (SPY)", chk); res["y2025"] = block("2025 to 19 Nov (SPY, reported apart)", y25)
res["pooled_4etf_check"] = block("CHECK 2022-2024, four ETFs pooled (reported)", push & (dt >= 20220110) & (dt <= 20241231))
P("\n== each vote alone, check block (SPY): rate at push moments; push-direction trade with / without the vote")
res["votes"] = {}
for k, v in V.items():
    a = chk & v; b = chk & ~v
    res["votes"][k] = {"rate_pct": round(100 * float(a.sum() / max(chk.sum(), 1)), 1), "with_c": round(float(cont[a].mean()), 1) if a.any() else None, "without_c": round(float(cont[b].mean()), 1) if b.any() else None}
    P("   %-52s rate %4.1f%% | with %+7.1f | without %+7.1f" % (k, res["votes"][k]["rate_pct"], res["votes"][k]["with_c"] or 0, res["votes"][k]["without_c"] or 0))
M = np.column_stack([v[chk] for v in V.values()]).astype(float); cm = np.corrcoef(M.T); off = cm[np.triu_indices(len(V), 1)]
res["vote_correlation_max"] = round(float(np.nanmax(np.abs(off))), 2); P("   largest correlation between two votes: %.2f" % res["vote_correlation_max"])
c = res["check_2022_2024"]; l = res["look_2019_2020"]; bs = c["by_score"]
r1 = c.get("D_high_minus_low_c", 0) < 0 and c.get("p_one_sided", 1) <= 0.05; r2 = l.get("D_high_minus_low_c", 0) < 0
r3 = all(k in bs for k in ("score 0-1 (low)", "score 2", "score 3+ (high)")) and bs["score 0-1 (low)"]["cont_c"] >= bs["score 2"]["cont_c"] >= bs["score 3+ (high)"]["cont_c"]
r4 = bs.get("score 3+ (high)", {}).get("n", 0) >= 300
res["rule"] = {"check_D_below_zero_p_005": bool(r1), "look_D_below_zero": bool(r2), "monotone": bool(r3), "at_least_300_high": bool(r4), "pass": bool(r1 and r2 and r3 and r4)}
P("\n== RULE: %s -> %s" % (res["rule"], "PASS" if res["rule"]["pass"] else "NO PASS"))
# the veto on the N6 gate trades (seen; deciding nothing)
T = pd.read_csv(os.path.join(HERE, "n6_out", "n6_gate_trades_v1.csv")); key = pd.Series(np.arange(len(dt)), index=pd.MultiIndex.from_arrays([sym, dt, tm]))
ti = key.reindex(pd.MultiIndex.from_arrays([np.zeros(len(T), int), T["date"], T["tm"]])).to_numpy().astype(np.int64)
ts = np.where(T["action"] == 1, 1.0, -1.0); tv = sum(np.asarray(V[k][ti]).astype(int) * (np.sign(b5[ti]) == ts) for k in V)    # votes count only when the trade is in the push direction
net = T["result_c"].to_numpy() - COST; res["veto_on_gate_trades"] = {}
for lab, g in (("score 0-1", tv <= 1), ("score 2", tv == 2), ("score 3+", tv >= 3)):
    res["veto_on_gate_trades"][lab] = {"n": int(g.sum()), "after_cost_c": round(float(net[g].mean()), 1) if g.any() else None, "se": round(cr1(net[g], T["date"].to_numpy()[g]), 1) if g.sum() > 1 else None}
P("== veto on the 907 N6 gate trades (seen data, deciding nothing): %s" % res["veto_on_gate_trades"])
json.dump(res, open(os.path.join(HERE, "n6_out", "r1_reversal_scorecard_v1.json"), "w"), indent=1)
P("R1_END")
