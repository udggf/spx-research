"""Owner 8 Dec 2026: "Why can't we pass it? Just like the way we did it for M2 and S1." - the SAME test S1-base and M2 passed on 7 Dec
(PREREG_2026-12-07_crypto-realask-sol-xrp_v1.md: buy the model's likelier side at the recorded ask if side chance >= ask + fee + 0.03, fee 0.07 p (1 - p),
actual settlement; REPLICATES = at least 100 trades, mean at least +4% a trade, t at least 1.5), applied to each model ALONE: S1-base, M2, M3 v1, M3 v2.
Same windows (16 Nov - 4 Dec, four coins), same asks. train2 ~/mm/crypto1s. Descriptive: the bar is the one written on 7 Dec."""
import datetime as dt
import numpy as np
import pandas as pd
import xgboost as xgb
import crypto_m3_v2_v1 as V

ld = {}; exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0], ld)   # noqa: S102
NOW = V.span(["BTC", "ETH", "SOL", "XRP"], dt.date(2026, 11, 15), dt.date(2026, 12, 4))
J = ld["J"].merge(NOW[["coin", "t0"] + V.F2], on=["coin", "t0"], how="inner").dropna(subset=["up_actual"]).reset_index(drop=True)
v1 = xgb.XGBClassifier(); v1.load_model("m3_structure_v1.json"); v2 = xgb.XGBClassifier(); v2.load_model("m3_v2_v1.json")
J["m3v1"] = np.where(J[V.F1].notna().all(axis=1), v1.predict_proba(J[V.F1].fillna(0))[:, 1], np.nan)
J["m3v2"] = np.where(J[V.F2].notna().all(axis=1), v2.predict_proba(J[V.F2].fillna(0))[:, 1], np.nan)
f07 = lambda a: 0.07 * a * (1 - a)  # noqa: E731
WEEKS = [0, 1795305600, 1795910400, 2e9]
print(f"coin-windows {len(J)} (16 Nov - 4 Dec, four coins, recorded asks, actual settlement)")
for nm, col in (("S1-base", "p1"), ("M2", "p2"), ("M3 v1", "m3v1"), ("M3 v2", "m3v2")):
    p = J[col].values; up = p >= .5; ps = np.maximum(p, 1 - p); ask = np.where(up, J.ask_up, J.ask_dn).astype(float)
    take = np.isfinite(p) & np.isfinite(ask) & (ask > 0) & (ps >= ask + f07(ask) + 0.03 - 1e-9)
    won = ((J.up_actual.values == 1) == up).astype(float); r = won / (ask + f07(ask)) - 1
    rp = won / (ask + np.where(J.coin == "BTC", 0.05, 0.01) * ask * (1 - ask)) - 1
    x = pd.DataFrame({"coin": J.coin, "t0": J.t0, "r": r, "rp": rp, "won": won, "ask": ask})[take]
    t = x.r.mean() / x.r.std() * np.sqrt(len(x)); pw = x.groupby("t0").r.sum(); tw = pw.mean() / pw.std() * np.sqrt(len(pw))
    wk = x.r.groupby(pd.cut(x.t0, WEEKS, labels=False)).mean()
    ok = len(x) >= 100 and x.r.mean() >= 0.04 and t >= 1.5
    print(f"{nm}: trades {len(x)}, won {x.won.mean():.1%}, mean ask {x.ask.mean():.3f}, {x.r.mean():+.1%} a trade (published fee {x.rp.mean():+.1%}), t {t:.2f} (by window {tw:.2f}), "
          f"weeks {[f'{v:+.1%}' for v in wk.values]} -> {'PASSES the 7 Dec bar' if ok else 'does not pass the 7 Dec bar'}")
    print("    by coin: " + "; ".join(f"{c} {len(g)} {g.r.mean():+.1%}" for c, g in x.groupby("coin")) +
          f" | SOL + XRP (coins no model was fitted on): {len(x[x.coin.isin(['SOL', 'XRP'])])} trades {x[x.coin.isin(['SOL', 'XRP'])].r.mean():+.1%}")
# how much of each model's own trade set is new against the other two
