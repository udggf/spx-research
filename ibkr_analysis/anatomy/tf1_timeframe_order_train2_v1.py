#!/usr/bin/env python3
"""PREREG TF1 (`tf1_timeframe_order_train2_v1.py`): identification check of the owner's cross-timeframe reads. No model, no rule.
Q1: the hour has a direction; does the move in that direction differ when the 1m / 5m agree, are silent, or point the other way?
Q2: the 1m / 5m turn first; does the hour follow more often than it would anyway, and which way does price go?
States come from columns already in `ag_a12_dataset.npz` (SPY, 5-minute decisions, to 30 Apr 2026)."""
import glob, json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a15_score_train2_v1 as B

MM = os.path.expanduser("~/mm")
D = np.load(os.path.join(HERE, "ag_a12_dataset.npz"))
dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); gk = D["dec_gk"].astype(np.int64); X = D["Xctx"].astype(np.float32)
assert dt.max() <= 20260430
slp1, slp5, h1_slp, h1_vs = X[:, 7], X[:, 8], X[:, 29], X[:, 30]
b1 = D["X1m"][gk][:, 5].astype(np.float32)                                    # price against the 1-minute midline
L = np.where((h1_slp >= 0.25) & (h1_vs > 0), 1, np.where((h1_slp <= -0.25) & (h1_vs < 0), -1, 0))
Sd = np.where((slp1 > 0.5) & (slp5 > 0.5) & (b1 > 0), 1, np.where((slp1 < -0.5) & (slp5 < -0.5) & (b1 < 0), -1, 0))

fs = [f for f in sorted(glob.glob(MM + "/in/moomoo/1m/SPY/*.parquet")) if "2018-11" <= os.path.basename(f)[:7] <= "2026-04"]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "close"]) for f in fs], ignore_index=True)
ts = pd.to_datetime(raw["time_key"].astype(str)); raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
px = raw[(raw["m"] >= 571) & (raw["m"] <= 960)].drop_duplicates(["di", "m"]).set_index(["di", "m"])["close"]
R = pd.DataFrame({"dt": dt, "tm": tm, "L": L, "S": Sd})
ent = px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1])).to_numpy()
for H in (15, 30, 60):
    ex = px.reindex(pd.MultiIndex.from_arrays([dt, tm + 1 + H])).to_numpy()
    R["f%d" % H] = (ex / ent - 1.0) * 68000.0
R["date"] = [B.dt_str(x) for x in dt]
R["prevS"] = R.groupby("dt")["S"].shift(1).fillna(0).astype(int); R["fresh"] = (R["S"] != 0) & (R["S"] != R["prevS"])
P1, P2 = R["dt"] < 20220101, R["dt"] >= 20220101


def ms(v, dates):
    v = np.asarray(v, float); ok = np.isfinite(v); v = v[ok]; d = np.asarray(dates)[ok]
    return (round(float(v.mean()), 2), round(float(B.cl_t(v, d)), 2), int(len(v))) if len(v) > 30 else (None, None, int(len(v)))


def diff(a, b, col):
    """Day-by-day difference of means between two groups of rows (days that have both), with a t on the daily differences."""
    da = a.groupby("date")[col].mean(); db = b.groupby("date")[col].mean(); j = pd.concat([da, db], axis=1, keys=["a", "b"]).dropna()
    d = (j["a"] - j["b"]).to_numpy()
    return (round(float(d.mean()), 2), round(float(d.mean() / d.std(ddof=1) * np.sqrt(len(d))), 2), int(len(d))) if len(d) > 30 else (None, None, int(len(d)))


out = {"rows": int(len(R)), "share_hour_up_down_flat_pct": [round(100 * float((L == v).mean()), 1) for v in (1, -1, 0)], "share_short_up_down_silent_pct": [round(100 * float((Sd == v).mean()), 1) for v in (1, -1, 0)]}
# ---- Q1
Q = R[R["L"] != 0].copy()
for H in (15, 30, 60): Q["g%d" % H] = Q["L"] * Q["f%d" % H]              # move in the hour's direction
grp = {"agree": Q[Q["S"] == Q["L"]], "silent": Q[Q["S"] == 0], "against": Q[Q["S"] == -Q["L"]]}
q1 = {k: {"share_pct": round(100 * len(g) / len(Q), 1), **{"move_%dm" % H: ms(g["g%d" % H], g["date"]) for H in (15, 30, 60)}} for k, g in grp.items()}
q1["agree_minus_silent"] = {"%dm" % H: {"all": diff(grp["agree"], grp["silent"], "g%d" % H), "2019_2021": diff(grp["agree"][grp["agree"]["dt"] < 20220101], grp["silent"][grp["silent"]["dt"] < 20220101], "g%d" % H),
                                         "2022_Apr2026": diff(grp["agree"][grp["agree"]["dt"] >= 20220101], grp["silent"][grp["silent"]["dt"] >= 20220101], "g%d" % H)} for H in (15, 30, 60)}
q1["against_minus_silent"] = {"%dm" % H: diff(grp["against"], grp["silent"], "g%d" % H) for H in (15, 30, 60)}
# the wait: from a silent moment with the hour set, minutes until the short timeframes agree (same day, same hour direction), and the move given up
waits, gone, never = [], [], 0
for d, g in Q.groupby("dt"):
    g = g.reset_index(drop=True); t_ = g["tm"].to_numpy(); s_ = g["S"].to_numpy(); l_ = g["L"].to_numpy(); e_ = px.reindex(pd.MultiIndex.from_arrays([np.full(len(g), d), t_ + 1])).to_numpy()
    for i in range(len(g)):
        if s_[i] != 0: continue
        nxt = [j for j in range(i + 1, len(g)) if l_[j] == l_[i] and s_[j] == l_[i]]
        if not nxt: never += 1; continue
        j = nxt[0]; waits.append(t_[j] - t_[i]); gone.append(l_[i] * (e_[j] / e_[i] - 1.0) * 68000.0)
q1["the_wait"] = {"silent_moments": int((Q["S"] == 0).sum()), "short_timeframes_agree_later_same_day_pct": round(100 * len(waits) / max(len(waits) + never, 1), 1),
                  "median_minutes_waited": float(np.median(waits)), "mean_move_already_gone_c": round(float(np.nanmean(gone)), 2), "median_move_already_gone_c": round(float(np.nanmedian(gone)), 2)}
v = q1["agree_minus_silent"]["30m"]
q1["reading_30m"] = "VALID READ" if (v["all"][1] is not None and abs(v["all"][1]) >= 2 and np.sign(v["2019_2021"][0]) == np.sign(v["2022_Apr2026"][0])) else "NOT SHOWN"
out["Q1_hour_has_direction"] = q1
# ---- Q2
R["key"] = np.arange(len(R))
def hour_follows(side_col, win):
    """For each row: does the hour take the given side at any decision within `win` minutes later the same day?"""
    res = np.zeros(len(R), bool)
    for d, g in R.groupby("dt"):
        t_ = g["tm"].to_numpy(); l_ = g["L"].to_numpy(); s_ = g[side_col].to_numpy(); k_ = g["key"].to_numpy()
        for i in range(len(g)):
            if s_[i] == 0: continue
            j = (t_ > t_[i]) & (t_ <= t_[i] + win)
            res[k_[i]] = bool((l_[j] == s_[i]).any())
    return res
q2 = {}
# test rows: a fresh short sign the hour does not share. Comparison rows: same hour state, same side asked, no fresh sign (short silent).
R["ask"] = np.where(R["fresh"], R["S"], 0)
T_ = R[(R["ask"] != 0) & (R["L"] != R["ask"])].copy()
for win in (30, 60): T_["fol%d" % win] = hour_follows("ask", win)[T_["key"].to_numpy()]
for H in (15, 30, 60): T_["g%d" % H] = T_["ask"] * T_["f%d" % H]
base_rows = []
for side in (1, -1):
    Cc = R[(R["S"] == 0) & (R["L"] != side)].copy(); Cc["ask2"] = side; base_rows.append(Cc)
Cb = pd.concat(base_rows, ignore_index=True)
fol = {}
for win in (30, 60):
    # the hour takes side `ask2` within the window
    f = np.zeros(len(Cb), bool); idx = {(d, t): l for d, t, l in zip(R["dt"], R["tm"], R["L"])}
    for i, (d, t, s) in enumerate(zip(Cb["dt"].to_numpy(), Cb["tm"].to_numpy(), Cb["ask2"].to_numpy())):
        f[i] = any(idx.get((d, t + k)) == s for k in range(5, win + 1, 5))
    Cb["fol%d" % win] = f
for H in (15, 30, 60): Cb["g%d" % H] = Cb["ask2"] * Cb["f%d" % H]
for nm, tt, cc in (("hour_flat", T_[T_["L"] == 0], Cb[Cb["L"] == 0]), ("hour_opposite", T_[T_["L"] == -T_["ask"]], Cb[Cb["L"] == -Cb["ask2"]])):
    o = {"fresh_signs": int(len(tt)), "comparison_moments": int(len(cc))}
    for win in (30, 60):
        o["hour_follows_within_%dm_pct" % win] = {"with_fresh_sign": round(100 * float(tt["fol%d" % win].mean()), 1), "without": round(100 * float(cc["fol%d" % win].mean()), 1),
                                                  "difference_points_t": diff(tt.assign(v=tt["fol%d" % win].astype(float) * 100), cc.assign(v=cc["fol%d" % win].astype(float) * 100), "v")}
    for H in (15, 30, 60):
        o["move_in_sign_direction_%dm" % H] = {"with_fresh_sign": ms(tt["g%d" % H], tt["date"]), "without": ms(cc["g%d" % H], cc["date"]), "difference": diff(tt, cc, "g%d" % H),
                                               "2019_2021": diff(tt[tt["dt"] < 20220101], cc[cc["dt"] < 20220101], "g%d" % H), "2022_Apr2026": diff(tt[tt["dt"] >= 20220101], cc[cc["dt"] >= 20220101], "g%d" % H)}
    d60 = o["hour_follows_within_60m_pct"]["difference_points_t"]; mv = o["move_in_sign_direction_30m"]
    o["reading_hour_follows"] = "VALID READ" if (d60[1] is not None and abs(d60[1]) >= 2) else "NOT SHOWN"
    o["reading_price_30m"] = "VALID READ" if (mv["difference"][1] is not None and abs(mv["difference"][1]) >= 2 and np.sign(mv["2019_2021"][0]) == np.sign(mv["2022_Apr2026"][0])) else "NOT SHOWN"
    q2[nm] = o
out["Q2_short_turns_first"] = q2
json.dump(out, open(os.path.join(HERE, "tf1_results_v1.json"), "w"), indent=1)
print(json.dumps(out, indent=1))


# ---- CORRECTION ADDED AFTER THE FIRST READ (2 Dec 2026). The planned `diff` pairs the two groups on days that contain BOTH. That is a
# selection on the future: a day that has an "agree" moment is a day on which price did move that way, so the silent moments of the same
# day look good by construction (the planned figures, -25 to -75 cents with t of -11 to -16, against group means that differ by 3 cents,
# are that artefact). The honest comparison uses every row of each group, with a day-clustered standard error for the difference of means.
def cdiff(a, b, col):
    ya = a[col].to_numpy(float); yb = b[col].to_numpy(float); da = a["date"].to_numpy(); dbb = b["date"].to_numpy()
    oka, okb = np.isfinite(ya), np.isfinite(yb); ya, da, yb, dbb = ya[oka], da[oka], yb[okb], dbb[okb]
    if len(ya) < 30 or len(yb) < 30: return (None, None)
    y = np.concatenate([ya, yb]); x = np.concatenate([np.ones(len(ya)), np.zeros(len(yb))]); d = np.concatenate([da, dbb])
    beta = ya.mean() - yb.mean(); e = y - np.where(x == 1, ya.mean(), yb.mean()); xt = x - x.mean()
    se = np.sqrt((pd.Series(xt * e).groupby(d).sum() ** 2).sum()) / (xt ** 2).sum()
    return (round(float(beta), 2), round(float(beta / se), 2))


cor = {"Q1": {}, "Q2": {}}
for H in (15, 30, 60):
    c = "g%d" % H
    cor["Q1"]["%dm" % H] = {"agree_minus_silent": {"all": cdiff(grp["agree"], grp["silent"], c), "2019_2021": cdiff(grp["agree"][grp["agree"]["dt"] < 20220101], grp["silent"][grp["silent"]["dt"] < 20220101], c),
                                                  "2022_Apr2026": cdiff(grp["agree"][grp["agree"]["dt"] >= 20220101], grp["silent"][grp["silent"]["dt"] >= 20220101], c)},
                            "against_minus_silent": {"all": cdiff(grp["against"], grp["silent"], c), "2019_2021": cdiff(grp["against"][grp["against"]["dt"] < 20220101], grp["silent"][grp["silent"]["dt"] < 20220101], c),
                                                    "2022_Apr2026": cdiff(grp["against"][grp["against"]["dt"] >= 20220101], grp["silent"][grp["silent"]["dt"] >= 20220101], c)}}
    for nm, tt, cc in (("hour_flat", T_[T_["L"] == 0], Cb[Cb["L"] == 0]), ("hour_opposite", T_[T_["L"] == -T_["ask"]], Cb[Cb["L"] == -Cb["ask2"]])):
        cor["Q2"].setdefault(nm, {})["%dm" % H] = {"all": cdiff(tt, cc, c), "2019_2021": cdiff(tt[tt["dt"] < 20220101], cc[cc["dt"] < 20220101], c), "2022_Apr2026": cdiff(tt[tt["dt"] >= 20220101], cc[cc["dt"] >= 20220101], c)}
tt, cc = T_[T_["L"] == 0], Cb[Cb["L"] == 0]
cor["Q2"]["hour_flat"]["hour_follows_60m_points"] = cdiff(tt.assign(v=tt["fol60"].astype(float) * 100), cc.assign(v=cc["fol60"].astype(float) * 100), "v")
out["corrected_differences_all_rows_day_clustered"] = cor
json.dump(out, open(os.path.join(HERE, "tf1_results_v1.json"), "w"), indent=1)
print("CORRECTED:", json.dumps(cor))
