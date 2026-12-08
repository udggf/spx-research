"""PREREG_2026-12-08_crypto-m3-newrule-dec4-6_v1.md: A / B / C on the new-rule BTC / ETH windows 4 - 6 Dec at the last pre-open BUY print."""
import json, os, sys
import numpy as np
import pandas as pd
import xgboost as xgb
sys.path.insert(0, "vps_models/pkg_nr1")
from newrule_feats import features, FEATS   # noqa: E402
from newrule_m2 import M2   # noqa: E402
import datetime as dt   # noqa: E402

MD = __import__("pathlib").Path("vps_models/model_newrule")
b2 = xgb.Booster(); b2.load_model(str(MD / "frozen_newrule_s1base_fwd_v1.xgb")); m2 = M2(MD, FEATS)
ns = {}; exec(open("crypto_m3_structure_v1.py").read().split("cache = ")[0], ns)   # noqa: S102  M3 build()
m3 = xgb.XGBClassifier(); m3.load_model("m3_structure_v1.json")
P = json.load(open("prints_dev_dec4_6_v1.json"))
M1 = {c: (lambda m: m.reset_index() if "ts" not in m.columns else m)(pd.read_parquet(f"m1/klines_{c}USDT_1m_to20261206.parquet")) for c in ("BTC", "ETH")}
dc = {}


def secs(coin, t0):
    out = {}
    for t in range(t0 - 90, t0 - 5):
        day = pd.to_datetime(t, unit="s").strftime("%Y-%m-%d"); k = (coin, day)
        if k not in dc:
            f = f"{coin}/{day}.parquet"; d = pd.read_parquet(f) if os.path.exists(f) else None
            dc[k] = {} if d is None else {int(a): (np.log((h + l) / 2), np.log(h), np.log(l)) for a, h, l in zip(d.ts, d.high, d.low)}
        if t in dc[k]: out[t] = dc[k][t]
    return out


V = pd.concat([ns["span"]([c], dt.date(2026, 12, 4), dt.date(2026, 12, 6)) for c in ("BTC", "ETH")], ignore_index=True)
V["pm3"] = np.where(V[ns["FEATS"]].notna().all(axis=1), m3.predict_proba(V[ns["FEATS"]].fillna(0))[:, 1], np.nan)
pm3 = {(r.coin, r.t0): r.pm3 for r in V.itertuples()}
rows = []
for w in P:
    if w.get("up") is None: continue
    t0, coin = w["t0"], w["coin"]
    try:
        F = features({c: secs(c, t0) for c in ("BTC", "ETH")}, {c: M1[c][(M1[c].ts >= t0 - 120 - 420 * 60) & (M1[c].ts <= t0 - 120)] for c in ("BTC", "ETH")}, t0)
    except Exception:  # noqa: BLE001
        continue
    f = F[coin]
    if not (np.isfinite(f.get("H60", np.nan)) and np.isfinite(f.get("rv60", np.nan))): continue
    df = pd.DataFrame([{k: f[k] for k in FEATS}])
    pre = {tok: [p for p in w["prints"] if p[1] == tok and p[2] == "BUY" and t0 - 30 <= p[0] <= t0 - 1] for tok in (w["tok_up"], w["tok_dn"])}
    last = {s: (max(pre[tok], key=lambda p: p[0])[3] if pre[tok] else np.nan) for s, tok in (("up", w["tok_up"]), ("dn", w["tok_dn"]))}
    rows.append(dict(coin=coin, t0=t0, up=w["up"], p1=float(b2.predict(xgb.DMatrix(df))[0]), p2=float(m2.p(df)[0]), p3=pm3.get((coin, t0), np.nan),
                     px_up=last["up"], px_dn=last["dn"]))
R = pd.DataFrame(rows); print(f"windows scored {len(R)}; with a pre-open BUY print: Up side {R.px_up.notna().sum()}, Down side {R.px_dn.notna().sum()}; M3 present {R.p3.notna().sum()}")


def rule(models):
    cl, s, a = {}, {}, {}
    for k in models:
        p = R[k].values; s[k] = p >= .5; a[k] = np.where(s[k], R.px_up, R.px_dn).astype(float); q = np.maximum(p, 1 - p)
        cap = np.minimum(np.floor((q - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60); cl[k] = (np.nan_to_num(a[k], nan=9) <= cap + 1e-9) & np.isfinite(p)
    anyc = np.zeros(len(R), bool); side = np.zeros(len(R), bool); ask = np.full(len(R), np.nan); opp = np.zeros(len(R), bool)
    for k in models:
        new = cl[k] & ~anyc; side = np.where(new, s[k], side); ask = np.where(new, a[k], ask); opp |= cl[k] & anyc & (s[k] != side); anyc |= cl[k]
    ok = anyc & ~opp & (ask > 0)
    won = ((R.up.values == 1) == side).astype(float); rate = np.where(R.coin == "BTC", 0.05, 0.01)
    rp = won / (ask + rate * ask * (1 - ask)) - 1; r7 = won / (ask + 0.07 * ask * (1 - ask)) - 1
    return pd.DataFrame({"coin": R.coin, "t0": R.t0, "won": won, "ask": ask, "ret": rp, "r07": r7})[ok]


res = {}
for nm, use in (("A now", ["p1", "p2"]), ("B + M3", ["p1", "p2", "p3"]), ("C M3 alone", ["p3"])):
    x = rule(use); pw = x.groupby("t0").ret.sum()
    t = pw.mean() / pw.std() * np.sqrt(len(pw)) if len(pw) > 1 else np.nan
    d = x.groupby(x.t0 // 86400).ret.sum(); sh = d.mean() / d.std() * np.sqrt(365) if len(d) > 1 and d.std() > 0 else np.nan
    res[nm] = (len(x), x.ret.mean(), x.ret.sum())
    print(f"{nm}: trades {len(x)}, won {x.won.mean():.1%}, mean price {x.ask.mean():.3f}, {x.ret.mean():+.1%} a trade (fee 0.07: {x.r07.mean():+.1%}), total {x.ret.sum():+.2f}, "
          f"t by window {t:.2f}, Sharpe over the days {sh:.1f}; by coin " + "; ".join(f"{c} {len(g)} {g.ret.mean():+.1%}" for c, g in x.groupby("coin")))
a, b = res["A now"], res["B + M3"]
print("B HOLDS UP here" if b[1] >= a[1] - 0.05 and b[2] > a[2] else "B does not hold up here")
