#!/usr/bin/env python3
"""Opening the frozen tree (`tree_open_train2_v1.py`), owner 2 Dec 2026: "formulate the rules that frozen tree is taking, and we
inspect them line by line". A DESCRIPTION for understanding; it designs nothing and changes no book.
  A. what the saved model leans on: gain importance of its 70 inputs, calls and puts separately;
  B. which way each input pushes: its contribution to the call score when the input is high against low (2019 - Oct 2025 rows);
  C. what is present when it trades: inputs at its trades against all moments (walk-forward trades as scored in A16);
  D. where its trades lose: results by conditions known at entry (A16 walk-forward trades 2022 - Apr 2026, and the sealed-read trades).
Everything in D is after the fact on spent data: it says where to look, not what works."""
import json, os, sys
import numpy as np
import pandas as pd
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B
import ag_a16_score_train2_v1 as S

CTX = ["15m band position", "30m band position", "1h band position", "4h band position", "daily band position", "higher frames stretched down (count)", "higher frames stretched up (count)",
       "1m midline slope", "5m midline slope", "15m midline slope", "30m midline slope", "15m RSI", "1h RSI", "daily RSI", "15m MACD", "1h MACD", "speed (3 bars)", "acceleration",
       "1m bullish candle score", "1m bearish candle score", "15m bullish candle score", "15m bearish candle score", "1h bullish candle score", "1h bearish candle score",
       "failed pushes up (15 bars)", "failed pushes down (15 bars)", "1m midline hold", "5m midline hold", "daily EMA stack", "1h midline slope", "price vs 1h midline",
       "day push from the open", "day lower tail", "day upper tail", "4h push", "4h lower tail", "4h upper tail", "1h candle flip", "1h NEW0", "4h NEW0",
       "distance to support", "distance to resistance", "5m band width vs normal", "VIX (prior day)", "VIX 5-day change", "opening gap", "time of day (sin)", "time of day (cos)"]
X1 = ["1m body", "1m upper wick", "1m lower wick", "1m body vs normal", "1m volume vs normal", "price vs 1m band", "price vs 5m band", "1m RSI(6)", "1m MACD", "price vs VWAP", "price vs 1m midline", "1m range vs normal"]
X5 = ["5m body", "5m upper wick", "5m lower wick", "5m volume vs normal", "price vs 5m band (5m row)", "price vs 15m band (rolling)", "price vs 30m band (rolling)", "5m RSI(6)", "5m MACD", "5-bar move"]
NAMES = CTX + X1 + X5
MD = os.path.join(HERE, "a17_fwd", "model")
meta = json.load(open(os.path.join(MD, "meta.json")))
boost = {(s, a): lgb.Booster(model_file=os.path.join(MD, "T_s%d_a%d.txt" % (s, a))) for s in meta["seeds"] for a in range(6)}

D = np.load(S.DATA_NPZ); dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"]; gk = D["dec_gk"].astype(np.int64)
spy = np.where(sym == 0)[0]
Xall = np.concatenate([D["Xctx"][spy][:, :48].astype(np.float32), D["X1m"][gk[spy]].astype(np.float32), D["X5m"][gk[spy]].astype(np.float32)], axis=1)
dts, tms = dt[spy], tm[spy]
out = {}

# ---- A. importance
imp = {"call": np.zeros(70), "put": np.zeros(70)}
for (s, a), b in boost.items():
    g = b.feature_importance(importance_type="gain").astype(float); imp["call" if a < 3 else "put"] += g / g.sum()
for k in imp: imp[k] = 100 * imp[k] / imp[k].sum()
# ---- B. direction: contribution to the call-minus-put score, top fifth of the input against bottom fifth
rng = np.random.default_rng(3); tr_rows = np.where(dts <= 20251031)[0]; smp = rng.choice(tr_rows, size=20000, replace=False); Xs = Xall[smp]
contrib = np.zeros((len(smp), 70))
for (s, a), b in boost.items():
    c = b.predict(Xs, pred_contrib=True)[:, :70]; contrib += (c if a < 3 else -c) / (3 * len(meta["seeds"]))
push = np.zeros(70)
for j in range(70):
    lo, hi = np.quantile(Xs[:, j], [0.2, 0.8])
    if hi > lo: push[j] = contrib[Xs[:, j] >= hi, j].mean() - contrib[Xs[:, j] <= lo, j].mean()
order = np.argsort(-(imp["call"] + imp["put"]))
out["A_B_inputs"] = [{"input": NAMES[j], "importance_calls_pct": round(float(imp["call"][j]), 1), "importance_puts_pct": round(float(imp["put"][j]), 1),
                      "high_value_pushes_toward": ("calls" if push[j] > 0 else "puts"), "size_of_push": round(float(abs(push[j])), 2)} for j in order[:25]]
print("A/B. what the tree leans on (share of its splits' gain; which side a HIGH value pushes it to; size of that push in score points)")
for r in out["A_B_inputs"][:22]:
    print("   %-36s calls %4.1f%%  puts %4.1f%%  | high -> %-5s (%.2f)" % (r["input"], r["importance_calls_pct"], r["importance_puts_pct"], r["high_value_pushes_toward"], r["size_of_push"]))
grp = {"candle and bar shape (1m, 5m)": [48, 49, 50, 51, 59, 60, 61, 62, 18, 19, 20, 21, 22, 23], "where price sits in its bands": [0, 1, 2, 3, 4, 5, 6, 53, 54, 64, 65, 66], "slopes, momentum, RSI, MACD": [7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 29, 30, 55, 56, 67, 68, 69],
       "daily / 4h / 1h candle and trend": [28, 31, 32, 33, 34, 35, 36, 37, 38, 39], "levels (support, resistance, VWAP, midlines)": [24, 25, 26, 27, 40, 41, 57, 58], "volatility, VIX, gap, band width": [42, 43, 44, 45, 52, 63], "time of day": [46, 47]}
tot = imp["call"] + imp["put"]; out["A_groups_pct"] = {k: round(float(tot[v].sum() / 2), 1) for k, v in grp.items()}
print("   by family:", out["A_groups_pct"])

# ---- trades: A16 walk-forward (capped, as scored) + the sealed read (no cap, no gap)
key = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(dts, tms))}
trs = []
for ft in B.FOLDS:
    tr, _, _, _, _ = S.score_fold(D, "T", ft, S.ARMS["T"], 0, True); trs.append(tr[["date_int", "tm", "side", "score", "mv_c", "hold_m"]].assign(src="walk-forward"))
T = pd.concat(trs, ignore_index=True); T["row"] = [key[(int(a), int(b))] for a, b in zip(T["date_int"], T["tm"])]
XT = Xall[T["row"].to_numpy()]
sp = os.path.join(HERE, "sealed_read", "sealed_trades_T_ncg.csv"); Z = np.load(os.path.join(HERE, "sealed_read", "sealed_SPY.npz"))
zs = pd.read_csv(sp); zs = zs[zs["date_int"] >= 20260501]; zk = {(int(a), int(b)): i for i, (a, b) in enumerate(zip(Z["dec_dt"], Z["dec_tm"]))}
zr = np.array([zk[(int(a), int(b))] for a, b in zip(zs["date_int"], zs["tm"])]); zg = Z["dec_gk"].astype(np.int64)[zr]
XZ = np.concatenate([Z["Xctx"][zr][:, :48].astype(np.float32), Z["X1m"][zg].astype(np.float32), Z["X5m"][zg].astype(np.float32)], axis=1)
ALL = pd.concat([T[["date_int", "tm", "side", "score", "mv_c", "hold_m", "src"]], zs[["date_int", "tm", "side", "score", "mv_c", "hold_m"]].assign(src="sealed months")], ignore_index=True)
XA = np.concatenate([XT, XZ]); sd = Xall.std(axis=0) + 1e-9; mu = Xall.mean(axis=0)
# ---- C. what is present when it trades
out["C_when_it_trades"] = {}
for nm, m in (("calls", ALL["side"].to_numpy() > 0), ("puts", ALL["side"].to_numpy() < 0)):
    z = (XA[m].mean(axis=0) - mu) / sd; top = np.argsort(-np.abs(z))[:10]
    out["C_when_it_trades"][nm] = [{"input": NAMES[j], "vs_normal_sd": round(float(z[j]), 2)} for j in top]
    print("C. %s (%d trades): unusually %s" % (nm, int(m.sum()), "; ".join("%s %s (%.1f sd)" % ("HIGH" if z[j] > 0 else "LOW", NAMES[j], abs(z[j])) for j in top)))

# ---- D. where its trades lose
ALL["win"] = ALL["mv_c"] > 0
ALL["time"] = pd.cut(ALL["tm"], [0, 629, 719, 839, 999], labels=["09:45-10:25", "10:30-11:55", "12:00-13:55", "14:00-15:40"])
def terc(v, lab): return pd.qcut(pd.Series(v), 3, labels=[lab + " low", lab + " mid", lab + " high"], duplicates="drop").to_numpy()
ALL["vix"] = terc(XA[:, 43], "VIX"); ALL["band width"] = terc(XA[:, 42], "5m band width"); ALL["score"] = terc(ALL["score"].to_numpy(), "score")
h1s, h1v = XA[:, 29], XA[:, 30]; hour = np.where((h1s >= 0.25) & (h1v > 0), 1, np.where((h1s <= -0.25) & (h1v < 0), -1, 0)); sdn = ALL["side"].to_numpy()
ALL["hour"] = np.where(hour == 0, "hour flat", np.where(hour == sdn, "with the hourly trend", "against the hourly trend"))
ALL["daily trend"] = np.where(XA[:, 28] * sdn >= 2, "with the daily stack", np.where(XA[:, 28] * sdn <= -2, "against the daily stack", "daily stack mixed"))
ALL["stretch"] = np.where(XA[:, 54] * sdn >= 0.8, "entered INTO a 5m stretch", np.where(XA[:, 54] * sdn <= -0.8, "entered against a 5m stretch (fade)", "5m not stretched"))
ALL["side_name"] = np.where(sdn > 0, "calls", "puts")
def tab(col):
    rows = []
    for k, g in ALL.groupby(col, observed=True):
        w = g.loc[g["win"], "mv_c"]; l = g.loc[~g["win"], "mv_c"]
        rows.append({"bucket": str(k), "trades": int(len(g)), "winners_pct": round(100 * float(g["win"].mean()), 1), "mean_c": round(float(g["mv_c"].mean()), 1), "avg_winner_c": round(float(w.mean()), 0) if len(w) else None,
                     "avg_loser_c": round(float(l.mean()), 0) if len(l) else None, "t": round(float(B.cl_t(g["mv_c"].to_numpy(), g["date_int"].astype(str).to_numpy())), 2) if len(g) >= 30 else None})
    return rows
out["D_where_it_loses"] = {"all": tab(ALL["src"].map(lambda x: "all trades"))}
print("D. results by conditions known at entry (cents a trade; walk-forward 2022 - Apr 2026 capped as scored, plus the sealed months)")
for col in ("src", "side_name", "time", "hour", "daily trend", "stretch", "vix", "band width", "score"):
    out["D_where_it_loses"][col] = tab(col)
    for r in out["D_where_it_loses"][col]:
        print("   %-13s %-34s trades %4d | winners %4.1f%% | mean %+6.1f (t %s) | avg winner %s, avg loser %s" % (col, r["bucket"], r["trades"], r["winners_pct"], r["mean_c"], r["t"], r["avg_winner_c"], r["avg_loser_c"]))
json.dump(out, open(os.path.join(HERE, "tree_open_results_v1.json"), "w"), indent=1)

# ---- added after the first look: is "calm market" the same thing as "the sealed months"? cross-table of period x VIX third, and by year
ALL["year"] = (ALL["date_int"] // 10000).astype(str)
print("E. period x VIX third:")
for (s_, v_), g in ALL.groupby(["src", "vix"], observed=True):
    print("   %-13s %-9s trades %4d | winners %4.1f%% | mean %+6.1f" % (s_, v_, len(g), 100 * g["win"].mean(), g["mv_c"].mean()))
print("   VIX third cut points (prior-day VIX, standardised input):", [round(float(x), 2) for x in np.quantile(XA[:, 43], [1 / 3, 2 / 3])], "-> VIX about", [round(18 + 8 * float(x), 1) for x in np.quantile(XA[:, 43], [1 / 3, 2 / 3])])
for y, g in ALL.groupby("year"):
    print("   year %s: trades %4d | winners %4.1f%% | mean %+6.1f | share of trades in the low-VIX third %4.0f%%" % (y, len(g), 100 * g["win"].mean(), g["mv_c"].mean(), 100 * (g["vix"] == "VIX low").mean()))
