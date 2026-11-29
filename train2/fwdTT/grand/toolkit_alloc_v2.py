"""Toolkit v2 allocation study (PREREG_2026-11-26_toolkit-prune_v1.md, section v2). Daily sleeve P&L only.
usage: python -I toolkit_alloc_v2.py <grand_book_sleeves_daily.csv> <grand_scales_v1.json> <r3_trades.csv> <out.json>
Implementation detail not in the plan text: allocator F holds A's equal weights until 252 days of history exist (warm-up)."""
import sys, json
import numpy as np, pandas as pd
from scipy.optimize import minimize

D = pd.read_csv(sys.argv[1], index_col=0); D.index = D.index.astype(str)
SC = json.load(open(sys.argv[2]))["scale"]; R = D.fillna(0.0) * pd.Series(SC)
T = pd.read_csv(sys.argv[3]); f = T[T.setup.str.startswith("PAPER-ON-20a")]
R["FOMC"] = f.groupby("date").pnl_bp.sum().reindex(R.index).fillna(0.0) / f[f.date <= "2019-12-31"].pnl_bp.std(ddof=1)
S = list(R.columns); N = len(S); yr = R.index.str[:4]
P1, P2, P3 = yr <= "2019", (yr >= "2020") & (yr <= "2023"), yr >= "2024"
H1 = {"P1": (yr <= "2017", (yr >= "2018") & (yr <= "2019")), "P2": ((yr >= "2020") & (yr <= "2021"), (yr >= "2022") & (yr <= "2023")), "ALL": (yr <= "2019", (yr >= "2020") & (yr <= "2023"))}


def sharpe(x):
    sd = x.std(); return float(x.mean() / sd * np.sqrt(252)) if sd > 0 else 0.0


def mdd(v):
    c = np.cumsum(v); return float((c - np.maximum.accumulate(c)).min())


def score(v):
    v = np.asarray(v); d = mdd(v); return float(v.mean() * 252 / -d) if d < 0 else 0.0


def norm(w):
    w = np.clip(np.asarray(w, float), 0, None); return w / w.sum() if w.sum() > 0 else w


def fit(name, m, key):
    X = R[m]
    if name == "A":
        return np.ones(N) / N
    sh = np.array([sharpe(X[s]) for s in S])
    if name == "B":
        return np.where(sh > 0, 1.0 / N, 0.0)
    if name == "C":
        a, b = H1[key]; c = np.array([min(sharpe(R.loc[a, s]), sharpe(R.loc[b, s])) for s in S]); return norm(np.where(c > 0, c, 0))
    if name == "D":
        return norm(np.where(sh > 0, sh, 0))
    if name == "E":
        Xv = X.values; act = np.array([X[s].abs().sum() > 0 for s in S]); best = None; rng = np.random.default_rng(11)
        obj = lambda w: -score(Xv @ w)  # noqa: E731
        bnds = [(0, 0.25 if a else 0.0) for a in act]; cons = [dict(type="ineq", fun=lambda w: 1 - w.sum())]
        starts = [np.where(act, 1.0 / act.sum(), 0)] + [np.where(act, rng.dirichlet(np.ones(N)), 0) for _ in range(20)]
        for w0 in starts:
            w0 = np.minimum(w0, 0.25); r = minimize(obj, w0, method="SLSQP", bounds=bnds, constraints=cons, options=dict(maxiter=300))
            if best is None or r.fun < best.fun:
                best = r
        return np.clip(best.x, 0, 0.25)
    raise ValueError(name)


def rolling_F():
    out = np.zeros(len(R)); mon = R.index.str[:7]; Wlog = {}
    for mo in sorted(set(mon)):
        idx = np.where(mon == mo)[0]; k0 = idx[0]
        if k0 < 252:
            w = np.ones(N) / N
        else:
            hist = R.iloc[k0 - 252:k0]; w = norm([max(sharpe(hist[s]), 0) for s in S])
        out[idx] = R.iloc[idx].values @ w; Wlog[mo] = w.round(3).tolist()
    return pd.Series(out, index=R.index), Wlog


FB, FW = rolling_F()
res = {}
A1 = R[P2].values @ fit("A", P1, "P1"); A2 = R[P1].values @ fit("A", P2, "P2")
for name in "ABCDEF":
    if name == "F":
        h2, h1 = FB[P2].values, FB[P1].values; w1 = w2 = None
    else:
        w1 = fit(name, P1, "P1"); w2 = fit(name, P2, "P2"); h2 = R[P2].values @ w1; h1 = R[P1].values @ w2
    elig = bool(h2.mean() >= 0.9 * A1.mean() and h1.mean() >= 0.9 * A2.mean())
    res[name] = dict(fold1_fit1619_score2023=dict(mean=round(float(h2.mean()), 5), maxdd=round(mdd(h2), 3), score=round(score(h2), 3), sharpe=round(sharpe(pd.Series(h2)), 2)),
                     fold2_fit2023_score1619=dict(mean=round(float(h1.mean()), 5), maxdd=round(mdd(h1), 3), score=round(score(h1), 3), sharpe=round(sharpe(pd.Series(h1)), 2)),
                     avg_score=round((score(h2) + score(h1)) / 2, 3), eligible=elig, w_fit1619=None if w1 is None else dict(zip(S, np.round(w1, 3).tolist())),
                     w_fit2023=None if w2 is None else dict(zip(S, np.round(w2, 3).tolist())))
    r = res[name]; print(f"{name}: held-out 20-23 {r['fold1_fit1619_score2023']} | held-out 16-19 {r['fold2_fit2023_score1619']} | avg score {r['avg_score']} | eligible {elig}")
el = [n for n in res if res[n]["eligible"]]; win = max(el, key=lambda n: res[n]["avg_score"]) if el else "A"
print("WINNER:", win)
P12 = yr <= "2023"
if win == "F":
    wf = None; book = FB
else:
    wf = fit(win, P12, "ALL"); book = pd.Series(R.values @ wf, index=R.index)
v1 = R[[c for c in S if c != "FOMC"]].mean(1)
ref = {}
for nm, b in (("v1 full 11 equal", v1), (f"v2 winner {win}", book)):
    for per, m in (("2016-19", P1), ("2020-23", P2), ("2024-25 (reference only)", P3)):
        v = b[m].values; ref[f"{nm} {per}"] = dict(mean=round(float(v.mean()), 5), sharpe=round(sharpe(pd.Series(v)), 2), maxdd=round(mdd(v), 3), score=round(score(v), 3))
        print(nm, per, ref[f"{nm} {per}"])
if wf is not None:
    print("frozen v2 weights (fit 2016-23):", {s: round(float(w), 3) for s, w in zip(S, wf) if w > 0}, "cash", round(float(1 - wf.sum()), 3))
json.dump(dict(results=res, winner=win, frozen_weights=None if wf is None else dict(zip(S, np.round(wf, 4).tolist())), F_monthly_weights=FW, reference=ref, sleeves=S),
          open(sys.argv[4], "w"), indent=1)
