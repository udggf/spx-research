# FREE cost quote only (metadata.get_cost spends nothing). No data is requested. The key comes from the environment and is never printed.
import os, sys, glob, datetime as dt
import pandas as pd
import databento as db

key = os.environ.get("DATABENTO_API_KEY")
if not key:
    sys.exit("no key in the environment")
c = db.Historical(key)
DS = "OPRA.PILLAR"
try:
    r = c.metadata.get_dataset_range(dataset=DS); print("dataset range:", {k: str(v)[:10] for k, v in r.items() if k in ("start", "end")})
except Exception as e:
    print("range error:", str(e)[:200])
try:
    print("schemas:", c.metadata.list_schemas(dataset=DS))
except Exception as e:
    print("schemas error:", str(e)[:200])

# Sample days across the years we would need (2022 to Oct 2025). SPY price near the open from the minute files on this server.
MM = os.path.expanduser("~/mm/in/moomoo/1m/SPY")
def spy_open(day):
    f = os.path.join(MM, day[:7] + ".parquet"); d = pd.read_parquet(f, columns=["time_key", "close"])
    d = d[d["time_key"].astype(str).str.startswith(day)]
    return float(d["close"].iloc[5]) if len(d) > 10 else None
def next_trading_day(day):
    t = dt.date.fromisoformat(day) + dt.timedelta(days=1)
    while True:
        px = spy_open(t.isoformat()) if os.path.exists(os.path.join(MM, t.isoformat()[:7] + ".parquet")) else None
        if px: return t.isoformat()
        t += dt.timedelta(days=1)
def occ(root, exp, cp, k):
    return "%-6s%s%s%08d" % (root, exp[2:4] + exp[5:7] + exp[8:10], cp, int(round(k * 1000)))
tot_t, tot_f, n = 0.0, 0.0, 0
for day in ("2022-06-15", "2023-06-14", "2024-06-12", "2025-06-18"):
    px = spy_open(day); nd = next_trading_day(day); atm = round(px)
    syms = [occ("SPY", e, cp, atm + j) for e in (day, nd) for cp in ("C", "P") for j in range(-10, 11)]
    start = day + "T13:30:00"; end = day + "T20:00:00"
    for schema in ("cbbo-1m",):
        try:
            ct = c.metadata.get_cost(dataset=DS, symbols=syms, stype_in="raw_symbol", schema=schema, start=start, end=end)
            try:
                cf = c.metadata.get_cost(dataset=DS, symbols=["SPY.OPT"], stype_in="parent", schema=schema, start=start, end=end)
            except Exception as e:
                cf = float("nan"); print("  full-chain quote error:", str(e)[:160])
            print("%s %s: SPY %.0f | 0DTE+1DTE, 21 strikes each side, calls+puts (%d contracts): US$%.4f a day | whole SPY chain: US$%.2f a day" % (day, schema, px, len(syms), ct, cf))
            tot_t += ct; tot_f += (cf if cf == cf else 0.0); n += 1
        except Exception as e:
            print(day, schema, "quote error:", str(e)[:200])
if n:
    days = 962
    print("ESTIMATE for 2022-01 to 2025-10 (%d trading days): targeted contracts about US$%.2f | whole chain about US$%.0f" % (days, tot_t / n * days, tot_f / n * days))
