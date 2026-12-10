"""C. The 907 seen gate trades, descriptive only: by action x day type, and a same-day other-minute placebo from the development outcome arrays."""
import json, os
import numpy as np, pandas as pd
W = os.path.expanduser("~/mm/ag_work"); os.chdir(W)
D = np.load("ag_n1_dataset.npz"); dt = D["dec_dt"].astype(np.int64); tm = D["dec_tm"].astype(np.int64); sym = D["dec_sym"].astype(int)
Y = D["Y_moves"].astype(np.float64); EX = D["Y_exm"].astype(np.int64)
T = pd.read_csv("n6_out/n6_gate_trades_v1.csv"); assert len(T) == 907 and int(T["date"].max()) <= 20251119
spy = np.where(sym == 0)[0]; key = pd.Series(spy, index=pd.MultiIndex.from_arrays([dt[spy], tm[spy]]))
r = key.reindex(pd.MultiIndex.from_arrays([T["date"].to_numpy(), T["tm"].to_numpy()])).to_numpy().astype(np.int64); a = T["action"].to_numpy()
assert np.abs(Y[r, a] - T["result_c"].to_numpy()).max() < 1e-3, "gate result differs from the outcome array"
byday = pd.Series(spy).groupby(dt[spy]).apply(lambda s: s.to_numpy()).to_dict()
p_all, p_far, n_all, n_far, p_bef, p_aft = [], [], [], [], [], []
for ri, ai, d, t in zip(r, a, T["date"], T["tm"]):
    rows = byday[d]; oth = rows[tm[rows] != t]; ex_t = EX[ri, ai]
    far = oth[(EX[oth, ai] <= t) | (tm[oth] >= ex_t)]                         # other minutes whose hold does not overlap the trade's hold
    p_all.append(Y[oth, ai].mean()); n_all.append(len(oth)); p_far.append(Y[far, ai].mean() if len(far) else np.nan); n_far.append(len(far))
    e = oth[tm[oth] < t]; l = oth[tm[oth] > t]; p_bef.append(Y[e, ai].mean() if len(e) else np.nan); p_aft.append(Y[l, ai].mean() if len(l) else np.nan)
T["placebo_all"] = p_all; T["placebo_nonoverlap"] = p_far; T["n_all"] = n_all; T["n_far"] = n_far; T["placebo_before"] = p_bef; T["placebo_after"] = p_aft
T["band"] = pd.cut(T["u"], [-np.inf, 0.8, 1.3, np.inf], right=False, labels=["calm u<0.8", "normal 0.8-1.3", "volatile u>=1.3"])
T["act"] = T["action"].map({1: "call_target", 5: "put_target"}); T["year"] = T["date"] // 10000

def se_cluster(v, g):
    v = np.asarray(v, float); s = pd.Series(v - v.mean()).groupby(np.asarray(g)).sum().to_numpy(); G = len(s)
    return float(np.sqrt((s ** 2).sum()) / len(v) * np.sqrt(G / (G - 1))) if len(v) > 1 and G > 1 else float("nan")
def line(x):
    d = x["date"].to_numpy(); out = {"n": int(len(x)), "days": int(x["date"].nunique())}
    for c, nm in (("result_c", "trade"), ("placebo_all", "placebo_all"), ("placebo_nonoverlap", "placebo_nonoverlap"), ("placebo_before", "placebo_earlier_minutes"), ("placebo_after", "placebo_later_minutes")):
        v = x[c].to_numpy(float); ok = np.isfinite(v); out[nm] = [round(float(v[ok].mean()), 1), round(se_cluster(v[ok], d[ok]), 1)]
    for c, nm in (("placebo_all", "trade_minus_placebo_all"), ("placebo_nonoverlap", "trade_minus_placebo_nonoverlap"), ("placebo_before", "trade_minus_earlier"), ("placebo_after", "trade_minus_later")):
        v = (x["result_c"] - x[c]).to_numpy(float); ok = np.isfinite(v); out[nm] = [round(float(v[ok].mean()), 1), round(se_cluster(v[ok], d[ok]), 1), int(ok.sum())]
    return out
res = {"all": line(T), "mean_other_minutes_per_trade": round(float(np.mean(n_all)), 1), "mean_nonoverlap_minutes_per_trade": round(float(np.mean(n_far)), 1),
       "by_action": {k: line(g) for k, g in T.groupby("act")}, "by_band": {str(k): line(g) for k, g in T.groupby("band", observed=True)},
       "by_action_band": {"%s | %s" % k: line(g) for k, g in T.groupby(["act", "band"], observed=True)}, "by_year": {str(k): line(g) for k, g in T.groupby("year")}}
json.dump(res, open(os.path.join(W, "n6_free_checks", "c_gate_trades.json"), "w"), indent=1); print(json.dumps(res, indent=1))
