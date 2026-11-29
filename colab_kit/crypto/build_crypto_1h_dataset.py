"""
Ultra-fast Official Binance Vision Bulk Archive (data.binance.vision, zero rate limits!) +
Deribit Public API (BTC/ETH 1H Options Implied Vol DVOL) downloader.

Fetches 5.8+ Years (2021-01 .. 2026-10) of 1H USDT-M Perp Klines + Taker Buy/Sell Flow +
Real 8H Funding Rates across 18 liquid Binance Futures coins.

Outputs ONE compact parquet for 1-click Colab A100 upload:
  D:\\0dte\\colab_kit\\crypto\\crypto_18coins_1h_2021_2026.parquet
"""
import io
import os
import time
import json
import zipfile
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np
import pandas as pd

OUT_DIR = r"D:\0dte\colab_kit\crypto"
os.makedirs(OUT_DIR, exist_ok=True)

SYMBOLS = [
    "BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "BNBUSDT", "DOGEUSDT",
    "ADAUSDT", "AVAXUSDT", "LINKUSDT", "LTCUSDT", "BCHUSDT", "DOTUSDT",
    "NEARUSDT", "UNIUSDT", "AAVEUSDT", "ATOMUSDT", "SUIUSDT", "ARBUSDT",
]

MONTHS = []
for yr in range(2021, 2027):
    max_m = 10 if yr == 2026 else 12
    for mo in range(1, max_m + 1):
        MONTHS.append(f"{yr}-{mo:02d}")


def fetch_bytes(url, retries=3):
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None  # Coin not listed yet in this month
            if attempt == retries - 1:
                return None
            time.sleep(0.5 * (attempt + 1))
        except Exception:
            if attempt == retries - 1:
                return None
            time.sleep(0.5 * (attempt + 1))
    return None


def fetch_kline_month(sym, ym):
    url = f"https://data.binance.vision/data/futures/um/monthly/klines/{sym}/1h/{sym}-1h-{ym}.zip"
    b = fetch_bytes(url)
    if b is None:
        return None
    with zipfile.ZipFile(io.BytesIO(b)) as zf:
        raw = zf.read(zf.namelist()[0]).decode("utf-8")
    first = raw.splitlines()[0].split(",")[0]
    has_hdr = not first.strip().isdigit()
    df = pd.read_csv(
        io.StringIO(raw),
        header=0 if has_hdr else None,
        names=[
            "open_time", "open", "high", "low", "close", "volume",
            "close_time", "quote_vol", "trades", "taker_buy_vol", "taker_buy_quote_vol", "ignore"
        ],
    )
    df["ts_ms"] = pd.to_numeric(df["open_time"], errors="coerce")
    df = df.dropna(subset=["ts_ms"])
    df["ts_ms"] = df["ts_ms"].astype(np.int64)
    for c in ("open", "high", "low", "close", "volume", "quote_vol", "trades", "taker_buy_quote_vol"):
        df[c] = pd.to_numeric(df[c], errors="coerce").astype(np.float32)
    df["symbol"] = sym
    return df[["symbol", "ts_ms", "open", "high", "low", "close", "volume", "quote_vol", "trades", "taker_buy_quote_vol"]]


def fetch_funding_month(sym, ym):
    url = f"https://data.binance.vision/data/futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{ym}.zip"
    b = fetch_bytes(url)
    if b is None:
        return None
    with zipfile.ZipFile(io.BytesIO(b)) as zf:
        raw = zf.read(zf.namelist()[0]).decode("utf-8")
    first = raw.splitlines()[0].split(",")[0]
    has_hdr = not first.strip().isdigit()
    df = pd.read_csv(
        io.StringIO(raw),
        header=0 if has_hdr else None,
        names=["calc_time", "funding_interval_hours", "last_funding_rate"],
    )
    df["calc_time"] = pd.to_numeric(df["calc_time"], errors="coerce")
    df = df.dropna(subset=["calc_time"])
    df["ts_ms"] = ((df["calc_time"].astype(np.int64) + 1800_000) // 3600_000) * 3600_000
    df["funding_rate"] = pd.to_numeric(df["last_funding_rate"], errors="coerce").fillna(0.0).astype(np.float32)
    df["symbol"] = sym
    return df[["symbol", "ts_ms", "funding_rate"]]


def fetch_deribit_dvol_1h(currency):
    rows = []
    step_ms = 35 * 86400 * 1000
    cur = int(pd.Timestamp("2021-03-25 00:00:00", tz="UTC").timestamp() * 1000)
    end_ms = int(pd.Timestamp("2026-11-01 00:00:00", tz="UTC").timestamp() * 1000)
    while cur < end_ms:
        nxt = min(end_ms, cur + step_ms)
        url = (
            f"https://www.deribit.com/api/v2/public/get_volatility_index_data"
            f"?currency={currency}&start_timestamp={cur}&end_timestamp={nxt}&resolution=3600"
        )
        b = fetch_bytes(url)
        if b:
            try:
                pts = json.loads(b.decode("utf-8")).get("result", {}).get("data", [])
                if pts:
                    rows.extend(pts)
            except Exception:
                pass
        cur = nxt + 3600_000
        time.sleep(0.04)
    if not rows:
        return pd.DataFrame(columns=["ts_ms", f"dvol_{currency.lower()}"])
    df = pd.DataFrame(rows, columns=["ts_ms", "o", "h", "l", "c"])
    df["ts_ms"] = df["ts_ms"].astype(np.int64)
    df[f"dvol_{currency.lower()}"] = df["c"].astype(np.float32)
    return df.drop_duplicates("ts_ms").sort_values("ts_ms")[["ts_ms", f"dvol_{currency.lower()}"]]


def main():
    t0 = time.time()
    print(f"1/3 Downloading 1H klines + real 8H funding from Binance Vision ({len(SYMBOLS)} coins x {len(MONTHS)} months)...")
    kl_jobs = [(s, ym) for s in SYMBOLS for ym in MONTHS]
    fn_jobs = [(s, ym) for s in SYMBOLS for ym in MONTHS]

    kl_dfs = []
    with ThreadPoolExecutor(max_workers=16) as ex:
        futs = [ex.submit(fetch_kline_month, s, ym) for s, ym in kl_jobs]
        for f in as_completed(futs):
            r = f.result()
            if r is not None and len(r):
                kl_dfs.append(r)
    print(f"  Klines downloaded: {len(kl_dfs)} coin-months in {time.time()-t0:.1f}s")

    fn_dfs = []
    with ThreadPoolExecutor(max_workers=16) as ex:
        futs = [ex.submit(fetch_funding_month, s, ym) for s, ym in fn_jobs]
        for f in as_completed(futs):
            r = f.result()
            if r is not None and len(r):
                fn_dfs.append(r)
    print(f"  Funding downloaded: {len(fn_dfs)} coin-months in {time.time()-t0:.1f}s")

    print("2/3 Downloading Deribit BTC & ETH 1H Options Implied Vol (DVOL)...")
    dvol_btc = fetch_deribit_dvol_1h("BTC")
    dvol_eth = fetch_deribit_dvol_1h("ETH")
    print(f"  Deribit DVOL BTC: {len(dvol_btc):,} 1H bars | ETH: {len(dvol_eth):,} 1H bars")

    print("3/3 Merging full panel & saving single compact Colab parquet...")
    kl = pd.concat(kl_dfs, ignore_index=True).drop_duplicates(["symbol", "ts_ms"]).sort_values(["symbol", "ts_ms"])
    fn = pd.concat(fn_dfs, ignore_index=True).drop_duplicates(["symbol", "ts_ms"])
    panel = kl.merge(fn, on=["symbol", "ts_ms"], how="left")
    panel["funding_rate"] = panel["funding_rate"].fillna(0.0).astype(np.float32)
    panel["funding_last"] = panel.groupby("symbol", sort=False)["funding_rate"].transform(
        lambda s: s.replace(0.0, np.nan).ffill().fillna(0.0)
    ).astype(np.float32)

    panel = panel.merge(dvol_btc, on="ts_ms", how="left").merge(dvol_eth, on="ts_ms", how="left")
    panel = panel.sort_values(["symbol", "ts_ms"]).reset_index(drop=True)
    panel["dvol_btc"] = panel.groupby("symbol", sort=False)["dvol_btc"].ffill().fillna(60.0).astype(np.float32)
    panel["dvol_eth"] = panel.groupby("symbol", sort=False)["dvol_eth"].ffill().fillna(70.0).astype(np.float32)

    out_path = os.path.join(OUT_DIR, "crypto_18coins_1h_2021_2026.parquet")
    panel.to_parquet(out_path, index=False, compression="snappy")
    sz_mb = os.path.getsize(out_path) / (1024 * 1024)
    d0 = pd.to_datetime(panel["ts_ms"].min(), unit="ms", utc=True).strftime("%Y-%m-%d")
    d1 = pd.to_datetime(panel["ts_ms"].max(), unit="ms", utc=True).strftime("%Y-%m-%d")
    print(f"DONE in {time.time()-t0:.1f}s! Saved {out_path} ({sz_mb:.1f} MB, {len(panel):,} coin-hours, {panel['symbol'].nunique()} coins, {d0} .. {d1})")
    print("Bars per coin:", panel["symbol"].value_counts().sort_index().to_dict())


if __name__ == "__main__":
    main()
