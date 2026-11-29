# SECOND friend account (owner 27 Nov 2026): key ~/.databento_key_friend2, ledger ~/mm/gex/friend2_spend.json, ceiling US$30. Planned: SPXW May 2022 - Mar 2023, --dry-run (free cost checks) first.
"""SPX / SPXW quotes (cbbo-1m) + open interest (statistics) from the FRIEND's Databento account. The owner confirmed in session
c51d1380 on 26 Nov 2026: "Yes, full plan, cap US$110" (friend agreed). Band = contracts expiring within 7 days at strikes within 5%
of SPX's 09:30 level (SPY 09:30 open x 10.05; 5-point grid; SPXW every weekday, SPX AM on the third Friday). Symbols are built from that
rule (a symbol that does not exist simply returns nothing and costs nothing).

ONE ledger shared with every pull on the friend's account: ~/mm/gex/friend2_spend.json, hard cap --cap (<= 110). FREE cost check per
request first; the cost is written to the ledger BEFORE the paid request and never refunded; a day already saved is never bought again;
a paid failure other than one retried gateway timeout stops the run. The key is read by friend_db_key_v1 and never printed.
train2: cd ~/mm/gex && nice -n 10 ~/mm/venv/bin/python -I -W ignore friend_spx_pull_v1.py <out dir> --from D --to D --cap 110 [--dry-run]"""
import json
import math
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import friend2_db_key_v1 as fk  # noqa: E402

A = sys.argv; OUT = A[1]; DRY = "--dry-run" in A
FROM, TO = A[A.index("--from") + 1], A[A.index("--to") + 1]
CAP_TOTAL = float(A[A.index("--cap") + 1]) if "--cap" in A else 0.0
MAX_REQ, CHUNK, RATIO = 0.40, 900, 10.05
if not DRY and not (0 < CAP_TOTAL <= 30.0):
    sys.exit("a paid run needs --cap between 0 and 30 (a paid run on the SECOND friend account also needs the owner yes on the amount)")
os.makedirs(OUT, exist_ok=True)
LED = os.path.expanduser("~/mm/gex/friend2_spend.json")
LOG = open(os.path.join(OUT, "dry.log" if DRY else "pull.log"), "a")


def P(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


# SPY 09:30 open: lockbox build to 2025-10-31, then the spot saved with the owner's SPY open-interest pull
spy = {}
for y in range(2022, 2026):
    b = pd.read_parquet(os.path.expanduser(f"~/mm/in/lockbox_build/base/{y}.parquet"), columns=["date", "minute", "B_open"])
    b = b[(b.minute == 570) & b.B_open.notna()]; spy.update({str(d)[:10]: float(v) for d, v in zip(b.date, b.B_open)})
OID = os.path.expanduser("~/mm/gex/oi")
for f in sorted(os.listdir(OID)):
    if f.endswith(".parquet") and f[:10] not in spy:
        s = pd.read_parquet(os.path.join(OID, f), columns=["spot_open"]).spot_open
        if len(s) and np.isfinite(s.iloc[0]):
            spy[f[:10]] = float(s.iloc[0])
# after the last saved SPY open: moomoo 1-minute SPY (time_key = bar END, NY time; the 09:30-09:31 bar is stamped 09:31:00)
MM = os.path.expanduser("~/mm/in/moomoo/1m/SPY")
for f in sorted(os.listdir(MM)):
    if f.endswith(".parquet") and f >= "2026-10":
        m = pd.read_parquet(os.path.join(MM, f), columns=["time_key", "open"])
        m = m[m.time_key.astype(str).str.endswith(" 09:31:00")]
        for t, o in zip(m.time_key.astype(str), m.open):
            if t[:10] not in spy and np.isfinite(o):
                spy[t[:10]] = float(o)
days = sorted(d for d in spy if FROM <= d <= TO)
TRADING = set(spy)
LAST_KNOWN = max(spy)
HOLIDAYS = {"2026-11-26"}   # Thanksgiving; 27 Nov is a half day with expiries (a symbol that does not exist costs nothing)   # beyond the SPY data's end: US market closed


def is_trading(e):
    k = e.strftime("%Y-%m-%d")
    return (k in TRADING) if k <= LAST_KNOWN else (e.weekday() < 5 and k not in HOLIDAYS)


def band(day):
    S = spy[day] * RATIO; d0 = pd.Timestamp(day); out = []
    for k in range(8):
        e = d0 + pd.Timedelta(days=k)
        if e.weekday() >= 5 or not is_trading(e):
            continue
        for K in range(int(S * 0.95 // 5 * 5), int(S * 1.05) + 5, 5):
            for r in "CP":
                out.append(f"SPXW  {e:%y%m%d}{r}{K * 1000:08d}")
                if e.weekday() == 4 and 15 <= e.day <= 21:
                    out.append(f"SPX   {e:%y%m%d}{r}{K * 1000:08d}")
    return S, out


L = json.load(open(LED)) if os.path.exists(LED) else dict(total_usd=0.0, requests=[])
assert isinstance(L.get("total_usd"), (int, float)) and math.isfinite(L["total_usd"]) and isinstance(L.get("requests"), list), "ledger damaged"
import databento as db  # noqa: E402

client = db.Historical(fk.load_key()); est = 0.0


import threading  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
LOCK = threading.Lock(); STOP = threading.Event()


def reserve(tag, cost, n, note=""):
  with LOCK:
    if L["total_usd"] + cost > CAP_TOTAL + 1e-9:
        return False
    L["total_usd"] += cost; L["requests"].append(dict(day=tag, usd=cost, n=n, note=note, at=time.strftime("%Y-%m-%dT%H:%M:%S")))
    json.dump(L, open(LED + ".tmp", "w"), indent=1); os.replace(LED + ".tmp", LED)          # written BEFORE the paid request
    return True


def cost_of(kw):
    for a in range(4):
        try:
            return float(client.metadata.get_cost(**kw))
        except Exception as ex:  # noqa: BLE001
            if "422" in str(ex) and "symbology" in str(ex):
                P("  no symbol in this batch exists (422): nothing to buy"); return 0.0
            P("  cost check retry", str(ex)[:80]); time.sleep(20)
    raise RuntimeError("cost check failed 4 times")


TRANSIENT = ("504", "502", "503", "timed out", "ended prematurely", "error streaming", "connection")


def get(kw, tag, cost, n):
    for attempt in (1, 2, 3):                                  # each retry is charged to the ledger again
        if attempt > 1 and not reserve(tag, cost, n, "retry after a network error"):
            raise RuntimeError("retry would pass the cap")
        try:
            return client.timeseries.get_range(**kw).to_df().reset_index()
        except Exception as ex:  # noqa: BLE001
            msg = str(ex)[:150]
            if attempt < 3 and any(x in msg.lower() for x in TRANSIENT):
                P(tag, f"network error ({msg}); retry in 60 s"); time.sleep(60); continue
            raise RuntimeError(f"paid request FAILED ({msg})")


def job(day, sch, f, S, nsym, reqs):
    """fetch the already-reserved chunks of one day and schema, then save; any failure stops the whole run."""
    parts = []
    for kw, c, tag in reqs:
        if STOP.is_set():
            break
        try:
            df = get(kw, tag, c, len(kw["symbols"]))
        except RuntimeError as ex:
            P(tag, f"{ex}: STOP"); STOP.set(); break
        if sch == "cbbo-1m" and len(df):
            df = df[["ts_recv", "symbol", "bid_px_00", "ask_px_00", "bid_sz_00", "ask_sz_00"]].copy()
            for col in ("bid_px_00", "ask_px_00"):
                df[col] = df[col].astype("float32")
        parts.append(df)
    if len(parts) < len(reqs):
        if parts:                                                         # already paid: keep what arrived
            pd.concat(parts, ignore_index=True).to_parquet(f.replace(".parquet", ".partial.parquet"), index=False)
        return
    df = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()
    if sch == "cbbo-1m" and len(df):
        df["symbol"] = df.symbol.astype(str).astype("category")
    df["spx_est_open"] = S
    df.to_parquet(f + ".tmp", index=False, compression="zstd"); os.replace(f + ".tmp", f)
    P(day, f"{sch}: {len(df)} rows, {nsym} symbols asked; ledger ${L['total_usd']:.4f}")


pool = ThreadPoolExecutor(4); futs = []
for day in days:
    if STOP.is_set():
        break
    fs, fq = os.path.join(OUT, f"{day}.stats.parquet"), os.path.join(OUT, f"{day}.cbbo.parquet")
    if os.path.exists(fs) and os.path.exists(fq):
        continue
    S, syms = band(day); d0 = pd.Timestamp(day)
    end = (d0 + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    q0 = (pd.Timestamp(f"{day} 09:25", tz="America/New_York")).tz_convert("UTC").isoformat()     # quotes: regular hours only
    q1 = (pd.Timestamp(f"{day} 16:05", tz="America/New_York")).tz_convert("UTC").isoformat()
    for sch, f in (("statistics", fs), ("cbbo-1m", fq)):
        if os.path.exists(f) or STOP.is_set():
            continue
        reqs = []
        for i in range(0, len(syms), CHUNK):
            kw = dict(dataset="OPRA.PILLAR", symbols=syms[i:i + CHUNK], schema=sch, stype_in="raw_symbol",
                      start=(day if sch == "statistics" else q0), end=(end if sch == "statistics" else q1))
            c = cost_of(kw); est += c; tag = f"{day} SPX {sch} {i // CHUNK}"
            if DRY or c == 0:
                continue
            if c > MAX_REQ:
                P(tag, f"cost ${c:.4f} above the per-request cap: STOP"); STOP.set(); break
            if not reserve(tag, c, len(kw["symbols"])):
                P(tag, f"would pass ${CAP_TOTAL}: STOP"); STOP.set(); break
            reqs.append((kw, c, tag))
        if DRY or STOP.is_set():
            continue
        futs.append(pool.submit(job, day, sch, f, S, len(syms), reqs))
        while sum(not x.done() for x in futs) >= 4:
            time.sleep(1)
    if DRY:
        P(day, f"{len(syms)} symbols (SPX ~{S:.0f}); running estimate ${est:.2f}")
pool.shutdown(wait=True)
P(("DRY RUN estimate" if DRY else "ledger total"), f"${(est if DRY else L['total_usd']):.4f}" + ("" if DRY else f" of ${CAP_TOTAL}"))
