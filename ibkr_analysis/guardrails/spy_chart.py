"""SPY 1-minute chart for the weekly check's FADE flag (PREREG_2026-11-27_owner-trades-chart-tags_v1.md, forward section).
Local files first (market_data/hf_spy_stock_1m.parquet, oos_2025_11 base + premarket), then Yahoo's free 1-minute chart (pre / post
market included, last ~29 days) cached in guardrails/spy_1m_cache.parquet so the history keeps growing. Only the ticker SPY is requested."""
import json
import os
import urllib.request

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); MD = os.path.join(os.path.dirname(os.path.dirname(HERE)), "market_data")
CACHE = os.path.join(HERE, "spy_1m_cache.parquet")
COLS = ["date", "minute", "open", "high", "low", "close", "volume"]


def _yahoo():
    now = int(pd.Timestamp.now("UTC").timestamp()); out = []
    for k in range(4):                                                 # 4 x 7 days (Yahoo serves 1-minute bars for ~30 days)
        p2 = now - k * 7 * 86400; p1 = p2 - 7 * 86400
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/SPY?interval=1m&includePrePost=true&period1={p1}&period2={p2}"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"}), timeout=60) as r:
                j = json.loads(r.read())["chart"]["result"][0]
        except Exception:  # noqa: BLE001  (no network: the check still runs on what is cached)
            continue
        q = j["indicators"]["quote"][0]; ts = pd.to_datetime(j.get("timestamp", []), unit="s", utc=True).tz_convert("America/New_York")
        out.append(pd.DataFrame(dict(date=ts.strftime("%Y-%m-%d"), minute=ts.hour * 60 + ts.minute, open=q["open"], high=q["high"], low=q["low"],
                                     close=q["close"], volume=q["volume"])))
    return pd.concat(out).dropna(subset=["open"]) if out else pd.DataFrame(columns=COLS)


def load():
    parts = []
    f = os.path.join(MD, "hf_spy_stock_1m.parquet")
    if os.path.exists(f):
        h = pd.read_parquet(f); ts = h.ts.dt.tz_convert("America/New_York")
        parts.append(pd.DataFrame(dict(date=ts.dt.strftime("%Y-%m-%d"), minute=ts.dt.hour * 60 + ts.dt.minute, open=h.open, high=h.high, low=h.low,
                                       close=h.close, volume=h.volume)).query("date < '2025-11-03'"))
    for sub in ("base", "premarket"):
        dd = os.path.join(MD, "oos_2025_11", sub)
        if os.path.isdir(dd):
            x = pd.concat([pd.read_parquet(os.path.join(dd, z)) for z in sorted(os.listdir(dd)) if z.endswith(".parquet")]).rename(columns=lambda c: c.replace("B_", ""))
            x = x.dropna(subset=["open"])
            if sub == "premarket":
                x = x[(x.minute < 570) | (x.minute >= 960)]
            parts.append(x[COLS])
    cache = pd.read_parquet(CACHE) if os.path.exists(CACHE) else pd.DataFrame(columns=COLS)
    y = _yahoo()
    if len(y):
        cache = pd.concat([cache, y]).drop_duplicates(["date", "minute"], keep="last"); cache.to_parquet(CACHE)
    parts.append(cache)
    M = pd.concat(parts); M["date"] = M.date.astype(str)
    return M.drop_duplicates(["date", "minute"], keep="first").sort_values(["date", "minute"]).reset_index(drop=True)


def fade_flags(entries):
    """entries: DataFrame with t (tz-aware), dr (+1 long call / -1 long put). Returns Series of True (fade) / False (not) / None (no chart).
    Fade = trade against the move since the reference (09:30 open in regular hours, last regular close otherwise) AND against the day's
    trend (VWAP since 09:30 in regular hours, last regular close otherwise); only bars completed before the entry minute."""
    M = load(); R = M[(M.minute >= 570) & (M.minute < 960)]; g = R.groupby("date"); DAY = pd.DataFrame(dict(c=g.close.last())); days = list(DAY.index)
    BYD = {d: x for d, x in M.groupby("date")}; out = []
    for r in entries.itertuples():
        ny = r.t.tz_convert("America/New_York"); d = ny.strftime("%Y-%m-%d"); em = ny.hour * 60 + ny.minute; x = BYD.get(d)
        if x is None or not r.dr:
            out.append(None); continue
        x = x[x.minute <= em - 1]
        if not len(x) or x.minute.iloc[-1] < em - 60:
            out.append(None); continue
        k = int(np.searchsorted(days, d))
        if k == 0:
            out.append(None); continue
        prev_c = DAY.c.iloc[k - 1]; px = x.close.iloc[-1]; rth = 570 <= em < 960
        if rth and (x.minute >= 570).any():
            y = x[x.minute >= 570]; ref = y.open.iloc[0]; vw = (((y.high + y.low + y.close) / 3) * y.volume).sum() / max(y.volume.sum(), 1); trend_up = px > vw
        else:
            ref = DAY.c.loc[d] if (em >= 960 and d in DAY.index) else prev_c; trend_up = px > prev_c
        mv_up = px > ref
        out.append(bool((mv_up != (r.dr > 0)) and (trend_up != (r.dr > 0))))
    return pd.Series(out, index=entries.index, dtype=object)
