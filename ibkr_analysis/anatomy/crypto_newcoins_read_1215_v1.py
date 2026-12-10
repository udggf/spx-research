"""The 15 Dec 2026 real-ask read of DOGE, BNB and HYPE 15-minute windows with the live frozen models (S1-base and M2, as in vps_models/ and on the VPS),
the live rule unchanged. Rules: PREREG_2026-12-08_crypto-new-coins-doge-bnb-hype_v1.md (RESULT / Next): books from ct-book5m1h v2 (horizon "15m" rows
for DOGE / BNB / HYPE, from 8 Dec 15:30 AEST), actual results, published fee; bar as the SOL / XRP replication: at least 50 trades, mean at least
+4% a trade, t at least 1.5. Nothing goes into the pilot without this test and the owner. train2 ~/mm/crypto1s.
  1. copy the recorder's books and official results from the VPS (run on the Windows machine):
     ssh vps 'cd ~/crypto_lab/data/book5m1h && tar cf - books_*.jsonl outcomes.jsonl' | ssh train2 'mkdir -p ~/mm/crypto1s/read1215/book5m1h && tar xf - -C ~/mm/crypto1s/read1215/book5m1h'
  2. nice -n 10 ~/mm/venv/bin/python crypto_newcoins_read_1215_v1.py          the read (refuses before 15 Dec 16:00 AEST)
     nice -n 10 ~/mm/venv/bin/python crypto_newcoins_read_1215_v1.py --dry    mechanics test: every official result replaced by a seeded coin flip
Live rule (newrule_paper order path, v1.9 form): each model's cap = min(floor((side chance - 1.75c - 3c) x 100) / 100, 0.60); a model clears when the best
ask on its side <= cap; buy when one clears and the two do not clear opposite sides; buy at the best ask (the book between t0 - 5 s and t0, as the
5-minute read). Return = won / (ask + fee) - 1, published fee 0.01 x ask x (1 - ask).
Inputs: newrule_feats.features() on Binance 1-second bars (daily-fetch files linked, newer days fetched into read1215/1s/) and Binance 1-minute klines
with taker volume (fetched into read1215/m1/); BTC is the other coin for every coin, as live."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "4")
import datetime as dt
import glob
import hashlib
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
import numpy as np
import pandas as pd

DRY = "--dry" in sys.argv
NOW = int(time.time())
OPEN = int(dt.datetime(2026, 12, 15, 6, 0, tzinfo=dt.timezone.utc).timestamp())   # 15 Dec 16:00 AEST
if not DRY and NOW < OPEN:
    print(f"REFUSED: the read opens 15 Dec 2026 16:00 AEST; now {dt.datetime.fromtimestamp(NOW, dt.timezone.utc):%Y-%m-%d %H:%M} UTC. "
          "Use --dry for the mechanics test.")
    sys.exit(1)

HOME = os.path.expanduser("~/mm/crypto1s"); RD = f"{HOME}/read1215"; S1 = f"{RD}/1s"; M1D = f"{RD}/m1"; BK = f"{RD}/book5m1h"
COINS = ["DOGE", "BNB", "HYPE"]
START = int(dt.datetime(2026, 12, 8, 5, 30, tzinfo=dt.timezone.utc).timestamp())   # the recorder's DOGE / BNB / HYPE books start 8 Dec 15:30 AEST
END = NOW
D_FIRST = dt.date(2026, 12, 7)
print(("DRY RUN - coin-flip outcomes" if DRY else "READ - official outcomes") +
      f"; read time {dt.datetime.fromtimestamp(END, dt.timezone.utc):%Y-%m-%d %H:%M} UTC ({dt.datetime.fromtimestamp(END + 36000, dt.timezone.utc):%d %b %H:%M} AEST)")


def get(url):
    for k_try in range(5):
        try:
            with urllib.request.urlopen(url, timeout=20) as r: return json.load(r)
        except Exception:  # noqa: BLE001
            if k_try == 4: raise
            time.sleep(2)


def fetch_1s(coins, d_first):
    """read1215/1s/<coin>/<day>.parquet: a link to the daily-fetch file where one exists, else Binance public 1-second klines (same as the 5m read)."""
    done_f = f"{S1}/fetched.json"; done = json.load(open(done_f)) if os.path.exists(done_f) else {}
    today = dt.datetime.fromtimestamp(NOW, dt.timezone.utc).date()
    for c in coins:
        os.makedirs(f"{S1}/{c}", exist_ok=True)
        for i in range((today - d_first).days + 1):
            d = d_first + dt.timedelta(days=i); dst, src = f"{S1}/{c}/{d}.parquet", f"{HOME}/{c}/{d}.parquet"
            if os.path.exists(src):
                if not os.path.islink(dst):
                    if os.path.exists(dst): os.remove(dst)
                    os.symlink(src, dst)
                continue
            t_a = int(dt.datetime.combine(d, dt.time(), dt.timezone.utc).timestamp()); t_b = min(t_a + 86400, NOW - NOW % 60)
            if done.get(f"{c}/{d}", 0) >= t_b and os.path.exists(dst): continue
            rows, t = [], t_a
            while t < t_b:
                q = urllib.parse.urlencode({"symbol": f"{c}USDT", "interval": "1s", "startTime": t * 1000, "limit": 1000})
                k = get(f"https://data-api.binance.vision/api/v3/klines?{q}")
                if not k: t += 1000; continue
                rows += [(x[0] // 1000, float(x[2]), float(x[3]), float(x[5])) for x in k if x[0] // 1000 < t_b]
                t = k[-1][0] // 1000 + 1; time.sleep(0.15)
            df = pd.DataFrame(rows, columns=["ts", "high", "low", "volume"]).drop_duplicates("ts").sort_values("ts")
            df.to_parquet(dst, index=False); done[f"{c}/{d}"] = t_b
            print(f"   fetched {c} {d}: {len(df)} seconds to {dt.datetime.fromtimestamp(t_b, dt.timezone.utc):%H:%M} UTC")
    json.dump(done, open(done_f, "w"))


def fetch_1m(coin, t_a):
    """Closed 1-minute candles from t_a to now (ts = open second, close, volume, taker_base), as the m1/ files."""
    rows, t, t_b = [], t_a, NOW - NOW % 60 - 60
    while t < t_b:
        q = urllib.parse.urlencode({"symbol": f"{coin}USDT", "interval": "1m", "startTime": t * 1000, "limit": 1000})
        k = get(f"https://data-api.binance.vision/api/v3/klines?{q}")
        if not k: t += 60000; continue
        rows += [(x[0] // 1000, float(x[1]), float(x[2]), float(x[3]), float(x[4]), float(x[5]), int(x[8]), float(x[9])) for x in k if x[0] // 1000 < t_b]
        t = k[-1][0] // 1000 + 60; time.sleep(0.15)
    df = pd.DataFrame(rows, columns=["ts", "open", "high", "low", "close", "volume", "n_trades", "taker_base"]).drop_duplicates("ts").sort_values("ts")
    os.makedirs(M1D, exist_ok=True); df.to_parquet(f"{M1D}/{coin}.parquet", index=False)
    return df.reset_index(drop=True)


ALLC = ["BTC"] + COINS
fetch_1s(ALLC, D_FIRST)
M1 = {c: fetch_1m(c, int(dt.datetime.combine(D_FIRST, dt.time(), dt.timezone.utc).timestamp())) for c in ALLC}
print("   1-minute candles: " + ", ".join(f"{c} {len(m)} to {pd.to_datetime(m.ts.max(), unit='s')}" for c, m in M1.items()))

# ---------------------------------------------------------------- live models and live input code
os.chdir(HOME); sys.path.insert(0, f"{HOME}/vps_models/pkg_nr1")
from newrule_feats import features, FEATS   # noqa: E402
from newrule_m2 import M2   # noqa: E402
import xgboost as xgb  # noqa: E402

MD = Path(f"{HOME}/vps_models/model_newrule")
J1 = json.load(open(MD / "frozen_newrule_s1base_fwd_v1.json"))
assert hashlib.sha256(open(MD / "frozen_newrule_s1base_fwd_v1.xgb", "rb").read()).hexdigest() == J1["model_sha256"] == \
    "e6abb7bddc3914504f638351fc641b2edd3d79f9e4b9fdc54883bf7b385f3175", "S1-base is not the live frozen file"
assert J1["feats"] == FEATS
b1 = xgb.Booster(); b1.load_model(str(MD / "frozen_newrule_s1base_fwd_v1.xgb")); b1.set_param({"nthread": 4})
m2 = M2(MD, FEATS)   # checks its own file hashes
print("   models: S1-base frozen_newrule_s1base_fwd_v1 (e6abb7bd...), M2 frozen_newrule_m2_fwd_v1 (m1 431673fe..., sc 0d16dfbe...) - the live files")

SEC = {}
for c in ALLC:
    d = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(f"{S1}/{c}/*.parquet"))]).drop_duplicates("ts").set_index("ts").sort_index()
    SEC[c] = d


def secs(c, t0):
    s = SEC[c].loc[t0 - 90: t0 - 6]
    return {int(t): (np.log((h + lw) / 2), np.log(h), np.log(lw)) for t, h, lw in zip(s.index, s.high, s.low)}


# ---------------------------------------------------------------- books and official results
assert glob.glob(f"{BK}/books_*.jsonl") and os.path.exists(f"{BK}/outcomes.jsonl"), f"copy the recorder's files to {BK} first (see the top)"
rows, seen, any_row, last_t0 = [], set(), set(), 0
for f in sorted(glob.glob(f"{BK}/books_*.jsonl")):
    for line in open(f):
        o = json.loads(line)
        if o.get("horizon") != "15m" or o.get("coin") not in COINS: continue
        last_t0 = max(last_t0, o["t0"])
        if not (o["t0"] >= START and o["t0"] + 900 <= END): continue
        k = (o["t0"], o["coin"]); any_row.add(k)
        if k in seen: continue
        bu, bd = (o.get("books") or {}).get("up") or {}, (o.get("books") or {}).get("dn") or {}
        if not (-5 <= bu.get("at", 99) <= 0 and -5 <= bd.get("at", 99) <= 0): continue
        seen.add(k); au, ad = bu.get("asks") or [], bd.get("asks") or []
        rows.append(dict(t0=o["t0"], coin=o["coin"], ask_up=au[0][0] if au else np.nan, sz_up=au[0][1] if au else np.nan,
                         ask_dn=ad[0][0] if ad else np.nan, sz_dn=ad[0][1] if ad else np.nan))
if not DRY: assert last_t0 >= END - 1800, f"the books copy ends at t0 {last_t0}, more than 30 min before the read time: copy again (see the top)"
K = pd.DataFrame(rows)
res = {}
for line in open(f"{BK}/outcomes.jsonl"):
    x = json.loads(line)
    if x.get("horizon") == "15m" and x.get("coin") in COINS: res[(x["t0"], x["coin"])] = None if DRY else int(x["up"])   # dry run never reads a result
if DRY:
    rng = np.random.default_rng(1215); res = {k: int(rng.integers(0, 2)) for k in sorted(res)}
K["up"] = [res.get((t, c), np.nan) for t, c in zip(K.t0, K.coin)]
n_slots = (END - 900 - START) // 900 + 1 if END - 900 >= START else 0
print(f"15-minute windows from 8 Dec 15:30 AEST closed by the read time: {n_slots} (x 3 coins = {3 * n_slots}); coin-windows with any book row "
      f"{len(any_row)}; with a book between t0 - 5 s and t0 {len(K)}; of those with an official result {int(K.up.notna().sum())}")

# ---------------------------------------------------------------- live inputs and the two models' chances
out = []
for t0 in sorted(K.t0.unique()):
    t0 = int(t0)
    sec = {c: secs(c, t0) for c in ALLC}; m1 = {c: M1[c][(M1[c].ts >= t0 - 120 - 420 * 60) & (M1[c].ts <= t0 - 120)] for c in ALLC}
    F = features(sec, m1, t0)
    for c in COINS:
        f = F[c]
        if np.isfinite(f.get("H60", np.nan)) and np.isfinite(f.get("rv60", np.nan)): out.append(dict(t0=t0, coin=c, **{k: f[k] for k in FEATS}))
X = pd.DataFrame(out)
D = K.merge(X, on=["t0", "coin"], how="left")
miss = D.H60.isna() | D.up.isna()
print(f"   without inputs {int(D.H60.isna().sum())}, without a result {int(D.up.isna().sum())}; scored {int((~miss).sum())} coin-windows in "
      f"{D[~miss].t0.nunique()} windows ({', '.join(f'{c} {int(((D.coin == c) & ~miss).sum())}' for c in COINS)})")
D = D[~miss].reset_index(drop=True)
p1 = b1.predict(xgb.DMatrix(D[FEATS])); p2 = m2.p(D[FEATS])

# ---------------------------------------------------------------- the live rule
cl, s, a, sz = {}, {}, {}, {}
for k, p in (("S1", p1), ("M2", p2)):
    s[k] = p >= 0.5; ps = np.where(s[k], p, 1 - p)
    a[k] = np.where(s[k], D.ask_up, D.ask_dn).astype(float); sz[k] = np.where(s[k], D.sz_up, D.sz_dn).astype(float)
    cap = np.minimum(np.floor((ps - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60)
    cl[k] = (np.nan_to_num(a[k], nan=9.0) <= cap + 1e-9) & (np.nan_to_num(a[k], nan=0.0) > 0)
take = (cl["S1"] | cl["M2"]) & ~(cl["S1"] & cl["M2"] & (s["S1"] != s["M2"]))
side_up = np.where(cl["S1"], s["S1"], s["M2"]); ask = np.where(cl["S1"], a["S1"], a["M2"]); size = np.where(cl["S1"], sz["S1"], sz["M2"])
fee = 0.01 * ask * (1 - ask); won = np.where(side_up, D.up == 1, D.up == 0).astype(float)
T = D.assign(side=np.where(side_up, "Up", "Down"), ask=ask, won=won, ret=won / (ask + fee) - 1, size=size,
             by=np.where(cl["S1"] & cl["M2"], "both", np.where(cl["S1"], "S1 only", "M2 only")))[take].copy()
print(f"   opposite clears (no order): {int((cl['S1'] & cl['M2'] & (s['S1'] != s['M2'])).sum())}")


def tplain(r): return float(np.mean(r) / np.std(r, ddof=1) * math.sqrt(len(r))) if len(r) > 1 and np.std(r, ddof=1) > 0 else np.nan


def line(x, nm):
    if len(x) == 0: return f"{nm}: trades 0"
    return (f"{nm}: trades {len(x)}, won {x.won.mean():.1%}, mean ask {x.ask.mean():.3f}, {x.ret.mean():+.1%} a trade, total {x.ret.sum():+.1f} stakes, "
            f"t {tplain(x.ret.values):.2f}; Up {int((x.side == 'Up').sum())} / Down {int((x.side == 'Down').sum())}")


print("== the live rule at the recorded asks, published fee (0.01), held to the official result; bar per coin: 50+ trades, mean >= +4% a trade, t >= 1.5")
for c in COINS:
    x = T[T.coin == c]; ok = len(x) >= 50 and x.ret.mean() >= 0.04 and tplain(x.ret.values) >= 1.5
    print(f"-- {line(x, c)} -> {'PASSES THE BAR' if ok else 'does not pass'}")
    print("      " + "; ".join(f"{b}: {int((x.by == b).sum())} trades {x.ret[x.by == b].mean():+.1%}" for b in ("both", "S1 only", "M2 only") if (x.by == b).any()) +
          f"; best-ask size below a $3 stake on {int((x['size'] * x.ask < 3).sum())} of them (shown, not a rule)")
pw = T.groupby("t0").ret.sum()
print(f"-- {line(T, 'three coins together (shown)')}; counting each window once: {len(pw)} windows, t {tplain(pw.values):.2f}")
print("   A coin that passes is NOT added to the pilot by this read: that needs the owner.")
if DRY: print("DRY RUN - coin-flip outcomes: nothing above says anything about the models.")
