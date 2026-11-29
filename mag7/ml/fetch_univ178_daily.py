"""Fetch daily OHLCV (2015-01-01 .. 2023-12-31 ONLY, 2024+ strictly excluded) for universe_200.csv.
Owner-approved download from Yahoo Finance public chart API.
Saves: D:\\0dte\\mag7\\data\\univ178_daily_2015_2023.parquet
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
from pathlib import Path
import time
import urllib.request
import pandas as pd

t0 = time.time()
DATA = Path(r"D:\0dte\mag7\data")
OUT = DATA / "univ178_daily_2015_2023.parquet"
tickers = pd.read_csv(DATA / "universe_200.csv")["ticker"].astype(str).str.strip().tolist()

# Strictly 2015-01-01 00:00 UTC to 2024-01-01 00:00 UTC (last trading day 2023-12-29)
P1 = 1420070400
P2 = 1704067200
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def fetch_one(sym):
    ysym = sym.replace(".", "-")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ysym}?period1={P1}&period2={P2}&interval=1d&events=div%2Csplits"
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=15) as r:
                data = json.loads(r.read().decode("utf-8"))
            res = data["chart"]["result"][0]
            ts = res.get("timestamp", [])
            if not ts:
                return sym, None, "empty"
            q = res["indicators"]["quote"][0]
            adj = res["indicators"]["adjclose"][0]["adjclose"]
            df = pd.DataFrame({
                "date": pd.to_datetime(ts, unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d"),
                "ticker": sym,
                "open": q["open"],
                "high": q["high"],
                "low": q["low"],
                "close": q["close"],
                "adjclose": adj,
                "volume": q["volume"],
            })
            df = df[(df["date"] >= "2015-01-01") & (df["date"] <= "2023-12-31")].dropna(subset=["close", "adjclose"])
            df = df.drop_duplicates("date")
            return sym, df, None
        except Exception as e:
            if attempt == 2:
                return sym, None, str(e)
            time.sleep(0.5 * (attempt + 1))


dfs = []
errs = []
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = [ex.submit(fetch_one, sym) for sym in tickers]
    for fut in as_completed(futs):
        sym, df, err = fut.result()
        if df is not None and len(df) > 0:
            dfs.append(df)
        else:
            errs.append((sym, err))

full = pd.concat(dfs, ignore_index=True).sort_values(["ticker", "date"]).reset_index(drop=True)
assert full["date"].max() <= "2023-12-31", f"LOCK VIOLATION: {full['date'].max()}"
for c in ["open", "high", "low", "close", "adjclose", "volume"]:
    full[c] = full[c].astype("float32")
full.to_parquet(OUT, index=False)
print(f"Saved {OUT} | rows={len(full):,} | tickers={full['ticker'].nunique()}/{len(tickers)} | range={full['date'].min()}..{full['date'].max()} | size={OUT.stat().st_size/1e6:.2f}MB | errs={len(errs)} | {time.time()-t0:.1f}s")
if errs:
    print("Errors:", errs[:15])
