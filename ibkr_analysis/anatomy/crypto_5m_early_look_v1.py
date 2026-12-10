"""EARLY LOOK (not counted), PREREG_2026-12-08_crypto-5m-1h-models_v1.md: frozen 5-minute model v2 at the new recorder's real asks, 8 Dec.
train2 ~/mm/crypto1s. Run: python crypto_5m_early_look_v1.py fetch   (8 Dec 1-second klines -> early5m/), then: python crypto_5m_early_look_v1.py read"""
import datetime as dt
import json
import os
import sys
import time
import numpy as np
import pandas as pd

HOME = os.path.expanduser("~/mm/crypto1s")
E = f"{HOME}/early5m"
COINS = ["BTC", "ETH", "SOL", "XRP"]
DAY = "2026-12-08"

if sys.argv[1] == "fetch":
    import urllib.parse
    import urllib.request
    t_start = int(dt.datetime(2026, 12, 8, tzinfo=dt.timezone.utc).timestamp())
    t_end = min(t_start + 86400, int(time.time()) // 60 * 60)
    for c in COINS:
        os.makedirs(f"{E}/{c}", exist_ok=True)
        for d in ("2026-12-06", "2026-12-07"):   # earlier days: link the daily-fetch files, read-only
            if not os.path.exists(f"{E}/{c}/{d}.parquet"): os.symlink(f"{HOME}/{c}/{d}.parquet", f"{E}/{c}/{d}.parquet")
        rows, t = [], t_start
        while t < t_end:
            q = urllib.parse.urlencode({"symbol": f"{c}USDT", "interval": "1s", "startTime": t * 1000, "limit": 1000})
            with urllib.request.urlopen(f"https://data-api.binance.vision/api/v3/klines?{q}", timeout=20) as r: k = json.load(r)
            if not k: t += 1000; continue
            rows += [(x[0] // 1000, float(x[2]), float(x[3]), float(x[5])) for x in k if x[0] // 1000 < t_end]
            t = k[-1][0] // 1000 + 1; time.sleep(0.15)
        d = pd.DataFrame(rows, columns=["ts", "high", "low", "volume"]).drop_duplicates("ts").sort_values("ts")
        d.to_parquet(f"{E}/{c}/{DAY}.parquet", index=False)
        print(c, len(d), "seconds", d.ts.min(), d.ts.max())
    sys.exit()

# read
os.chdir(HOME)
src = open("crypto_5m_1h_models_v2.py").read().split("cache = ")[0]
exec(src)   # noqa: S102  build, FEATS (B set to ~/mm/crypto1s)
B = E       # noqa: F811  build() reads 1-second files from early5m/
import xgboost as xgb
m = xgb.XGBClassifier(); m.load_model("m5h_model_5m_v2.json")

books, seen = [], set()
for line in open(f"{E}/books_20261208.jsonl"):
    o = json.loads(line)
    if o["horizon"] != "5m" or (o["t0"], o["coin"]) in seen: continue
    seen.add((o["t0"], o["coin"]))
    a_up, a_dn = o["books"]["up"]["asks"], o["books"]["dn"]["asks"]
    books.append({"t0": o["t0"], "coin": o["coin"], "ask_up": a_up[0][0] if a_up else np.nan, "ask_dn": a_dn[0][0] if a_dn else np.nan})
K = pd.DataFrame(books)
out = {}
for line in open(f"{E}/outcomes.jsonl"):
    x = json.loads(line)
    if x.get("horizon") == "5m": out[(x["t0"], x["coin"])] = x["up"]
K["up"] = [out.get((t, c), np.nan) for t, c in zip(K.t0, K.coin)]

parts = []
for c in COINS:
    W = build(c, dt.date(2026, 12, 7), dt.date(2026, 12, 8))
    parts.append(K[K.coin == c].merge(W[["t0"] + FEATS], on="t0", how="inner"))
D = pd.concat(parts, ignore_index=True)
print(f"book windows {len(K)}; with outcome {K.up.notna().sum()}; with model inputs {D.dropna(subset=['r240', 'rv60']).shape[0]}")
D = D.dropna(subset=["r240", "rv60", "up"])
p = m.predict_proba(D[FEATS])[:, 1]
up = p >= 0.5; ps = np.where(up, p, 1 - p); ask = np.where(up, D.ask_up, D.ask_dn)
rate = np.where(D.coin == "BTC", 0.05, 0.01); fee = rate * ask * (1 - ask)
won = np.where(up, D.up == 1, D.up == 0)
take = (ps >= ask + fee + 0.03) & (ask <= 0.60) & (ask > 0)
D = D.assign(p_up=p, side=np.where(up, "Up", "Down"), ps=ps, ask=ask, won=won, take=take, ret=won / (ask + fee) - 1)
print(f"model right on all {len(D)} windows: {D.won.mean():.1%}; where side chance >= 0.55: {D.won[D.ps >= 0.55].mean():.1%} ({(D.ps >= 0.55).sum()})")


def line(x, nm):
    if len(x) < 2: print(f"{nm}: trades {len(x)}"); return
    t = x.ret.mean() / x.ret.std() * np.sqrt(len(x))
    print(f"{nm}: trades {len(x)}, won {x.won.mean():.1%}, mean ask {x.ask.mean():.3f}, {x.ret.mean():+.1%} a trade, "
          f"total {x.ret.sum():+.1f} stakes, t {t:.2f}; Up {int((x.side == 'Up').sum())} / Down {int((x.side == 'Down').sum())}")


T = D[D["take"]]
line(T, "ALL FOUR")
for c in COINS: line(T[T.coin == c], f"   {c}")
line(T[T.coin.isin(["BTC", "ETH"])], "BTC + ETH (fitted coins)")
T = T.assign(aest_h=((T.t0 + 36000) % 86400) // 3600)
g = T.groupby(pd.cut(T.aest_h, [-1, 5, 11, 17, 23], labels=["00-06", "06-12", "12-18", "18-24"]), observed=False).ret.agg(["size", "mean"])
print("by AEST hours:", "; ".join(f"{i}: {int(r['size'])} trades {r['mean']:+.1%}" for i, r in g.iterrows() if r["size"]))
