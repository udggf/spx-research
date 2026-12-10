"""PREREG_2026-12-08_crypto-loss-id-book_v1.md: book features at entry against losses, L1 - L5, on the 574 live-rule trades at the published fee."""
import json
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import GroupKFold, cross_val_predict
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J, trades(), stats(), f07

BK = pd.concat([pd.DataFrame(json.load(open("books_oldrule_rich_v1.json"))), pd.read_parquet("realask_solxrp_rows_v2.parquet")], ignore_index=True)
cols = ["ask_up", "asz_up", "bid_up", "w100_up", "ask_dn", "asz_dn", "bid_dn", "w100_dn"]
X = trades(f07, 0.03).reset_index(drop=True)  # noqa: F821
X = X.merge(BK[["coin", "t0"] + cols], on=["coin", "t0"], how="left"); assert len(X) == 574
up = np.isclose(X.ask, X.ask_up) & ~np.isclose(X.ask, X.ask_dn) | (X.ask_up == X.ask_dn)
own = lambda c: np.where(up, X[c + "_up"], X[c + "_dn"]); oth = lambda c: np.where(up, X[c + "_dn"], X[c + "_up"])  # noqa: E731
Fm = pd.DataFrame({"spread": own("ask") - own("bid"), "usd_at_ask": np.log1p(own("asz") * own("ask")), "slope": own("w100") - own("ask"),
                   "overround": X.ask_up + X.ask_dn - 1, "mid": (own("ask") + own("bid")) / 2, "spread_other": oth("ask") - oth("bid"),
                   "size_ratio": np.log((own("asz") + 1) / (oth("asz") + 1))})
print(f"book features missing on {Fm.isna().any(axis=1).sum()} trades (filled with medians)"); Fm = Fm.fillna(Fm.median())
L = (X.won == 0).values
print("losers vs winners (medians): " + "; ".join(f"{c} {Fm[c][L].median():.3f} / {Fm[c][~L].median():.3f}" for c in Fm.columns))
Z = (Fm - Fm.mean()) / Fm.std(); g = (X.t0 // 86400).values
risk = cross_val_predict(LogisticRegression(C=0.3, max_iter=2000), Z, L.astype(int), cv=GroupKFold(6), groups=g, method="predict_proba")[:, 1]
print(f"AUC of out-of-day loss scores: {roc_auc_score(L, risk):.3f} (0.50 = a coin)")
RULES = {"L1": risk <= np.quantile(risk, .75), "L2": risk <= np.quantile(risk, .50), "L3": Fm.spread.values < 0.02 - 1e-9,
         "L4": Fm.overround.values < 0.03 - 1e-9, "L5": np.expm1(Fm.usd_at_ask.values) >= 10}
F = stats(X)  # noqa: F821
print(f"flat: total {F['total']:+.1f}, Sharpe {F['sharpe']:.1f}, worst day {F['worst']:+.1f}, drop {F['drop']:.1f}, weeks {F['wk']}")
rng = np.random.default_rng(0)
for k, keep in RULES.items():
    S = stats(X[keep]); better = sum(a_ > b_ for a_, b_ in zip(S["wk"], F["wk"]))  # noqa: F821
    rnd = [stats(X.iloc[rng.choice(len(X), keep.sum(), replace=False)])["sharpe"] for _ in range(2000)]  # noqa: F821
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    q = S["sharpe"] >= F["sharpe"] + 1.0 and S["total"] >= 0.9 * F["total"] and S["drop"] <= F["drop"] + 1e-9 and better >= 2 and pct >= 0.95
    print(f"{k}: trades {S['n']} | removed losses {int((~keep & L).sum())}, wins {int((~keep & ~L).sum())} | total {S['total']:+.1f} ({100 * S['total'] / F['total']:.0f}%) | "
          f"Sharpe {S['sharpe']:.1f} | worst day {S['worst']:+.1f} | drop {S['drop']:.1f} | weeks {S['wk']} ({better}/3) | beats {pct:.0%} of random | {'QUALIFIES' if q else 'no'}")
