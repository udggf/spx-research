"""SPY same-day calls / puts, strikes within +/- 2% of the 09:30 price, 09:30-16:00, every day of the owner SPY chain (no trade info)."""
import os, sys, pandas as pd, pyarrow.parquet as pq
CH = os.path.expanduser("~/mm/in/owner_spy_chain_20251103_20261030/options"); OUT = os.path.expanduser("~/exitq/spy0dte_atm2pct_v1.parquet")
S = pd.read_csv(os.path.expanduser("~/fwdD/data/SPY_daily_current.csv")); S["date"] = S.date.astype(str).str[:10]; OP = dict(zip(S.date, S.open))
parts = []
for f in sorted(os.listdir(CH)):
    day = f[:10]; o = OP.get(day)
    if o is None: continue
    t = pq.read_table(os.path.join(CH, f), columns=["symbol", "ts_recv", "bid_px_00", "ask_px_00"]).to_pandas()
    exp = pd.to_datetime("20" + t.symbol.str[6:12], format="%Y%m%d").dt.strftime("%Y-%m-%d"); t = t[exp == day]
    K = t.symbol.str[13:].astype(int) / 1000; t = t[(K >= 0.98 * o) & (K <= 1.02 * o)].copy(); t["K"] = K[t.index]; t["cp"] = t.symbol.str[12]
    ts = t.ts_recv.dt.tz_convert("America/New_York"); t["minute"] = ts.dt.hour * 60 + ts.dt.minute; t = t[(t.minute >= 570) & (t.minute < 960)]
    t = t.sort_values("ts_recv").groupby(["K", "cp", "minute"]).tail(1)
    parts.append(pd.DataFrame(dict(date=day, K=t.K.values, cp=t.cp.values, minute=t.minute.values, bid=t.bid_px_00.values, ask=t.ask_px_00.values)))
    print(day, len(parts[-1]), flush=True)
pd.concat(parts).to_parquet(OUT); print("done", sum(len(p) for p in parts))
