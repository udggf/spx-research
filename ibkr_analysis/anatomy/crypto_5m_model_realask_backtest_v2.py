"""PREREG_2026-12-08_crypto-5m-model-realask-backtest_v1.md: frozen 5-minute model at the recorded asks (hs5m books), BTC, 20 Nov - 6 Dec 2026."""
import datetime as dt
import json
import numpy as np
import pandas as pd
import xgboost as xgb
exec(open("crypto_5m_1h_models_v1.py").read().split("cache = ")[0])   # noqa: S102  build, FEATS

K = pd.DataFrame(json.load(open("hs5m_books_outcomes_v1.json")))
W = build("BTC", dt.date(2026, 11, 19), dt.date(2026, 12, 6))
m = xgb.XGBClassifier(); m.load_model("m5h_model_5m_v2.json")   # v2: model fitted with the corrected label
D = K.merge(W[["t0"] + FEATS].dropna(subset=["r240", "rv60"]), on="t0", how="inner")
print(f"book windows {len(K)}; with model inputs (1-second data to 6 Dec) {len(D)}; rules {D.rules.value_counts().to_dict()}")
p = m.predict_proba(D[FEATS])[:, 1]; D["p_up"] = p
up = p >= 0.5; ps = np.where(up, p, 1 - p); ask = np.where(up, D.ask_up, D.ask_dn)
print(f"model side chance: median {np.median(ps):.3f}; >= 0.55 in {np.mean(ps >= 0.55):.1%}; mean ask on the model's side {ask.mean():.3f}")
for rate, nm in ((0.05, "published fee 0.05"), (0.07, "assumed 0.07")):
    fee = rate * ask * (1 - ask); take = (ps >= ask + fee + 0.03) & (ask <= 0.60) & (ask > 0)
    won = np.where(up, D.up == 1, D.up == 0); ret = won / (ask + fee) - 1
    x = pd.DataFrame({"t0": D.t0, "ret": ret, "won": won, "ask": ask, "rules": D.rules})[take]
    if len(x) < 2: print(nm, "trades", len(x)); continue
    t = x.ret.mean() / x.ret.std() * np.sqrt(len(x))
    print(f"{nm}: trades {len(x)}, won {x.won.mean():.1%}, mean ask {x.ask.mean():.3f}, {x.ret.mean():+.1%} a trade, total {x.ret.sum():+.1f}, t {t:.2f}")
    for r_ in ("single", "twap"):
        y = x[x.rules == r_]
        if len(y): print(f"   settled on {r_}: {len(y)} trades, won {y.won.mean():.0%}, {y.ret.mean():+.1%} a trade")
    wk = x.groupby(pd.cut(x.t0, [0, 1795305600, 1795910400, 2e9], labels=["to 23 Nov", "23-30 Nov", "from 30 Nov"]), observed=False).ret.agg(["size", "mean"])
    print("   by week:", "; ".join(f"{i}: {int(r['size'])} trades {r['mean']:+.1%}" for i, r in wk.iterrows() if r["size"]))
# all windows (no price rule): is the model right on these picked windows?
right = np.where(up, D.up == 1, D.up == 0)
print(f"model right on all {len(D)} book windows: {right.mean():.1%}; where side chance >= 0.55: {right[ps >= 0.55].mean():.1%} ({(ps >= 0.55).sum()})")
