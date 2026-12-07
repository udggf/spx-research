"""PREREG_2026-12-07_crypto-price-proxy-check_v1.md (train2 ~/mm/crypto1s): real t0-5 s asks (old pilot's books) against the print stand-ins.
  python crypto_price_proxy_check_v1.py books_oldrule_t05_v1.json prints_oldrule_nov16_dec4_v1.json"""
import json, sys
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, price_of, fee

B = pd.DataFrame(json.load(open(f"{D}/{sys.argv[1]}")))
W = {(w["coin"], w["t0"]): w for w in json.load(open(f"{D}/{sys.argv[2]}")) if "err" not in w}
P = pd.read_parquet(f"{D}/panel_dev_v1.parquet", columns=["coin", "t0", "H60", "late_share", "rv60", "up"])
rows = []
for b in B.itertuples():
    w = W.get((b.coin, b.t0))
    if not w: continue
    for side, tok, ask in (("Up", w["tok_up"], b.ask_up), ("Down", w["tok_dn"], b.ask_dn)):
        if ask is None or not np.isfinite(ask): continue
        pre = [p for (ti, tk, sd, p, sz) in w["prints"] if tk == tok and sd == "BUY" and b.t0 - 30 <= ti < b.t0 - 3]
        opn = [p for (ti, tk, sd, p, sz) in w["prints"] if tk == tok and sd == "BUY" and b.t0 - 10 <= ti < b.t0 + 10]
        rows.append(dict(coin=b.coin, t0=b.t0, side=side, ask=ask, pre=max(pre) if pre else np.nan, opn=max(opn) if opn else np.nan))
X = pd.DataFrame(rows).merge(P, on=["coin", "t0"])
X["sgn"] = np.where(X.side == "Up", 1, -1); X["with_h"] = np.where(X.H60 * X.sgn > 0, "with H", "against H")
X["gap_pre"] = X.ask - X.pre; X["gap_open"] = X.ask - X.opn
X["hsize"] = pd.cut(X.H60.abs(), [-1, 3, 8, 1e9], labels=["|H|<3", "3-8", ">=8"]); X["late"] = np.where(X.late_share >= 0.5, "late>=0.5", "late<0.5")
X["vol"] = pd.qcut(X.rv60, 3, labels=["low vol", "mid vol", "high vol"])
ag = lambda g: g.agg(n=("gap_pre", "count"), pre_mean=("gap_pre", "mean"), pre_median=("gap_pre", "median"), open_mean=("gap_open", "mean")).round(4)  # noqa: E731
print("side-windows", len(X), "with a pre print", int(X.pre.notna().sum()), "with an open print", int(X.opn.notna().sum()))
print("ALL:", ag(X.assign(k="all").groupby("k")).to_dict("index"))
for k in ("with_h", "hsize", "late", "vol"): print(ag(X.groupby(k, observed=True)).to_string(), "\n")
print(ag(X.groupby(["with_h", "late"], observed=True)).to_string(), "\n")
# the windows the S1-base walk-forward would have traded: real ask vs fitted decision-time price
S = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p", "H60"]); f = json.load(open(f"{D}/pricefit_s1base_realprice_newrule_dec_pre30_v1.json"))
S = S.merge(B, on=["coin", "t0"]); s = np.where(S.p >= .5, 1, -1); ps = np.maximum(S.p, 1 - S.p); tab, _ = price_of(S.H60.values * s)
S["fitp"] = f["a"] + f["b"] * tab + f["c"] * (ps - .5); S["ask"] = np.where(s > 0, S.ask_up, S.ask_dn).astype(float)
for mg in (0.0, 0.03, 0.05):
    t = S[(ps >= S.fitp + fee(S.fitp) + mg) & S.ask.notna()]
    print(f"S1-base trades at margin {mg}: n {len(t)}, fitted {t.fitp.mean():.4f}, real t0-5 ask {t.ask.mean():.4f}, ask - fitted {np.mean(t.ask - t.fitp):+.4f}")
X.to_parquet(f"{D}/price_proxy_check_v1.parquet")
