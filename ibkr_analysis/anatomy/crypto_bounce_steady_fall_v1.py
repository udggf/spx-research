"""PREREG_2026-12-08_crypto-bounce-in-steady-fall_v1.md: B1 / B2 on the 574 live-rule trades at the published fee (backtest first look)."""
import numpy as np
import pandas as pd
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J, f07, fpub, stats()

RV = pd.concat([pd.read_parquet("realask_solxrp_rows_v2.parquet")[["coin", "t0", "r15m", "r60m"]],
                pd.read_parquet("panel_dev_v1.parquet", columns=["coin", "t0", "r15m", "r60m"])]).drop_duplicates(["coin", "t0"])
JJ = J.merge(RV, on=["coin", "t0"], how="left")  # noqa: F821


def trades(extra):
    cl, s, a = {}, {}, {}
    case = None
    for k in ("1", "2"):
        s[k] = np.where(JJ["p" + k] >= .5, 1, -1); a[k] = np.where(s[k] > 0, JJ.ask_up, JJ.ask_dn).astype(float)
        c = (s[k] * np.sign(JJ.r15m) < 0) & (np.sign(JJ.r60m) == np.sign(JJ.r15m)) & (JJ.r15m.abs() >= 40)
        need = 0.03 + np.where(c, extra, 0.0)
        cl[k] = np.nan_to_num(np.maximum(JJ["p" + k], 1 - JJ["p" + k]) - a[k] - f07(a[k]), nan=-9) >= need - 1e-9  # noqa: F821
        if k == "1": case1 = c
        else: case2 = c
    take = (cl["1"] | cl["2"]) & ~(cl["1"] & cl["2"] & (s["1"] != s["2"]))
    side = np.where(cl["1"], s["1"], s["2"]); ask = np.where(cl["1"], a["1"], a["2"]); case = np.where(cl["1"], case1, case2)
    won = ((JJ.up_actual.values == 1) == (side > 0)).astype(float); ret = won / (ask + fpub(ask)) - 1  # noqa: F821
    return pd.DataFrame({"coin": JJ.coin, "t0": JJ.t0, "ret": ret, "won": won, "ask": ask, "case": case})[take & np.isfinite(ret) & (ask > 0)].reset_index(drop=True)


X = trades(0.0); assert len(X) == 574, len(X)
c = X.case.values.astype(bool)
print(f"the case: {c.sum()} trades, won {X.won[c].mean():.0%}, {X.ret[c].mean():+.1%} a trade, total {X.ret[c].sum():+.1f}; "
      f"the rest: {(~c).sum()}, won {X.won[~c].mean():.0%}, {X.ret[~c].mean():+.1%}")
print("  by coin in the case: " + "; ".join(f"{k} {len(g)} trades {g.ret.mean():+.1%}" for k, g in X[c].groupby("coin")))
F = stats(X); L = (X.won == 0).values; rng = np.random.default_rng(0)  # noqa: F821
print(f"flat: total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, drop {F['drop']:.1f}, weeks {F['wk']}")
keep = ~c; S = stats(X[keep]); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
rnd = [stats(X.iloc[rng.choice(len(X), keep.sum(), replace=False)])["sharpe"] for _ in range(2000)]  # noqa: F821
pct = float(np.mean(np.array(rnd) < S["sharpe"]))
q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and S["drop"] <= F["drop"] + 1e-9 and better >= 2 and pct >= 0.95
print(f"B1 skip the case: trades {S['n']} | removed losses {int((c & L).sum())}, wins {int((c & ~L).sum())} | total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%) | "
      f"Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | drop {S['drop']:.1f} | weeks {S['wk']} ({better}/3) | beats {pct:.0%} | {'QUALIFIES' if q else 'no'}")
Y = trades(0.02); S = stats(Y); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and S["drop"] <= F["drop"] + 1e-9 and better >= 2
print(f"B2 2c more edge in the case: trades {S['n']} | total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%) | Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | "
      f"drop {S['drop']:.1f} | weeks {S['wk']} ({better}/3) | {'QUALIFIES' if q else 'no'}")
