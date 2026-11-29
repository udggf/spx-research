"""SPY open interest pull (owner "approved", 26 Nov 2026; PREREG_2026-11-26_spy-gex-intraday_v1.md). Databento OPRA.PILLAR `statistics`
for SPY contracts expiring within 7 days at strikes within 5% of SPY's first regular-hours quote, 2025-11-03 .. 2026-10-29.
Own ledger <out>/spend.json: hard cap US$13.00 in total, US$0.10 a request; a FREE cost check for each day first; the cost is written to the
ledger BEFORE each paid request and never refunded; a day already saved is never bought again; any paid failure stops the run.
The key is read by the reviewed loader in ~/fwdQ/fwd_realquotes_v1.py and never printed.
train2:  nice -n 10 ~/mm/venv/bin/python -I spy_oi_pull_v1.py <out dir> [--dry-run]"""
import json, math, os, sys, time
import numpy as np, pandas as pd, pyarrow.parquet as pq, pyarrow.compute as pc

OUT = sys.argv[1]; DRY = "--dry-run" in sys.argv[2:]; os.makedirs(OUT, exist_ok=True)
CH = os.path.expanduser("~/mm/in/owner_spy_chain_20251103_20261030")
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "fwdQ"))
import fwd_realquotes_v1 as base  # noqa: E402
CAP_TOTAL, MAX_REQ = 13.00, 0.10
LED = os.path.join(OUT, "spend.json"); LOG = open(os.path.join(OUT, "pull.log"), "a")


def P(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def spot_open(day):
    s = day.replace("-", "")
    for p in ("raw/spy", "raw/20251101/spy"):
        f = os.path.join(CH, p, f"equs-mini-{s}.bbo-1s.csv.zst")
        if os.path.exists(f):
            for q in pd.read_csv(f, compression="zstd", usecols=["ts_recv", "bid_px_00", "ask_px_00"], chunksize=20000):   # rows are in time order
                t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert("America/New_York"); m = t.dt.hour * 60 + t.dt.minute
                q = q[(m >= 570) & (q.bid_px_00 > 0) & (q.ask_px_00 >= q.bid_px_00)]
                if len(q):
                    return float((q.bid_px_00.iloc[0] + q.ask_px_00.iloc[0]) / 2)
            return np.nan
    return np.nan


L = json.load(open(LED)) if os.path.exists(LED) else dict(total_usd=0.0, requests=[])
assert isinstance(L.get("total_usd"), (int, float)) and math.isfinite(L["total_usd"]) and isinstance(L.get("requests"), list), "ledger damaged"
days = sorted(f[:10] for f in os.listdir(os.path.join(CH, "options")) if f.endswith(".parquet") and f[:10] <= "2026-10-29")
import databento as db  # noqa: E402
client = db.Historical(base.load_key())
est_total = 0.0
import threading
from concurrent.futures import ThreadPoolExecutor
LOCK = threading.Lock(); STOPPED = threading.Event()


def reserve(day, cost, n, note):
    with LOCK:
        if L["total_usd"] + cost > CAP_TOTAL:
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
            if attempt == 1 and ("504" in msg or "timed out" in msg.lower() or "502" in msg or "503" in msg):
                P(day, f"gateway timeout ({msg}); one retry in 30 s"); time.sleep(30); continue
            P(day, f"paid request FAILED ({msg}): STOP"); STOPPED.set(); return
    df["spot_open"] = S; df.to_parquet(f + ".tmp", index=False); os.replace(f + ".tmp", f)
    P(day, f"saved {len(df)} rows ({int((df.stat_type == 9).sum())} open-interest rows, {n} contracts); ledger ${L['total_usd']:.4f}")


pool = ThreadPoolExecutor(4); futs = []
for day in days:
    if STOPPED.is_set():
        break
    f = os.path.join(OUT, f"{day}.parquet")
    if os.path.exists(f):
        continue
    S = spot_open(day)
    if not np.isfinite(S):
        P(day, "no SPY open quote: skipped"); continue
    syms = pd.Series(pc.unique(pq.read_table(os.path.join(CH, "options", f"{day}.parquet"), columns=["symbol"])["symbol"]).to_pylist())
    exp = pd.to_datetime("20" + syms.str[6:12], format="%Y%m%d"); K = syms.str[13:21].astype(int) / 1000
    pick = syms[(exp >= pd.Timestamp(day)) & (exp <= pd.Timestamp(day) + pd.Timedelta(days=7)) & ((K / S - 1).abs() <= 0.05)].tolist()
    end = (pd.Timestamp(day) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    kw = dict(dataset="OPRA.PILLAR", symbols=pick, schema="statistics", stype_in="raw_symbol", start=day, end=end)
    cost = float(client.metadata.get_cost(**kw)); est_total += cost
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
P(("DRY RUN estimate" if DRY else "ledger total"), f"${(est_total if DRY else L['total_usd']):.4f} of ${CAP_TOTAL}")
