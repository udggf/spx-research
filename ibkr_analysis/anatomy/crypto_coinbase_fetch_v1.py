"""Coinbase public 1-minute candles, four coins, 15 Nov - 5 Dec 2026 -> train2 ~/mm/crypto1s/cb_1m_v1.parquet (t = minute open, close). No key."""
import json, time, urllib.request
import pandas as pd

out = []
for coin in ("BTC", "ETH", "SOL", "XRP"):
    t = 1794700800  # 15 Nov 2026 00:00 UTC (was 1795132800 = 20 Nov in the first fetch: start-date error)
    while t < 1796515200:  # 6 Dec 2026 00:00 UTC
        e = min(t + 300 * 60, 1796515200)
        url = (f"https://api.exchange.coinbase.com/products/{coin}-USD/candles?granularity=60"
               f"&start={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(t))}&end={time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime(e - 60))}")
        for _ in range(5):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "research-client"}); rows = json.load(urllib.request.urlopen(req, timeout=20)); break
            except Exception:  # noqa: BLE001
                time.sleep(2)
        else: rows = []
        out += [dict(coin=coin, t=int(r[0]), close=float(r[4])) for r in rows]
        t = e; time.sleep(0.15)
    print(coin, sum(1 for x in out if x["coin"] == coin), "minutes", flush=True)
pd.DataFrame(out).drop_duplicates(["coin", "t"]).sort_values(["coin", "t"]).to_parquet("cb_1m_v1.parquet")
