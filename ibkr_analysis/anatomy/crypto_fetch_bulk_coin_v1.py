"""Binance bulk daily files for one more coin (train2 ~/mm/crypto1s): 1 s klines -> {COIN}/{day}.parquet (ts, high, low, volume), 1-minute klines ->
m1/klines_{COIN}USDT_1m_{TAG}.parquet (ts, close, volume, taker_base).   python crypto_fetch_bulk_coin_v1.py SOL 2026-11-13 2026-12-06 to20261206"""
import io, os, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
import pandas as pd

D = os.path.expanduser("~/mm/crypto1s"); coin, a, b, tag = sys.argv[1:5]
days = [date.fromisoformat(a) + timedelta(days=i) for i in range((date.fromisoformat(b) - date.fromisoformat(a)).days + 1)]


def get(kind, d):
    url = f"https://data.binance.vision/data/spot/daily/klines/{coin}USDT/{kind}/{coin}USDT-{kind}-{d}.zip"
    for _ in range(4):
        try: raw = urllib.request.urlopen(url, timeout=60).read(); break
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(3)
        except Exception: time.sleep(3)
    else: return None
    z = zipfile.ZipFile(io.BytesIO(raw)); df = pd.read_csv(z.open(z.namelist()[0]), header=None)
    if not str(df.iloc[0, 0]).isdigit(): df = df.iloc[1:]
    df = df.astype(float); t = df[0].astype("int64"); df["ts"] = (t // 1_000_000 if t.iloc[0] > 1e14 else t // 1000).astype("int64")
    return df.drop_duplicates("ts")


def one_s(d):
    fn = f"{D}/{coin}/{d}.parquet"
    if os.path.exists(fn): return "have"
    df = get("1s", d)
    if df is None: return "missing"
    df.rename(columns={2: "high", 3: "low", 5: "volume"})[["ts", "high", "low", "volume"]].to_parquet(fn); return len(df)


os.makedirs(f"{D}/{coin}", exist_ok=True)
with ThreadPoolExecutor(6) as ex: res = list(ex.map(one_s, days)); m = list(ex.map(lambda d: get("1m", d), days))
print(coin, "1 s days:", {str(d): r for d, r in zip(days, res) if not isinstance(r, int) and r != "have"} or "all fetched", "| 1m days missing:", [str(d) for d, x in zip(days, m) if x is None])
M = pd.concat([x for x in m if x is not None]).rename(columns={1: "open", 2: "high", 3: "low", 4: "close", 5: "volume", 8: "n_trades", 9: "taker_base"})[["ts", "open", "high", "low", "close", "volume", "n_trades", "taker_base"]].sort_values("ts")
M.to_parquet(f"{D}/m1/klines_{coin}USDT_1m_{tag}.parquet"); print(coin, "1m rows", len(M), "from", M.ts.min(), "to", M.ts.max())
