"""train2: cut same-day option quotes around each (date, minute) for PREREG_2026-11-27_owner-calls-real-options_v1 (no directions here).
SPY (<= 2023-12-31): ~/mm/in/opra_0dte/<date>.parquet, strikes within 1.5% of the SPY close of bar t-1 (clean 1m file).
SPX (>= 2024-01-01): ~/mm/gex/friend_spx/<date>.cbbo.parquet, same-day SPXW, strikes within 1.5% of SPY close x 10.05.
Minutes t-1 .. t+62 (New York). Output: extract_quotes_spxdesk_v1.parquet (id, und, symbol, right, K, minute, bid, ask) + coverage log."""
import json, os
import pandas as pd
H = os.path.expanduser("~")
L = json.load(open("moments_dates_spxdesk.json"))
spy = pd.read_parquet(f"{H}/mm/efeat/hf_spy_stock_1m_clean.parquet"); ny = spy.ts.dt.tz_convert("America/New_York")
spy = pd.DataFrame(dict(date=ny.dt.strftime("%Y-%m-%d"), m=ny.dt.hour * 60 + ny.dt.minute, c=spy.close.values)).set_index(["date", "m"]).c
out = []
for x in L:
    d, t = x["date"], x["t"]; s0 = x["s0"]
    if s0 is None: print(x["id"], d, "no SPY price"); continue
    if False:
        f = f"{H}/mm/in/opra_0dte/{d}.parquet"; und = "SPY"; S = s0
        if not os.path.exists(f): print(x["id"], d, "no SPY same-day options (not an expiry day)"); continue
        q = pd.read_parquet(f).reset_index(); ts = pd.to_datetime(q.ts_recv)
    else:
        f = f"{H}/mm/gex/friend_spx/{d}.cbbo.parquet"; und = "SPX"; S = s0 * 10.05
        if not os.path.exists(f): f = f"{H}/mm/gex/friend2_spx/{d}.cbbo.parquet"
        if not os.path.exists(f): print(x["id"], d, "no SPX file"); continue
        q = pd.read_parquet(f); ts = pd.to_datetime(q.ts_recv)
        exp = d[2:4] + d[5:7] + d[8:10]; sy = q.symbol.astype(str); q = q[(sy.str[:4] == "SPXW") & (sy.str[6:12] == exp)]; ts = ts[q.index]
    ny = ts.dt.tz_convert("America/New_York"); q = q.assign(minute=(ny.dt.hour * 60 + ny.dt.minute).values)
    sy = q.symbol.astype(str); q = q.assign(right=sy.str[12].values, K=sy.str[13:].astype(int).values / 1000)
    q = q[(q.minute >= t - 1) & (q.minute <= 960) & ((q.K / S - 1).abs() <= 0.015)]
    out.append(pd.DataFrame(dict(id=x["id"], und=und, symbol=sy[q.index].values, right=q.right.values, K=q.K.values, minute=q.minute.values,
                                 bid=q.bid_px_00.astype(float).values, ask=q.ask_px_00.astype(float).values, s0=s0)))
    print(x["id"], d, und, len(q), "rows")
pd.concat(out, ignore_index=True).to_parquet("extract_quotes_spxdesk_v1.parquet", index=False)
