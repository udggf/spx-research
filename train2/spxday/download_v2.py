"""PAID download v2 (train2 ~/spxday): same as v1, 4 days at a time. Same plan, same cap ($1.20 for the whole pull, v1 spend included),
cost reserved under a lock BEFORE each paid call; days already on disk are skipped."""
import json, os, threading
from concurrent.futures import ThreadPoolExecutor
import pandas as pd, databento as db

MAX_USD = 1.20; HERE = os.path.expanduser("~/spxday"); OUT = os.path.join(HERE, "quotes"); LP = os.path.join(HERE, "spend.json")
KEY = open(os.path.expanduser("~/.databento_key")).read().strip(); plan = json.load(open(os.path.join(HERE, "plan_v1.json")))
L = json.load(open(LP)) if os.path.exists(LP) else dict(total_usd=0.0, n=0); lock = threading.Lock(); st = dict(stop=False); tl = threading.local()
todo = [p for p in plan if not os.path.exists(os.path.join(OUT, f"{p['date']}.parquet"))]
print(f"{len(plan) - len(todo)} days on disk, {len(todo)} to go, spent so far ${L['total_usd']:.4f}", flush=True)


def one(p):
    if st["stop"]:
        return
    if not hasattr(tl, "c"):
        tl.c = db.Historical(KEY)
    C = tl.c; day = p["date"]; fn = os.path.join(OUT, f"{day}.parquet")
    s = pd.Timestamp(f"{day} 09:30", tz="America/New_York").tz_convert("UTC"); e = pd.Timestamp(f"{day} 16:00", tz="America/New_York").tz_convert("UTC")
    try:
        res = C.symbology.resolve(dataset="OPRA.PILLAR", symbols=p["symbols"], stype_in="raw_symbol", stype_out="instrument_id", start_date=day,
                                  end_date=(pd.Timestamp(day) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")).get("result", {})
        live = [z for z in p["symbols"] if z in res]
        if not live:
            pd.DataFrame().to_parquet(fn); return
        kw = dict(dataset="OPRA.PILLAR", symbols=live, schema="cbbo-1m", stype_in="raw_symbol", start=s.isoformat(), end=e.isoformat())
        c = float(C.metadata.get_cost(**kw))
        with lock:
            if st["stop"] or L["total_usd"] + c > MAX_USD:
                st["stop"] = True; print(f"STOP before {day}: cap", flush=True); return
            L["total_usd"] += c; L["n"] += 1; json.dump(L, open(LP, "w"))
        df = C.timeseries.get_range(**kw).to_df().reset_index()
        df[[k for k in ("ts_recv", "symbol", "bid_px_00", "ask_px_00") if k in df.columns]].to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
    except Exception as ex:  # noqa: BLE001
        print(f"{day}: ERROR {ex!r}"[:200], flush=True)


with ThreadPoolExecutor(max_workers=4) as ex:
    list(ex.map(one, todo))
print(f"done: ${L['total_usd']:.4f} spent, {L['n']} requests", flush=True)
