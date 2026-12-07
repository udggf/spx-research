"""Data for PREREG_2026-12-07_crypto-newrule-model-v2-twostage_v1.md, S1-flow inputs (train2 ~/mm/crypto1s/flow/). Public data, no key.
  premium_{coin}.parquet  Binance USDT-M perpetual premium index, 1 min (ts = open second, close)     2021-01 .. 2026-12-06
  funding_{coin}.parquet  funding rate (ts = funding time second, rate)
  cb_{coin}.parquet       Coinbase {coin}-USD 1-minute candles (ts, close, volume)
  python crypto_flow_fetch_v1.py premium|funding|coinbase"""
import io, json, os, sys, time, urllib.request, zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
import pandas as pd
OUT = os.path.expanduser("~/mm/crypto1s/flow"); os.makedirs(OUT, exist_ok=True)
END = int(datetime(2026, 12, 7, tzinfo=timezone.utc).timestamp())
V = "https://data.binance.vision/data/futures/um"
def get(url, tries=6):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client/1.0"}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code == 404: return None
            time.sleep(2 + 3 * k)
        except Exception: time.sleep(2 + 3 * k)
    raise RuntimeError("failed " + url)
def zcsv(raw):
    z = zipfile.ZipFile(io.BytesIO(raw)); df = pd.read_csv(z.open(z.namelist()[0]), header=None)
    if not str(df.iloc[0, 0]).lstrip("-").isdigit(): df = df.iloc[1:]
    return df
def months():
    y, m = 2021, 1
    while (y, m) <= (2026, 11): yield f"{y}-{m:02d}"; y, m = (y + 1, 1) if m == 12 else (y, m + 1)
def premium(coin):
    parts = [f"{V}/monthly/premiumIndexKlines/{coin}USDT/1m/{coin}USDT-1m-{mo}.zip" for mo in months()]
    parts += [f"{V}/daily/premiumIndexKlines/{coin}USDT/1m/{coin}USDT-1m-2026-12-0{d}.zip" for d in range(1, 7)]
    with ThreadPoolExecutor(6) as ex: raws = list(ex.map(get, parts))
    miss = [u.rsplit("/", 1)[1] for u, r in zip(parts, raws) if r is None]
    df = pd.concat([zcsv(r)[[0, 4]] for r in raws if r is not None]); df.columns = ["ts", "close"]
    t = df.ts.astype("int64"); df["ts"] = (t // 1000).astype("int64"); df["close"] = df.close.astype(float)
    df = df[df.ts < END].drop_duplicates("ts").sort_values("ts"); df.to_parquet(f"{OUT}/premium_{coin}.parquet"); print(coin, "premium", len(df), "missing", miss, flush=True)
def funding(coin):
    parts = [f"{V}/monthly/fundingRate/{coin}USDT/{coin}USDT-fundingRate-{mo}.zip" for mo in months()]
    with ThreadPoolExecutor(6) as ex: raws = list(ex.map(get, parts))
    df = pd.concat([zcsv(r) for r in raws if r is not None]); df = pd.DataFrame(dict(ts=df[0].astype("int64") // 1000, rate=df[2].astype(float)))
    js = json.loads(get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={coin}USDT&startTime={int(df.ts.max()) * 1000 + 1}&limit=1000"))
    df = pd.concat([df, pd.DataFrame(dict(ts=[int(x["fundingTime"]) // 1000 for x in js], rate=[float(x["fundingRate"]) for x in js]))])
    df = df[df.ts < END].drop_duplicates("ts").sort_values("ts"); df.to_parquet(f"{OUT}/funding_{coin}.parquet"); print(coin, "funding", len(df), flush=True)
def cb_chunk(job):
    coin, s = job; e = min(s + 300 * 60, END)
    u = f"https://api.exchange.coinbase.com/products/{coin}-USD/candles?granularity=60&start={datetime.fromtimestamp(s, timezone.utc):%Y-%m-%dT%H:%M:%SZ}&end={datetime.fromtimestamp(e - 60, timezone.utc):%Y-%m-%dT%H:%M:%SZ}"
    js = json.loads(get(u, tries=10)); time.sleep(0.25)
    return [(int(r[0]), float(r[4]), float(r[5])) for r in js if s <= int(r[0]) < e]
def coinbase(coin):
    s0 = int(datetime(2021, 1, 1, tzinfo=timezone.utc).timestamp()); jobs = [(coin, s) for s in range(s0, END, 300 * 60)]; rows = []
    with ThreadPoolExecutor(3) as ex:
        for i, r in enumerate(ex.map(cb_chunk, jobs)):
            rows += r
            if i % 1000 == 0: print(coin, "coinbase", i, "/", len(jobs), time.strftime("%H:%M:%S"), flush=True)
    df = pd.DataFrame(rows, columns=["ts", "close", "volume"]).drop_duplicates("ts").sort_values("ts")
    df.to_parquet(f"{OUT}/cb_{coin}.parquet"); print(coin, "coinbase", len(df), flush=True)
if __name__ == "__main__":
    for coin in ("BTC", "ETH"): {"premium": premium, "funding": funding, "coinbase": coinbase}[sys.argv[1]](coin)
