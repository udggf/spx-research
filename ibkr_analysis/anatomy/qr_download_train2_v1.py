#!/usr/bin/env python3
"""Downloads, per event, SPY quotes and trades from 20 s before the touch minute to 10 s after it and keeps compact 1-second summaries (no outcome, no later data).
Development events only. Resumable; at most ~180 requests a minute. Usage: qr_download_train2_v1.py [max_events]"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import alp_lib as A
OUT = os.path.join(HERE, "qr_out"); SH = os.path.join(OUT, "sec"); os.makedirs(SH, exist_ok=True)
E = pd.read_csv(os.path.join(OUT, "events_dev_v1.csv")); assert int(E["di"].max()) <= 20230703
NY = "America/New_York"


def one(e):
    i, di, m, s, lv = e; f = os.path.join(SH, f"{i:05d}.npz")
    if os.path.exists(f): return 0
    t1 = pd.Timestamp(f"{di//10000}-{di//100%100:02d}-{di%100:02d}", tz=NY) + pd.Timedelta(minutes=int(m)); a, b = t1 - pd.Timedelta(seconds=80), t1 + pd.Timedelta(seconds=10)   # the touch minute is (m-1, m]
    iso = lambda t: t.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
    q, n1 = A.get("SPY", iso(a), iso(b)); tr, n2 = A.get("SPY", iso(a), iso(b), "trades")
    if not q: np.savez_compressed(f, empty=1); return 1
    t = (pd.to_datetime([x["t"] for x in q], utc=True, format="ISO8601").tz_convert(NY) - a).total_seconds().to_numpy(); bp, ap, bs, as_ = [np.array([x[k] for x in q], float) for k in ("bp", "ap", "bs", "as")]
    ok = (bp > 0) & (ap > 0) & (ap >= bp) & (ap - bp < 0.5); t, bp, ap, bs, as_ = t[ok], bp[ok], ap[ok], bs[ok], as_[ok]
    tt = (pd.to_datetime([x["t"] for x in tr], utc=True, format="ISO8601").tz_convert(NY) - a).total_seconds().to_numpy() if tr else np.zeros(0); tp = np.array([x["p"] for x in tr], float); tv = np.array([x["s"] for x in tr], float)
    np.savez_compressed(f, t=t.astype(np.float32), bp=bp.astype(np.float32), ap=ap.astype(np.float32), bs=bs.astype(np.float32), as_=as_.astype(np.float32), tt=tt.astype(np.float32), tp=tp.astype(np.float32), tv=tv.astype(np.float32), di=di, m=m, side=s, level=lv)
    return 1


ev = list(zip(range(len(E)), E["di"], E["m"], E["side"], E["price"])); ev = ev[: int(sys.argv[1])] if len(sys.argv) > 1 else ev; done = t0 = time.time(); n = err = 0
with ThreadPoolExecutor(6) as ex:
    for k, fu in enumerate([ex.submit(one, e) for e in ev]):
        try: n += fu.result()
        except Exception as x:  # noqa: BLE001
            err += 1; print("err", k, type(x).__name__, str(x)[:120], flush=True)
        if k % 200 == 0: print(k, "events", n, "new", err, "errors", round(time.time() - t0), "s", flush=True)
print("QR_DL_END", n, "errors", err)
