"""PREREG_2026-12-08_crypto-loss-cut-day-and-agreement_v1.md: pause after losses (D1-D4) and model agreement (A1-A3) on the 574 trades.
Loading and helpers from crypto_side_phase_v1.py. Rules and bar fixed before this ran."""
import numpy as np
exec(open("crypto_side_phase_v1.py").read().split("H = stats(HOLD)")[0])   # noqa: S102  T, HOLD, stats

order = np.lexsort((T.coin.values, T.t0.values)); t0s = T.t0.values; L = (T.win.values == 0)  # noqa: F821


def pause_rule(n_loss=None, day_floor=None):
    keep = np.zeros(len(T), bool); taken = []
    for t in np.unique(t0s):
        closed = [i for i in taken if t0s[i] + 900 <= t]
        skip = False
        if n_loss:
            streak = 0; until = -1
            for i in closed:
                streak = streak + 1 if L[i] else 0
                if streak >= n_loss: until = t0s[i] + 900 + 3600
            skip = t < until
        if day_floor is not None:
            day = t // 86400; net = sum(HOLD[i] for i in closed if t0s[i] // 86400 == day)  # noqa: F821
            skip = skip or net <= day_floor
        if not skip:
            for i in order[t0s[order] == t]:
                keep[i] = True; taken.append(i)
        taken.sort(key=lambda i: (t0s[i], T.coin.values[i]))
    return keep


by = T["by"].values
RULES = {"D1": pause_rule(n_loss=2), "D2": pause_rule(n_loss=3), "D3": pause_rule(day_floor=-3.0), "D4": pause_rule(day_floor=-5.0),
         "A1": by == "both", "A2": by != "M2", "A3": by != "S1"}
H = stats(HOLD)  # noqa: F821
days = np.arange(T.t0.min() // 86400, T.t0.max() // 86400 + 1)


def extra(r):
    d = pd.Series(np.nan_to_num(r), index=T.t0 // 86400).groupby(level=0).sum().reindex(days, fill_value=0.0)  # noqa: F821
    pw = pd.Series(np.nan_to_num(r), index=T.t0).groupby(level=0).sum().sort_index(); cum = np.r_[0, pw.cumsum().values]  # noqa: F821
    return d.min(), (np.maximum.accumulate(cum) - cum).max()


wH, dH = extra(HOLD)  # noqa: F821
print(f"HOLD: total {H['total']:+.1f}, Sharpe {H['sharpe']:.1f}, worst day {wH:+.1f}, worst drop {dH:.1f}, weeks {H['wk']}")
rng = np.random.default_rng(0); best = None
for nm, k in RULES.items():
    r = np.where(k, HOLD, np.nan); S = stats(r); wd, dd = extra(r); better = sum(a > b for a, b in zip(S["wk"], H["wk"]))  # noqa: F821
    rnd = []
    for _ in range(2000):
        kk = np.zeros(len(T), bool); kk[rng.choice(len(T), k.sum(), replace=False)] = True
        rnd.append(stats(np.where(kk, HOLD, np.nan))["sharpe"])  # noqa: F821
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    q = S["sharpe"] >= H["sharpe"] + 1.0 and S["total"] >= 0.9 * H["total"] and dd <= dH + 1e-9 and better >= 2 and pct >= 0.95
    print(f"{nm}: trades {S['n']} | removed losses {int((~k & L).sum())}, wins {int((~k & ~L).sum())} | total {S['total']:+.1f} "
          f"({100 * S['total'] / H['total']:.0f}% of HOLD) | Sharpe {S['sharpe']:.1f} | worst day {wd:+.1f} | worst drop {dd:.1f} | weeks {S['wk']} "
          f"(better in {better}/3) | beats {pct:.0%} of random skips | {'QUALIFIES' if q else 'no'}")
    if q and (best is None or S["sharpe"] > best[1]): best = (nm, S["sharpe"])
print("BEST QUALIFYING:", best[0] if best else "none")
for b in ("both", "S1", "M2"):
    m = by == b; print(f"cleared by {b}: trades {m.sum()}, won {T.win[m].mean():.0%}, {HOLD[m].mean():+.1%} a trade, total {HOLD[m].sum():+.1f}")  # noqa: F821
