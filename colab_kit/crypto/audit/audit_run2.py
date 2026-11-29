"""Independent check of the cost-aware run (run 2) from its saved daily returns. Run from D:/0dte/colab_kit/crypto."""
import numpy as np, pandas as pd
d = pd.read_csv("run2/bundle/crypto_costaware_daily.csv", index_col=0, parse_dates=True)
f = pd.read_csv("run2/bundle/crypto_costaware_folds.csv")
print("columns:", list(d.columns), "| days:", len(d), d.index.min().date(), "->", d.index.max().date())
rng = np.random.default_rng(7)
def stats(x):
    x = x.dropna(); sr = x.mean() / x.std() * np.sqrt(365)
    eq = (1 + x).cumprod(); dd = (eq / eq.cummax() - 1).min()
    n = len(x); bs = [x.values[rng.integers(0, n, n)] for _ in range(4000)]
    p = np.mean([b.mean() > 0 for b in bs])
    ex2 = x.drop(x.nlargest(2).index).sum()
    yrs = x.groupby(x.index.year).apply(lambda s: (1 + s).prod() - 1).round(3).to_dict()
    return f"SR {sr:+.2f} CAGR {eq.iloc[-1] ** (365 / n) - 1:+.1%} MaxDD {dd:.1%} P(mean>0) {p:.3f} ex2 {ex2:+.2f} years {yrs}"
for c in d.columns:
    print(f"{c:22s} {stats(d[c])}")
cta = [c for c in d.columns if "CTA" in c.upper()]
if cta:
    for c in [c for c in d.columns if c.startswith(("C4_mn", "C3_dir")) and "_" not in c[5:]] or ["C4_mn", "C3_dir"]:
        if c not in d: continue
        diff = (d[c] - d[cta[0]]).dropna(); n = len(diff)
        pb = np.mean([diff.values[rng.integers(0, n, n)].mean() > 0 for _ in range(4000)])
        print(f"{c} vs {cta[0]}: corr {d[c].corr(d[cta[0]]):+.2f}, paired P(better) {pb:.3f}")
print("\nfolds columns:", list(f.columns))
for s, g in f.groupby(f.columns[1]):
    v, t = g.iloc[:, 2], g.iloc[:, 3]
    print(f"{s}: validation-vs-test SR correlation {np.corrcoef(v, t)[0,1]:+.2f}; test SR positive in {int((t>0).sum())}/{len(t)} quarters")
