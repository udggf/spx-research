"""v2 (8 Dec, label fix: start average = the 60 s BEFORE the open, as Chainlink twap60). PREREG_2026-12-08_crypto-5m-1h-models_v1.md: XGBoost direction models for the 5-minute and 1-hour markets (new-rule proxy label), fitted on BTC + ETH
2025, checked on Jan - Oct 2026; then (1-hour) the real-ask read on the hourly recorder's books. train2 ~/mm/crypto1s. Rules fixed before this ran."""
import datetime as dt
import json
import os
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score

B = os.path.expanduser("~/mm/crypto1s")
VOTES = ["rsi_turn", "boll_turn", "contraction_break", "solid_5m", "hour_turn", "heavy_vol", "run_1m"]
FEATS = ["r1", "r5", "r15", "r60", "r240", "rv60", "z1", "z5", "z15", "z60", "vratio", "rng_rv", "hour", "wday"] + VOTES


def day_parts(coin, day):
    f = f"{B}/{coin}/{day}.parquet"
    if not os.path.exists(f): return None
    d = pd.read_parquet(f); ts = d.ts.values; mid = ((d.high + d.low) / 2).values; vol = d.volume.values
    lab = {}
    for L in (300, 3600):
        g = ts // L; sec = ts % L
        lab[L] = pd.DataFrame({"first": pd.Series(mid[sec < 60]).groupby(g[sec < 60]).mean(),
                               "last": pd.Series(mid[sec >= L - 60]).groupby(g[sec >= L - 60]).mean()})
    one = pd.DataFrame({"id": (ts + 5) // 60, "ts": ts, "mid": mid, "vol": vol}).groupby("id").agg(
        t_first=("ts", "min"), o=("mid", "first"), c=("mid", "last"), h=("mid", "max"), l=("mid", "min"), v=("vol", "sum"))
    return lab, one


def build(coin, d0, d1):
    days = [d0 - dt.timedelta(days=1) + dt.timedelta(days=i) for i in range((d1 - d0).days + 2)]
    parts = [p for d in days if (p := day_parts(coin, d.isoformat())) is not None]
    if not parts: return None
    lab = {L: pd.concat([p[0][L] for p in parts]) for L in (300, 3600)}
    one = pd.concat([p[1] for p in parts]).sort_values("t_first")
    one = one.groupby(level=0).agg(o=("o", "first"), c=("c", "last"), h=("h", "max"), l=("l", "min"), v=("v", "sum"))
    one = one.reindex(np.arange(one.index.min(), one.index.max() + 1))
    five = one.groupby(one.index // 5).agg(o=("o", "first"), c=("c", "last"), h=("h", "max"), l=("l", "min"), v=("v", "sum"))
    five = five.reindex(np.arange(five.index.min(), five.index.max() + 1)); c5 = five.c
    dlt = c5.diff(); up_ = dlt.clip(lower=0).ewm(alpha=1 / 14, adjust=False).mean(); dn_ = (-dlt.clip(upper=0)).ewm(alpha=1 / 14, adjust=False).mean()
    rsi = 100 - 100 / (1 + up_ / dn_); m20 = c5.rolling(20).mean(); s20 = c5.rolling(20).std(); lo_b, hi_b = m20 - 2 * s20, m20 + 2 * s20
    body5 = five.c - five.o; rng5 = five.h - five.l; v12 = five.v.shift(1).rolling(12).mean(); body1 = one.c - one.o
    lc = np.log(one.c); r1m = lc.diff() * 1e4; rv = r1m.rolling(60).std()
    rng60 = (one.h.rolling(60).max() - one.l.rolling(60).min()); pre_h = one.h.shift(5).rolling(55).max(); pre_l = one.l.shift(5).rolling(55).min()
    v5 = one.v.rolling(5).sum(); v60 = one.v.rolling(60).sum() / 12
    t0s = np.arange(int(dt.datetime.combine(d0, dt.time(), dt.timezone.utc).timestamp()),
                    int(dt.datetime.combine(d1 + dt.timedelta(days=1), dt.time(), dt.timezone.utc).timestamp()), 300)
    i1 = t0s // 60 - 1; i5 = t0s // 300 - 1
    g = lambda s, i: s.reindex(i).values  # noqa: E731
    W = pd.DataFrame({"coin": coin, "t0": t0s})
    for k in (1, 5, 15, 60, 240): W[f"r{k}"] = (g(lc, i1) - g(lc, i1 - k)) * 1e4
    W["rv60"] = g(rv, i1)
    for k in (1, 5, 15, 60): W[f"z{k}"] = W[f"r{k}"] / (np.maximum(W.rv60, 0.5) * np.sqrt(k))
    W["vratio"] = g(v5, i1) / g(v60, i1); W["rng_rv"] = g(rng60, i1) / np.exp(g(lc, i1)) * 1e4 / np.maximum(W.rv60, 0.5)
    W["hour"] = (t0s % 86400) // 3600; W["wday"] = (t0s // 86400 + 4) % 7
    r_now, r_prev = g(rsi, i5), g(rsi, i5 - 1)
    W["rsi_turn"] = np.where((r_prev < 30) & (r_now > r_prev), 1, np.where((r_prev > 70) & (r_now < r_prev), -1, 0))
    cp, cn = g(c5, i5 - 1), g(c5, i5)
    W["boll_turn"] = np.where((cp < g(lo_b, i5 - 1)) & (cn >= g(lo_b, i5)), 1, np.where((cp > g(hi_b, i5 - 1)) & (cn <= g(hi_b, i5)), -1, 0))
    rg = pd.Series(g(rng60, i1)); pct = rg.rolling(289).apply(lambda x: (x[:-1] < x[-1]).mean() if np.isfinite(x).all() else np.nan, raw=True).values
    quiet = pct < 0.2
    W["contraction_break"] = np.where(quiet & (cn > g(pre_h, i1)), 1, np.where(quiet & (cn < g(pre_l, i1)), -1, 0))
    b5, r5 = g(body5, i5), g(rng5, i5)
    W["solid_5m"] = np.where((r5 > 0) & (np.abs(b5) >= 0.7 * r5), np.sign(b5), 0)
    c1 = one.c; last60 = g(c1, i1) - g(c1, i1 - 60); prev60 = g(c1, i1 - 60) - g(c1, i1 - 120)
    W["hour_turn"] = np.where(np.sign(last60) * np.sign(prev60) < 0, np.sign(last60), 0)
    W["heavy_vol"] = np.where(g(five.v, i5) >= 2 * g(v12, i5), np.sign(b5), 0)
    b1a, b1b, b1c = g(body1, i1), g(body1, i1 - 1), g(body1, i1 - 2)
    W["run_1m"] = np.where((b1a > 0) & (b1b > 0) & (b1c > 0), 1, np.where((b1a < 0) & (b1b < 0) & (b1c < 0), -1, 0))
    for L, nm in ((300, "y5"), (3600, "y1h")):
        k = t0s // L; fst, lst = lab[L]["last"].reindex(k - 1).values, lab[L]["last"].reindex(k).values   # v2: start = the 60 s BEFORE the open (= last 60 s of the window before)
        W[nm] = np.where(np.isfinite(fst) & np.isfinite(lst), (lst >= fst).astype(float), np.nan)
    W.loc[t0s % 3600 != 0, "y1h"] = np.nan
    return W


def months(a, b):
    out = []; d = a
    while d <= b:
        e = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1); out.append((d, min(e, b))); d = e + dt.timedelta(days=1)
    return out


def span(coins, a, b):
    return pd.concat([w for c in coins for x, y in months(a, b) if (w := build(c, x, y)) is not None], ignore_index=True)


cache = f"{B}/m5h_windows_v2.parquet"
if os.path.exists(cache): ALL = pd.read_parquet(cache)
else:
    ALL = pd.concat([span(["BTC", "ETH"], dt.date(2025, 1, 1), dt.date(2025, 12, 31)).assign(part="fit"),
                     span(["BTC", "ETH"], dt.date(2026, 1, 1), dt.date(2026, 10, 31)).assign(part="check")], ignore_index=True)
    ALL.to_parquet(cache)
models = {}
for y, nm, nmin in (("y5", "5-minute", 300), ("y1h", "1-hour", 100)):
    D = ALL.dropna(subset=[y] + ["r240", "rv60"]); F, C = D[D.part == "fit"], D[D.part == "check"]
    m = xgb.XGBClassifier(max_depth=3, n_estimators=300, learning_rate=0.05, subsample=0.8, eval_metric="logloss").fit(F[FEATS], F[y])
    p = m.predict_proba(C[FEATS])[:, 1]; base = np.full(len(C), F[y].mean())
    print(f"== {nm}: fit {len(F)}, check {len(C)}; check log loss {log_loss(C[y], p):.5f} vs base rate {log_loss(C[y], base):.5f}; AUC {roc_auc_score(C[y], p):.4f}")
    ps = np.maximum(p, 1 - p); right = (p >= 0.5) == (C[y].values == 1)
    for th in (0.55, 0.58):
        k = ps >= th; print(f"   side chance >= {th}: {k.sum()} windows ({k.mean():.1%}), right {right[k].mean():.1%}")
    cal = pd.DataFrame({"p": p, "y": C[y].values}).groupby(pd.cut(p, [0, .4, .45, .5, .55, .6, 1])).agg(n=("y", "size"), p=("p", "mean"), y=("y", "mean"))
    print("   calibration:", "; ".join(f"{i}: n {int(r.n)} said {r.p:.3f} got {r.y:.3f}" for i, r in cal.iterrows() if r.n))
    k = ps >= 0.55; worth = log_loss(C[y], p) < log_loss(C[y], base) and k.sum() >= nmin and right[k].mean() >= 0.55
    print(f"   WORTH THE REAL-ASK READ: {'YES' if worth else 'no'}"); models[nm] = (m, worth)
json.dump({k: bool(v[1]) for k, v in models.items()}, open(f"{B}/m5h_worth_v2.json", "w"))
models["1-hour"][0].save_model(f"{B}/m5h_model_1h_v2.json"); models["5-minute"][0].save_model(f"{B}/m5h_model_5m_v2.json")
