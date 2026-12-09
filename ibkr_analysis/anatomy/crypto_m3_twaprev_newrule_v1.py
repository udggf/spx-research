"""PREREG_2026-12-09_crypto-m3-twaprev-under-new-rule_v1.md: the M3 TWAP-Rev signal (twap_rev_paper.compute_signals) on Binance 1-second mids,
OLD vs NEW rule labels, original (a) and pre-open (b) timing, BTC + ETH 2025 - 6 Dec 2026; then the pre-open new-rule books from 7 Dec.
train2 ~/mm/crypto1s.   python crypto_m3_twaprev_newrule_v1.py fetch   (8 - 9 Dec 1-second klines -> early15m/), then: ... read"""
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request
import numpy as np
import pandas as pd

HOME = os.path.expanduser("~/mm/crypto1s"); E = f"{HOME}/early15m"; os.chdir(HOME)
COINS4 = ["BTC", "ETH", "SOL", "XRP"]

if sys.argv[1] == "fetch":
    for c in COINS4:
        os.makedirs(f"{E}/{c}", exist_ok=True)
        for day in ("2026-12-08", "2026-12-09"):
            a = int(dt.datetime.fromisoformat(day).replace(tzinfo=dt.timezone.utc).timestamp()); b = min(a + 86400, int(time.time()) // 60 * 60)
            rows, t = [], a
            while t < b:
                q = urllib.parse.urlencode({"symbol": f"{c}USDT", "interval": "1s", "startTime": t * 1000, "limit": 1000})
                with urllib.request.urlopen(f"https://data-api.binance.vision/api/v3/klines?{q}", timeout=20) as r: k = json.load(r)
                if not k: t += 1000; continue
                rows += [(x[0] // 1000, float(x[2]), float(x[3]), float(x[5])) for x in k if x[0] // 1000 < b]
                t = k[-1][0] // 1000 + 1; time.sleep(0.15)
            d = pd.DataFrame(rows, columns=["ts", "high", "low", "volume"]).drop_duplicates("ts").sort_values("ts")
            d.to_parquet(f"{E}/{c}/{day}.parquet", index=False); print(c, day, len(d))
    sys.exit()


def mids(coin, a, b):
    fs = []
    for i in range((b - a).days + 1):
        d = (a + dt.timedelta(days=i)).isoformat()
        for root in (E, HOME):
            f = f"{root}/{coin}/{d}.parquet"
            if os.path.exists(f): fs.append(f); break
    x = pd.concat([pd.read_parquet(f) for f in fs]).drop_duplicates("ts").sort_values("ts")
    t_lo = int(x.ts.min()); m = np.full(int(x.ts.max()) - t_lo + 1, np.nan); m[x.ts.values - t_lo] = np.log(((x.high + x.low) / 2).values)
    return t_lo, pd.Series(m).ffill().values


def table(coin, d0, d1):
    t_lo, L = mids(coin, d0 - dt.timedelta(days=2), d1 + dt.timedelta(days=1))
    t0s = np.arange(int(dt.datetime.combine(d0, dt.time(), dt.timezone.utc).timestamp()),
                    int(dt.datetime.combine(d1 + dt.timedelta(days=1), dt.time(), dt.timezone.utc).timestamp()), 900)
    i = t0s - t_lo; ok = (i - 900 * 97 - 10 >= 0) & (i + 900 <= len(L)); t0s, i = t0s[ok], i[ok]
    T = pd.DataFrame({"coin": coin, "t0": t0s})
    s0 = L[i[:, None] + np.arange(-60, 0)[None, :]].mean(1)
    T["y_new"] = (L[i[:, None] + np.arange(840, 900)[None, :]].mean(1) >= s0).astype(float)
    T["y_old"] = (L[i + 899] >= s0).astype(float)
    bad = ~np.isfinite(s0) | ~np.isfinite(L[i + 899])
    for sh, nm in ((0, "a"), (5, "b")):
        c = i - 1 - sh; o1 = L[i - 60 - sh]; prev = L[i - 901 - sh]
        r14, r1 = o1 - prev, L[c] - o1
        k = np.arange(97); lv = L[c[:, None] - 900 * k[None, :]]; rets = lv[:, :-1] - lv[:, 1:]
        z = r14 / np.where(rets.std(1, ddof=1) > 0, rets.std(1, ddof=1), np.nan)
        T[f"sig_{nm}"] = (np.abs(z) >= 1.8) & (r1 * z < 0) & np.isfinite(z); T[f"up_{nm}"] = z < 0
    return T[~bad].reset_index(drop=True)


def months(a, b):
    out = []; d = a
    while d <= b:
        e = (d.replace(day=28) + dt.timedelta(days=4)).replace(day=1) - dt.timedelta(days=1); out.append((d, min(e, b))); d = e + dt.timedelta(days=1)
    return out


def hit(T, nm, lab):
    s = T[T[f"sig_{nm}"]]; w = (s[f"up_{nm}"] == (s[lab] == 1)); return len(s), (w.mean() if len(s) else np.nan)


H = pd.concat([table(c, a, b) for c in ("BTC", "ETH") for a, b in months(dt.date(2025, 1, 1), dt.date(2026, 12, 6))], ignore_index=True)
ts = pd.to_datetime(H.t0, unit="s")
H["period"] = np.select([ts < "2025-07-01", ts < "2026-01-01", ts < "2026-07-01"], ["2025 H1", "2025 H2", "2026 H1"], "2026 Jul - 6 Dec")
print(f"== history BTC + ETH: {len(H)} windows; Up new rule {H.y_new.mean():.1%}, old rule {H.y_old.mean():.1%}; old / new labels agree {(H.y_new == H.y_old).mean():.1%}")
res = {}
for per, g in list(H.groupby("period")) + [("pooled", H)]:
    na, ha_old = hit(g, "a", "y_old"); _, ha_new = hit(g, "a", "y_new"); nb, hb_new = hit(g, "b", "y_new"); res[per] = hb_new
    print(f"   {per:16s} (a) {na} signals: OLD rule {ha_old:.1%}, NEW rule {ha_new:.1%} | (b) pre-open {nb} signals: NEW rule {hb_new:.1%}")
for coin in ("BTC", "ETH"):
    g = H[H.coin == coin]; nb, hb = hit(g, "b", "y_new"); print(f"   {coin}: (b) {nb} signals, NEW rule {hb:.1%}")
works = res["pooled"] >= 0.57 and all(res[p] >= 0.55 for p in ("2025 H1", "2025 H2", "2026 H1", "2026 Jul - 6 Dec"))
print(f"   WORKS FOR DIRECTION under the new rule (timing b): {'YES' if works else 'no'}")
S = pd.concat([table(c, dt.date(2026, 11, 14), dt.date(2026, 12, 6)) for c in ("SOL", "XRP")], ignore_index=True)
nb, hb = hit(S, "b", "y_new"); na, ha = hit(S, "a", "y_old"); print(f"   SOL + XRP 14 Nov - 6 Dec: (b) {nb} signals NEW rule {hb:.1%}; (a) {na} OLD rule {ha:.1%}")

print("== real asks, new rule, pre-open books (3.5 s before the open), timing (b), band 0.45 < ask <= 0.60 (descriptive)")
rows = []
for f in sorted(os.listdir(E)):
    if not f.startswith("books_"): continue
    for line in open(f"{E}/{f}"):
        o = json.loads(line); s = (o.get("snaps") or {}).get("-3.5") or {}
        if not o.get("market", {}).get("new_wording") or "Up" not in s or "Down" not in s: continue
        au, ad = s["Up"]["asks"], s["Down"]["asks"]
        rows.append({"coin": o["coin"], "t0": o["t0"], "ask_up": au[0][0] if au else np.nan, "ask_dn": ad[0][0] if ad else np.nan})
B = pd.DataFrame(rows).drop_duplicates(["coin", "t0"])
R = pd.concat([table(c, dt.date(2026, 12, 7), dt.date(2026, 12, 9)) for c in COINS4], ignore_index=True)
X = B.merge(R, on=["coin", "t0"]); X = X[X.sig_b]
ask = np.where(X.up_b, X.ask_up, X.ask_dn); fee = np.where(X.coin == "BTC", 0.05, 0.01) * ask * (1 - ask)
won = np.where(X.up_b, X.y_new == 1, X.y_new == 0); take = (ask > 0.45) & (ask <= 0.60)
ret = won / (ask + fee) - 1
print(f"   book windows {len(B)}, settled with inputs {len(B.merge(R, on=['coin', 't0']))}, signals {len(X)} (won {won.mean():.0%} of all signals), "
      f"in band {take.sum()}: won {won[take].mean():.0%}, mean ask {ask[take].mean():.3f}, {ret[take].mean():+.1%} a trade, total {ret[take].sum():+.2f} stakes")
for c in COINS4:
    k = take & (X.coin == c).values
    if k.sum(): print(f"      {c}: {k.sum()} trades, won {won[k].mean():.0%}, {ret[k].mean():+.1%}")
