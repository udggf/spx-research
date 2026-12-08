"""PREREG_2026-12-08_crypto-stake-by-coin_v1.md: K1-K3 coin stakes from earlier days only, on the 574 live-rule trades at the published fee."""
import numpy as np
import pandas as pd
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  trades(), stats(), f07, days, WEEKS

X = trades(f07, 0.03).sort_values(["t0", "coin"]).reset_index(drop=True)  # noqa: F821
X["day"] = X.t0 // 86400; d_sorted = np.sort(X.day.unique())
assert len(X) == 574
K = {k: np.ones(len(X)) for k in ("K1", "K2", "K3")}
for d in d_sorted[3:]:
    prev = X[X.day < d]; m_all = prev.ret.mean(); cm = prev.groupby("coin").ret.mean(); cs = prev.groupby("coin").ret.std()
    sh_all = m_all / prev.ret.std(); low = cm.idxmin()
    for i in X.index[X.day == d]:
        c = X.coin[i]
        K["K1"][i] = np.clip(cm.get(c, m_all) / m_all, 0.5, 2) if m_all > 0 else 1
        K["K2"][i] = 0.5 if c == low else 1.0
        K["K3"][i] = np.clip((cm.get(c, m_all) / cs.get(c, np.nan)) / sh_all, 0.5, 2) if sh_all > 0 and np.isfinite(cs.get(c, np.nan)) else 1
F = stats(X)  # noqa: F821
print(f"flat: total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, drop {F['drop']:.1f}, weeks {F['wk']}")
for k, s in K.items():
    Y = X.assign(ret=X.ret * s / s.mean()); S = stats(Y); better = sum(a > b for a, b in zip(S["wk"], F["wk"]))  # noqa: F821
    q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and better >= 2
    avg = pd.Series(s / s.mean()).groupby(X.coin).mean().round(2).to_dict()
    print(f"{k}: total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%), Sharpe {S['sharpe']:.1f}, worst day {S['worst']:+.1f}, drop {S['drop']:.1f}, "
          f"weeks {S['wk']} ({better}/3) | average stake by coin {avg} | {'QUALIFIES' if q else 'no'}")
