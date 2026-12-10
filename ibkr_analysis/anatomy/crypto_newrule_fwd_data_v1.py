"""Forward data for PREREG_2026-12-07_crypto-newrule-forward-entries_v1.md (train2 ~/mm/crypto1s, next to fetch_1s_v1.py / fetch_1s_bulk_v1.py).
  python crypto_newrule_fwd_data_v1.py START END     (YYYY-MM-DD, END exclusive; complete UTC days only)
1 s klines per coin-day (bulk daily file, else the API) and 1-minute candles extended to END in m1/klines_{coin}USDT_1m_fwd{END}.parquet."""
import json, sys, time, urllib.request
from datetime import date, datetime, timezone, timedelta
import pandas as pd
import fetch_1s_bulk_v1 as Bk, fetch_1s_v1 as Ap
a, b = (date.fromisoformat(x) for x in sys.argv[1:3]); assert b <= datetime.now(timezone.utc).date(), "complete days only"
d = a
while d < b:
    for c in ("BTC", "ETH"):
        r = Bk.one((c, d))
        if r in ("missing", "failed"): r = Ap.one((c, d))
        print(c, d, r, flush=True)
    d += timedelta(days=1)
end = int(datetime(b.year, b.month, b.day, tzinfo=timezone.utc).timestamp())
for c in ("BTC", "ETH"):
    old = pd.read_parquet(f"{Ap.OUT}/m1/klines_{c}USDT_1m_to20261206.parquet"); s = int(old.ts.max()) + 60; rows = []
    while s < end:
        js = json.loads(urllib.request.urlopen(f"https://api.binance.com/api/v3/klines?symbol={c}USDT&interval=1m&startTime={s*1000}&limit=1000", timeout=30).read())
        if not js: break
        rows += [(int(r[0]) // 1000, *map(float, r[1:6]), int(r[8]), float(r[9])) for r in js if int(r[0]) // 1000 < end]
        s = int(js[-1][0]) // 1000 + 60; time.sleep(0.1)
    m = pd.concat([old, pd.DataFrame(rows, columns=old.columns)]).drop_duplicates("ts").sort_values("ts")
    m.to_parquet(f"{Ap.OUT}/m1/klines_{c}USDT_1m_fwd{b}.parquet"); print(c, "1m to", pd.to_datetime(m.ts.max(), unit="s"))
