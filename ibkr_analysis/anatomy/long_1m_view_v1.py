"""PREREG_2026-11-28_long-1m-view_v1.md: the owner's long 1-minute view (last 150 candles) as 11 inputs. Laptop only."""
import json, os, sys, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
src2 = open(os.path.join(AN, "copy_model_v2_rules.py"), encoding="utf8").read()
src = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read()
exec(src.split("# ---- examples")[0])
exec("def rules(" + src2.split("def rules(")[1].split("\n\n\nexec(")[0])
NAMES = ["pos150", "to_hi150", "to_lo150", "tests_hi", "tests_lo", "squeeze", "slope150", "chop60", "struct", "brk_up15", "brk_dn15"]


def pivots(x, kind):
    n = len(x); out = []
    for i in range(5, n - 5):
        w = x[i - 5:i + 6]
        if (kind == "hi" and x[i] == w.max()) or (kind == "lo" and x[i] == w.min()): out.append(i)
    return out


def long_view(d, t):
    B = bars(d, t, 1, 1, False).iloc[-170:]; c_all = B.c.values
    mid_all = pd.Series(c_all).rolling(20).mean().values; sd_all = pd.Series(c_all).rolling(20).std(ddof=0).values
    B = B.iloc[-150:]; c, hi, lo = B.c.values, B.h.values, B.l.values; mid, sd = mid_all[-150:], sd_all[-150:]
    H, L = hi.max(), lo.min(); rng_ = max(H - L, 1e-9); s = max(sd[-1], 1e-9)
    ph, pl = pivots(hi, "hi"), pivots(lo, "lo")
    tests_hi = sum(hi[i] >= H - 0.15 * rng_ for i in ph); tests_lo = sum(lo[i] <= L + 0.15 * rng_ for i in pl)
    bw = 4 * sd; squeeze = bw[-1] / max(np.nanmedian(bw), 1e-9)
    slope = np.polyfit(np.arange(150), c, 1)[0] * 150 / rng_
    above = (c[-60:] - mid[-60:]) > 0; chop = int(np.sum(above[1:] != above[:-1]))
    st = (np.sign(lo[pl[-1]] - lo[pl[-2]]) if len(pl) >= 2 else 0) + (np.sign(hi[ph[-1]] - hi[ph[-2]]) if len(ph) >= 2 else 0)
    eH, eL = hi[:-15].max(), lo[:-15].min()
    return [(c[-1] - L) / rng_, min((H - c[-1]) / s, 10), min((c[-1] - L) / s, 10), tests_hi, tests_lo, squeeze, slope, chop, st,
            (c[-1] - eH) / s, (eL - c[-1]) / s]


# ---- Test A: same 470 examples / folds
exec(src.split("# ---- examples")[1].split("print(\"examples\"")[0].replace(
    "S.append(np.concatenate(sv)); F.append(fv)", "S.append(np.concatenate(sv)); F.append(fv + rules(r.date, r.t)[0] + long_view(r.date, r.t))"))
F = np.nan_to_num(np.array(F, float)); y = E.y.values
print("examples", len(E), "| inputs", F.shape[1])
fit_src = src.split("def fit(")[1].split("ud = np.array")[0]; exec("def fit(" + fit_src)
ud = np.array(sorted(E.date.unique())); rng = np.random.default_rng(5); rng.shuffle(ud); fold_of = {d: i % 10 for i, d in enumerate(ud)}
fold = E.date.map(fold_of).values
cols = {"v1": list(range(60)), "v1+long": list(range(60)) + list(range(70, 81)), "v1+rules+long": list(range(81))}
pv = {k: np.zeros(len(y)) for k in cols}
for k in range(10):
    tr, te = fold != k, fold == k
    for n, cc in cols.items(): pv[n][te] = fit(F[tr][:, cc], y[tr], 0.2)(F[te][:, cc])
print("TEST A held-out agreement (bar 68.8%):")
for n in cols:
    ok = (pv[n] > 0.5) == (y == 1); print(f"   {n:14s} all {ok.mean():.1%} | desk {ok[E.src.values == 'desk'].mean():.1%}")
LV = F[:, 70:81]
print("   long-view inputs, mean when he bought vs sold:", {nm: (round(LV[y == 1, i].mean(), 2), round(LV[y == 0, i].mean(), 2)) for i, nm in enumerate(NAMES)})

# ---- Test B: 60 min vs less on his Desk trades
K = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\replay_desk_key_v1.json")); rows = []
for f in sorted(glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json"))):
    a = json.load(open(f, encoding="utf8"))
    if a["dir"] == "hold": continue
    d, t = K[a["mid"]]["date"], K[a["mid"]]["t"]
    if d not in di or di[d] < 220: continue
    sgn = 1 if a["dir"] == "buy" else -1
    rows.append(dict(mid=a["mid"], n=int(a["mid"][1:]), d=d, t=t, sgn=sgn, y60=int(a["horizon"] == 60)))
D = pd.DataFrame(rows)
# v1 inputs for the Desk rows: reuse the 470 table (desk rows carry the same date / minute)
key = {(r.date, int(r.t)): i for i, r in enumerate(E.itertuples()) if r.src == "desk"}
D = D[[(r.d, r.t) in key for r in D.itertuples()]].reset_index(drop=True)
idx = np.array([key[(r.d, r.t)] for r in D.itertuples()])
X1 = F[idx][:, :60] * 1.0; XL = F[idx][:, 70:81] * 1.0
sg = D.sgn.values[:, None]
dirx = lambda X: np.hstack([X, X * sg])     # direction-aware copies (a stretched-up 1m means different things for a buy and a sell)
yb = D.y60.values; n = len(yb)
def loo(X):
    p = np.zeros(n)
    for i in range(n):
        m = np.arange(n) != i; p[i] = fit(X[m], yb[m], 1.0)(X[i:i + 1])[0]
    return (p > 0.5).astype(int)
pa, pb = loo(dirx(X1)), loo(dirx(np.hstack([X1, XL])))
maj = max(yb.mean(), 1 - yb.mean())
print(f"\nTEST B (his {n} Desk trades, 60 min = {yb.sum()}): always-majority {maj:.1%} | v1 {np.mean(pa == yb):.1%} | v1+long {np.mean(pb == yb):.1%}")
fs = D.n.values >= 69
print(f"   full-screen {fs.sum()}: majority {max(yb[fs].mean(), 1 - yb[fs].mean()):.1%} | v1 {np.mean((pa == yb)[fs]):.1%} | v1+long {np.mean((pb == yb)[fs]):.1%}")
print("   PASS B:", bool(np.mean(pb == yb) > maj and np.mean(pb == yb) - np.mean(pa == yb) >= 0.05))
print("   long-view inputs (signed by trade direction where directional), mean on his 60-min vs shorter calls:")
for i, nm in enumerate(NAMES):
    v = XL[:, i] * (D.sgn.values if nm in ("pos150", "slope150", "struct") else 1)
    print(f"      {nm:9s} 60: {v[yb == 1].mean():+.2f}   <60: {v[yb == 0].mean():+.2f}")
