"""Part AF download: daily OHLCV for index symbols from Yahoo's free chart API (train2 only). python fetch_indices_v1.py <out dir>"""
import json
import os
import sys
import time
import urllib.request

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); UA = {"User-Agent": "Mozilla/5.0 (research script)"}
for sym in ("^GSPC", "^N225", "^FTSE", "^GDAXI", "^HSI", "^AXJO"):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym.replace('^', '%5E')}?period1=-315619200&period2=1795000000&interval=1d"
    raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
    open(os.path.join(OUT, sym.strip("^") + ".json"), "wb").write(raw)
    r = json.loads(raw)["chart"]["result"][0]; print(sym, len(r["timestamp"]), "rows,", len(raw), "bytes", flush=True); time.sleep(2)
