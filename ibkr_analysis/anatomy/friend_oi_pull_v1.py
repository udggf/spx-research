"""SPY open interest from the FRIEND's Databento account (owner 26 Nov 2026, relayed: "do b + latest spx year"; spend only after
the owner confirms the amount in the session that runs this). OPRA.PILLAR `statistics` for SPY contracts expiring within 7 days
at strikes within 5% of SPY's 09:30 open, 2022-09-12 .. 2025-10-31 (the year after that is already bought, ~/mm/gex/oi).
Contracts per day = the band contracts that traded that day in the owner's 1-minute trade bars (~/mm/in/hf_spy_options).

Own ledger <out>/spend.json, separate from every other pull; hard cap CAP_TOTAL for this script; a FREE cost check per day first;
the cost is written to the ledger BEFORE each paid request and never refunded; a day already saved is never bought again;
any paid failure other than one retried gateway timeout stops the run. The key is read by friend_db_key_v1 and never printed.
train2:  cd ~/mm/gex && nice -n 10 ~/mm/venv/bin/python -I friend_oi_pull_v1.py <out dir> --cap <usd> [--dry-run]"""
import json
import math
import os
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import pyarrow.dataset as ds

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import friend_db_key_v1 as fk  # noqa: E402

OUT = sys.argv[1]; DRY = "--dry-run" in sys.argv
CAP_TOTAL = float(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 0.0
MAX_REQ = 0.25
START, END = "2022-09-12", "2025-10-31"
os.makedirs(OUT, exist_ok=True)
HF = os.path.expanduser("~/mm/in/hf_spy_options")
BASE = os.path.expanduser("~/mm/in/lockbox_build/base")
LED = os.path.expanduser("~/mm/gex/friend_spend.json")   # ONE ledger for every pull on the friend's account (cap shared)
LOG = open(os.path.join(OUT, "pull.log" if not DRY else "dry.log"), "a")


def P(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


if not DRY and not (0 < CAP_TOTAL <= 110.0):
    sys.exit("a paid run needs --cap between 0 and 110 (the owner's ceiling for the friend's account)")

# SPY 09:30 open per day (lockbox build, bar minute 570 = 09:30-09:31)
opens = {}
for y in range(2022, 2026):
    b = pd.read_parquet(os.path.join(BASE, f"{y}.parquet"), columns=["date", "minute", "B_open"])
    b = b[(b.minute == 570) & b.B_open.notna()]
    opens.update({str(d)[:10]: float(v) for d, v in zip(b.date, b.B_open)})
days = sorted(d for d in opens if START <= d <= END)

hf = ds.dataset([os.path.join(HF, f) for f in sorted(os.listdir(HF)) if f.endswith(".parquet")], format="parquet")


def occ(exp, right, k):
    return f"SPY   {pd.Timestamp(exp):%y%m%d}{right}{int(round(k * 1000)):08d}"


def band(day):
    S = opens[day]; d0 = pd.Timestamp(day)
    t = hf.to_table(columns=["ts", "expiry", "right", "strike"],
                    filter=(ds.field("expiry") >= d0.date()) & (ds.field("expiry") <= (d0 + pd.Timedelta(days=7)).date())
                    & (ds.field("ts") >= pd.Timestamp(day, tz="America/New_York").tz_convert("UTC"))
                    & (ds.field("ts") < (pd.Timestamp(day, tz="America/New_York") + pd.Timedelta(days=1)).tz_convert("UTC"))).to_pandas()
    t = t[(t.strike / S - 1).abs() <= 0.05].drop_duplicates(["expiry", "right", "strike"])
    return S, sorted(occ(e, r, k) for e, r, k in zip(t.expiry, t.right, t.strike))


L = json.load(open(LED)) if os.path.exists(LED) else dict(total_usd=0.0, requests=[])
assert isinstance(L.get("total_usd"), (int, float)) and math.isfinite(L["total_usd"]) and isinstance(L.get("requests"), list), "ledger damaged"
import databento as db  # noqa: E402

client = db.Historical(fk.load_key())
LOCK = threading.Lock(); STOPPED = threading.Event(); est_total = 0.0


def reserve(day, cost, n, note):
    with LOCK:
        if L["total_usd"] + cost > CAP_TOTAL + 1e-9:
            return False
        L["total_usd"] += cost; L["requests"].append(dict(day=day, usd=cost, n=n, note=note, at=time.strftime("%Y-%m-%dT%H:%M:%S")))
        json.dump(L, open(LED + ".tmp", "w"), indent=1); os.replace(LED + ".tmp", LED)        # written BEFORE the paid request
        return True


def fetch(day, kw, cost, n, S):
    f = os.path.join(OUT, f"{day}.parquet")
    for attempt in (1, 2):
        if STOPPED.is_set():
            return
        if attempt == 2 and not reserve(day, cost, n, "retry after a gateway timeout"):
            P(day, "retry would pass the cap: STOP"); STOPPED.set(); return
        try:
            df = client.timeseries.get_range(**kw).to_df().reset_index(); break
        except Exception as ex:  # noqa: BLE001
            msg = str(ex)[:150]
            if attempt == 1 and any(x in msg.lower() for x in ("504", "502", "503", "timed out")):
                P(day, f"gateway timeout ({msg}); one retry in 30 s"); time.sleep(30); continue
            P(day, f"paid request FAILED ({msg}): STOP"); STOPPED.set(); return
    df["spot_open"] = S; df.to_parquet(f + ".tmp", index=False); os.replace(f + ".tmp", f)
    P(day, f"saved {len(df)} rows ({int((df.stat_type == 9).sum())} open-interest rows, {n} contracts); ledger ${L['total_usd']:.4f}")


pool = ThreadPoolExecutor(4); futs = []
for day in days:
    if STOPPED.is_set():
        break
    if os.path.exists(os.path.join(OUT, f"{day}.parquet")):
        continue
    S, pick = band(day)
    if not pick:
        P(day, "no band contracts traded: skipped"); continue
    end = (pd.Timestamp(day) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    kw = dict(dataset="OPRA.PILLAR", symbols=pick, schema="statistics", stype_in="raw_symbol", start=day, end=end)
    cost = None
    for _a in range(4):                                          # free cost check: retry server timeouts
        try:
            cost = float(client.metadata.get_cost(**kw)); break
        except Exception as ex:  # noqa: BLE001
            P(day, f"cost check retry ({str(ex)[:60]})"); time.sleep(20)
    if cost is None:
        P(day, "cost check failed 4 times: STOP"); break
    est_total += cost
    if DRY:
        P(day, f"{len(pick)} contracts (SPY {S:.2f}), cost ${cost:.4f}, running estimate ${est_total:.2f}"); continue
    if cost > MAX_REQ:
        P(day, f"cost ${cost:.4f} above the per-request cap: STOP"); break
    if not reserve(day, cost, len(pick), ""):
        P(day, f"would pass ${CAP_TOTAL}: STOP"); break
    futs.append(pool.submit(fetch, day, kw, cost, len(pick), S))
    while sum(not x.done() for x in futs) >= 4:
        time.sleep(1)
pool.shutdown(wait=True)
P(("DRY RUN estimate" if DRY else "ledger total"), f"${(est_total if DRY else L['total_usd']):.4f}" + ("" if DRY else f" of ${CAP_TOTAL}"))
