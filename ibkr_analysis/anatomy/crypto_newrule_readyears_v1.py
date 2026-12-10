"""PREREG_2026-12-07_crypto-newrule-model-older-years_v1.md: the frozen candidate (unchanged) on one older year.  train2 ~/mm/crypto1s:
  python crypto_newrule_readyears_v1.py 2021 panel_2021_v1.parquet   -> readyear_2021_v1.json   (same lines as crypto_newrule_read2024_v1.py)"""
import hashlib, json, sys
from datetime import datetime, timezone
import numpy as np
import pandas as pd
import xgboost as xgb
from crypto_newrule_wf_v1 import D, price_of, fee

yr, pf = int(sys.argv[1]), sys.argv[2]
F = json.load(open(f"{D}/frozen_newrule_v1.json")); MF = f"{D}/frozen_newrule_v1.xgb"
assert hashlib.sha256(open(MF, "rb").read()).hexdigest() == F["model_sha256"]
y0, y1, mid = (int(datetime(*a, tzinfo=timezone.utc).timestamp()) for a in ((yr, 1, 1), (yr + 1, 1, 1), (yr, 7, 1)))
S = pd.read_parquet(f"{D}/{pf}"); S = S[(S.t0 >= y0) & (S.t0 < y1)].reset_index(drop=True)
bst = xgb.Booster(); bst.load_model(MF); p = bst.predict(xgb.DMatrix(S[F["feats"]]))
side = np.where(p >= 0.5, 1, -1); ps = np.maximum(p, 1 - p); tab, _ = price_of(S.H60.values * side); days = S.t0.nunique() / 96
a, b, c = (F["price_fit_decision_time"][k] for k in "abc"); price = a + b * tab + c * (ps - 0.5)
take = ps >= price + fee(price) + F["margin"]; win = ((S.up.values == 1) == (side > 0)).astype(int)
def line(k, pr):
    r = win[k] / (pr[k] + fee(pr[k])) - 1; h1 = (S.t0.values < mid)[k]; co = S.coin.values[k]; mp = pd.Series(r).groupby(S.month.values[k]).mean()
    return dict(n=int(k.sum()), per_day=round(k.sum() / days, 2), win=round(win[k].mean(), 4), price=round(pr[k].mean(), 4), mean=round(r.mean(), 4),
                t=round(r.mean() / r.std(ddof=1) * np.sqrt(len(r)), 2), BTC=round(r[co == "BTC"].mean(), 4), ETH=round(r[co == "ETH"].mean(), 4),
                H1=round(r[h1].mean(), 4), H2=round(r[~h1].mean(), 4), months_pos=f"{int((mp > 0).sum())}/{len(mp)}")
res = dict(year=yr, windows=len(S), days=round(days, 1), logloss=round(float(-np.mean(S.up * np.log(p) + (1 - S.up) * np.log(1 - p))), 4))
res["PRIMARY candidate, decision-time price"] = C = line(take, price)
a1 = F["price_fit_amendment1"]; res["same trades, Amendment-1 price"] = line(take, a1["a"] + a1["b"] * tab + a1["c"] * (ps - 0.5))
hs = np.where(S.H60.values >= 0, 1, -1); hk = np.abs(S.H60.values) >= 3; hl = price_of(S.H60.values * hs)[1]
hp = np.array([F["h_alone_price_by_bin"].get(l, {}).get("mean", np.nan) for l in hl]); hw = ((S.up.values == 1) == (hs > 0)).astype(int)
res["H60>=3 alone"] = dict(n=int(hk.sum()), win=round(hw[hk].mean(), 4), mean=round(float(np.nanmean(hw[hk] / (hp[hk] + fee(hp[hk])) - 1)), 4))
res["made_money"] = bool(C["mean"] > 0 and C["t"] >= 2); res["reaches_bar"] = bool(C["mean"] >= 0.08 and C["per_day"] >= 3 and C["t"] >= 2)
json.dump(res, open(f"{D}/readyear_{yr}_v1.json", "w"), indent=1); print(json.dumps(res, indent=1))
