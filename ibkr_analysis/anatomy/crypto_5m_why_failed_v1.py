"""PREREG_2026-12-09_crypto-5m-why-it-failed-and-m3-inputs_v1.md, Part 1: why the frozen 5-minute model v2 lost on 8 Dec; is XRP a lasting weak spot.
train2 ~/mm/crypto1s (needs early5m/ from crypto_5m_early_look_v1.py)."""
import datetime as dt
import json
import os
import numpy as np
import pandas as pd
from sklearn.metrics import log_loss, roc_auc_score

HOME = os.path.expanduser("~/mm/crypto1s"); E = f"{HOME}/early5m"; os.chdir(HOME)
exec(open("crypto_5m_1h_models_v2.py").read().split("cache = ")[0])   # noqa: S102  build, span, FEATS, B
import xgboost as xgb
m = xgb.XGBClassifier(); m.load_model("m5h_model_5m_v2.json")
COINS = ["BTC", "ETH", "SOL", "XRP"]

# ---- last night: books, official results, model, stand-in result
books, seen = [], set()
for line in open(f"{E}/books_20261208.jsonl"):
    o = json.loads(line)
    if o["horizon"] != "5m" or (o["t0"], o["coin"]) in seen: continue
    seen.add((o["t0"], o["coin"])); a_up, a_dn = o["books"]["up"]["asks"], o["books"]["dn"]["asks"]
    books.append({"t0": o["t0"], "coin": o["coin"], "ask_up": a_up[0][0] if a_up else np.nan, "ask_dn": a_dn[0][0] if a_dn else np.nan})
K = pd.DataFrame(books)
off = {(x["t0"], x["coin"]): x["up"] for x in map(json.loads, open(f"{E}/outcomes.jsonl")) if x.get("horizon") == "5m"}
K["up"] = [off.get((t, c), np.nan) for t, c in zip(K.t0, K.coin)]
B = E   # noqa: F811
D = pd.concat([K[K.coin == c].merge(build(c, dt.date(2026, 12, 7), dt.date(2026, 12, 8))[["t0", "y5"] + FEATS], on="t0") for c in COINS], ignore_index=True)
B = HOME   # noqa: F811
D = D.dropna(subset=["r240", "rv60", "up"]).reset_index(drop=True)
p = m.predict_proba(D[FEATS])[:, 1]; upm = p >= 0.5; ps = np.where(upm, p, 1 - p); ask = np.where(upm, D.ask_up, D.ask_dn)
fee = np.where(D.coin == "BTC", 0.05, 0.01) * ask * (1 - ask)
D = D.assign(p=p, ps=ps, ask=ask, side=np.where(upm, "Up", "Down"), won=np.where(upm, D.up == 1, D.up == 0), marg=ps - ask - fee)
D["take"] = (D.ps >= D.ask + fee + 0.03) & (D.ask <= 0.60) & (D.ask > 0); D["ret"] = D.won / (D.ask + fee) - 1

print("== 1a. last night: Binance stand-in result vs official result")
for c in COINS:
    x = D[(D.coin == c) & D.y5.notna()]; print(f"   {c}: {len(x)} windows, agree {(x.y5 == x.up).mean():.1%}; official Up {x.up.mean():.1%}")

print("== 1b. last night, each coin")
for c in COINS:
    x = D[D.coin == c]
    cal = x.groupby(pd.cut(x.ps, [0.5, 0.55, 0.6, 1.0], include_lowest=True), observed=False).agg(n=("won", "size"), said=("ps", "mean"), got=("won", "mean"))
    print(f"   {c} said vs got: " + "; ".join(f"{i}: n {int(r.n)} said {r.said:.3f} got {r.got:.3f}" for i, r in cal.iterrows() if r.n))
    t = x[x["take"]]
    for nm, cut in (("margin", [0.03, 0.06, 0.10, 1.0]), ("ask", [0, 0.45, 0.52, 0.60])):
        g = t.groupby(pd.cut(t.marg if nm == "margin" else t.ask, cut, include_lowest=True), observed=False).agg(n=("ret", "size"), won=("won", "mean"), r=("ret", "mean"))
        print(f"      trades by {nm}: " + "; ".join(f"{i}: {int(r.n)} won {r.won:.0%} {r.r:+.1%}" for i, r in g.iterrows() if r.n))
    s = t.groupby("side").agg(n=("ret", "size"), won=("won", "mean"), r=("ret", "mean"))
    print("      trades by side: " + "; ".join(f"{i}: {int(r.n)} won {r.won:.0%} {r.r:+.1%}" for i, r in s.iterrows()))
t = D[D["take"]]
print(f"   all coins, trades by side: " + "; ".join(f"{i}: {int(r.n)} won {r.won:.0%} {r.r:+.1%}" for i, r in t.groupby('side').agg(n=('ret', 'size'), won=('won', 'mean'), r=('ret', 'mean')).iterrows()))


def judge(W, nm):
    W = W.dropna(subset=["y5", "r240", "rv60"])
    q = m.predict_proba(W[FEATS])[:, 1]; qs = np.maximum(q, 1 - q); right = (q >= 0.5) == (W.y5.values == 1); yb = W.y5.mean()
    k = qs >= 0.55
    r = dict(n=len(W), ll=log_loss(W.y5, q), base=log_loss(W.y5, np.full(len(W), yb)), auc=roc_auc_score(W.y5, q), hit=right[k].mean(), nk=int(k.sum()))
    print(f"   {nm}: {r['n']} windows, log loss {r['ll']:.5f} vs base {r['base']:.5f}, AUC {r['auc']:.4f}, side chance >= 0.55 on {r['nk']} right {r['hit']:.1%}")
    return r


print("== 1c. history, Binance stand-in results")
H = {c: build(c, dt.date(2026, 11, 14), dt.date(2026, 12, 7)) for c in COINS}
R = {c: judge(H[c], f"{c} 14 Nov - 7 Dec") for c in COINS}
be = judge(pd.concat([H["BTC"], H["ETH"]]), "BTC + ETH 14 Nov - 7 Dec")
judge(span(["BTC", "ETH"], dt.date(2026, 3, 1), dt.date(2026, 10, 31)), "BTC + ETH Mar - Oct 2026")
weak = (R["XRP"]["hit"] <= be["hit"] - 0.03) and not (R["XRP"]["ll"] < R["XRP"]["base"])
print(f"   XRP LASTING WEAK SPOT: {'YES' if weak else 'no'} (XRP {R['XRP']['hit']:.1%} vs BTC + ETH {be['hit']:.1%}; XRP log loss below base: {R['XRP']['ll'] < R['XRP']['base']})")
