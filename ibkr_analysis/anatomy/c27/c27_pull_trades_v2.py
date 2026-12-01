"""Cycle 27 stage 1 pull, parallel version (owner: "full download speed"). Same data, days, key handling and approved cap as v1.
Checks existing files (a file that does not open is treated as missing), prices every missing day first (free), refuses to start if
spent + remaining would cross US$9.17, records every request in ~/mm/gex/friend2_spend.json, then downloads with 8 threads.
Usage (train2, ~/mm/c27): DATABENTO_API_KEY=... python c27_pull_trades_v2.py"""
import os, json, threading, datetime as dt
from concurrent.futures import ThreadPoolExecutor, as_completed
import numpy as np, databento as db
from zoneinfo import ZoneInfo
APPROVED_USD = 9.17; NY = ZoneInfo("America/New_York"); UTC = ZoneInfo("UTC")
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "trades"); LEDGER = os.path.expanduser("~/mm/gex/friend2_spend.json")
Z = np.load(os.path.expanduser("~/mm/conf_v1/cycle22_modal/cycle8_data.npz"), allow_pickle=False)
DAYS = [str(d) for d in Z["dates"] if "2025-11-03" <= str(d) <= "2026-04-30"]
c = db.Historical(os.environ["DATABENTO_API_KEY"]); lock = threading.Lock()


def window(d):
    y, m, dd = map(int, d.split("-"))
    return (dt.datetime(y, m, dd, 9, 30, tzinfo=NY).astimezone(UTC).strftime("%Y-%m-%dT%H:%M"), dt.datetime(y, m, dd, 16, 0, tzinfo=NY).astimezone(UTC).strftime("%Y-%m-%dT%H:%M"))


def ok(f):
    try:
        return len(db.DBNStore.from_file(f).to_df()) > 1000
    except Exception:
        return False


L = json.load(open(LEDGER)); spent = sum(r["usd"] for r in L["requests"] if r["day"].startswith("c27 "))
todo = [d for d in DAYS if not (os.path.exists(os.path.join(OUT, f"{d}.dbn.zst")) and ok(os.path.join(OUT, f"{d}.dbn.zst")))]
costs = {d: c.metadata.get_cost(dataset="XNAS.ITCH", schema="trades", symbols=["SPY"], start=window(d)[0], end=window(d)[1]) for d in todo}
need = sum(costs.values())
print(f"{len(DAYS) - len(todo)} days already on disk; {len(todo)} to fetch for ${need:.4f}; spent so far ${spent:.4f}; approved ${APPROVED_USD}", flush=True)
if spent + need > APPROVED_USD + 1e-9:
    raise SystemExit(f"REFUSED: ${spent + need:.4f} would cross the approved ${APPROVED_USD}")


def fetch(d):
    a, b = window(d); f = os.path.join(OUT, f"{d}.dbn.zst")
    with lock:
        L = json.load(open(LEDGER)); L["total_usd"] += costs[d]
        L["requests"].append(dict(day=f"c27 {d} SPY XNAS trades", usd=costs[d], n=1, note="owner approved US$9.17 on 1 Dec 2026 (parallel pull)", at=dt.datetime.now().isoformat(timespec="seconds")))
        json.dump(L, open(LEDGER, "w"), indent=1)
    c.timeseries.get_range(dataset="XNAS.ITCH", schema="trades", symbols=["SPY"], start=a, end=b, path=f)
    return d, os.path.getsize(f) / 1e6


with ThreadPoolExecutor(8) as ex:
    for k, fu in enumerate(as_completed([ex.submit(fetch, d) for d in todo]), 1):
        try:
            d, mb = fu.result(); print(f"{k}/{len(todo)} {d} {mb:.1f} MB", flush=True)
        except Exception as e:
            print("FAILED", repr(e)[:200], flush=True)
bad = [d for d in DAYS if not ok(os.path.join(OUT, f"{d}.dbn.zst"))]
L = json.load(open(LEDGER)); print(f"DONE: {len(DAYS) - len(bad)} of {len(DAYS)} days good; c27 spend ${sum(r['usd'] for r in L['requests'] if r['day'].startswith('c27 ')):.4f}; bad {bad}", flush=True)
