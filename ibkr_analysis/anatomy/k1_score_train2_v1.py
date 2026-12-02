#!/usr/bin/env python3
"""PREREG K1 step 3 (`k1_score_train2_v1.py`): read the Kronos forecasts by the rule fixed in the plan.
Trade when |forecast return| is at or above the 90th percentile of the previous 60 trading days (none before 20 days);
side = sign of the forecast; enter at the close of the minute after the decision, exit 15 minutes later; one position at a time.
Outcome in cents of SPY move at a $680 price. Controls on the same rule: momentum, reversal, random sides (500 draws)."""
import glob, json, math, os, sys
import numpy as np
import pandas as pd
from scipy.stats import spearmanr

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B

K1 = os.path.join(HERE, "k1")
bars = pd.read_parquet(os.path.join(K1, "k1_bars.parquet")); D = pd.read_parquet(os.path.join(K1, "k1_decisions.parquet"))
c = bars["close"].to_numpy(float); h = bars["high"].to_numpy(float); lo_ = bars["low"].to_numpy(float)
g = D["g"].to_numpy(); dt = D["date"].str.replace("-", "").astype(int).to_numpy(); mm = D["m"].to_numpy()
ent = c[g + 1]; ex = c[g + 16]
fwd_c = (ex / ent - 1.0) * 68000.0                       # what a long entered one minute later makes, cents
real15 = c[g + 15] / c[g] - 1.0                          # the thing forecast: close 15 minutes ahead against the decision close
real_rng = (np.array([h[i + 1:i + 16].max() for i in g]) - np.array([lo_[i + 1:i + 16].min() for i in g])) / c[g]
o_ = bars["open"].to_numpy(float)
mom = c[g] / o_[g - 14] - 1.0                        # the last 15 minutes: open of the bar 14 back to this close (stays inside the day at 09:45)
HALF = 20250601


def trades(score):
    """The plan's rule for a signed score (its sign is the side, its size the strength). Returns the rows traded and their results."""
    thr = B.rolling_thr(dt, np.abs(score), 0.90)
    take, busy_until, cur = [], -1, None
    for i in range(len(g)):
        if dt[i] != cur: cur, busy_until = dt[i], -1
        if abs(score[i]) >= thr[i] and score[i] != 0 and mm[i] > busy_until:
            take.append(i); busy_until = mm[i] + 16
    take = np.array(take, int)
    return take, np.sign(score[take]), np.sign(score[take]) * fwd_c[take]


def summ(name, take, side, res):
    if len(res) < 5: return {"name": name, "trades": int(len(res))}
    d = pd.Series(dt[take]).astype(str).str.replace(r"(\d{4})(\d{2})(\d{2})", r"\1-\2-\3", regex=True).to_numpy()
    h1 = res[dt[take] < HALF]; h2 = res[dt[take] >= HALF]
    return {"name": name, "trades": int(len(res)), "days_with_a_trade": int(len(np.unique(dt[take]))), "mean_c": round(float(res.mean()), 2), "sd_c": round(float(res.std(ddof=1)), 1),
            "t_by_day": round(float(B.cl_t(res, d)), 2), "win_pct": round(100 * float((res > 0).mean()), 1), "long_share_pct": round(100 * float((side > 0).mean()), 1),
            "first_half_mean_c": round(float(h1.mean()), 2) if len(h1) else None, "first_half_n": int(len(h1)), "second_half_mean_c": round(float(h2.mean()), 2) if len(h2) else None, "second_half_n": int(len(h2))}


out = {"decisions": int(len(g)), "days": int(len(np.unique(dt))), "period": [str(D["date"].min()), str(D["date"].max())]}
live = int((np.isfinite(B.rolling_thr(dt, np.abs(mom), 0.90))).sum())
ctrl = {}
for nm, sc in (("momentum (last 15 minutes continue)", mom), ("reversal (last 15 minutes reverse)", -mom)):
    tk, sd_, rs = trades(sc); ctrl[nm] = summ(nm, tk, sd_, rs)
out["controls"] = ctrl
for mk in ("base", "small"):
    fs = sorted(glob.glob(os.path.join(K1, "preds", mk + "_*.npz")), key=lambda p: int(os.path.basename(p).split("_")[1]))
    if not fs: continue
    pc = np.concatenate([np.load(f)["pc"] for f in fs]); ph = np.concatenate([np.load(f)["ph"] for f in fs]); pl = np.concatenate([np.load(f)["pl"] for f in fs])
    if len(pc) != len(g):
        out[mk] = {"error": "forecast count %d does not match the %d decisions" % (len(pc), len(g))}; continue
    fr = pc / c[g] - 1.0
    tk, sd_, rs = trades(fr); s = summ("Kronos-" + mk, tk, sd_, rs)
    rng = np.random.default_rng(7); rand = np.array([(rng.choice([-1.0, 1.0], size=len(tk)) * fwd_c[tk]).mean() for _ in range(500)])
    s["above_random_draws_pct"] = round(100 * float((s.get("mean_c", -1e9) > rand).mean()), 1); s["random_mean_c"] = round(float(rand.mean()), 2)
    ic = spearmanr(fr, real15)[0]; ic1 = spearmanr(fr[dt < HALF], real15[dt < HALF])[0]; ic2 = spearmanr(fr[dt >= HALF], real15[dt >= HALF])[0]
    s["all_decisions"] = {"rank_corr_forecast_vs_real": round(float(ic), 4), "first_half": round(float(ic1), 4), "second_half": round(float(ic2), 4),
                          "hit_rate_pct": round(100 * float((np.sign(fr) == np.sign(real15))[fr != 0].mean()), 2), "forecast_up_share_pct": round(100 * float((fr > 0).mean()), 1),
                          "forecast_sd_bp": round(1e4 * float(fr.std()), 2), "real_sd_bp": round(1e4 * float(real15.std()), 2),
                          "rank_corr_with_momentum": round(float(spearmanr(fr, mom)[0]), 3)}
    s["range_side_reading"] = {"rank_corr_forecast_range_vs_real_range": round(float(spearmanr((ph - pl) / c[g], real_rng)[0]), 3),
                               "rank_corr_last15_range_vs_real_range": round(float(spearmanr((np.array([h[i - 14:i + 1].max() for i in g]) - np.array([lo_[i - 14:i + 1].min() for i in g])) / c[g], real_rng)[0]), 3)}
    m = s.get("mean_c", -1e9); best_ctrl = max(v.get("mean_c", -1e9) for v in ctrl.values())
    ok = (m >= 5.7 and s.get("t_by_day", -9) >= 2.0 and (s.get("first_half_mean_c") or -1) > 0 and (s.get("second_half_mean_c") or -1) > 0 and m > best_ctrl and s["above_random_draws_pct"] >= 95.0)
    s["reading"] = ("STRONG LEAD" if ok and m >= 12.0 else "LEAD") if ok else "NO LEAD"
    out[mk] = s
json.dump(out, open(os.path.join(K1, "k1_results_v1.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
