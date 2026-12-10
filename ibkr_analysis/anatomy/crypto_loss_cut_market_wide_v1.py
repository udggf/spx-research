"""PREREG_2026-12-08_crypto-loss-cut-market-wide-move_v1.md: BTC's run against us (B2 - B4) and whole-market windows against us (A4, A4x3)."""
import numpy as np
import pandas as pd
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J, trades(), stats(), f07

RV = pd.concat([pd.read_parquet("realask_solxrp_rows_v2.parquet")[["coin", "t0", "r15m"]],
                pd.read_parquet("panel_dev_v1.parquet", columns=["coin", "t0", "r15m"])]).drop_duplicates(["coin", "t0"])
R15 = {(c, t): r for c, t, r in zip(RV.coin, RV.t0, RV.r15m)}
X = trades(f07, 0.03).reset_index(drop=True); assert len(X) == 574  # noqa: F821
J2 = J.set_index(["coin", "t0"])  # noqa: F821
X["up_side"] = [bool(np.isclose(x.ask, J2.loc[(x.coin, x.t0), "ask_up"])) and not (np.isclose(x.ask, J2.loc[(x.coin, x.t0), "ask_dn"]) and
                not np.isclose(J2.loc[(x.coin, x.t0), "ask_up"], J2.loc[(x.coin, x.t0), "ask_dn"])) for x in X.itertuples()]
UP = {(c, t): u for c, t, u in zip(J.coin, J.t0, J.up_actual) if np.isfinite(u)}  # noqa: F821
COINS = sorted(J.coin.unique()); BTC = [c for c in COINS if c.upper().startswith("BTC")][0]  # noqa: F821
print("coins", COINS, "| BTC r15m coverage at trade times", f"{np.mean([np.isfinite(R15.get((BTC, t), np.nan)) for t in X.t0]):.0%}",
      "| all-coin r15m coverage", f"{np.mean([all(np.isfinite(R15.get((c, t), np.nan)) for c in COINS) for t in X.t0]):.0%}")


def now_against(coin, t0, side_up):
    r = R15.get((coin, t0), np.nan)
    return bool(np.isfinite(r) and r != 0 and ((r < 0) == side_up))


def settled_against(coin, t, side_up):
    u = UP.get((coin, t))
    return u is not None and (u == 1) != side_up


def btc_run(t0, side_up):
    if not now_against(BTC, t0, side_up): return 0
    n, t = 1, t0 - 1800
    while settled_against(BTC, t, side_up): n += 1; t -= 900
    return n


def market_windows(t0, side_up):
    """Whole-market windows in a row against us: now-ending (all four by r15m), then settled ones (all four)."""
    if not all(now_against(c, t0, side_up) for c in COINS): return 0
    n, t = 1, t0 - 1800
    while all(settled_against(c, t, side_up) for c in COINS): n += 1; t -= 900
    return n


X["brun"] = [btc_run(x.t0, x.up_side) for x in X.itertuples()]
X["mwin"] = [market_windows(x.t0, x.up_side) for x in X.itertuples()]
for col, lab in (("brun", "BTC run against us"), ("mwin", "whole-market windows against us")):
    print(f"trades by {lab}: " + "; ".join(f"{k}: {len(g)} trades, won {g.won.mean():.0%}, {g.ret.mean():+.1%}" for k, g in X.groupby(X[col].clip(upper=5))))

RULES = {"B2": (X.brun < 2).values, "B3": (X.brun < 3).values, "B4": (X.brun < 4).values, "A4": (X.mwin < 2).values, "A4x3": (X.mwin < 3).values}
F = stats(X); L = (X.won == 0).values; rng = np.random.default_rng(0)  # noqa: F821
print(f"flat: trades {F['n']}, total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, worst drop {F['drop']:.1f}, weeks {F['wk']}")
for k, keep in RULES.items():
    S = stats(X[keep]); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
    rl, rw = int((~keep & L).sum()), int((~keep & ~L).sum())
    rnd = [stats(X.iloc[rng.choice(len(X), keep.sum(), replace=False)])["sharpe"] for _ in range(1000)]  # noqa: F821
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    owner = rl >= rw and rl > 0 and S["drop"] < F["drop"] and S["worst"] > F["worst"] and S["total"] >= 0.75 * F["total"]
    strict = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and better >= 2 and pct >= 0.95
    print(f"{k}: trades {S['n']} | removed losses {rl}, wins {rw} | total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%) | Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | "
          f"drop {S['drop']:.1f} | weeks {S['wk']} ({better}/3) | beats {pct:.0%} | "
          f"{'LOSS CUT (owner bar)' if owner else 'not a loss cut'}{' and STRICT BAR' if strict else ''}")
