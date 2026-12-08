"""PREREG_2026-12-08_crypto-loss-id-chainlink-gap_v1.md: K1 - K3 on the live-rule trades with Chainlink seconds (16 - 30 Nov), published fee."""
import json
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
src = open("crypto_loss_id_coinbase_gap_v1.py").read()
exec(src.split("def gap(")[0])   # noqa: S102  X (574 trades), bn(), stats(), J

CL = {k.split("/")[0].upper(): {int(t): v for t, v in d.items()} for k, d in json.load(open("cl_px_v1.json")).items()}


def gap(coin, t0):
    c, b = CL[coin].get(t0 - 5), bn(coin, t0 - 5)  # noqa: F821
    return (c - b) / b * 1e4 if c is not None and b else np.nan


G = []
for coin in ("BTC", "ETH", "SOL", "XRP"):
    for t0 in range(1795219200, 1796478000, 900):           # 16 Nov - 30 Nov 13:40 UTC
        G.append((coin, t0, gap(coin, t0)))
G = pd.DataFrame(G, columns=["coin", "t0", "g"]).sort_values(["coin", "t0"])
G["med24"] = G.groupby("coin").g.transform(lambda s: s.shift(1).rolling(96, min_periods=40).median())
X = X.merge(G, on=["coin", "t0"], how="inner")  # noqa: F821
J2 = J.set_index(["coin", "t0"])  # noqa: F821
sup = []
for _, x in X.iterrows():
    au, ad = J2.loc[(x.coin, x.t0), ["ask_up", "ask_dn"]]
    sup.append(bool(np.isclose(x.ask, au)) and not (np.isclose(x.ask, ad) and not np.isclose(au, ad)))
X["sgap"] = (X.g - X.med24) * np.where(sup, 1, -1); X = X[X.sgap.notna()].reset_index(drop=True)
L = (X.won == 0).values
print(f"trades in range with a gap: {len(X)}; raw gap median {X.g.median():+.2f} bp; signed demeaned gap 10-90% {X.sgap.quantile(.1):+.2f} / {X.sgap.quantile(.9):+.2f}")
print(f"AUC for loss: signed gap {roc_auc_score(L, X.sgap):.3f}, minus signed gap {roc_auc_score(L, -X.sgap):.3f}")
for lab, m in (("Chainlink against us by > 2 bp", X.sgap < -2), ("within 2 bp", X.sgap.abs() <= 2), ("our way by > 2 bp", X.sgap > 2)):
    print(f"  {lab}: {m.sum()} trades, won {X.won[m].mean():.0%}, {X.ret[m].mean():+.1%} a trade")
day = (X.t0 // 86400).values; ds = np.sort(np.unique(day)); risk = np.full(len(X), np.nan); c25 = np.full(len(X), np.nan); c50 = np.full(len(X), np.nan)
for d in ds[3:]:
    prev = day < d; sgn = np.sign(np.corrcoef(X.sgap[prev], L[prev])[0, 1]) or 1.0; m = day == d
    risk[m] = X.sgap[m] * sgn; pr = X.sgap[prev] * sgn; c25[m], c50[m] = np.quantile(pr, .75), np.quantile(pr, .5)
RULES = {"K1": ~(np.isfinite(risk) & (risk > c25)), "K2": ~(np.isfinite(risk) & (risk > c50)), "K3": ~(X.sgap.values < -2.0)}
days = np.arange(X.t0.min() // 86400, X.t0.max() // 86400 + 1)  # stats() uses the global days: reset to the range
F = stats(X); rng = np.random.default_rng(0)  # noqa: F821
print(f"flat (trades in range): trades {F['n']}, total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, drop {F['drop']:.1f}, weeks {F['wk']}")
for k, keep in RULES.items():
    S = stats(X[keep]); wks = [i for i, w in enumerate(F["wk"]) if w != 0]; better = sum(S["wk"][i] > F["wk"][i] for i in wks)  # noqa: F821
    rnd = [stats(X.iloc[rng.choice(len(X), keep.sum(), replace=False)])["sharpe"] for _ in range(2000)]  # noqa: F821
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and S["drop"] <= F["drop"] + 1e-9 and better >= max(2, len(wks) - 1) and pct >= 0.95
    print(f"{k}: trades {S['n']} | removed losses {int((~keep & L).sum())}, wins {int((~keep & ~L).sum())} | total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%) | "
          f"Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | drop {S['drop']:.1f} | weeks {S['wk']} ({better}/{len(wks)}) | beats {pct:.0%} | {'QUALIFIES' if q else 'no'}")
