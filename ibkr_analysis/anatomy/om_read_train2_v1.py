#!/usr/bin/env python3
"""After the real run of the option-money tree (FAIL): what the tree used and what each plan paid. Shown only, on days already read; nothing here is a test."""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, "om_test_train2_v1.py")).read().split("rng = np.random.default_rng(SEED); Yr = Y")[0]; sys.argv = ["x", "noise"]; exec(src)
o = {}
for ty in (2024, 2025):                                                                          # what every buyer of each plan made in the test years (after 3 cents)
    te = YR == ty; o[f"plan_mean_{ty}"] = {f"{s}{h}": round(float(np.nanmean(Y[te][:, :, k])), 4) for k, (s, h) in enumerate(PLANS)}
tr = np.where(YR < 2025)[0][:-5]; X, T = [], []
for k in range(10): f = feats(k, tr)[:, TM].reshape(-1, len(NAMES)); t = np.clip(Y[tr][:, TM, k].reshape(-1), -1, 1); ok = np.isfinite(t) & np.isfinite(f[:, 0]); X.append(f[ok]); T.append(t[ok])
X, T = np.concatenate(X), np.concatenate(T); g = np.zeros(len(NAMES))
for sd in range(5): m = lgb.train(dict(PAR, seed=SEED + sd, bagging_seed=SEED + sd, feature_fraction_seed=SEED + sd), lgb.Dataset(X, T), num_boost_round=600); g += m.feature_importance("gain")
o["share_of_gain_pct"] = {n: round(float(100 * v / g.sum()), 1) for v, n in sorted(zip(g, NAMES), reverse=True)}
GR = {"option price / time": ["ivp", "cheap", "tleft", "hold"], "volume": ["vol5", "vol_day", "vwap"], "look-back levels, trend, past wicks": [n for n in NAMES if n[:3] in ("pl_", "tr_", "rj_")], "EMAs": ["ema20", "ema_run", "ema_rib", "ema_rej", "ema_h1"], "last candles and wicks": ["wick", "wick1", "body", "body0", "rng"], "momentum (5m move, RSI, NEW0)": ["mom5", "rsi6", "new0"], "frozen tree's read": ["n6_own"]}
o["groups_pct"] = {k: round(sum(o["share_of_gain_pct"][n] for n in v), 1) for k, v in GR.items()}
res = scores(Y, (2024, 2025), range(5)); t, _ = trade(res, Y, lambda P: P.mean(0)); t["plan"] = [f"{PLANS[k][0]}{PLANS[k][1]}" for k in t["k"]]; o["trades_by_plan"] = {p: (int(len(q)), round(float(q["y"].mean()), 4)) for p, q in t.groupby("plan")}
t["h"] = t["m"] // 60; o["trades_by_hour"] = {int(h): (int(len(q)), round(float(q["y"].mean()), 4)) for h, q in t.groupby("h")}; o["win_rate"] = round(float((t["y"] > 0).mean()), 3); o["gross_before_cost"] = round(float((t["y"] + 0.03 / t["prem"]).mean()), 4); o["mean_premium"] = round(float(t["prem"].mean()), 2)
json.dump(o, open(os.path.join(OUT, "om_read.json"), "w"), indent=1); print(json.dumps(o, indent=1)); print("OM_READ_END")
