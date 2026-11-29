"""
Key-free public market data feed for 4H Perpetual Futures klines & funding rates.
Primary: Binance USDT-M Futures public API (fapi.binance.com).
Fallback: Bybit v5 public linear API (api.bybit.com) if Binance is unavailable/geo-blocked.
"""
import json
import time
import urllib.request
import urllib.error
from typing import Dict, Tuple
import pandas as pd


USER_AGENT = "crypto-perp-cta/1.0"


def _http_get_json(url: str, timeout: int = 15):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _fetch_binance_4h(symbol: str, limit: int) -> Tuple[pd.DataFrame, float]:
    """Fetch closed 4H klines + latest 8H funding rate from Binance Futures public API."""
    # Request limit + 1 so we can safely drop the currently open (unclosed) bar
    url = f"https://fapi.binance.com/fapi/v1/klines?symbol={symbol}&interval=4h&limit={min(1500, limit + 1)}"
    raw = _http_get_json(url)
    now_ms = int(time.time() * 1000)

    rows = []
    for r in raw:
        open_ms = int(r[0])
        close_ms = int(r[6])
        if close_ms >= now_ms:
            continue  # Skip currently forming bar (strictly causal!)
        rows.append(
            {
                "ts": open_ms // 1000,
                "open": float(r[1]),
                "high": float(r[2]),
                "low": float(r[3]),
                "close": float(r[4]),
                "volume": float(r[5]),
            }
        )
    df = pd.DataFrame(rows).set_index("ts").sort_index()
    if len(df) > limit:
        df = df.iloc[-limit:]

    # Live 8H funding rate (per 8h; half applies per 4H bar)
    funding_8h = 0.0001  # default 0.01% per 8h (~10.95%/yr) if endpoint fails
    try:
        prem = _http_get_json(f"https://fapi.binance.com/fapi/v1/premiumIndex?symbol={symbol}")
        funding_8h = float(prem.get("lastFundingRate", 0.0001))
    except Exception:
        pass
    return df, funding_8h


def _fetch_bybit_4h(symbol: str, limit: int) -> Tuple[pd.DataFrame, float]:
    """Fallback: Fetch closed 4H klines + funding rate from Bybit v5 public linear API."""
    now_ms = int(time.time() * 1000)
    bar_ms = 4 * 3600 * 1000
    all_rows = []
    end_ms = now_ms
    # Bybit returns max 200 bars per call
    while len(all_rows) < limit + 2:
        url = (
            f"https://api.bybit.com/v5/market/kline?category=linear&symbol={symbol}"
            f"&interval=240&limit=200&end={end_ms}"
        )
        data = _http_get_json(url)
        lst = data.get("result", {}).get("list", [])
        if not lst:
            break
        for r in lst:
            open_ms = int(r[0])
            if open_ms + bar_ms > now_ms:
                continue  # Skip unclosed bar
            all_rows.append(
                {
                    "ts": open_ms // 1000,
                    "open": float(r[1]),
                    "high": float(r[2]),
                    "low": float(r[3]),
                    "close": float(r[4]),
                    "volume": float(r[5]),
                }
            )
        oldest_ms = int(lst[-1][0])
        if oldest_ms >= end_ms:
            break
        end_ms = oldest_ms - 1

    df = pd.DataFrame(all_rows).drop_duplicates("ts").set_index("ts").sort_index()
    if len(df) > limit:
        df = df.iloc[-limit:]

    funding_8h = 0.0001
    try:
        tick = _http_get_json(f"https://api.bybit.com/v5/market/tickers?category=linear&symbol={symbol}")
        tlist = tick.get("result", {}).get("list", [])
        if tlist:
            funding_8h = float(tlist[0].get("fundingRate", 0.0001))
    except Exception:
        pass
    return df, funding_8h


def fetch_4h_universe(
    symbols: Tuple[str, ...], limit: int = 480
) -> Tuple[Dict[str, pd.DataFrame], Dict[str, float], str]:
    """
    Fetch closed 4H klines and live 8H funding rates for all symbols.
    Returns: (bars_map, funding_8h_map, source_name)
    """
    bars_map: Dict[str, pd.DataFrame] = {}
    funding_map: Dict[str, float] = {}

    try:
        for sym in symbols:
            df, fr = _fetch_binance_4h(sym, limit)
            bars_map[sym] = df
            funding_map[sym] = fr
        return bars_map, funding_map, "binance_fapi"
    except Exception as e_bin:
        bars_map.clear()
        funding_map.clear()
        try:
            for sym in symbols:
                df, fr = _fetch_bybit_4h(sym, limit)
                bars_map[sym] = df
                funding_map[sym] = fr
            return bars_map, funding_map, "bybit_v5"
        except Exception as e_byb:
            raise RuntimeError(
                f"Both public feeds failed. Binance: {e_bin!r} | Bybit: {e_byb!r}"
            ) from e_byb
