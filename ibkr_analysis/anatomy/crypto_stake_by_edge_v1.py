"""PREREG_2026-12-08_crypto-stake-by-edge_v1.md: W1-W3 edge stakes on the 574 live-rule trades at the published fee."""
import numpy as np
import pandas as pd
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J, f07, fpub, stats(), days, WEEKS

e, s, a, ps = {}, {}, {}, {}
for k in ("1", "2"):
    s[k] = np.where(J["p" + k] >= .5, 1, -1); a[k] = np.where(s[k] > 0, J.ask_up, J.ask_dn).astype(float)  # noqa: F821
    ps[k] = np.maximum(J["p" + k], 1 - J["p" + k]); e[k] = np.nan_to_num(ps[k] - a[k] - f07(a[k]), nan=-9)  # noqa: F821
c1, c2 = e["1"] >= 0.03 - 1e-9, e["2"] >= 0.03 - 1e-9; take = (c1 | c2) & ~(c1 & c2 & (s["1"] != s["2"]))
side = np.where(c1, s["1"], s["2"]); ask = np.where(c1, a["1"], a["2"])
edge = np.maximum(np.where(c1, e["1"], -9), np.where(c2 & (s["2"] == side), e["2"], -9))
pch = np.where(edge == np.where(c1, e["1"], -9), ps["1"], ps["2"])
won = ((J.up_actual.values == 1) == (side > 0)).astype(float); ret = won / (ask + fpub(ask)) - 1  # noqa: F821
X = pd.DataFrame({"coin": J.coin, "t0": J.t0, "ret": ret, "won": won, "ask": ask, "edge": edge, "p": pch})[take & np.isfinite(ret) & (ask > 0)].reset_index(drop=True)  # noqa: F821
assert len(X) == 574, len(X)
print("edge buckets:", "; ".join(f"{lab}: {len(g)} trades, won {g.won.mean():.0%}, {g.ret.mean():+.1%}" for lab, g in X.groupby(pd.cut(X.edge, [0, .04, .05, .07, 1]), observed=True)))
F = stats(X)  # noqa: F821
print(f"flat: total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, drop {F['drop']:.1f}, weeks {F['wk']}")
m1 = X.edge / X.edge.mean(); w3 = X.edge / (X.p * (1 - X.p)); w3 = w3 / w3.mean()
RULES = {"W1": m1.clip(0.5, 2), "W2": np.where(X.edge < 0.04, 0.5, np.where(X.edge < 0.05, 1.0, 1.5)), "W3": w3.clip(0.5, 2)}
for k, st_ in RULES.items():
    st_ = np.asarray(st_, float); Y = X.assign(ret=X.ret * st_ / st_.mean()); S = stats(Y); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
    q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and better >= 2
    print(f"{k}: total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%), Sharpe {S['sharpe']:.1f}, worst day {S['worst']:+.1f}, drop {S['drop']:.1f}, "
          f"weeks {S['wk']} ({better}/3) | {'QUALIFIES' if q else 'no'}")
