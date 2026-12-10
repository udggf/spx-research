"""PREREG_2026-12-07_crypto-newrule-model-dev_v1.md, Amendment 3: freeze the one candidate, then read 2024 once (train2 ~/mm/crypto1s).
  python crypto_newrule_read2024_v1.py freeze  -> frozen_newrule_v1.json + frozen_newrule_v1.xgb (commit both, then:)
  python crypto_newrule_panel_v1.py sealed     -> panel_2024_SEALED_v1.parquet
  python crypto_newrule_read2024_v1.py read    -> read2024_v1.json (refuses to run twice)"""
import hashlib, json, os, sys
import numpy as np
import pandas as pd
import xgboost as xgb
from crypto_newrule_wf_v1 import D, BASE, PARAMS, price_of, fee

FZ, MF, OUT = f"{D}/frozen_newrule_v1.json", f"{D}/frozen_newrule_v1.xgb", f"{D}/read2024_v1.json"
MARGIN = 0.05


def freeze():
    P = pd.read_parquet(f"{D}/panel_dev_v1.parquet"); assert P.t0.min() >= 1735689600
    bst = xgb.train(PARAMS, xgb.DMatrix(P[BASE], label=P.up), 300); bst.save_model(MF)
    fit = json.load(open(f"{D}/pricefit_v1_realprice_newrule_dec_pre30_v1.json"))
    # "H60 >= 3 alone" comparison price: mean decision-time print by H60 alignment bin (4 - 6 Dec)
    R = pd.DataFrame(json.load(open(f"{D}/realprice_newrule_dec_pre30_v1.json"))).merge(P[["coin", "t0", "H60"]], on=["coin", "t0"])
    rows = [pd.DataFrame(dict(lab=price_of(R.H60.values * s)[1], real=R[c].astype(float))) for s, c in ((1, "real_up"), (-1, "real_dn"))]
    htab = pd.concat(rows).dropna().groupby("lab").real.agg(["mean", "size"]).round(4)
    json.dump(dict(prereg="PREREG_2026-12-07_crypto-newrule-model-dev_v1.md Amendment 3", feats=BASE, params=PARAMS, rounds=300, margin=MARGIN,
                   train="panel_dev_v1.parquet, 1 Jan 2025 - 6 Dec 2026", train_rows=len(P),
                   price_fit_decision_time=fit, price_fit_amendment1=json.load(open(f"{D}/pricefit_v1.json")),
                   h_alone_price_by_bin=htab.to_dict("index"), model_sha256=hashlib.sha256(open(MF, "rb").read()).hexdigest()),
              open(FZ, "w"), indent=1)
    print(open(FZ).read())


def read():
    assert not os.path.exists(OUT), "2024 has already been read once"
    F = json.load(open(FZ)); assert hashlib.sha256(open(MF, "rb").read()).hexdigest() == F["model_sha256"]
    S = pd.read_parquet(f"{D}/panel_2024_SEALED_v1.parquet"); assert S.t0.min() >= 1704067200 and S.t0.max() < 1735689600
    bst = xgb.Booster(); bst.load_model(MF); p = bst.predict(xgb.DMatrix(S[F["feats"]]))
    side = np.where(p >= 0.5, 1, -1); ps = np.maximum(p, 1 - p); tab, lab = price_of(S.H60.values * side); days = S.t0.nunique() / 96
    a, b, c = (F["price_fit_decision_time"][k] for k in "abc"); price = a + b * tab + c * (ps - 0.5)
    take = ps >= price + fee(price) + F["margin"]
    win = ((S.up.values == 1) == (side > 0)).astype(int)
    def line(k, pr):
        r = win[k] / (pr[k] + fee(pr[k])) - 1; h1 = (S.t0.values < 1719792000)[k]; co = S.coin.values[k]; mo = S.month.values[k]
        mp = pd.Series(r).groupby(mo).mean()
        return dict(n=int(k.sum()), per_day=round(k.sum() / days, 2), win=round(win[k].mean(), 4), price=round(pr[k].mean(), 4), mean=round(r.mean(), 4),
                    t=round(r.mean() / r.std(ddof=1) * np.sqrt(len(r)), 2), BTC=round(r[co == "BTC"].mean(), 4), ETH=round(r[co == "ETH"].mean(), 4),
                    H1=round(r[h1].mean(), 4), H2=round(r[~h1].mean(), 4), months_pos=f"{int((mp > 0).sum())}/{len(mp)}")
    res = dict(windows=len(S), days=round(days, 1), logloss=round(float(-np.mean(S.up * np.log(p) + (1 - S.up) * np.log(1 - p))), 4))
    res["CANDIDATE v1 margin 0.05, decision-time price"] = C = line(take, price)
    a1 = F["price_fit_amendment1"]; res["same trades at the Amendment-1 price (shown, not deciding)"] = line(take, a1["a"] + a1["b"] * tab + a1["c"] * (ps - 0.5))
    hs = np.where(S.H60.values >= 0, 1, -1); hk = np.abs(S.H60.values) >= 3; hl = price_of(S.H60.values * hs)[1]
    hp = np.array([F["h_alone_price_by_bin"].get(l, {}).get("mean", np.nan) for l in hl]); hw = ((S.up.values == 1) == (hs > 0)).astype(int)
    hr = hw[hk] / (hp[hk] + fee(hp[hk])) - 1
    res["H60>=3 alone, decision-time bin price"] = H = dict(n=int(hk.sum()), win=round(hw[hk].mean(), 4), mean=round(float(np.nanmean(hr)), 4))
    ok = dict(mean_ge_8pct=C["mean"] >= 0.08, per_day_ge_3=C["per_day"] >= 3, t_ge_2=C["t"] >= 2, BTC_pos=C["BTC"] > 0, ETH_pos=C["ETH"] > 0,
              H1_pos=C["H1"] > 0, H2_pos=C["H2"] > 0, beats_H_alone=C["mean"] > H["mean"])
    ok = {k: bool(v) for k, v in ok.items()}; res["checks"] = ok; res["READING"] = "REACHES THE BAR" if all(ok.values()) else "BELOW THE BAR"
    json.dump(res, open(OUT, "w"), indent=1); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"freeze": freeze, "read": read}[sys.argv[1]]()
