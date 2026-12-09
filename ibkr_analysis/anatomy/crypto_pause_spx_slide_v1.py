"""PREREG_2026-12-09_crypto-pause-on-whole-market-slide-spx_v1.md: skip bets against a whole-market slide confirmed by the S&P 500 (Dukascopy 1-min).
Same 574 trades and the same scoring as crypto_loss_cut_market_wide_v1.py. train2 ~/mm/crypto1s."""
import os
import numpy as np
import pandas as pd

exec(open("crypto_loss_cut_market_wide_v1.py").read().split("X[\"brun\"] =")[0])   # noqa: S102  X (574 trades, up_side), R15, COINS, now_against, stats
SPX = pd.concat([pd.read_parquet(os.path.expanduser(f)) for f in ("~/ctouch/data/macro/USA500IDXUSD.parquet", "~/mm/crypto1s/spx_fill/USA500IDXUSD.parquet")])
SPX = SPX.drop_duplicates("ts").set_index("ts").sort_index().close
print(f"S&P minutes {len(SPX)} from {pd.to_datetime(SPX.index.min(), unit='s')} to {pd.to_datetime(SPX.index.max(), unit='s')}")


def spx30(t0):
    a, b = SPX.get(t0 - 1920), SPX.get(t0 - 120)
    return np.log(b / a) * 1e4 if a is not None and b is not None and a > 0 else np.nan


X["spx30"] = [spx30(int(t)) for t in X.t0]
cov = np.isfinite(X.spx30)
print(f"trades with an S&P reading: {cov.sum()} of {len(X)}; |spx30| >= 15 bp on {int((X.spx30.abs() >= 15).sum())}, >= 10 on {int((X.spx30.abs() >= 10).sum())}")


def against_spx(x, k):
    return np.isfinite(x.spx30) and ((x.up_side and x.spx30 <= -k) or ((not x.up_side) and x.spx30 >= k))


def all_coins_same(t0, down):
    rs = [R15.get((c, t0), np.nan) for c in COINS]
    return all(np.isfinite(r) and (r < 0 if down else r > 0) for r in rs)


Pa = lambda k: np.array([not against_spx(x, k) for x in X.itertuples()])   # noqa: E731
Pb = np.array([not (against_spx(x, 15) and all_coins_same(x.t0, x.spx30 < 0)) for x in X.itertuples()])
Pc = np.array([not (np.isfinite(x.spx30) and x.spx30 <= -15 and all_coins_same(x.t0, True)) for x in X.itertuples()])
RULES = {"P-a (15 bp)": Pa(15), "P-b (15 bp + all coins)": Pb, "P-c (pause all, S&P -15 + all coins down)": Pc, "P-a (10 bp) shown": Pa(10), "P-a (20 bp) shown": Pa(20)}

F = stats(X); L = (X.won == 0).values; rng = np.random.default_rng(0)  # noqa: F821
print(f"flat: trades {F['n']}, total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, worst drop {F['drop']:.1f}, weeks {F['wk']}")
for k, keep in RULES.items():
    if keep.all():
        print(f"{k}: touches no trade"); continue
    S = stats(X[keep]); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
    rl, rw = int((~keep & L).sum()), int((~keep & ~L).sum())
    rnd = [stats(X.iloc[rng.choice(len(X), keep.sum(), replace=False)])["sharpe"] for _ in range(1000)]  # noqa: F821
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    owner = rl >= rw and rl > 0 and S["drop"] < F["drop"] and S["worst"] > F["worst"] and S["total"] >= 0.75 * F["total"]
    strict = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and better >= 2 and pct >= 0.95
    sk = X[~keep]
    print(f"{k}: skipped {len(sk)} (won {sk.won.mean():.0%}, {sk.ret.mean():+.1%} a trade) | removed losses {rl}, wins {rw} | total {S['total']:+.1f} "
          f"({100 * S['total'] / F['total']:.0f}%) | Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | drop {S['drop']:.1f} | weeks {S['wk']} ({better}/3) | "
          f"beats {pct:.0%} | {'LOSS CUT (owner bar)' if owner else 'not a loss cut'}{' and STRICT BAR' if strict else ''}")
