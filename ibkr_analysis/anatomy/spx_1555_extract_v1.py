"""train2 (Part AP): (1) SPY 15:55 snapshot per day from 1-minute bars; (2) SPX option quotes as of 15:55 from the Part AO day files.
python -I spx_1555_extract_v1.py <spy 1m parquet> <spx day-file dir> <out spy csv> <out spx parquet>
SPY: open = 09:30 bar open; high / low = over bars 09:30..15:54; p1555 = close of the bar starting 15:54.
SPX: per contract, the last row stamped at or before 15:55 New York.
"""
import glob
import os
import sys

import pandas as pd

SPY1M, IN, OUT_SPY, OUT_SPX = sys.argv[1:5]
B = pd.read_parquet(SPY1M, columns=["ts", "open", "high", "low", "close"])
t = pd.to_datetime(B.ts, utc=True).dt.tz_convert("America/New_York")
B = B.assign(day=t.dt.strftime("%Y-%m-%d"), hm=t.dt.strftime("%H:%M"))
B = B[(B.hm >= "09:30") & (B.hm <= "15:54")]
g = B.groupby("day")
S = pd.DataFrame(dict(open=g.open.first(), high=g.high.max(), low=g.low.min(), p1555=g.close.last(), last_hm=g.hm.last(), bars=g.size()))
S.to_csv(OUT_SPY)
print(f"SPY: {len(S)} days {S.index.min()}..{S.index.max()}; days whose last bar is not 15:54: {(S.last_hm != '15:54').sum()}", flush=True)

rows = []
for f in sorted(glob.glob(os.path.join(IN, "????-??-??.parquet"))):
    day = os.path.basename(f)[:10]
    df = pd.read_parquet(f)
    if not len(df):
        continue
    df = df.reset_index()
    df["ts"] = pd.to_datetime(df["ts_recv"], utc=True).dt.tz_convert("America/New_York")
    df = df[(df.ts.dt.strftime("%Y-%m-%d") == day) & (df.ts.dt.strftime("%H:%M") <= "15:55")]
    df = df.sort_values("ts").groupby("symbol", as_index=False).tail(1)
    s = df.symbol.str
    rows.append(pd.DataFrame(dict(date=day, root=s[:6].str.strip(), expiry="20" + s[6:8] + "-" + s[8:10] + "-" + s[10:12], right=s[12:13],
                                  strike=s[13:21].astype(int) / 1000.0, bid=df.bid_px_00.astype(float).values, ask=df.ask_px_00.astype(float).values,
                                  ts=df.ts.dt.strftime("%H:%M").values)))
T = pd.concat(rows, ignore_index=True)
T.to_parquet(OUT_SPX)
print(f"SPX 15:55: {len(T):,} quotes, {T.date.nunique()} days, quote minute counts {T.ts.value_counts().head(3).to_dict()}", flush=True)
