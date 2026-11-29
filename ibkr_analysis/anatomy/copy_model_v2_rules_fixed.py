"""PREREG_2026-11-28_copy-model-v2-rules_v1.md. Part 1: v1 inputs + the owner's 5 clarified rules as 10 inputs, same 470 examples / folds.
Part 2: his holding-time rule on his priced Desk calls. Laptop only."""
import json, os, sys
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
src = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read()
exec(src.split("# ---- examples")[0])                       # unified clean data, bars(), feats64(), sma_cn()


def rules(d, t):
    B1 = bars(d, t, 1, 1, False); c, hi, lo = B1.c.values, B1.h.values, B1.l.values
    mid = pd.Series(c).rolling(20).mean().values; sd = pd.Series(c).rolling(20).std(ddof=0).values
    def bandpos(B):
        cc = B.c.values; m = pd.Series(cc).rolling(20).mean().values[-1]; s = pd.Series(cc).rolling(20).std(ddof=0).values[-1]; return (cc[-1] - m) / max(2 * s, 1e-9)
    bp = [bandpos(bars(d, t, w, nd, fm)) for w, nd, fm, _ in SPEC]
    n_up, n_dn = sum(x > 0.8 for x in bp), sum(x < -0.8 for x in bp)
    def fail(sign):            # sign -1: lost the middle line downward and failed to recover
        k = len(c); below = sign * (c - mid) > 0
        for i in range(k - 10, k):
            if below[i] and not below[i - 1]:
                after = range(i + 1, k)
                touched = any(abs((hi[j] if sign < 0 else lo[j]) - mid[j]) <= 0.1 * sd[j] or sign * ((hi[j] if sign < 0 else lo[j]) - mid[j]) <= 0 for j in after)
                return int(touched and all(below[j] for j in after) and len(after) > 0)
        return 0
    H = bars(d, t, 60, 30, True); hh, ll_, oo, cc = H.h.values, H.l.values, H.o.values, H.c.values
    flip_dn = int(cc[-1] < oo[-1] and hh[-1] >= hh[-20:].max()); flip_up = int(cc[-1] > oo[-1] and ll_[-1] <= ll_[-20:].min())
    T = BY[d][BY[d].m < t]; early = T[T.m < t - 30]; s1 = max(sd[-1], 1e-9)
    brk_hi = (c[-1] - early.h.max()) / s1 if len(early) else 0.0; brk_lo = (early.l.min() - c[-1]) / s1 if len(early) else 0.0
    return [n_up, n_dn, fail(-1), fail(1), flip_dn, flip_up, int(lo[-10:].min() > lo[-20:-10].min()), int(hi[-10:].max() < hi[-20:-10].max()), brk_hi, brk_lo], bp


exec(src.split("# ---- examples")[1].split("print(\"examples\"")[0].replace("S.append(np.concatenate(sv)); F.append(fv)",
                                                                           "S.append(np.concatenate(sv)); F.append(fv + rules(r.date, r.t)[0])"))
F = np.nan_to_num(np.array(F, float)); y = E.y.values
print("examples", len(E), "| inputs", F.shape[1])
fit_src = src.split("def fit(")[1].split("ud = np.array")[0]; exec("def fit(" + fit_src)
ud = np.array(sorted(E.date.unique())); rng = np.random.default_rng(5); rng.shuffle(ud); fold_of = {d: i % 10 for i, d in enumerate(ud)}
fold = E.date.map(fold_of).values; pv1, pv2 = np.zeros(len(y)), np.zeros(len(y))
for k in range(10):
    tr, te = fold != k, fold == k
    pv1[te] = fit(F[tr, :60], y[tr], 0.2)(F[te, :60]); pv2[te] = fit(F[tr], y[tr], 0.2)(F[te])
a1, a2 = np.mean((pv1 > 0.5) == (y == 1)), np.mean((pv2 > 0.5) == (y == 1))
print(f"PART 1 held-out agreement: v1 inputs {a1:.1%} | v2 (+ his rules) {a2:.1%} | PASS (>= 68.8%): {a2 >= 0.688}")
for s in ("desk", "moomoo", "IBKR"):
    m = E.src.values == s; print(f"   {s:7s} v1 {np.mean(((pv1 > 0.5) == (y == 1))[m]):.1%}  v2 {np.mean(((pv2 > 0.5) == (y == 1))[m]):.1%}")
full_m = fit(F, y, 0.2); names = ["n_up_str", "n_dn_str", "fail_mid_dn", "fail_mid_up", "flip_dn_1h", "flip_up_1h", "ll_stopped", "hh_stopped", "brk_hi", "brk_lo"]
print("   rule inputs, mean when he bought vs sold:", {n: (round(F[y == 1, 60 + i].mean(), 2), round(F[y == 0, 60 + i].mean(), 2)) for i, n in enumerate(names)})

# ---- Part 2: holding-time rule on his priced Desk calls
A = {}
import glob
for f in glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json")):
    a = json.load(open(f, encoding="utf8")); A[a["mid"]] = a
K = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\replay_desk_key_v1.json")); Q = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_v1.parquet"))
P = pd.read_csv(os.path.join(AN, "owner_calls_options", "owner_calls_priced_v1.csv"))


def leg(mid, h, right):
    q = Q[Q.id == mid]; t = K[mid]["t"]; q1 = q[q.minute == t + 1]
    if q.und.iloc[0] == "SPY": S0 = q.s0.iloc[0]
    else:
        cc = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K"); pp = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
        j = pd.concat([((cc.bid + cc.ask) / 2).rename("C"), ((pp.bid + pp.ask) / 2).rename("P")], axis=1, join="inner").dropna()
        k0 = (j.C - j.P).abs().idxmin(); S0 = k0 + j.loc[k0, "C"] - j.loc[k0, "P"]
    kk = min(sorted(set(q1.K)), key=lambda k: abs(k - S0)); s = q[(q.right == right) & (q.K == kk)].set_index("minute").sort_index()
    a0 = float(s.loc[t + 1].ask); x = s[(s.index <= t + 1 + h) & (s.ask > 0)].iloc[-1]; return (max(np.nan_to_num(float(x.bid)), 0) - a0) / a0 * 100


rows = []
for r in P.itertuples():
    d, t = K[r.id]["date"], K[r.id]["t"]; sgn = 1 if r.dir == "buy" else -1; R_, bp = rules(d, t)
    room = (max(bp[0], bp[1]) > 0.8 if sgn > 0 else min(bp[0], bp[1]) < -0.8) and (bp[5] < 0 if sgn > 0 else bp[5] > 0)
    day_ = BY[d]; pre = day_[day_.m < t]; nxt = day_[(day_.m >= t) & (day_.m < t + 30)]
    brk = (nxt.c > pre.h.max()).any() if sgn > 0 else (nxt.c < pre.l.min()).any()
    h = 60 if (room or brk) else 30; right = "C" if sgn > 0 else "P"
    rows.append(dict(id=r.id, own=r.own, rule=leg(r.id, h, right), f30=leg(r.id, 30, right), f60=leg(r.id, 60, right), h=h, why=("room" if room else "") + ("break" if brk else "")))
R = pd.DataFrame(rows)
print(f"\nPART 2 ({len(R)} priced calls, % of premium a trade): his own holds {R.own.mean():+.1f}% | rule {R.rule.mean():+.1f}% | fixed 30 {R.f30.mean():+.1f}% | fixed 60 {R.f60.mean():+.1f}%")
print("   rule chose 60 min on", int((R.h == 60).sum()), "calls (room", int(R.why.str.contains("room").sum()), ", break", int(R.why.str.contains("break").sum()), ")")
print("   PASS:", bool(R.rule.mean() > R.own.mean() and R.rule.mean() > R.f30.mean() and R.rule.mean() > R.f60.mean() and R.rule.mean() > 0))
R.to_csv(os.path.join(AN, "copy_model_v2_rules_part2_fixed.csv"), index=False)
