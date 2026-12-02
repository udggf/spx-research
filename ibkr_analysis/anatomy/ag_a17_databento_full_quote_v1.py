#!/usr/bin/env python3
"""FREE full-range cost quote (`ag_a17_databento_full_quote_v1.py`): `metadata.get_cost` only, no data is requested, nothing is spent.
What would be pulled: OPRA.PILLAR `cbbo-1m` (best bid / ask by minute), SPY calls and puts expiring the same day (0DTE) and the
next trading day (1DTE), 21 strikes around the price near the open (the 09:36 close, so the strike list uses nothing later),
regular session 09:30-16:00 New York, every trading day 3 Jan 2022 to 31 Oct 2025. The key comes from the environment and is never printed.
Writes `a17_fwd/databento_full_quote.json` with the per-day cost and the total."""
import glob, json, os, sys, time
import pandas as pd
import databento as db

key = os.environ.get("DATABENTO_API_KEY")
if not key:
    sys.exit("no key in the environment")
c = db.Historical(key)
MM = os.path.expanduser("~/mm"); OUT = os.path.join(MM, "ag_work", "a17_fwd", "databento_full_quote.json")
fs = [f for f in sorted(glob.glob(os.path.join(MM, "in", "moomoo", "1m", "SPY", "*.parquet"))) if "2022-01" <= os.path.basename(f)[:7] <= "2025-10"]
raw = pd.concat([pd.read_parquet(f, columns=["time_key", "close"]) for f in fs], ignore_index=True)
raw["time_key"] = raw["time_key"].astype(str); raw["date"] = raw["time_key"].str[:10]
px = raw[raw["time_key"].str[11:] == "09:36:00"].drop_duplicates("date").set_index("date")["close"]
days = sorted(px.index)


def occ(exp, cp, k):
    return "%-6s%s%s%08d" % ("SPY", exp[2:4] + exp[5:7] + exp[8:10], cp, int(round(k * 1000)))


per_day, total, errs = {}, 0.0, []
for i, day in enumerate(days[:-1]):
    nd = days[i + 1]; atm = round(float(px[day]))
    syms = [occ(e, cp, atm + j) for e in (day, nd) for cp in ("C", "P") for j in range(-10, 11)]
    s = pd.Timestamp(day + " 09:30", tz="America/New_York").tz_convert("UTC"); e = pd.Timestamp(day + " 16:00", tz="America/New_York").tz_convert("UTC")
    for attempt in range(3):
        try:
            cost = float(c.metadata.get_cost(dataset="OPRA.PILLAR", symbols=syms, stype_in="raw_symbol", schema="cbbo-1m", start=s.strftime("%Y-%m-%dT%H:%M:%S"), end=e.strftime("%Y-%m-%dT%H:%M:%S")))
            per_day[day] = cost; total += cost; break
        except Exception as ex:
            if attempt == 2: errs.append((day, str(ex)[:120]))
            time.sleep(2)
    if i % 100 == 0:
        print(i, day, round(total, 4), flush=True)
json.dump({"dataset": "OPRA.PILLAR", "schema": "cbbo-1m", "first_day": days[0], "last_day": days[-2], "days_quoted": len(per_day), "days_failed": len(errs),
           "total_usd": round(total, 4), "largest_day_usd": round(max(per_day.values()), 4), "errors": errs[:10], "per_day": per_day}, open(OUT, "w"))
print("FULL QUOTE: %d days, total US$%.4f, largest day US$%.4f, failed days %d" % (len(per_day), total, max(per_day.values()), len(errs)), flush=True)
