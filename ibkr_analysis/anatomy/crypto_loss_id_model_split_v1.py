"""PREREG_2026-12-08_crypto-loss-id-model-split_v1.md: D1 - D3 on the 574 live-rule trades at the published fee."""
import numpy as np
import pandas as pd
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J, f07, fpub, stats()

e, s, a, pside = {}, {}, {}, {}
for k in ("1", "2"):
    s[k] = np.where(J["p" + k] >= .5, 1, -1); a[k] = np.where(s[k] > 0, J.ask_up, J.ask_dn).astype(float)  # noqa: F821
    e[k] = np.nan_to_num(np.maximum(J["p" + k], 1 - J["p" + k]) - a[k] - f07(a[k]), nan=-9)  # noqa: F821
c1, c2 = e["1"] >= 0.03 - 1e-9, e["2"] >= 0.03 - 1e-9; take = (c1 | c2) & ~(c1 & c2 & (s["1"] != s["2"]))
side = np.where(c1, s["1"], s["2"]); ask = np.where(c1, a["1"], a["2"])
p_our = {k: np.where(side > 0, J["p" + k], 1 - J["p" + k]) for k in ("1", "2")}  # noqa: F821
other = np.where(c1 & ~c2, p_our["2"], np.where(c2 & ~c1, p_our["1"], np.minimum(p_our["1"], p_our["2"])))   # the model that did not clear (both clear: the weaker)
won = ((J.up_actual.values == 1) == (side > 0)).astype(float); ret = won / (ask + fpub(ask)) - 1  # noqa: F821
X = pd.DataFrame({"coin": J.coin, "t0": J.t0, "ret": ret, "won": won, "ask": ask, "other": other})[take & np.isfinite(ret) & (ask > 0)].reset_index(drop=True)  # noqa: F821
assert len(X) == 574
split = X.other < 0.5
print(f"both lean our way: {(~split).sum()} trades, won {X.won[~split].mean():.1%}, {X.ret[~split].mean():+.1%}; split: {split.sum()}, won {X.won[split].mean():.1%}, {X.ret[split].mean():+.1%}")
F = stats(X); L = (X.won == 0).values  # noqa: F821
print(f"flat: total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, drop {F['drop']:.1f}, weeks {F['wk']}")
rng = np.random.default_rng(0)
for k, keep in (("D1", (X.other >= 0.5).values), ("D2", (X.other >= 0.48).values)):
    S = stats(X[keep]); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
    rnd = [stats(X.iloc[rng.choice(len(X), keep.sum(), replace=False)])["sharpe"] for _ in range(2000)]  # noqa: F821
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and S["drop"] <= F["drop"] + 1e-9 and better >= 2 and pct >= 0.95
    print(f"{k}: trades {S['n']} | removed losses {int((~keep & L).sum())}, wins {int((~keep & ~L).sum())} | total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%) | "
          f"Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | drop {S['drop']:.1f} | weeks {S['wk']} ({better}/3) | beats {pct:.0%} | {'QUALIFIES' if q else 'no'}")
st_ = np.where(split, 0.5, 1.5); Y = X.assign(ret=X.ret * st_ / st_.mean()); S = stats(Y); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and better >= 2
print(f"D3: total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%) | Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | drop {S['drop']:.1f} | weeks {S['wk']} ({better}/3) | {'QUALIFIES' if q else 'no'}")
