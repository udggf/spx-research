"""PREREG_2026-11-28_bot-v2-wait-balance-levels_v1.md. Laptop only."""
import os, sys, json, glob, re, math
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
wf = open(os.path.join(AN, "why_bot_fails_v1.py"), encoding="utf8").read()
exec(wf.split("SH = [")[0])                                   # data, must_haves(), shape(), E (470), M / yv (96), loo3, kappa, boot_kappa
SH = ["4h_body", "4h_uptail", "4h_lotail", "4h_gap", "D_body", "D_uptail", "D_lotail", "D_gap"]
NEW = ["d_early_hi", "d_early_lo", "d_yday_hi", "d_yday_lo", "above_early_hi", "below_early_lo", "rej_hi", "rej_lo", "stretch_dir", "stretch_x_room"]


def levels(d, t):
    T = BY[d]; pre = T[T.m < t]; early = T[T.m < t - 30]; Y = BY[days[di[d] - 1]]; c = pre.c.iloc[-1]
    B15 = bars(d, t, 15, 8, False); atr = max(np.mean((B15.h - B15.l).values[-20:]), 1e-9)
    eh = early.h.max() if len(early) else pre.h.max(); el = early.l.min() if len(early) else pre.l.min()
    W = bars(d, t, 1, 1, False).iloc[-30:]; h, l, cc = W.h.values, W.l.values, W.c.values; H, L = h.max(), l.min()
    rh = sum((H - h[k] <= 0.1 * atr) and (H - cc[k] >= 0.2 * atr) for k in range(15, 30))
    rl = sum((l[k] - L <= 0.1 * atr) and (cc[k] - L >= 0.2 * atr) for k in range(15, 30))
    b1 = bars(d, t, 1, 1, False).c.values; b5 = bars(d, t, 5, 3, False).c.values; bD = bars(d, t, 390, 200, True).c.values
    bp = lambda x: (x[-1] - x[-20:].mean()) / max(2 * x[-20:].std(), 1e-9)
    st = (bp(b1) + bp(b5)) / 2
    return [(eh - c) / atr, (c - el) / atr, (Y.h.max() - c) / atr, (c - Y.l.min()) / atr, float(c > eh), float(c < el), rh, rl, st, st * -bp(bD)]


def feats(d, t): return must_haves(d, t) + shape(d, t) + levels(d, t)


# ---- training pool: every Buy / Sell he made (470 set + SPX desk trades)
Pool = [(r.date, r.t, r.y) for r in E.itertuples()]
for r in M.itertuples():
    if r.id.startswith("s") and r.dir != "hold": Pool.append((r.date, r.t, 1 if r.dir == "buy" else 0))
P = pd.DataFrame(Pool, columns=["date", "t", "y"]).drop_duplicates(["date", "t"]).reset_index(drop=True)
XP = np.nan_to_num(np.array([feats(r.date, r.t) for r in P.itertuples()], float), posinf=10, neginf=-10); yP = P.y.values.astype(float)
XB = np.nan_to_num(np.array([feats(r.date, r.t) for r in M.itertuples()], float), posinf=10, neginf=-10)
key = {(r.date, r.t): i for i, r in enumerate(P.itertuples())}


def fit_bal(X, y, lam=1.0, it=800, lr=0.05):
    mu, sd = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sd; w = np.zeros(Z.shape[1]); b = 0.0
    sw = np.where(y == 1, 0.5 / max(y.mean(), 1e-9), 0.5 / max(1 - y.mean(), 1e-9))
    for _ in range(it):
        p = 1 / (1 + np.exp(-(Z @ w + b))); g = sw * (p - y); w -= lr * (Z.T @ g / len(y) + lam * w); b -= lr * g.mean()
    return lambda Xb: 1 / (1 + np.exp(-(((Xb - mu) / sd) @ w + b))), (w, b)


# buy probability for each of the 96, trained without that moment
pb = np.zeros(len(M))
for i, r in enumerate(M.itertuples()):
    keep = np.ones(len(P), bool); j = key.get((r.date, r.t))
    if j is not None: keep[j] = False
    pb[i] = fit_bal(XP[keep], yP[keep])[0](XB[i:i + 1])[0]

MS = [0.05, 0.10, 0.15, 0.20]
def call(p, m): return np.where(np.abs(p - 0.5) < m, 1, np.where(p >= 0.5, 0, 2))
# nested choice of the wait margin m: for each scored moment, pick m by kappa on 5 inner folds of the other 95
rg = np.random.default_rng(20261128); out = np.zeros(len(M), int); chosen = []
for i in range(len(M)):
    oth = np.delete(np.arange(len(M)), i); best = max(MS, key=lambda m: kappa(yv[oth], call(pb[oth], m)))
    chosen.append(best); out[i] = call(pb[i:i + 1], best)[0]
notes = []
for r in M.itertuples():
    f = glob.glob(os.path.join(AN, "replay_desk_answers" if r.id.startswith("m") else "spx_desk_answers", "**", f"{r.id}.json"), recursive=True)[0]
    j = json.load(open(f, encoding="utf8")); notes.append((j.get("data", j).get("note") or "").lower())
uns = np.array([bool(re.search(r"could also|can hold|maybe|may |might|unclear|not sure|\?|wait|but", n)) for n in notes]); has = np.array([bool(n.strip()) for n in notes])
trd = yv != 1; sure = trd & has & ~uns
k_ = kappa(yv, out); lo, hi = boot_kappa(yv, out); side_sure = np.mean(out[sure] == yv[sure]); hold_on_holds = np.mean(out[yv == 1] == 1); hold_on_trades = np.mean(out[trd] == 1)
print(f"wait margin chosen (nested): {pd.Series(chosen).value_counts().to_dict()}")
print(pd.crosstab(pd.Series([CL[k] for k in yv], name="his"), pd.Series([CL[k] for k in out], name="bot")).to_string())
print(f"1. kappa {k_:+.3f} (90% {lo:+.2f}..{hi:+.2f})  bar +0.338 -> {'PASS' if k_ >= 0.338 else 'FAIL'}")
print(f"2. side agreement on his sure trades ({int(sure.sum())}): {side_sure:.0%}  bar 85% -> {'PASS' if side_sure >= 0.85 else 'FAIL'}")
print(f"3. holds on his holds {hold_on_holds:.0%} (bar >= 30%), holds on his trades {hold_on_trades:.0%} (bar <= 25%) -> {'PASS' if hold_on_holds >= 0.30 and hold_on_trades <= 0.25 else 'FAIL'}")
tb = trd & (out != 1)
print(f"   side agreement where both trade: {np.mean(out[tb] == yv[tb]):.0%} ({int(tb.sum())}) | bot buy share {np.mean(out[out != 1] == 0):.0%} vs his {np.mean(yv[trd] == 0):.0%}")

# 470-set side agreement of the balanced model (10 day folds)
ud = np.array(sorted(E.date.unique())); rng = np.random.default_rng(5); rng.shuffle(ud); fold_of = {d: i % 10 for i, d in enumerate(ud)}
XE = XP[[key[(r.date, r.t)] for r in E.itertuples()]]; yE = E.y.values; fold = E.date.map(fold_of).values; pe = np.zeros(len(yE))
for k in range(10):
    tr, te = fold != k, fold == k; pe[te] = fit_bal(XE[tr], yE[tr].astype(float))[0](XE[te])
print(f"   470 set, balanced side model: {np.mean((pe > 0.5) == (yE == 1)):.1%} (bar 68.8%)")

# money, report only
cr = open(os.path.join(AN, "chart_reader_bot_v1.py"), encoding="utf8").read()
exec(cr.split("# ---- Test C: money of the reader bot's calls (fixed 60), report only")[1].split("pv = PB[")[0])
calls = [(r, CL[q]) for r, q in zip(M.itertuples(), out) if CL[q] != "hold"]
C = np.array([f60(r.id, r.t, "C") for r, _ in calls]); P_ = np.array([f60(r.id, r.t, "P") for r, _ in calls])
bot = np.where(np.array([c == "buy" for _, c in calls]), C, P_); ok = np.isfinite(C) & np.isfinite(P_)
rr = np.random.default_rng(20261128); rnd = np.array([np.where(rr.random(ok.sum()) < 0.5, C[ok], P_[ok]).mean() for _ in range(10000)])
print(f"   money: {ok.sum()} priced calls, fixed 60 {bot[ok].mean():+.1f}% a trade | beats {np.mean(rnd < bot[ok].mean()):.0%} of random direction")

# freeze: model on all of the pool, margin chosen on all 96
m_all = max(MS, key=lambda m: kappa(yv, call(pb, m))); _, (w, b0) = fit_bal(XP, yP)
names = MH + SH + NEW
json.dump(dict(frozen="2026-11-28", prereg="PREREG_2026-11-28_bot-v2-wait-balance-levels_v1.md", wait_margin=m_all, inputs=names,
               mean=XP.mean(0).tolist(), sd=(XP.std(0) + 1e-9).tolist(), weights=w.tolist(), intercept=float(b0), note="buy prob = sigmoid(((x-mean)/sd).w + b); refit with fit_bal on the pool"),
          open(os.path.join(AN, "FROZEN_2026-11-28_bot-v2.json"), "w"), indent=1)
print(f"\nFROZEN for s045-s079: wait margin {m_all}; biggest weights (+ = buy):", {n: round(float(x), 2) for n, x in sorted(zip(names, w), key=lambda a: -abs(a[1]))[:10]})
