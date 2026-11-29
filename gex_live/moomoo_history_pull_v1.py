"""Package moomoo price history (owner 26 Nov 2026: "take what you can take and package"). READ-ONLY quote context; no orders.
1-minute bars, unadjusted, extended hours (04:00-20:00 New York), from the first available month (2018-2019) to the last completed day; plus daily
bars from 2010 both unadjusted and forward-adjusted. 20 tickers (uses 20 of the account's 100 history tickers per 30 days).
Resumable: one parquet per ticker per month; a month already saved is not requested again (except the current, incomplete month).
Out: D:\\0dte\\market_data\\moomoo\\{1m\\<T>\\<YYYY-MM>.parquet, daily\\<T>_{none,qfq}.parquet, manifest.csv, README.txt}
Run:  D:\\0dte\\gex_live\\venv\\Scripts\\python.exe D:\\0dte\\gex_live\\moomoo_history_pull_v1.py"""
import datetime as dt, hashlib, os, sys, time
import pandas as pd
from moomoo import OpenQuoteContext, RET_OK, KLType, AuType

OUT = r"D:\0dte\market_data\moomoo"; os.makedirs(os.path.join(OUT, "1m"), exist_ok=True); os.makedirs(os.path.join(OUT, "daily"), exist_ok=True)
TICKERS = ["SPY", "QQQ", "IWM", "DIA", "AAPL", "MSFT", "GOOGL", "AMZN", "NVDA", "META", "TSLA", "TLT", "HYG", "GLD", "SMH", "XLF", "XLK", "XLE", "VXX"]
TICKERS += ["UVXY"]
LAST_DAY = sys.argv[1] if len(sys.argv) > 1 else "2026-11-25"           # last completed US session before this run
FIRST_MONTH = "2018-01"; LOG = os.path.join(OUT, "pull.log"); GAP = 0.55


def log(m):
    s = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {m}"; print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(s + "\n")


q = OpenQuoteContext(host="127.0.0.1", port=11111); last = [0.0]


def kl(code, start, end, ktype, autype, ext):
    rows, key, tries = [], None, 0
    while True:
        w = last[0] + GAP - time.time()
        if w > 0:
            time.sleep(w)
        last[0] = time.time()
        ret, df, key2 = q.request_history_kline(code, start=start, end=end, ktype=ktype, autype=autype, max_count=1000, page_req_key=key, extended_time=ext)
        if ret != RET_OK:
            msg = str(df)
            if ("frequen" in msg.lower() or "too many" in msg.lower() or "limit" in msg.lower()) and tries < 8:
                tries += 1; log(f"{code} {start}: rate limited ({msg[:80]}), wait 30 s"); time.sleep(30); continue
            raise RuntimeError(f"{code} {start}..{end}: {msg[:200]}")
        rows.append(df); tries = 0
        if not key2:
            break
        key = key2
    return pd.concat(rows, ignore_index=True) if rows else pd.DataFrame()


def months(a, b):
    p = pd.Period(a, "M")
    while p <= pd.Period(b[:7], "M"):
        yield p; p += 1


try:
    r, d = q.get_history_kl_quota(get_detail=False); log(f"start; history quota used / left: {d}; last day {LAST_DAY}")
    for t in TICKERS:
        code = "US." + t
        for au, nm in ((AuType.NONE, "none"), (AuType.QFQ, "qfq")):
            f = os.path.join(OUT, "daily", f"{t}_{nm}.parquet")
            if not os.path.exists(f):
                df = kl(code, "2010-01-01", LAST_DAY, KLType.K_DAY, au, False); df.to_parquet(f, index=False); log(f"{t} daily {nm}: {len(df)} rows")
        tdir = os.path.join(OUT, "1m", t); os.makedirs(tdir, exist_ok=True); started = False
        for p in months(FIRST_MONTH, LAST_DAY):
            f = os.path.join(tdir, f"{p}.parquet"); s = max(p.start_time.strftime("%Y-%m-%d"), "2018-01-01"); e = min(p.end_time.strftime("%Y-%m-%d"), LAST_DAY)
            if os.path.exists(f) and e < LAST_DAY:
                started = True; continue
            df = kl(code, s, e, KLType.K_1M, AuType.NONE, True)
            if len(df) == 0 and not started:
                continue                                                 # before the first available month
            started = True
            df.to_parquet(f + ".tmp", index=False); os.replace(f + ".tmp", f)
            log(f"{t} 1m {p}: {len(df)} rows ({df.time_key.iloc[0] if len(df) else '-'} .. {df.time_key.iloc[-1] if len(df) else '-'})")
    # manifest
    rows = []
    for root, _, files in os.walk(OUT):
        for fn in files:
            if fn.endswith(".parquet"):
                p_ = os.path.join(root, fn); n = len(pd.read_parquet(p_, columns=["time_key"]))
                rows.append(dict(path=os.path.relpath(p_, OUT), rows=n, bytes=os.path.getsize(p_), sha256=hashlib.sha256(open(p_, "rb").read()).hexdigest()))
    pd.DataFrame(rows).sort_values("path").to_csv(os.path.join(OUT, "manifest.csv"), index=False)
    r, d = q.get_history_kl_quota(get_detail=False); log(f"done; {len(rows)} files; history quota used / left: {d}")
finally:
    q.close()
