"""PREREG_2026-12-08_crypto-loss-cut-continuous-move_v1.md: runs of windows against us (C2 - C4) and a coin-and-side stop (L1, L2) on the 574 trades."""
import numpy as np
import pandas as pd
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J, trades(), stats(), f07

RV = pd.concat([pd.read_parquet("realask_solxrp_rows_v2.parquet")[["coin", "t0", "r15m"]],
                pd.read_parquet("panel_dev_v1.parquet", columns=["coin", "t0", "r15m"])]).drop_duplicates(["coin", "t0"])
X = trades(f07, 0.03).reset_index(drop=True); assert len(X) == 574  # noqa: F821
J2 = J.set_index(["coin", "t0"])  # noqa: F821
sup = np.array([bool(np.isclose(x.ask, J2.loc[(x.coin, x.t0), "ask_up"])) and not (np.isclose(x.ask, J2.loc[(x.coin, x.t0), "ask_dn"]) and
                not np.isclose(J2.loc[(x.coin, x.t0), "ask_up"], J2.loc[(x.coin, x.t0), "ask_dn"])) for x in X.itertuples()])
X = X.merge(RV, on=["coin", "t0"], how="left"); X["up_side"] = sup
UP = {(c, t): u for c, t, u in zip(J.coin, J.t0, J.up_actual) if np.isfinite(u)}  # noqa: F821  settled direction of every window


def run_against(coin, t0, side_up, r15):
    n = 0
    if np.isfinite(r15) and r15 != 0 and ((r15 < 0) == side_up): n = 1          # the window now ending is going against us
    else: return 0
    t = t0 - 1800                                                               # the last window that has settled (ended at t0 - 900)
    while True:
        u = UP.get((coin, t))
        if u is None or (u == 1) == side_up: break
        n += 1; t -= 900
    return n


X["run"] = [run_against(x.coin, x.t0, x.up_side, x.r15m) for x in X.itertuples()]
print("trades by run against us: " + "; ".join(f"{k}: {len(g)} trades, won {g.won.mean():.0%}, {g.ret.mean():+.1%}" for k, g in X.groupby(X.run.clip(upper=5))))


def side_stop(n_loss):
    keep = np.ones(len(X), bool)
    for (coin, s), g in X.sort_values("t0").groupby(["coin", "up_side"]):
        streak = 0; blocked_from = None; hist = []                                # hist: (close time, lost?) of our taken trades on this coin and side
        for i, x in g.iterrows():
            closed = [h for h in hist if h[0] <= x.t0]; streak = 0
            for _, lost in closed: streak = streak + 1 if lost else 0
            blocked = False
            if streak >= n_loss:
                t_last = max(h[0] for h in closed)                                # the losing run's last close; unblocked once a window of this coin settles our way after it
                t = t_last
                blocked = True
                while t + 900 <= x.t0:                                            # windows starting at t settle at t + 900
                    u = UP.get((coin, t))
                    if u is not None and ((u == 1) == s): blocked = False; break
                    t += 900
            if blocked: keep[i] = False
            else: hist.append((x.t0 + 900, x.won == 0))
    return keep


RULES = {"C2": (X.run < 2).values, "C3": (X.run < 3).values, "C4": (X.run < 4).values, "L1": side_stop(1), "L2": side_stop(2)}
F = stats(X); L = (X.won == 0).values; rng = np.random.default_rng(0)  # noqa: F821


def longest_losing(x):
    m = c = 0
    for w in x.sort_values(["t0", "coin"]).won.values:
        c = c + 1 if w == 0 else 0; m = max(m, c)
    return m


print(f"flat: trades {F['n']}, total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, worst drop {F['drop']:.1f}, longest losing run {longest_losing(X)}, weeks {F['wk']}")
for k, keep in RULES.items():
    S = stats(X[keep]); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
    rl, rw = int((~keep & L).sum()), int((~keep & ~L).sum())
    rnd = [stats(X.iloc[rng.choice(len(X), keep.sum(), replace=False)])["sharpe"] for _ in range(1000)]  # noqa: F821
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    owner = rl >= rw and rl > 0 and S["drop"] < F["drop"] and S["worst"] > F["worst"] and S["total"] >= 0.75 * F["total"]
    strict = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and better >= 2 and pct >= 0.95
    print(f"{k}: trades {S['n']} | removed losses {rl}, wins {rw} | total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%) | Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | "
          f"drop {S['drop']:.1f} | longest losing run {longest_losing(X[keep])} | weeks {S['wk']} ({better}/3) | beats {pct:.0%} | "
          f"{'LOSS CUT (owner bar)' if owner else 'not a loss cut'}{' and STRICT BAR' if strict else ''}")
