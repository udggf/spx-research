"""PREREG_2026-12-08_crypto-loss-id-coinbase-gap_v1.md: G1 - G3 on the 574 live-rule trades at the published fee."""
import os
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  trades(), stats(), f07

X = trades(f07, 0.03).reset_index(drop=True); assert len(X) == 574  # noqa: F821
CB = pd.read_parquet("cb_1m_v1.parquet"); cb = {(c, t): v for c, t, v in zip(CB.coin, CB.t, CB.close)}
bn_cache = {}


def bn(coin, ts):
    day = pd.to_datetime(ts, unit="s").strftime("%Y-%m-%d"); k = (coin, day)
    if k not in bn_cache:
        f = f"{os.path.expanduser('~/mm/crypto1s')}/{coin}/{day}.parquet"
        d = pd.read_parquet(f) if os.path.exists(f) else None
        bn_cache[k] = dict(zip(d.ts, (d.high + d.low) / 2)) if d is not None else {}
    return bn_cache[k].get(ts)


def gap(coin, t0):   # Coinbase close of the minute [t0-120, t0-60) against Binance at t0-61, bp
    c, b = cb.get((coin, t0 - 120)), bn(coin, t0 - 61)
    return (c - b) / b * 1e4 if c is not None and b else np.nan


# raw gap for every 15-minute window of each coin (for the 24-hour median), then the trades' demeaned, signed gap
G = []
for coin in X.coin.unique():
    for t0 in range(1794700800 + 86400, 1796515200, 900):
        G.append((coin, t0, gap(coin, t0)))
G = pd.DataFrame(G, columns=["coin", "t0", "g"]).sort_values(["coin", "t0"])
G["med24"] = G.groupby("coin").g.transform(lambda s: s.shift(1).rolling(96, min_periods=40).median())
X = X.merge(G, on=["coin", "t0"], how="left")
side_up = X.ret.notna()  # placeholder to keep shape
J2 = J.set_index(["coin", "t0"])  # noqa: F821
sup = []
for _, x in X.iterrows():   # side of the trade: the ask paid equals ask_up for an Up buy
    au, ad = J2.loc[(x.coin, x.t0), ["ask_up", "ask_dn"]]
    sup.append(bool(np.isclose(x.ask, au)) and not (np.isclose(x.ask, ad) and not np.isclose(au, ad)))
X["sgap"] = (X.g - X.med24) * np.where(sup, 1, -1)
L = (X.won == 0).values; ok = X.sgap.notna().values
print(f"trades with a gap: {ok.sum()} of {len(X)}; signed gap median {X.sgap.median():+.2f} bp, 10-90% {X.sgap.quantile(.1):+.2f} / {X.sgap.quantile(.9):+.2f}")
print(f"AUC for loss: signed gap {roc_auc_score(L[ok], X.sgap[ok]):.3f}, minus signed gap {roc_auc_score(L[ok], -X.sgap[ok]):.3f}")
day = (X.t0 // 86400).values; ds = np.sort(np.unique(day)); risk = np.full(len(X), np.nan); cut25 = np.full(len(X), np.nan); cut50 = np.full(len(X), np.nan)
for d in ds[3:]:
    prev = ok & (day < d)
    if prev.sum() < 30: continue
    sgn = np.sign(np.corrcoef(X.sgap[prev], L[prev])[0, 1]) or 1.0
    m = day == d; risk[m] = X.sgap[m] * sgn; pr = X.sgap[prev] * sgn
    cut25[m], cut50[m] = np.quantile(pr, .75), np.quantile(pr, .5)
RULES = {"G1": ~(np.isfinite(risk) & (risk > cut25)), "G2": ~(np.isfinite(risk) & (risk > cut50)), "G3": ~(ok & (X.sgap.values < -2.0))}
F = stats(X); rng = np.random.default_rng(0)  # noqa: F821
print(f"flat: total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, drop {F['drop']:.1f}, weeks {F['wk']}")
for k, keep in RULES.items():
    S = stats(X[keep]); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
    rnd = [stats(X.iloc[rng.choice(len(X), keep.sum(), replace=False)])["sharpe"] for _ in range(2000)]  # noqa: F821
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and S["drop"] <= F["drop"] + 1e-9 and better >= 2 and pct >= 0.95
    print(f"{k}: trades {S['n']} | removed losses {int((~keep & L).sum())}, wins {int((~keep & ~L).sum())} | total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%) | "
          f"Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | drop {S['drop']:.1f} | weeks {S['wk']} ({better}/3) | beats {pct:.0%} | {'QUALIFIES' if q else 'no'}")
