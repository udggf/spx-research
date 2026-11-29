"""Combine the per-day Databento cbbo-1m files of the Dip-buy calls v2.0 trades into one table (date, minute, symbol, bid, ask).
Runs on train2. A Databento cbbo-1m row stamped HH:MM is the consolidated quote at HH:MM:00 (the END of the minute that began one minute
earlier). Here `minute` = minute of the day of the 1-minute BAR that the quote closes: minute 570 = the quote at 09:31:00 = the end of
the 09:30 bar. So a row (date, minute m) is the market at the END of SPY bar m of the minute panel. Range 570..958 (the 15:59 bar's
closing quote, stamped 16:00, is outside the pull).
python -I spy_intraday_combine_v1.py <dir with YYYY-MM-DD.parquet> <plan json> <out parquet>"""
import glob, json, os, sys
import pandas as pd

D, PLAN, OUT = sys.argv[1:4]
plan = json.load(open(PLAN)); want = {p["date"]: set(p["symbols"]) for p in plan["plan"]}
parts, missing, short = [], [], []
for dt in sorted(want):
    f = os.path.join(D, f"{dt}.parquet")
    if not os.path.exists(f):
        missing.append(dt); continue
    x = pd.read_parquet(f).reset_index()
    ts = pd.to_datetime(x["ts_recv"], utc=True).dt.tz_convert("America/New_York")
    y = pd.DataFrame(dict(date=ts.dt.strftime("%Y-%m-%d"), minute=(ts.dt.hour * 60 + ts.dt.minute - 1).astype("int16"), symbol=x["symbol"].astype(str),
                          bid=x["bid_px_00"].astype(float), ask=x["ask_px_00"].astype(float)))
    assert (y.date == dt).all(), dt
    y = y[y.symbol.isin(want[dt])]
    for s in want[dt]:
        k = int((y.symbol == s).sum())
        if k < 300:
            short.append((dt, s, k))
    parts.append(y)
T = pd.concat(parts, ignore_index=True).drop_duplicates(["date", "minute", "symbol"], keep="last").sort_values(["symbol", "date", "minute"]).reset_index(drop=True)
T.to_parquet(OUT, index=False)
print(f"rows {len(T)}, days {T.date.nunique()} of {len(want)}, symbols {T.symbol.nunique()}, minute {T.minute.min()}..{T.minute.max()}")
print(f"bid NaN {int(T.bid.isna().sum())}, bid<=0 {int((T.bid <= 0).sum())}, ask<bid {int((T.ask < T.bid).sum())}")
print("missing days:", missing)
print("contract-days with < 300 rows:", short)
