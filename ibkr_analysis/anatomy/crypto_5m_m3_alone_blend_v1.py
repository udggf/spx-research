"""PREREG_2026-12-09_crypto-5m-why-it-failed-and-m3-inputs_v1.md, Part 2b: M3-5m on its own and BLEND-5m (v2 + M3-5m in log-odds), against frozen
v2-5m on Mar - Oct 2026; shown at the real asks. Reuses Part 2's window cache and builders. train2 ~/mm/crypto1s."""
import os
import sys
import numpy as np

sys.argv = ["x"]
src = open(os.path.expanduser("~/mm/crypto1s/crypto_5m_m3inputs_v1.py")).read()
head, tail = src.split("v2 = xgb.XGBClassifier(); v2.load_model")
exec(head)   # noqa: S102  builders, ALL, Fi, Ch, F3, M3F, kw, mirror_all
v2 = xgb.XGBClassifier(); v2.load_model("m5h_model_5m_v2.json")
Fm = pd.concat([Fi, mirror_all(Fi)], ignore_index=True)
m3 = xgb.XGBClassifier(**kw).fit(Fm[M3F], Fm.y5); m3.save_model(f"{HOME}/m5_m3alone_v1.json")
lo = lambda p: np.log(np.clip(p, 1e-6, 1 - 1e-6) / (1 - np.clip(p, 1e-6, 1 - 1e-6)))   # noqa: E731


def probs(D):
    a = v2.predict_proba(D[FEATS])[:, 1]; b = m3.predict_proba(D[M3F])[:, 1]
    return {"v2-5m": a, "M3-5m": b, "BLEND-5m": 1 / (1 + np.exp(-(lo(a) + lo(b)) / 2))}


yb = Ch.y5.mean(); res = {}; P = probs(Ch)
print(f"== check Mar - Oct 2026, {len(Ch)} windows (Up settled {yb:.1%}; base log loss {log_loss(Ch.y5, np.full(len(Ch), yb)):.5f})")
for nm, p in P.items():
    ps = np.maximum(p, 1 - p); right = (p >= .5) == (Ch.y5.values == 1)
    res[nm] = dict(ll=log_loss(Ch.y5, p), auc=roc_auc_score(Ch.y5, p), up=float(np.mean(p >= .5)))
    print(f"   {nm}: log loss {res[nm]['ll']:.5f}, AUC {res[nm]['auc']:.4f}, >= 0.55 on {(ps >= .55).mean():.1%} right {right[ps >= .55].mean():.1%}, "
          f">= 0.58 on {(ps >= .58).mean():.1%} right {right[ps >= .58].mean():.1%}, says Up {res[nm]['up']:.1%}")
a = res["v2-5m"]
for nm in ("M3-5m", "BLEND-5m"):
    b = res[nm]; ok = b["ll"] < a["ll"] and b["auc"] >= a["auc"] + 0.003 and abs(b["up"] - yb) <= 0.02
    print(f"   {nm} HELPS: {'YES' if ok else 'no'}")


def show(D, nm):
    for mn, p in probs(D).items():
        upm = p >= 0.5; ps = np.where(upm, p, 1 - p); ask = np.where(upm, D.ask_up, D.ask_dn)
        fee = np.where(D.coin == "BTC", 0.05, 0.01) * ask * (1 - ask); won = np.where(upm, D.up == 1, D.up == 0)
        take = (ps >= ask + fee + 0.03) & (ask <= 0.60) & (ask > 0); r = won / (ask + fee) - 1; ret = r[take]
        t = ret.mean() / ret.std() * np.sqrt(len(ret)) if len(ret) > 1 else np.nan
        by = "; ".join(f"{c} {int((take & (D.coin == c)).sum())} {np.mean(r[take & (D.coin == c)]):+.1%}" for c in D.coin.unique() if (take & (D.coin == c)).sum())
        print(f"   {nm}, {mn}: {take.sum()} trades, won {won[take].mean():.1%}, {ret.mean():+.1%} a trade, t {t:.2f} | {by}")


print("== shown at the real asks (not a pass or fail)")
K = pd.DataFrame(json.load(open("hs5m_books_outcomes_v1.json"))).assign(coin="BTC")
Wb = windows(["BTC", "ETH"], dt.date(2026, 11, 19), dt.date(2026, 12, 6))
show(K.merge(Wb[Wb.coin == "BTC"].drop(columns=["coin"]), on="t0").dropna(subset=["r240", "rv60", "up"]), "BTC hs5m books 20 Nov - 6 Dec")
books, seen = [], set()
for line in open(f"{E}/books_20261208.jsonl"):
    o = json.loads(line)
    if o["horizon"] != "5m" or (o["t0"], o["coin"]) in seen: continue
    seen.add((o["t0"], o["coin"])); a_up, a_dn = o["books"]["up"]["asks"], o["books"]["dn"]["asks"]
    books.append({"t0": o["t0"], "coin": o["coin"], "ask_up": a_up[0][0] if a_up else np.nan, "ask_dn": a_dn[0][0] if a_dn else np.nan})
K = pd.DataFrame(books)
off = {(x["t0"], x["coin"]): x["up"] for x in map(json.loads, open(f"{E}/outcomes.jsonl")) if x.get("horizon") == "5m"}
K["up"] = [off.get((t, c), np.nan) for t, c in zip(K.t0, K.coin)]
Wn = windows(["BTC", "ETH", "SOL", "XRP"], dt.date(2026, 12, 8), dt.date(2026, 12, 8), root=E)
show(K.merge(Wn, on=["coin", "t0"]).dropna(subset=["r240", "rv60", "up"]), "last night 8 Dec, four coins")
