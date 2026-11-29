"""Diagnosis (28 Nov 2026, owner: "figure why it didn't do as well"). Not a model test: nothing here is chosen for use.
1. Where the bot's mistakes are (confusion on the 96).  2. Learning curve: does accuracy still rise with more of his calls?
3. Interactions: does a model that can combine reads (nearest-neighbour, pairwise terms) beat the straight-line one?
4. The calls it misses: what his notes cite there.  Laptop only."""
import os, sys, json, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AN)
mh = open(os.path.join(AN, "must_haves_bot_v1.py"), encoding="utf8").read()
exec(mh.split("\n# ---- Test A: 470")[0])
exec(src.split("# ---- examples")[1].split("S, F = [], []")[0])
cr = open(os.path.join(AN, "chart_reader_bot_v1.py"), encoding="utf8").read()
_b = cr.split("# ---- Test B: 96 full-screen moments, 3-class leave-one-out")[1].split("print(f\"\\nTEST B")[0]
exec(_b.split("FB = np.nan_to_num")[0]); exec("def loo3(" + _b.split("def loo3(")[1])


def shape(d, t):
    out = []
    for w, nd in ((240, 60), (390, 200)):
        B = bars(d, t, w, nd, True); o, h, l, c = B.o.values[-1], B.h.values[-1], B.l.values[-1], B.c.values[-1]; rg = max(h - l, 1e-9)
        out += [(c - o) / rg, (h - max(o, c)) / rg, (min(o, c) - l) / rg, (o / B.c.values[-2] - 1) * 100]
    return out


SH = ["4h_body", "4h_uptail", "4h_lotail", "4h_gap", "D_body", "D_uptail", "D_lotail", "D_gap"]
y = E.y.values
XA = np.nan_to_num(np.array([must_haves(r.date, r.t) + shape(r.date, r.t) for r in E.itertuples()], float), posinf=10, neginf=-10)
XV = np.nan_to_num(np.array([v1_inputs(r.date, r.t) for r in E.itertuples()], float))
XB = np.nan_to_num(np.array([must_haves(r.date, r.t) + shape(r.date, r.t) for r in M.itertuples()], float), posinf=10, neginf=-10)
np.savez(os.path.join(AN, "why_bot_fails_v1_inputs.npz"), XA=XA, XV=XV, XB=XB, y=y, yv=yv)
ud = np.array(sorted(E.date.unique())); rng = np.random.default_rng(5); rng.shuffle(ud); fold_of = {d: i % 10 for i, d in enumerate(ud)}
fold = E.date.map(fold_of).values

# 1. confusion of the must-haves bot on the 96 (leave-one-out, as in its test)
pv = loo3(XB[:, :16], 1.0)
print("1. MISTAKES, must-haves bot on the 96 (rows = his call, cols = bot):")
print(pd.crosstab(pd.Series([CL[k] for k in yv], name="his"), pd.Series([CL[k] for k in pv], name="bot")).to_string())
tr_ = yv != 1; print(f"   on moments where he traded, bot agreed on the side {np.mean(pv[tr_] == yv[tr_]):.0%}; it called Hold on {np.mean(pv[tr_] == 1):.0%}")
print(f"   on his {int((yv == 1).sum())} holds the bot held {np.mean(pv[yv == 1] == 1):.0%}")

# 2. learning curve on the 470 (10 day folds; train on a random share of each training fold, 20 repeats)
print("\n2. LEARNING CURVE (held-out buy / sell agreement, 470 calls):")
for nm, X, lam in (("v1 (60 inputs)", XV, 0.2), ("must-haves + shape (24)", XA, 1.0)):
    row = []
    for frac in (0.2, 0.4, 0.6, 0.8, 1.0):
        accs = []
        for rep in range(20 if frac < 1 else 1):
            rg = np.random.default_rng(100 + rep); p = np.zeros(len(y))
            for k in range(10):
                tr = np.nonzero(fold != k)[0]; tr = rg.choice(tr, int(len(tr) * frac), replace=False) if frac < 1 else tr; te = fold == k
                p[te] = fit(X[tr], y[tr], lam)(X[te])
            accs.append(np.mean((p > 0.5) == (y == 1)))
        row.append(f"{int(frac * 423):3d} calls {np.mean(accs):.1%}")
    print(f"   {nm:26s} " + " | ".join(row))

# 3. interactions: straight-line vs nearest-neighbour vs pairwise terms (470, same folds)
def knn(Xtr, ytr, Xte, k=15):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; A, B_ = (Xtr - mu) / sd, (Xte - mu) / sd
    D = ((B_[:, None, :] - A[None, :, :]) ** 2).sum(2); idx = np.argsort(D, 1)[:, :k]; return ytr[idx].mean(1)
def pairs(X):
    Z = (X - X.mean(0)) / (X.std(0) + 1e-9); i, j = np.triu_indices(X.shape[1], 1); return np.hstack([Z, Z[:, i] * Z[:, j]])
print("\n3. CAN A MODEL THAT COMBINES READS DO BETTER? (470, 10 day folds)")
for nm, fn in (("straight-line (logistic)", lambda a, b, c: fit(a, b, 1.0)(c)), ("nearest-neighbour k=15", knn), ("nearest-neighbour k=31", lambda a, b, c: knn(a, b, c, 31)),
               ("logistic + all pairs", lambda a, b, c: fit(pairs(np.vstack([a, c]))[:len(a)], b, 5.0)(pairs(np.vstack([a, c]))[len(a):]))):
    p = np.zeros(len(y))
    for k in range(10):
        tr, te = fold != k, fold == k; p[te] = fn(XA[tr], y[tr], XA[te])
    print(f"   {nm:26s} {np.mean((p > 0.5) == (y == 1)):.1%}")

# 4. what his notes cite on the moments the bot misses vs gets right (96)
notes = []
for r in M.itertuples():
    f = glob.glob(os.path.join(AN, "replay_desk_answers" if r.id.startswith("m") else "spx_desk_answers", "**", f"{r.id}.json"), recursive=True)[0]
    j = json.load(open(f, encoding="utf8")); notes.append((j.get("data", j).get("note") or "").lower())
cats = {"candle shape / pattern": r"engulf|enguling|hammer|doji|tail|wick|body|shape|candle|opened lower|opened higher|pushed|push",
        "earlier high / low / level": r"previous|prior|support|resist|broke|broken|break|breaj|high made|low made|reclaim|claim|1308|1403|10 15",
        "Bollinger middle / band": r"bollinger|mid ?line|mid ?band|midband|midlane|upper band|lower band",
        "stretched / overbought": r"overbought|oversold|over sold|stretch|streched|extreme|ober bought",
        "unsure / could also": r"could also|can hold|maybe|may |might|unclear|not sure|\?|wait|but"}
import re
hit = pv == yv; has = np.array([bool(n.strip()) for n in notes])
print(f"\n4. WHAT HIS NOTES CITE: bot right vs wrong ({int(has.sum())} moments with a note)")
for c, pat in cats.items():
    m_ = np.array([bool(re.search(pat, n)) for n in notes])
    print(f"   {c:28s} cited on {m_[has & hit].mean():.0%} of right calls | {m_[has & ~hit].mean():.0%} of missed calls | bot right when cited {hit[has & m_].mean():.0%}")
