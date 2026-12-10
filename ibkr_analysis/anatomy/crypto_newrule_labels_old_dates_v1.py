"""PREREG_2026-12-08_crypto-newrule-labels-on-old-dates_v1.md: A / B / C on 16 Nov - 4 Dec at the recorded asks, results by the NEW rule (Binance proxy)."""
src = open("crypto_m3_structure_v1.py").read()
src = src.replace('m3 = xgb.XGBClassifier(max_depth=3, n_estimators=300, learning_rate=0.05, subsample=0.8, eval_metric="logloss").fit(Fi[FEATS], Fi.y)',
                  'm3 = xgb.XGBClassifier(); m3.load_model("m3_structure_v1.json")')
src = src.replace('m3.save_model(f"{B1S}/m3_structure_v1.json")', "")
src = src.replace('JJ = J.merge(NOW[["coin", "t0", "p3"]], on=["coin", "t0"], how="left")',
                  'JJ = J.merge(NOW[["coin", "t0", "p3", "y"]], on=["coin", "t0"], how="inner").dropna(subset=["y"]).reset_index(drop=True); '
                  'old_up = JJ.up_actual.copy(); JJ["up_actual"] = JJ.y')
src = src.split("S = {}\nfor nm, args")[0]
exec(src)   # noqa: S102
print(f"windows {len(JJ)}; the new-rule result differs from the old-rule settlement in {(JJ.up_actual.values != old_up.values).mean():.1%} of windows")  # noqa: F821
for nm, args in (("A now", (["p1", "p2"],)), ("B + M3", (["p1", "p2", "p3"],)), ("C M3 alone", (["p3"],))):
    x = rule(*args); s_ = stats(x)  # noqa: F821
    print(f"{nm}: trades {s_['n']}, won {s_['won']:.1%}, {s_['mean']:+.1%} a trade, total {s_['total']:+.1f}, Sharpe {s_['sharpe']:.1f}, worst day {s_['worst']:+.1f}, drop {s_['drop']:.1f}")
    print("   " + "; ".join(f"{c} {len(g)} won {g.won.mean():.0%} {g.ret.mean():+.1%} total {g.ret.sum():+.1f}" for c, g in x.groupby("coin")))
