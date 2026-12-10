"""PREREG_2026-12-08_crypto-against-trend_v1.md: T1 - T4 against-trend splits on the 574 live-rule trades (actual and new-rule results)."""
src = open("crypto_m3_structure_v1.py").read()
src = src.replace('m3 = xgb.XGBClassifier(max_depth=3, n_estimators=300, learning_rate=0.05, subsample=0.8, eval_metric="logloss").fit(Fi[FEATS], Fi.y)',
                  'm3 = xgb.XGBClassifier(); m3.load_model("m3_structure_v1.json")')
src = src.replace('m3.save_model(f"{B1S}/m3_structure_v1.json")', "")
src = src.split("JJ = J.merge(")[0]
exec(src)   # noqa: S102  NOW (structure inputs + y for 16 Nov - 4 Dec), J, trades(), stats(), f07
import numpy as np, pandas as pd   # noqa: E401,E402
RV = pd.concat([pd.read_parquet("realask_solxrp_rows_v2.parquet")[["coin", "t0", "r60m", "r240m"]],
                pd.read_parquet("panel_dev_v1.parquet", columns=["coin", "t0", "r60m", "r240m"])]).drop_duplicates(["coin", "t0"])
X0 = trades(f07, 0.03).reset_index(drop=True); assert len(X0) == 574  # noqa: F821
J2 = J.set_index(["coin", "t0"])  # noqa: F821
sup = np.array([bool(np.isclose(x.ask, J2.loc[(x.coin, x.t0), "ask_up"])) and not (np.isclose(x.ask, J2.loc[(x.coin, x.t0), "ask_dn"]) and
                not np.isclose(J2.loc[(x.coin, x.t0), "ask_up"], J2.loc[(x.coin, x.t0), "ask_dn"])) for x in X0.itertuples()])
X0 = X0.merge(RV, on=["coin", "t0"], how="left").merge(NOW[["coin", "t0", "y", "m15_ll", "m15_lh", "m15_hh", "m15_hl"]], on=["coin", "t0"], how="left")  # noqa: F821
sg = np.where(sup, 1, -1)
T1 = (sg * X0.r60m.values < 0) & (np.abs(X0.r60m.values) >= 20)
T2 = (sg * X0.r240m.values < 0) & (np.abs(X0.r240m.values) >= 40)
T3 = np.where(sup, (X0.m15_ll >= 2) & (X0.m15_lh >= 2), (X0.m15_hh >= 2) & (X0.m15_hl >= 2)).astype(bool)
T4 = T1 & T2
fee_pub = lambda a, c: np.where(c == "BTC", 0.05, 0.01) * a * (1 - a)  # noqa: E731
for lab, won in (("ACTUAL settlement", X0.won.values), ("NEW-rule results", ((X0.y.values == 1) == sup).astype(float))):
    X = X0.assign(won=won, ret=won / (X0.ask + fee_pub(X0.ask, X0.coin)) - 1)
    F = stats(X); L = (X.won == 0).values; rng = np.random.default_rng(0)  # noqa: F821
    print(f"== {lab}: all 574: won {X.won.mean():.1%}, {X.ret.mean():+.1%} a trade, total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, drop {F['drop']:.1f}")
    for nm, ag in (("T1 vs 60 min", T1), ("T2 vs 4 hours", T2), ("T3 vs 15-min candles", T3), ("T4 vs 60 min and 4 hours", T4)):
        print(f"  {nm}: against {ag.sum()} trades, won {X.won[ag].mean():.0%}, {X.ret[ag].mean():+.1%} a trade | with / no trend {(~ag).sum()}, won {X.won[~ag].mean():.0%}, {X.ret[~ag].mean():+.1%}")
        keep = ~ag; S = stats(X[keep]); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
        rnd = [stats(X.iloc[rng.choice(len(X), keep.sum(), replace=False)])["sharpe"] for _ in range(1000)]  # noqa: F821
        pct = float(np.mean(np.array(rnd) < S["sharpe"]))
        q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and S["drop"] <= F["drop"] + 1e-9 and better >= 2 and pct >= 0.95
        st_ = np.where(ag, 0.5, 1.5); Y = X.assign(ret=X.ret * st_ / st_.mean()); S2 = stats(Y); b2 = sum(a_ > b_ for a_, b_ in zip(S2["wk"], F["wk"]))  # noqa: F821
        q2 = S2["sharpe"] >= F["sharpe"] + 1.0 and S2["total"] >= 0.9 * F["total"] and b2 >= 2
        print(f"     skip against: total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%), Sharpe {S['sharpe']:.1f}, drop {S['drop']:.1f}, {better}/3 weeks, beats {pct:.0%} -> {'PASS' if q else 'no'}"
              f" | stake 0.5 / 1.5: total {S2['total']:+.1f}, Sharpe {S2['sharpe']:.1f} -> {'PASS' if q2 else 'no'}")
