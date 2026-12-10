"""PREREG_2026-12-09_crypto-5m-why-it-failed-and-m3-inputs_v1.md, Part 2: v3-5m = 5-minute v2 inputs + M3 v2 inputs (at each 5-minute open), mirror
training, fit BTC + ETH 2025; judged against frozen v2-5m on Mar - Oct 2026; then shown at the real asks. train2 ~/mm/crypto1s."""
import datetime as dt
import json
import os
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score

HOME = os.path.expanduser("~/mm/crypto1s"); E = f"{HOME}/early5m"; os.chdir(HOME)
import crypto_m3_v2_v1 as M3   # noqa: E402  (its run code sits under __main__)
exec(open("crypto_5m_1h_models_v2.py").read().split("cache = ")[0])   # noqa: S102  build (v2 inputs, y5), FEATS, B
M3F = [f for f in M3.F2 if f != "rv60"]   # rv60 is the same in both input sets


def m3_build5(coin, d0, d1, root):
    """crypto_m3_v2_v1.build with 300-second windows (inputs unchanged; candles end 5 s before the open; 15m candle = the last complete one)."""
    M3.B1S = root
    src_day = M3.day_parts
    def day5(c, day):   # noqa: E306
        f = f"{root}/{c}/{day}.parquet"
        if not os.path.exists(f): return None
        d = pd.read_parquet(f); ts = d.ts.values; mid = ((d.high + d.low) / 2).values
        g = ts // 300; sec = ts % 300
        last = pd.Series(mid[sec >= 240]).groupby(g[sec >= 240]).mean()
        one = pd.DataFrame({"id": (ts + 5) // 60, "ts": ts, "mid": mid, "vol": d.volume.values}).groupby("id").agg(
            t_first=("ts", "min"), o=("mid", "first"), c=("mid", "last"), h=("mid", "max"), l=("mid", "min"), v=("vol", "sum"))
        return last, one
    M3.day_parts = day5
    code = open("crypto_m3_v2_v1.py").read().split("def build(coin, d0, d1):")[1].split("def months(")[0]
    code = "def build5(coin, d0, d1):" + code.replace(", 900)", ", 300)").replace("k = t0s // 900", "k = t0s // 300")
    ns = {"dt": dt, "np": np, "pd": pd, "day_parts": day5, "TFS": M3.TFS, "BASE": M3.BASE, "EXTRA": M3.EXTRA, "M60": M3.M60}
    exec(code, ns)   # noqa: S102
    M3.day_parts = src_day
    return ns["build5"](coin, d0, d1)


def months(a, b):
    out = []; d = a
    while d <= b:
        e = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1); out.append((d, min(e, b))); d = e + dt.timedelta(days=1)
    return out


def windows(coins, a, b, root=HOME):
    """v2 inputs + M3 inputs (with the other coin's structure) for every 5-minute window of coins, a..b."""
    global B
    B = root   # noqa: F811
    parts = {}
    for c in coins:
        got = []
        for x, y in months(a, b):
            v2w = build(c, x, y); m3w = m3_build5(c, x, y, root)
            assert v2w is not None and m3w is not None, f"{c} {x}: no 1-second files"
            got.append(v2w.merge(m3w.drop(columns=["coin", "rv60"]), on="t0"))
        parts[c] = pd.concat(got, ignore_index=True)
    B = HOME   # noqa: F811
    out = []
    for c in coins:
        o = parts["ETH" if c == "BTC" else "BTC"].set_index("t0"); d = parts[c].copy()
        for nm in M3.XB: d[nm] = o[nm[3:]].reindex(d.t0.values).values
        out.append(d)
    W = pd.concat(out, ignore_index=True)
    ok = W.y.notna() & W.y5.notna()
    assert (W.y[ok] == W.y5[ok]).mean() > 0.999, "the two label builders disagree"
    return W


NEG_V2 = [f for f in FEATS if f[0] in "rz" and f[1:].isdigit()] + VOTES


def mirror_all(df):
    m = M3.mirror(df.assign(y=df.y5), M3F)
    for f in NEG_V2: m[f] = -df[f].values
    m["y5"] = 1 - df.y5.values
    return m


F3 = FEATS + M3F
kw = dict(max_depth=3, n_estimators=300, learning_rate=0.05, subsample=0.8, eval_metric="logloss")
cache = f"{HOME}/m5_m3inputs_windows_v1.parquet"
if os.path.exists(cache): ALL = pd.read_parquet(cache)
else:
    ALL = pd.concat([windows(["BTC", "ETH"], dt.date(2025, 1, 1), dt.date(2025, 12, 31)).assign(part="fit"),
                     windows(["BTC", "ETH"], dt.date(2026, 3, 1), dt.date(2026, 10, 31)).assign(part="check")], ignore_index=True)
    ALL.to_parquet(cache)
Dd = ALL.dropna(subset=["y5", "r240", "rv60"] + M3F); Fi, Ch = Dd[Dd.part == "fit"], Dd[Dd.part == "check"]
print(f"fit {len(Fi)} windows; check Mar - Oct 2026 {len(Ch)} windows on {Ch.t0.floordiv(86400).nunique()} days")
v2 = xgb.XGBClassifier(); v2.load_model("m5h_model_5m_v2.json")
Fm = pd.concat([Fi, mirror_all(Fi)], ignore_index=True)
v3 = xgb.XGBClassifier(**kw).fit(Fm[F3], Fm.y5); v3.save_model(f"{HOME}/m5_m3inputs_v3_v1.json")
yb = Ch.y5.mean(); res = {}
print(f"== check (Up settled {yb:.1%}; base log loss {log_loss(Ch.y5, np.full(len(Ch), yb)):.5f})")
for nm, mod, F in (("v2-5m (frozen)", v2, FEATS), ("v3-5m (v2 + M3 inputs, mirror)", v3, F3)):
    p = mod.predict_proba(Ch[F])[:, 1]; ps = np.maximum(p, 1 - p); right = (p >= .5) == (Ch.y5.values == 1)
    res[nm] = dict(ll=log_loss(Ch.y5, p), auc=roc_auc_score(Ch.y5, p), up=float(np.mean(p >= .5)))
    print(f"   {nm}: log loss {res[nm]['ll']:.5f}, AUC {res[nm]['auc']:.4f}, >= 0.55 on {(ps >= .55).mean():.1%} right {right[ps >= .55].mean():.1%}, "
          f">= 0.58 on {(ps >= .58).mean():.1%} right {right[ps >= .58].mean():.1%}, says Up {res[nm]['up']:.1%}")
a, b = res["v2-5m (frozen)"], res["v3-5m (v2 + M3 inputs, mirror)"]
helps = b["ll"] < a["ll"] and b["auc"] >= a["auc"] + 0.003 and abs(b["up"] - yb) <= 0.02
print(f"   v3 HELPS: {'YES' if helps else 'no'}")
imp = pd.Series(v3.feature_importances_, index=F3).sort_values(ascending=False); print("   v3 strongest inputs: " + ", ".join(f"{k} {v:.3f}" for k, v in imp.head(10).items()))


def rule_show(D, nm):
    for mn, mod, F in (("v2", v2, FEATS), ("v3", v3, F3)):
        p = mod.predict_proba(D[F])[:, 1]; upm = p >= 0.5; ps = np.where(upm, p, 1 - p); ask = np.where(upm, D.ask_up, D.ask_dn)
        fee = np.where(D.coin == "BTC", 0.05, 0.01) * ask * (1 - ask); won = np.where(upm, D.up == 1, D.up == 0)
        take = (ps >= ask + fee + 0.03) & (ask <= 0.60) & (ask > 0); ret = (won / (ask + fee) - 1)[take]
        t = ret.mean() / ret.std() * np.sqrt(len(ret)) if len(ret) > 1 else np.nan
        by = "; ".join(f"{c} {int((take & (D.coin == c)).sum())} {np.mean((won / (ask + fee) - 1)[take & (D.coin == c)]):+.1%}" for c in D.coin.unique() if (take & (D.coin == c)).sum())
        print(f"   {nm}, {mn}: {take.sum()} trades, won {won[take].mean():.1%}, {ret.mean():+.1%} a trade, t {t:.2f} | {by}")


print("== shown at the real asks (not a pass or fail)")
K = pd.DataFrame(json.load(open("hs5m_books_outcomes_v1.json"))).assign(coin="BTC")
Wb = windows(["BTC", "ETH"], dt.date(2026, 11, 19), dt.date(2026, 12, 6))
rule_show(K.merge(Wb[Wb.coin == "BTC"].drop(columns=["coin"]), on="t0").dropna(subset=["r240", "rv60", "up"]), "BTC hs5m books 20 Nov - 6 Dec")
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
rule_show(K.merge(Wn, on=["coin", "t0"]).dropna(subset=["r240", "rv60", "up"]), "last night 8 Dec, four coins")
