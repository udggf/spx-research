"""PREREG_2026-12-07_crypto-newrule-model-dev_v1.md: monthly walk-forward on DEVELOPMENT data only (1 Jan 2025 - 6 Dec 2026), train2 ~/mm/crypto1s.
  python crypto_newrule_wf_v1.py v1      -> wf_v1_preds.parquet + printed table for each margin, beside "H60 >= 3 alone"
Train on every development month before m, predict m; first predicted month Apr 2025. 2024 is never read here."""
import json, os, sys
import numpy as np
import pandas as pd
import xgboost as xgb

D = os.path.expanduser("~/mm/crypto1s")
BASE = ["H30", "H60", "H90", "late_share", "last5", "range60", "r1m", "r3m", "r5m", "r15m", "r60m", "r240m", "rsi14", "rv60", "vratio",
        "taker5", "taker15", "x_H60", "x_r5m", "hour", "wday", "is_eth"]
PARAMS = dict(objective="binary:logistic", eta=0.05, max_depth=4, min_child_weight=500, subsample=0.7, colsample_bytree=0.7, nthread=8, seed=0,
              eval_metric="logloss")
VARIANTS = {"v1": dict(feats=BASE, rounds=300),
            "v3": dict(feats=BASE, rounds=300, pre="panel_2023_train_v1.parquet"),  # Amendment 2
            "v2": dict(feats=BASE + ["H300", "H900", "rv1s60", "pos15"], rounds=600, params=dict(eta=0.03, max_depth=6, min_child_weight=200))}
MARGINS = (0, 0.01, 0.02, 0.03, 0.05)
fee = lambda p: 0.07 * p * (1 - p)  # noqa: E731


def price_of(align):
    T = json.load(open(f"{D}/price_table_newrule_v1.json")); e = np.array(T["edges"])
    b = np.clip(np.searchsorted(e, align, side="right") - 1, 0, len(T["labels"]) - 1)
    pr = np.array([T["table"][l]["price"] if T["table"][l]["n"] >= 15 else np.nan for l in T["labels"]])
    return pr[b], np.array(T["labels"])[b]


def book(df, side, take):
    """side +1 Up / -1 Down; take = bool mask. Returns per-trade frame."""
    price, lab = price_of(df.H60.values * side)
    t = df.assign(side=side, price=price, bin=lab)[take & np.isfinite(price)].copy()
    t["win"] = ((t.up == 1) == (t.side > 0)).astype(int); t["ret"] = t.win / (t.price + fee(t.price)) - 1
    return t


def summ(t, days):
    if not len(t): return dict(n=0)
    r = t.ret.values; sd = r.std(ddof=1) if len(r) > 1 else np.nan
    half = t.t0 < 1767225600  # 2025 / 2026
    return dict(n=len(t), per_day=round(len(t) / days, 2), win=round(t.win.mean(), 4), mean=round(r.mean(), 4), t=round(r.mean() / sd * np.sqrt(len(r)), 2),
                BTC=round(t.ret[t.coin == "BTC"].mean(), 4), ETH=round(t.ret[t.coin == "ETH"].mean(), 4),
                y2025=round(t.ret[half].mean(), 4), y2026=round(t.ret[~half].mean(), 4),
                months_pos=f"{int((t.groupby('month').ret.mean() > 0).sum())}/{t.month.nunique()}")


def main():
    v = sys.argv[1]; V = VARIANTS[v]
    P = pd.read_parquet(f"{D}/panel_dev_v1.parquet")
    assert P.t0.min() >= 1735689600, "2024 must never be in development"
    months = sorted(P.month.unique()); out = []
    PRE = pd.read_parquet(f"{D}/{V['pre']}") if "pre" in V else P.iloc[:0]
    assert PRE.empty or PRE.t0.max() < 1704067200, "training-only history must end before 2024"
    for m in months[3:]:
        tr, te = pd.concat([PRE, P[P.month < m]]), P[P.month == m]
        bst = xgb.train({**PARAMS, **V.get("params", {})},xgb.DMatrix(tr[V["feats"]], label=tr.up), V["rounds"])
        out.append(te.assign(p=bst.predict(xgb.DMatrix(te[V["feats"]]))))
        print(m, len(tr), len(te), flush=True)
    W = pd.concat(out, ignore_index=True); W.to_parquet(f"{D}/wf_{v}_preds.parquet")
    days = W.t0.nunique() / 96
    ll = -np.mean(W.up * np.log(W.p) + (1 - W.up) * np.log(1 - W.p))
    print(f"\n{v}: predicted windows {len(W)} ({days:.0f} days), logloss {ll:.4f} (coin flip 0.6931), AUC-ish: Up rate when p>0.5 {W.up[W.p > .5].mean():.4f}, p<0.5 {W.up[W.p < .5].mean():.4f}")
    side = np.where(W.p >= 0.5, 1, -1); ps = np.maximum(W.p, 1 - W.p).values
    price, _ = price_of(W.H60.values * side)
    res = {"H60>=3 alone": summ(book(W, np.where(W.H60 >= 0, 1, -1), (W.H60.abs() >= 3).values), days)}
    for mg in MARGINS:
        res[f"model margin {mg}"] = summ(book(W, side, ps >= price + fee(price) + mg), days)
    res["model agrees & H60>=3 (any margin)"] = summ(book(W, np.where(W.H60 >= 0, 1, -1), ((W.H60.abs() >= 3) & ((W.p - .5) * W.H60 > 0)).values), days)
    for k, r in res.items(): print(k, r)
    for mg in (0.03, 0.05):  # where the trades sit in the price table (H60 alignment of the side bought)
        t = book(W, side, ps >= price + fee(price) + mg)
        print(f"margin {mg} by price bin:\n" + t.groupby("bin").agg(n=("ret", "size"), win=("win", "mean"), price=("price", "first"), mean=("ret", "mean")).round(4).to_string())
    # where the model's edge sits: win rate by model confidence
    W["conf"] = pd.cut(ps, [0.5, 0.52, 0.54, 0.56, 0.58, 0.6, 0.65, 1]); W["won"] = ((W.up == 1) == (side > 0)).astype(int)
    print(W.groupby("conf", observed=True).agg(n=("won", "size"), win=("won", "mean")).round(4).to_string())
    json.dump(res, open(f"{D}/wf_{v}_result.json", "w"), indent=1)


if __name__ == "__main__":
    main()
