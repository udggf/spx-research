"""PAID download (train2 ~/spxday): the plan_v1.json days (every SPXW same-day near-the-money contract, 09:30-16:00, cbbo-1m).
Free cost check before every request; the cost is reserved in spend.json BEFORE the paid call; hard cap MAX_USD for the whole pull."""
import json, os, sys
import pandas as pd, databento as db

MAX_USD = 1.20; HERE = os.path.expanduser("~/spxday"); OUT = os.path.join(HERE, "quotes"); os.makedirs(OUT, exist_ok=True)
C = db.Historical(open(os.path.expanduser("~/.databento_key")).read().strip())
plan = json.load(open(os.path.join(HERE, "plan_v1.json"))); LP = os.path.join(HERE, "spend.json")
L = json.load(open(LP)) if os.path.exists(LP) else dict(total_usd=0.0, n=0)
for p in plan:
    day = p["date"]; fn = os.path.join(OUT, f"{day}.parquet")
    if os.path.exists(fn):
        continue
    s = pd.Timestamp(f"{day} 09:30", tz="America/New_York").tz_convert("UTC"); e = pd.Timestamp(f"{day} 16:00", tz="America/New_York").tz_convert("UTC")
    res = C.symbology.resolve(dataset="OPRA.PILLAR", symbols=p["symbols"], stype_in="raw_symbol", stype_out="instrument_id", start_date=day,
                              end_date=(pd.Timestamp(day) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")).get("result", {})
    live = [z for z in p["symbols"] if z in res]
    if not live:
        pd.DataFrame().to_parquet(fn); continue
    kw = dict(dataset="OPRA.PILLAR", symbols=live, schema="cbbo-1m", stype_in="raw_symbol", start=s.isoformat(), end=e.isoformat())
    c = float(C.metadata.get_cost(**kw))
    if L["total_usd"] + c > MAX_USD:
        print(f"STOP before {day}: ${c:.5f} would cross the cap (${L['total_usd']:.4f} spent)", flush=True); break
    L["total_usd"] += c; L["n"] += 1; json.dump(L, open(LP, "w"))
    df = C.timeseries.get_range(**kw).to_df().reset_index()
    keep = [k for k in ("ts_recv", "symbol", "bid_px_00", "ask_px_00") if k in df.columns]
    df[keep].to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
    if L["n"] % 25 == 0:
        print(f"{day}: {len(live)} contracts, {len(df):,} rows, total ${L['total_usd']:.4f}", flush=True)
print(f"done: ${L['total_usd']:.4f} spent, {L['n']} requests", flush=True)
