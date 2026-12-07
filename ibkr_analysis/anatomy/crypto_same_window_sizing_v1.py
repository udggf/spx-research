"""PREREG_2026-12-08_crypto-same-window-sizing_v1.md: stakes when several coins trade in one window (K1 / K2 / K3) on the 574 trades, and the :00
windows by UTC hour (descriptive). Loading and helpers from crypto_side_phase_v1.py. Rules and bar fixed before this ran."""
import itertools
import numpy as np
import pandas as pd
exec(open("crypto_side_phase_v1.py").read().split("H = stats(HOLD)")[0])   # noqa: S102  T, up, HOLD, stats, minute

T["day"] = T.t0 // 86400; T["up_"] = up; W = T.win.values.astype(float)  # noqa: F821
k = T.groupby("t0").t0.transform("size").values
print("windows by number of trades:", T.groupby("t0").size().value_counts().sort_index().to_dict())

# pairs of trades in the same window
P = [(i, j) for _, g in T.groupby("t0") for i, j in itertools.combinations(g.index, 2)]
P = pd.DataFrame(P, columns=["i", "j"]); P["same"] = T.up_.values[P.i] == T.up_.values[P.j]; P["day"] = T.day.values[P.i]


def phi(rows):
    if len(rows) < 3: return 0.0
    a, b = W[rows.i], W[rows.j]; a = np.r_[a, b]; b = np.r_[W[rows.j], W[rows.i]]          # symmetric
    return float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else 0.0


print(f"phi_same {phi(P[P.same]):+.2f} ({P.same.sum()} pairs), phi_opp {phi(P[~P.same]):+.2f} ({(~P.same).sum()} pairs), all days")
H = stats(HOLD)  # noqa: F821
print(f"HOLD: total {H['total']:+.1f}, Sharpe {H['sharpe']:.1f}, weeks {H['wk']}")

# K1: leave-one-day-out phi
ps = {d: phi(P[P.same & (P.day != d)]) for d in T.day.unique()}; po = {d: phi(P[~P.same & (P.day != d)]) for d in T.day.unique()}
s1 = np.ones(len(T))
for _, g in T.groupby("t0"):
    for i in g.index:
        tot = sum(ps[T.day[i]] if T.up_[i] == T.up_[j] else po[T.day[i]] for j in g.index if j != i)
        s1[i] = min(max(1 / (1 + tot), 0.25), 2.0)
RULES = {"K1": s1, "K2": 1 / k, "K3": 1 / np.sqrt(k)}
days = np.arange(T.t0.min() // 86400, T.t0.max() // 86400 + 1)
for nm, s in RULES.items():
    s = s / s.mean(); r = HOLD * s; S = stats(r)  # noqa: F821
    d = pd.Series(r, index=T.day).groupby(level=0).sum().reindex(days, fill_value=0.0)
    pw = pd.Series(r, index=T.t0).groupby(level=0).sum().sort_index(); cum = np.r_[0, pw.cumsum().values]
    better = sum(a > b for a, b in zip(S["wk"], H["wk"]))
    q = S["sharpe"] >= H["sharpe"] + 1.0 and S["total"] >= 0.9 * H["total"] and better >= 2
    print(f"{nm}: total {S['total']:+.1f} ({100 * S['total'] / H['total']:.0f}% of HOLD) | Sharpe {S['sharpe']:.1f} | worst day {d.min():+.1f} | "
          f"worst drop {(np.maximum.accumulate(cum) - cum).max():.1f} | weeks {S['wk']} (better in {better}/3) | {'QUALIFIES' if q else 'no'}")
dH = pd.Series(HOLD, index=T.day).groupby(level=0).sum().reindex(days, fill_value=0.0); pw = pd.Series(HOLD, index=T.t0).groupby(level=0).sum().sort_index()
cum = np.r_[0, pw.cumsum().values]; print(f"HOLD worst day {dH.min():+.1f}, worst drop {(np.maximum.accumulate(cum) - cum).max():.1f}")

print("---- descriptive: :00 windows by UTC hour ----")
hr = (T.t0 % 86400 // 3600).values; z = minute == 0  # noqa: F821
for nm, m in (("00 / 08 / 16 UTC", z & np.isin(hr, [0, 8, 16])), ("15 / 16 UTC", z & np.isin(hr, [15, 16])), ("other :00 hours", z & ~np.isin(hr, [0, 8, 16, 15, 16]))):
    print(f"{nm}: trades {m.sum()}, won {W[m].mean():.0%}, {HOLD[m].mean():+.1%} a trade, total {HOLD[m].sum():+.1f}")
