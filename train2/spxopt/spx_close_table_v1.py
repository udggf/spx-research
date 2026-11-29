"""train2: turn the Databento SPX cbbo-1m day files into one closing-quote table (Part AO).
python -I spx_close_table_v1.py <in dir with YYYY-MM-DD.parquet> <out parquet>
Closing quote of a contract on a day = its last row stamped before 16:00 New York (13:00 on early-close days: simply the last row).
Columns out: date, root, expiry, right, strike, bid, ask, ts (NY).
"""
import glob
import os
import sys

import pandas as pd

IN, OUT = sys.argv[1], sys.argv[2]
rows, bad = [], 0
files = sorted(f for f in glob.glob(os.path.join(IN, "????-??-??.parquet")))
for f in files:
    day = os.path.basename(f)[:10]
    df = pd.read_parquet(f)
    if not len(df):
        bad += 1; continue
    df = df.reset_index()                                     # ts_recv is the index in Databento's to_df(); keep the time zone
    df["ts"] = pd.to_datetime(df["ts_recv"], utc=True).dt.tz_convert("America/New_York")
    df = df[df.ts.dt.strftime("%Y-%m-%d") == day]
    df = df[df.ts.dt.strftime("%H:%M") < "16:00"]
    df = df.sort_values("ts").groupby("symbol", as_index=False).tail(1)
    s = df.symbol.str
    out = pd.DataFrame(dict(date=day, root=s[:6].str.strip(), expiry="20" + s[6:8] + "-" + s[8:10] + "-" + s[10:12], right=s[12:13],
                            strike=s[13:21].astype(int) / 1000.0, bid=df.bid_px_00.astype(float).values, ask=df.ask_px_00.astype(float).values,
                            ts=df.ts.dt.strftime("%H:%M").values))
    rows.append(out)
T = pd.concat(rows, ignore_index=True)
T.to_parquet(OUT)
print(f"{len(files)} day files ({bad} empty) -> {len(T):,} closing quotes, {T.date.nunique()} days, roots {sorted(T.root.unique())}, "
      f"last-quote minute counts {T.ts.value_counts().head(3).to_dict()} -> {OUT}", flush=True)
