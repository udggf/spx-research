"""Recent Binance 1-second bars from the public API (the daily files lag a day) -> train2 ~/mm/crypto1s/live1s/{coin}/{day}.parquet (ts, high, low, volume).
Kept apart from the main {coin}/ folders so the daily file fetch is not fooled by a partial day. Usage: python crypto_fetch_recent_1s_v1.py START_UNIX END_UNIX"""
import json, os, sys, time, urllib.request
import pandas as pd

a, b = int(sys.argv[1]), int(sys.argv[2])
for coin in ("BTC", "ETH", "SOL", "XRP"):
    rows = []; t = a
    while t < b:
        url = f"https://data-api.binance.vision/api/v3/klines?symbol={coin}USDT&interval=1s&startTime={t * 1000}&limit=1000"
        for _ in range(4):
            try: k = json.load(urllib.request.urlopen(url, timeout=20)); break
            except Exception: time.sleep(2)  # noqa: BLE001
        else: k = []
        if not k: t += 1000; continue
        rows += [(int(x[0]) // 1000, float(x[2]), float(x[3]), float(x[5])) for x in k]
        t = int(k[-1][0]) // 1000 + 1; time.sleep(0.05)
    df = pd.DataFrame(rows, columns=["ts", "high", "low", "volume"]).drop_duplicates("ts").sort_values("ts")
    df["day"] = pd.to_datetime(df.ts, unit="s").dt.strftime("%Y-%m-%d")
    os.makedirs(f"live1s/{coin}", exist_ok=True)
    for d, g in df.groupby("day"): g.drop(columns="day").to_parquet(f"live1s/{coin}/{d}.parquet", index=False)
    print(coin, len(df), "seconds", df.day.min(), df.day.max(), flush=True)
