"""Toolkit pruning (PREREG_2026-11-26_toolkit-prune_v1.md). Backward elimination on 2016-23 only; 2024-25 printed once for reference.
usage: python -I toolkit_prune_v1.py <grand_book_sleeves_daily.csv> <grand_scales_v1.json> <r3_trades.csv> <out.json>"""
import sys, json
import numpy as np, pandas as pd

D = pd.read_csv(sys.argv[1], index_col=0); D.index = D.index.astype(str)
SC = json.load(open(sys.argv[2]))["scale"]
R = D.fillna(0.0) * pd.Series(SC)  # risk-scaled, 0 on idle days
T = pd.read_csv(sys.argv[3]); f = T[T.setup.str.startswith("PAPER-ON-20a")]
fd = f.groupby("date").pnl_bp.sum().reindex(D.index).fillna(0.0)
fs = f[f.date <= "2019-12-31"].pnl_bp.std(ddof=1); R["FOMC"] = fd / fs
yr = D.index.str[:4]
P1, P2, P12, P3 = yr <= "2019", (yr >= "2020") & (yr <= "2023"), yr <= "2023", yr >= "2024"


def book(cols, m):
    return R.loc[m, list(cols)].mean(1)


def dd(v):
    c = np.cumsum(v.values); return float((c - np.maximum.accumulate(c)).min())


def meas(cols):
    return dict(m1619=float(book(cols, P1).mean()), m2023=float(book(cols, P2).mean()), dd1623=dd(book(cols, P12)))


def ok(new, cur):
    return new["dd1623"] > cur["dd1623"] and new["m1619"] >= cur["m1619"] and new["m2023"] >= cur["m2023"]


cur = [c for c in D.columns]; cm = meas(cur); steps = [dict(step="start", sleeves=list(cur), **cm)]
print("start", {k: round(v, 4) for k, v in cm.items()})
while len(cur) > 1:
    cand = []
    for s in cur:
        nm = meas([c for c in cur if c != s])
        if ok(nm, cm):
            cand.append((nm["dd1623"], s, nm))
    if not cand:
        break
    _, s, nm = max(cand)  # dd is negative: max = smallest drawdown
    cur.remove(s); cm = nm; steps.append(dict(step=f"remove {s}", sleeves=list(cur), **cm))
    print(f"remove {s:6s}", {k: round(v, 4) for k, v in cm.items()})
nm = meas(cur + ["FOMC"]); addF = ok(nm, cm)
print("FOMC add test", {k: round(v, 4) for k, v in nm.items()}, "-> added" if addF else "-> not added")
if addF:
    cur.append("FOMC"); cm = nm; steps.append(dict(step="add FOMC", sleeves=list(cur), **cm))
full = list(D.columns)


def rep(cols, m):
    v = book(cols, m); rng = np.random.default_rng(7); bs = [rng.choice(v.values, len(v)).mean() for _ in range(2000)]
    return dict(mean=round(float(v.mean()), 4), lo90=round(float(np.percentile(bs, 5)), 4), sharpe=round(float(v.mean() / v.std() * np.sqrt(252)), 2), maxdd=round(dd(v), 2))


out = dict(steps=steps, final=cur, reference={})
for nmb, cols in (("full", full), ("pruned", cur)):
    for per, m in (("2016-19", P1), ("2020-23", P2), ("2024-25 (reference only)", P3)):
        out["reference"][f"{nmb} {per}"] = rep(cols, m); print(nmb, per, out["reference"][f"{nmb} {per}"])
print("final:", cur)
json.dump(out, open(sys.argv[4], "w"), indent=1)
