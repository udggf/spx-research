"""Independent audit of Antigravity Task 3 Addendum v2 (28 Nov 2026). Own code; uses only the 96 answered moments + teach-back 30;
never reads s045-s079 answers. Research only.
1. Hybrid-MustHave (18+TB) nested-LOO kappa: rebuilt with my own feature code + a label-shuffle placebo through the same pipeline.
2. E2_5m2_1h exit on the owner's 64 priced calls with my own pricer (NaN bid = $0), vs fixed 60 and his own holds; paired bootstrap.
3. kNN-ShapeColor (8 in) money: my own features, k sensitivity, trim, top-trade dependence, random-direction percentile."""
import os, sys, json, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
br = open(os.path.join(AN, "bot_rerun_clarif5_7_v1.py"), encoding="utf8").read()
exec(br.split("# ---- Tests 1 and 2: his calls")[0])                 # BY, bars, feats64, rules, fit, M (96 + notes), opt_series, ret (NaN-safe)
EDITED = {"s014", "s016", "s022", "s024", "s040", "s041"}
M = M.reset_index(drop=True); M["edited"] = M.id.isin(EDITED)
KT = json.load(open(os.path.join(IB, "paper_bots", "teachback_key_v1_LOCAL_ONLY.json")))
TB = []
for f in sorted(glob.glob(os.path.join(AN, "teachback_answers", "data", "users", "me", "t*.json"))):
    a = json.load(open(f, encoding="utf8")); TB.append(dict(id=a["mid"], date=KT[a["mid"]]["date"], t=KT[a["mid"]]["t"], dir=a["own"]))
TB = pd.DataFrame(TB); CL = ["buy", "hold", "sell"]
yv = np.array([CL.index(x) for x in M.dir]); yt = np.array([CL.index(x) for x in TB.dir])


def shapes(B):
    o, h, l, c = B.o.values[-1], B.h.values[-1], B.l.values[-1], B.c.values[-1]; rg = max(h - l, 1e-9)
    return (c - o) / rg, (min(o, c) - l) / rg - (h - max(o, c)) / rg


def my18(d, t):
    v = []; [v.extend(feats64(bars(d, t, w, nd, fm))) for w, nd, fm, _ in SPEC]   # 6 x 10: band, slope, rsi, n0s, n0m, n0l, body, uwick, lwick, mom3
    ru = rules(d, t)[0]; T = BY[d]; gap = (T.o.iloc[0] / BY[days[di[d] - 1]].c.iloc[-1] - 1) * 100
    Db, Dt = shapes(bars(d, t, 390, 200, True)); Hb, Ht = shapes(bars(d, t, 240, 60, True)); hb, ht = shapes(bars(d, t, 60, 30, True))
    c15 = bars(d, t, 15, 8, False).c.values[-13:]; eff = abs(c15[-1] - c15[0]) / max(np.abs(np.diff(c15)).sum(), 1e-9)
    return [Db, Dt, Hb, Ht, hb, ht, 0.5 * (v[40] + v[50]), 0.5 * (v[41] + v[51]), v[0], (ru[3] - ru[2]) + np.clip(v[10], -1, 1),
            v[6], v[16] + 0.5 * (v[18] - v[17]), np.clip(ru[8], -2, 2) - np.clip(ru[9], -2, 2), (ru[0] - ru[1]) / 6, ru[5] - ru[4], gap, abs(gap), eff]


SH8 = [0, 1, 2, 3, 15, 10, 11, 8]          # D_body, D_tail_asym, 4h_body, 4h_tail_asym, gap, m1_body, m5_body_tail, m1_band
X = np.nan_to_num(np.array([my18(r.date, r.t) for r in M.itertuples()], float)); XT = np.nan_to_num(np.array([my18(r.date, r.t) for r in TB.itertuples()], float))


def knnP(Xtr, ytr, Xte, k):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; A, Bz = (Xtr - mu) / sd, (Xte - mu) / sd; out = np.zeros((len(Bz), 3))
    for i, b in enumerate(Bz):
        dd = np.sqrt(((A - b) ** 2).sum(1)); nn = np.argsort(dd)[:k]; w = 1 / (dd[nn] + 0.15)
        out[i] = [w[ytr[nn] == c].sum() / w.sum() for c in range(3)]
    return out


def logP(Xtr, ytr, Xte, lam, it=400, lr=0.12):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; A, Bz = (Xtr - mu) / sd, (Xte - mu) / sd; n = len(ytr)
    cw = np.sqrt((n / 3) / np.maximum(np.bincount(ytr, minlength=3), 1)); sw = cw[ytr] / cw[ytr].mean(); Y = np.eye(3)[ytr]
    W = np.zeros((A.shape[1], 3)); b = np.zeros(3)
    for _ in range(it):
        L = A @ W + b; L -= L.max(1, keepdims=True); P = np.exp(L); P /= P.sum(1, keepdims=True); g = (P - Y) * sw[:, None]
        W -= lr * (A.T @ g / n + lam * W); b -= lr * g.mean(0)
    L = Bz @ W + b; L -= L.max(1, keepdims=True); P = np.exp(L); return P / P.sum(1, keepdims=True)


def kap(a, b):
    po = np.mean(a == b); pe = sum(np.mean(a == k) * np.mean(b == k) for k in range(3)); return (po - pe) / (1 - pe) if pe < 1 else 0.0


def hybrid_nested(Xm, y, Xe, ye):
    n = len(y); P = np.zeros((n, 3))
    for i in range(n):
        tr = np.arange(n) != i; Xa, ya = Xm[tr], y[tr]
        def inner_knn(k):
            p = np.zeros(len(ya), int)
            for j in range(len(ya)):
                m = np.arange(len(ya)) != j; p[j] = knnP(np.vstack([Xa[m], Xe]), np.r_[ya[m], ye], Xa[j:j + 1], k).argmax()
            return kap(ya, p)
        def inner_log(lam):
            p = np.zeros(len(ya), int)
            for f in range(5):
                va = np.arange(len(ya)) % 5 == f; p[va] = logP(np.vstack([Xa[~va], Xe]), np.r_[ya[~va], ye], Xa[va], lam, it=250).argmax(1)
            return kap(ya, p)
        k = max((5, 7, 9), key=inner_knn); lam = max((0.5, 1.5, 4.0), key=inner_log)
        P[i] = 0.5 * knnP(np.vstack([Xa, Xe]), np.r_[ya, ye], Xm[i:i + 1], k)[0] + 0.5 * logP(np.vstack([Xa, Xe]), np.r_[ya, ye], Xm[i:i + 1], lam)[0]
    return P.argmax(1)


pred = hybrid_nested(X, yv, XT, yt)
un = ~M.edited.values; spx = M.src.values == "spx"
print(f"1. HYBRID-MUSTHAVE (18+TB), my own features + code: kappa all96 {kap(yv, pred):+.3f} | unedited 90 {kap(yv[un], pred[un]):+.3f} | "
      f"SPX unedited 39 {kap(yv[un & spx], pred[un & spx]):+.3f} | calls {np.bincount(pred, minlength=3).tolist()}  (AG: +0.325 / +0.344 / +0.357)")
rg = np.random.default_rng(20261128); pl = []
for rep in range(8):
    ys = rg.permutation(yv); yts = rg.permutation(yt); pl.append(kap(ys, hybrid_nested(X, ys, XT, yts)))
print(f"   label-shuffle placebo through the same nested pipeline (8 runs): kappa mean {np.mean(pl):+.3f}, max {np.max(pl):+.3f}  (leak would show as > 0)")

# 2. E2_5m2_1h on his priced calls, my own code
def e2_exit(d, t, sgn, cap=60):
    end = min(t + 1 + cap, 959); T = BY[d]; Tm = T.m.values; hh0, ll0 = hours_before(d)
    X5 = pd.concat([day(x, 5) for x in days[di[d] - 3:di[d]]] + [day(d, 5)], ignore_index=True)
    c5 = X5.c.values; mid5 = pd.Series(c5).rolling(20).mean().values; n_prev = sum(len(day(x, 5)) for x in days[di[d] - 3:di[d]])
    t5 = day(d, 5).m.values
    for j in range(t + 1, end - 1):
        b = (j - 570) // 60; seg = T[(Tm >= 570 + 60 * b) & (Tm <= j)]
        if len(seg):
            prev = T[Tm < 570 + 60 * b].assign(b=lambda z: (z.m - 570) // 60).groupby("b")
            ph, pl_ = (hh0 + list(prev.h.max()))[-19:], (ll0 + list(prev.l.min()))[-19:]
            if (sgn > 0 and seg.c.iloc[-1] < seg.o.iloc[0] and seg.h.max() >= max(ph)) or (sgn < 0 and seg.c.iloc[-1] > seg.o.iloc[0] and seg.l.min() <= min(pl_)):
                return min(max(t + 2, j + 2), end)
        k5 = np.nonzero(t5 + 5 == j + 1)[0]                # a 5m candle finished at minute j + 1
        if len(k5):
            i5 = n_prev + k5[0]
            if i5 >= 22 and sgn * (c5[i5 - 2] - mid5[i5 - 2]) > 0 and sgn * (c5[i5 - 1] - mid5[i5 - 1]) < 0 and sgn * (c5[i5] - mid5[i5]) < 0:
                return min(max(t + 2, j + 2), end)
    return end


rows = []
for r in M[M.dir != "hold"].itertuples():
    sgn = 1 if r.dir == "buy" else -1; s = opt_series(r.id, r.t, "C" if sgn > 0 else "P")
    if s is None: continue
    ex = e2_exit(r.date, r.t, sgn); ex120 = e2_exit(r.date, r.t, sgn, 120)
    rows.append(dict(id=r.id, edited=r.id in EDITED, own=ret(s, r.t, r.t + 1 + int(r.h)), f60=ret(s, r.t, r.t + 61), e2=ret(s, r.t, ex), e2_120=ret(s, r.t, ex120), held=ex - (r.t + 1)))
R = pd.DataFrame(rows)
def trim(a): a = np.sort(np.asarray(a)); return a[2:-2].mean()
def pboot(a, b):
    d = np.asarray(a) - np.asarray(b); g = np.random.default_rng(20261128); bs = d[g.integers(0, len(d), (20000, len(d)))].mean(1)
    return d.mean(), np.percentile(bs, 5), np.percentile(bs, 95), np.mean(bs > 0)
for nm, S in (("all", R), ("unedited", R[~R.edited])):
    dm, lo, hi, pp = pboot(S.e2, S.f60)
    print(f"2. E2 exit on his {len(S)} priced calls ({nm}): own {S.own.mean():+.2f} | fixed 60 {S.f60.mean():+.2f} (trim {trim(S.f60):+.2f}) | E2 {S.e2.mean():+.2f} (trim {trim(S.e2):+.2f}) | "
          f"E2 120m {S.e2_120.mean():+.2f} | median held {S.held.median():.0f} min | E2 - fixed60 {dm:+.2f} (90% {lo:+.1f}..{hi:+.1f}, better in {pp:.0%} of resamples)")

# 3. kNN-ShapeColor money, my features
def knn_loo(Xs, y, k): return np.array([knnP(Xs[np.arange(len(y)) != i], y[np.arange(len(y)) != i], Xs[i:i + 1], k)[0].argmax() for i in range(len(y))])
CP = {}
for r in M.itertuples():
    sC, sP = opt_series(r.id, r.t, "C"), opt_series(r.id, r.t, "P")
    CP[r.id] = (ret(sC, r.t, r.t + 61) if sC is not None else np.nan, ret(sP, r.t, r.t + 61) if sP is not None else np.nan)
print("3. kNN-ShapeColor (8 in), my features, leave-one-out, fixed 60, unedited moments:")
for k in (5, 7, 9, 11, 15, 21):
    p = knn_loo(X[:, SH8], yv, k); res = []
    for i, r in enumerate(M.itertuples()):
        if r.edited or p[i] == 1: continue
        c, q = CP[r.id]
        if np.isfinite(c) and np.isfinite(q): res.append((c if p[i] == 0 else q, c, q))
    A = np.array(res); g = np.random.default_rng(20261128)
    rnd = np.array([np.where(g.random(len(A)) < 0.5, A[:, 1], A[:, 2]).mean() for _ in range(10000)])
    wo2 = np.sort(A[:, 0])[:-2].mean()
    print(f"   k={k:2d}: {len(A)} trades, mean {A[:, 0].mean():+.2f}% | trim {trim(A[:, 0]):+.2f}% | without its 2 best {wo2:+.2f}% | "
          f"beats {np.mean(rnd < A[:, 0].mean()):.0%} of random | kappa {kap(yv, p):+.3f}")
