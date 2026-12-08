"""PREREG_2026-12-08_crypto-new-coins-doge-bnb-hype_v1.md: the frozen S1-base and M2 on DOGE, BNB, HYPE (and SOL, XRP as reference), new-rule proxy label,
windows 1 Nov - 5 Dec 2026. train2 ~/mm/crypto1s; live input code and models from vps_models/."""
import os, sys
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score
sys.path.insert(0, "vps_models/pkg_nr1")
from newrule_feats import features, FEATS   # noqa: E402
from newrule_m2 import M2   # noqa: E402

MD = __import__("pathlib").Path("vps_models/model_newrule")
b2 = xgb.Booster(); b2.load_model(str(MD / "frozen_newrule_s1base_fwd_v1.xgb")); m2 = M2(MD, FEATS)
COINS = ("DOGE", "BNB", "HYPE", "SOL", "XRP")
M1 = {}
for c in COINS + ("BTC",):
    m = pd.read_parquet(f"m1/klines_{c}USDT_1m_to20261206.parquet"); M1[c] = m.reset_index() if "ts" not in m.columns else m
day_cache = {}


def day(coin, d):
    k = (coin, d)
    if k not in day_cache:
        f = f"{coin}/{d}.parquet"; x = pd.read_parquet(f) if os.path.exists(f) else None
        day_cache[k] = None if x is None else x.set_index("ts")
        if len(day_cache) > 40: day_cache.pop(next(iter(day_cache)))
    return day_cache[k]


def secs(coin, t0):
    d = day(coin, pd.to_datetime(t0 - 90, unit="s").strftime("%Y-%m-%d")); d2 = day(coin, pd.to_datetime(t0 - 6, unit="s").strftime("%Y-%m-%d"))
    out = {}
    for dd in {id(d): d, id(d2): d2}.values():
        if dd is None: continue
        s = dd.loc[(dd.index >= t0 - 90) & (dd.index < t0 - 5)]
        for t, h, l in zip(s.index, s.high, s.low): out[int(t)] = (np.log((h + l) / 2), np.log(h), np.log(l))
    return out


def label(coin, t0):
    d = day(coin, pd.to_datetime(t0, unit="s").strftime("%Y-%m-%d"))
    if d is None: return np.nan
    a = d.loc[(d.index >= t0 - 60) & (d.index < t0)]; b = d.loc[(d.index >= t0 + 840) & (d.index < t0 + 900)]   # start = the 60 s BEFORE the open (Chainlink twap60 at t0); fixed 8 Dec
    if len(a) < 50 or len(b) < 50: return np.nan
    return float(((b.high + b.low) / 2).mean() >= ((a.high + a.low) / 2).mean())


rows = []
for t0 in range(1793491200, 1796515200, 900):     # 1 Nov - 5 Dec 2026
    sec = {"BTC": secs("BTC", t0)}; m1 = {"BTC": M1["BTC"][(M1["BTC"].ts >= t0 - 120 - 420 * 60) & (M1["BTC"].ts <= t0 - 120)]}
    for c in COINS:
        sec[c] = secs(c, t0); m1[c] = M1[c][(M1[c].ts >= t0 - 120 - 420 * 60) & (M1[c].ts <= t0 - 120)]
    try: F = features(sec, m1, t0)
    except Exception: continue  # noqa: BLE001
    for c in COINS:
        f = F[c]
        if not (np.isfinite(f.get("H60", np.nan)) and np.isfinite(f.get("rv60", np.nan))): continue
        y = label(c, t0)
        if not np.isfinite(y): continue
        df = pd.DataFrame([{k: f[k] for k in FEATS}])
        rows.append(dict(coin=c, t0=t0, y=y, p2=float(b2.predict(xgb.DMatrix(df))[0]), p3=float(m2.p(df)[0])))
R = pd.DataFrame(rows); R.to_parquet("new_coins_preds_v1.parquet")
print(f"scored coin-windows: {R.coin.value_counts().to_dict()}")
for c in COINS:
    X = R[R.coin == c]; base = np.full(len(X), X.y.mean())
    for m, nm in (("p2", "S1-base"), ("p3", "M2")):
        p = np.clip(X[m].values, 1e-4, 1 - 1e-4); ps = np.maximum(p, 1 - p); right = (p >= .5) == (X.y.values == 1); k = ps >= 0.55
        auc = roc_auc_score(X.y, p); ok = auc >= 0.53 and k.sum() >= 300 and right[k].mean() >= 0.54
        print(f"{c} {nm}: log loss {log_loss(X.y, p):.5f} (base {log_loss(X.y, base):.5f}), AUC {auc:.4f}, side chance >= 0.55: {k.sum()} windows, right "
              f"{right[k].mean():.1%} | {'WORTH THE RECORDED-ASK TEST' if ok else 'no'}")
