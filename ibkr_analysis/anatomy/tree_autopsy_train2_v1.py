#!/usr/bin/env python3
"""Full autopsy of the frozen tree (`tree_autopsy_train2_v1.py`), owner 2 Dec 2026: "document every single detail from that tree ...
including the noises ... what failed, what prompted the decisions, how are these decisions made, how can we mitigate them".
A DESCRIPTION on spent data. It uses the saved forward model (the exact model that traded the sealed months) and changes nothing.
Sections: A structure, B every input (gain, splits, stability across seeds, direction), C day-constant inputs, D shape of the main
inputs, E noise between seeds, F what the model was taught (targets per action, clipping), G does a higher score mean a better
result, H score / threshold / trades a day, I what prompted each sealed-month trade (winners, losers, big losers), J example trades."""
import json, os, sys
import numpy as np
import pandas as pd
import lightgbm as lgb
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B
import ag_a16_score_train2_v1 as S
import ag_a17_final_tree_train2_v1 as T
import ag_a17e_forward_score_nocap_train2_v1 as E

CTX = ["15m band position", "30m band position", "1h band position", "4h band position", "daily band position", "higher frames stretched down (count)", "higher frames stretched up (count)",
       "1m midline slope", "5m midline slope", "15m midline slope", "30m midline slope", "15m RSI", "1h RSI", "daily RSI", "15m MACD", "1h MACD", "speed (3 bars)", "acceleration",
       "1m bullish candle score", "1m bearish candle score", "15m bullish candle score", "15m bearish candle score", "1h bullish candle score", "1h bearish candle score",
       "failed pushes up (15 bars)", "failed pushes down (15 bars)", "1m midline hold", "5m midline hold", "daily EMA stack", "1h midline slope", "price vs 1h midline",
       "day push from the open", "day lower tail", "day upper tail", "4h push", "4h lower tail", "4h upper tail", "1h candle flip", "1h NEW0", "4h NEW0",
       "distance to support", "distance to resistance", "5m band width vs normal", "VIX (prior day)", "VIX 5-day change", "opening gap", "time of day (sin)", "time of day (cos)"]
X1 = ["1m body", "1m upper wick", "1m lower wick", "1m body vs normal", "1m volume vs normal", "price vs 1m band", "price vs 5m band", "1m RSI(6)", "1m MACD", "price vs VWAP", "price vs 1m midline", "1m range vs normal"]
X5 = ["5m body", "5m upper wick", "5m lower wick", "5m volume vs normal", "price vs 5m band (5m row)", "price vs 15m band (rolling)", "price vs 30m band (rolling)", "5m RSI(6)", "5m MACD", "5-bar move"]
NAMES = CTX + X1 + X5
ACT = ["call quick target", "call midline hold", "call runner", "put quick target", "put midline hold", "put runner"]
DAYCONST = [43, 44, 45, 13]
meta = json.load(open(os.path.join(T.MODEL_DIR, "meta.json"))); SEEDS = meta["seeds"]
boost = {(s, a): lgb.Booster(model_file=os.path.join(T.MODEL_DIR, "T_s%d_a%d.txt" % (s, a))) for s in SEEDS for a in range(6)}
out = {}
def P(*a): print(*a, flush=True)

# ---------------- A. structure
st = []
for (s, a), b in boost.items():
    df = b.trees_to_dataframe(); leaves = df[df["split_feature"].isna()]
    st.append({"seed": s, "action": a, "trees": int(b.num_trees()), "leaves": int(len(leaves)), "max_depth": int(df["node_depth"].max()), "min_rows_in_a_leaf": int(leaves["count"].min())})
S_ = pd.DataFrame(st)
out["A_structure"] = {"models": int(len(S_)), "trees_total": int(S_["trees"].sum()), "trees_per_model_min_med_max": [int(S_["trees"].min()), int(S_["trees"].median()), int(S_["trees"].max())],
                      "trees_by_action_median": {ACT[a]: int(S_[S_["action"] == a]["trees"].median()) for a in range(6)}, "leaves_total": int(S_["leaves"].sum()), "deepest_path": int(S_["max_depth"].max()),
                      "smallest_leaf_rows": int(S_["min_rows_in_a_leaf"].min()), "quantile": meta["q_star"], "quantile_selection": meta["quantile_selection"], "train_rows": meta["train_rows"]}
P("A.", json.dumps(out["A_structure"]))

# ---------------- B. every input
gain = np.zeros((len(SEEDS), 6, 70)); split = np.zeros((len(SEEDS), 6, 70))
for (s, a), b in boost.items():
    g = b.feature_importance(importance_type="gain").astype(float); gain[SEEDS.index(s), a] = 100 * g / g.sum()
    k = b.feature_importance(importance_type="split").astype(float); split[SEEDS.index(s), a] = 100 * k / k.sum()
g_all = gain.mean(axis=(0, 1)); k_all = split.mean(axis=(0, 1)); g_seed = gain.mean(axis=1)                       # (seeds, 70)
rk = [spearmanr(g_seed[i], g_seed[j])[0] for i in range(len(SEEDS)) for j in range(i + 1, len(SEEDS))]
cv = g_seed.std(axis=0) / np.maximum(g_seed.mean(axis=0), 1e-9)

Dz = np.load(S.DATA_NPZ); dt = Dz["dec_dt"].astype(np.int64); sym = Dz["dec_sym"]; gk = Dz["dec_gk"].astype(np.int64); spy = np.where(sym == 0)[0]
Xall = np.concatenate([Dz["Xctx"][spy][:, :48].astype(np.float32), Dz["X1m"][gk[spy]].astype(np.float32), Dz["X5m"][gk[spy]].astype(np.float32)], axis=1); dts = dt[spy]
rng = np.random.default_rng(3); smp = rng.choice(np.where(dts <= 20251031)[0], size=20000, replace=False); Xs = Xall[smp]
contrib = np.zeros((len(smp), 70))
for (s, a), b in boost.items():
    c = b.predict(Xs, pred_contrib=True)[:, :70]; contrib += (c if a < 3 else -c) / (3 * len(SEEDS))
push = np.zeros(70); curve = {}
for j in range(70):
    qs_ = np.quantile(Xs[:, j], np.linspace(0, 1, 11)); lo, hi = np.quantile(Xs[:, j], [0.2, 0.8])
    if hi > lo: push[j] = contrib[Xs[:, j] >= hi, j].mean() - contrib[Xs[:, j] <= lo, j].mean()
    bins = np.clip(np.searchsorted(qs_[1:-1], Xs[:, j], side="right"), 0, 9)
    curve[j] = ([round(float(contrib[bins == d, j].mean()), 2) if (bins == d).any() else None for d in range(10)], [round(float(x), 2) for x in qs_])
order = np.argsort(-g_all)
out["B_inputs"] = [{"rank": int(r + 1), "input": NAMES[j], "gain_pct": round(float(g_all[j]), 2), "splits_pct": round(float(k_all[j]), 2), "gain_calls_pct": round(float(gain[:, :3, j].mean()), 2), "gain_puts_pct": round(float(gain[:, 3:, j].mean()), 2),
                    "varies_between_seeds_cv": round(float(cv[j]), 2), "high_value_pushes_toward": "calls" if push[j] > 0 else "puts", "push_size": round(float(abs(push[j])), 2), "same_all_day": j in DAYCONST} for r, j in enumerate(order)]
out["B_stability"] = {"rank_correlation_of_importance_between_seeds_mean": round(float(np.mean(rk)), 3), "min": round(float(np.min(rk)), 3)}
P("B. importance agrees between seeds: rank correlation", out["B_stability"])
for r in out["B_inputs"]:
    P("   %2d %-38s gain %5.2f%% splits %5.2f%% | calls %5.2f puts %5.2f | seed spread %.2f | high -> %-5s %5.2f%s" % (r["rank"], r["input"], r["gain_pct"], r["splits_pct"], r["gain_calls_pct"], r["gain_puts_pct"], r["varies_between_seeds_cv"], r["high_value_pushes_toward"], r["push_size"], "  [same all day]" if r["same_all_day"] else ""))
# ---------------- C. day-constant inputs
out["C_day_constant"] = {"inputs": [NAMES[j] for j in DAYCONST], "gain_pct": round(float(g_all[DAYCONST].sum()), 1), "splits_pct": round(float(k_all[DAYCONST].sum()), 1)}
P("C.", json.dumps(out["C_day_constant"]))
# ---------------- D. shape of the main inputs
out["D_shape"] = {NAMES[j]: {"contribution_to_call_minus_put_by_tenth_of_the_input": curve[j][0], "tenth_edges": curve[j][1]} for j in order[:12]}
for j in order[:12]: P("D. %-34s by tenth (low -> high): %s" % (NAMES[j], curve[j][0]))

# ---------------- sealed months: the exact model's decisions
Z = np.load(os.path.join(HERE, "sealed_read", "sealed_SPY.npz")); zdt = Z["dec_dt"].astype(np.int64); ztm = Z["dec_tm"].astype(np.int64); zg = Z["dec_gk"].astype(np.int64)
XZ = np.concatenate([Z["Xctx"][:, :48].astype(np.float32), Z["X1m"][zg].astype(np.float32), Z["X5m"][zg].astype(np.float32)], axis=1)
qs = np.stack([T.predict(XZ, s, "T") for s in SEEDS])                               # (seeds, rows, 6)
sc, sct, act = S.ensemble(qs, True); thr = B.rolling_thr(zdt, sc, meta["q_star"]); drift = np.array(meta["drift_raw_cents"], np.float32)
Y = Z["Y_moves"].astype(np.float32); live = zdt >= 20260501
arg = (zdt, ztm, Z["dec_entm"], Y, Z["Y_exm"], Z["mv_15m"])
tr = E.sim(*arg, sct, act, drift, thr, max_per_day=None, gap=0); tr = tr[tr["date_int"] >= 20260501].reset_index(drop=True)
zk = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(zdt, ztm))}; trow = np.array([zk[(int(a), int(b))] for a, b in zip(tr["date_int"], tr["tm"])])
P("sealed months: decisions %d on %d days | trades rebuilt %d, mean %.2f cents (the sealed read recorded 179, +2.61)" % (int(live.sum()), len(np.unique(zdt[live])), len(tr), tr["mv_c"].mean()))
# ---------------- E. noise between seeds
side_seed = (qs.argmax(axis=2) < 3); best_seed = qs.max(axis=2)
cs = [np.corrcoef(best_seed[i][live], best_seed[j][live])[0, 1] for i in range(len(SEEDS)) for j in range(i + 1, len(SEEDS))]
all_agree = (side_seed[:, live].all(axis=0) | (~side_seed[:, live]).all(axis=0)); same_act = (qs.argmax(axis=2)[:, live] == qs.argmax(axis=2)[0, live]).all(axis=0)
within = qs[:, live, :].var(axis=0).mean(); between = qs[:, live, :].mean(axis=0).var()
single = {}
for i, s in enumerate(SEEDS):
    sc1 = qs[i].max(axis=1); a1 = qs[i].argmax(axis=1); t1 = E.sim(*arg, sc1, a1, drift, B.rolling_thr(zdt, sc1, meta["q_star"]), max_per_day=None, gap=0); t1 = t1[t1["date_int"] >= 20260501]
    k1 = set(zip(t1["date_int"], t1["tm"])); k0 = set(zip(tr["date_int"], tr["tm"]))
    single[str(s)] = {"trades": int(len(t1)), "mean_c": round(float(t1["mv_c"].mean()), 2), "winners_pct": round(100 * float((t1["mv_c"] > 0).mean()), 1), "shared_with_the_five_seed_model": int(len(k1 & k0))}
out["E_noise"] = {"score_correlation_between_seeds_mean_min": [round(float(np.mean(cs)), 3), round(float(np.min(cs)), 3)], "all_five_seeds_same_side_pct_of_decisions": round(100 * float(all_agree.mean()), 1),
                  "all_five_seeds_same_action_pct_of_decisions": round(100 * float(same_act.mean()), 1), "share_of_score_variance_that_is_seed_noise_pct": round(100 * float(within / (within + between)), 1),
                  "all_five_same_side_at_the_trades_pct": round(100 * float((side_seed[:, trow].all(axis=0) | (~side_seed[:, trow]).all(axis=0)).mean()), 1), "each_seed_alone": single}
P("E.", json.dumps(out["E_noise"]))
# ---------------- F. what the model was taught
Yt = Dz["Y_moves"].astype(np.float32); vol = Dz["dec_vol"].astype(np.float64); m_tr = dt <= 20251031
R = T.target(Yt, vol, m_tr); f = {}
for a in range(6):
    y = Yt[m_tr, a]; r = R[m_tr, a]
    f[ACT[a]] = {"real_mean_c": round(float(y.mean()), 2), "real_sd_c": round(float(y.std()), 0), "real_winners_pct": round(100 * float((y > 0).mean()), 1), "real_avg_winner_c": round(float(y[y > 0].mean()), 0), "real_avg_loser_c": round(float(y[y <= 0].mean()), 0),
                 "worst_real_c": round(float(y.min()), 0), "target_mean": round(float(r.mean()), 2), "target_rows_cut_off_at_minus_150_pct": round(100 * float((r <= -149.99).mean()), 2), "target_rows_cut_off_at_plus_250_pct": round(100 * float((r >= 249.99).mean()), 2),
                 "real_rows_worse_than_minus_150_pct": round(100 * float((y < -150).mean()), 2), "real_rows_better_than_plus_250_pct": round(100 * float((y > 250).mean()), 2)}
out["F_what_it_was_taught"] = f
for k, v in f.items(): P("F. %-18s %s" % (k, json.dumps(v)))
# ---------------- G. does a higher score mean a better result (sealed months, every decision, the action the model preferred)
ch = Y[np.arange(len(Y)), act]; lv = np.where(live)[0]
dec = pd.qcut(pd.Series(sc[lv]), 10, labels=False, duplicates="drop").to_numpy()
out["G_score_vs_result"] = {"rank_correlation_all_decisions": round(float(spearmanr(sc[lv], ch[lv])[0]), 4), "by_tenth_of_score_low_to_high": [{"mean_result_c": round(float(ch[lv][dec == d].mean()), 1), "winners_pct": round(100 * float((ch[lv][dec == d] > 0).mean()), 1), "score_from": round(float(sc[lv][dec == d].min()), 1)} for d in range(10)],
                            "per_action_rank_correlation_prediction_vs_real": {ACT[a]: round(float(spearmanr(qs[:, lv, a].mean(axis=0), Y[lv, a])[0]), 4) for a in range(6)},
                            "preferred_action_share_pct": {ACT[a]: round(100 * float((act[lv] == a).mean()), 1) for a in range(6)},
                            "mean_predicted_value_by_action": {ACT[a]: round(float(qs[:, lv, a].mean()), 2) for a in range(6)}}
P("G.", json.dumps(out["G_score_vs_result"]))
# ---------------- H. score, threshold, trades a day
tl = thr[live]; above = (sct[live] >= tl); dpd = pd.Series(above).groupby(zdt[live]).sum(); tpd = tr.groupby("date_int").size().reindex(np.unique(zdt[live])).fillna(0)
out["H_threshold"] = {"score_all_decisions_p10_p50_p90_p99": [round(float(x), 1) for x in np.quantile(sc[live], [0.1, 0.5, 0.9, 0.99])], "threshold_min_med_max": [round(float(tl.min()), 1), round(float(np.median(tl)), 1), round(float(tl.max()), 1)],
                      "decisions_above_threshold_pct": round(100 * float(above.mean()), 2), "decisions_above_threshold_a_day_med_max": [float(dpd.median()), int(dpd.max())], "days_with_no_decision_above_pct": round(100 * float((dpd == 0).mean()), 1),
                      "trades_a_day_mean_med_max": [round(float(tpd.mean()), 2), float(tpd.median()), int(tpd.max())], "days_without_a_trade_pct": round(100 * float((tpd == 0).mean()), 1),
                      "signals_not_taken_because_a_trade_was_open": int(above.sum() - len(tr))}
P("H.", json.dumps(out["H_threshold"]))
# ---------------- I. what prompted each trade
XT = XZ[trow]; pct = np.array([[float((Xall[:, j] <= XT[i, j]).mean() * 100) for j in range(70)] for i in range(len(tr))])
ctr = np.zeros((len(tr), 70))
for (s, a), b in boost.items():
    m = tr["act"].to_numpy() == a
    if m.any(): ctr[m] += b.predict(XT[m], pred_contrib=True)[:, :70] / len(SEEDS)
res = tr["mv_c"].to_numpy(); grp = {"winners": res > 0, "losers": res <= 0, "big losers (-100 or worse)": res <= -100}
top = np.argsort(-np.abs(ctr).mean(axis=0))[:14]
out["I_what_prompted"] = {"share_of_the_score_from_each_input_at_the_trades_pct": {NAMES[j]: round(100 * float(np.abs(ctr[:, j]).sum() / np.abs(ctr).sum()), 1) for j in top},
                          "mean_contribution_by_group": {g: {NAMES[j]: round(float(ctr[m, j].mean()), 2) for j in top} for g, m in grp.items()},
                          "where_the_input_sat_by_group_percentile_signed_to_the_trade": {}}
sgn = tr["side"].to_numpy()
for g, m in grp.items():
    out["I_what_prompted"]["where_the_input_sat_by_group_percentile_signed_to_the_trade"][g] = {NAMES[j]: round(float(np.where(sgn[m] > 0, pct[m, j], 100 - pct[m, j]).mean()), 0) for j in (54, 58, 55, 67, 0, 2, 12, 13)}
big = ctr[grp["big losers (-100 or worse)"]].mean(axis=0) - ctr[grp["winners"]].mean(axis=0); o2 = np.argsort(-np.abs(big))[:8]
out["I_what_prompted"]["inputs_that_pushed_harder_at_big_losers_than_at_winners"] = {NAMES[j]: round(float(big[j]), 2) for j in o2}
out["I_what_prompted"]["counts"] = {g: int(m.sum()) for g, m in grp.items()}
out["I_what_prompted"]["score_mean_by_group"] = {g: round(float(tr["score"].to_numpy()[m].mean()), 1) for g, m in grp.items()}
out["I_what_prompted"]["minutes_held_median_by_group"] = {g: float(np.median(tr["hold_m"].to_numpy()[m])) for g, m in grp.items()}
out["I_what_prompted"]["entry_time_median_by_group"] = {g: int(np.median(tr["tm"].to_numpy()[m])) for g, m in grp.items()}
P("I.", json.dumps(out["I_what_prompted"]))
# ---------------- J. example trades
def explain(i):
    o = np.argsort(-np.abs(ctr[i]))[:6]
    return {"date": str(tr["date"].iat[i]), "decision_minute": int(tr["tm"].iat[i]), "side": "call" if sgn[i] > 0 else "put", "score": round(float(tr["score"].iat[i]), 1), "threshold": round(float(thr[trow[i]]), 1),
            "result_c": round(float(res[i]), 0), "minutes_held": int(tr["hold_m"].iat[i]), "seeds_on_this_side": int(side_seed[:, trow[i]].sum() if sgn[i] > 0 else (~side_seed[:, trow[i]]).sum()),
            "reasons": [{"input": NAMES[j], "value_percentile": round(float(pct[i, j]), 0), "added_to_score": round(float(ctr[i, j]), 1)} for j in o]}
ix = np.argsort(res); out["J_examples"] = {"three_worst": [explain(int(i)) for i in ix[:3]], "three_best": [explain(int(i)) for i in ix[-3:][::-1]], "three_typical_winners": [explain(int(i)) for i in ix[np.searchsorted(res[ix], np.median(res[res > 0])) + np.array([-1, 0, 1])]]}
for k, v in out["J_examples"].items():
    for e in v: P("J. %-22s %s" % (k, json.dumps(e)))
json.dump(out, open(os.path.join(HERE, "tree_autopsy_results_v1.json"), "w"), indent=1)
P("DONE")
