#!/usr/bin/env python3
"""Per event: SPY quotes and trades from 20 s before the touch minute to 10 s after it (no outcome, nothing later). Files are named by moment (date_minute_side). Resumable.
Usage: qr_download_train2_v1.py dev|sealed [max_events]   (sealed only after qr_out/FROZEN.json exists)"""
import os, sys, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import alp_lib as A
OUT = os.path.join(HERE, "qr_out"); SH = os.path.join(OUT, "sec"); os.makedirs(SH, exist_ok=True); W = sys.argv[1]; assert W in ("dev", "sealed")
if W == "sealed": assert os.path.exists(os.path.join(OUT, "FROZEN.json"))
E = pd.read_csv(os.path.join(OUT, f"events_{W}_v2.csv")); assert W == "sealed" or int(E["di"].max()) <= 20230703; NY = "America/New_York"; BAD = set("CHNMPQRTUVWZ47")                                       # same rule for regular trades as in the inputs script
nm = lambda di, m, s: os.path.join(SH, f"{di}_{m:03d}_{'u' if s > 0 else 'd'}.npz")  # noqa: E731


def one(e):
    di, m, s, lv = e; f = nm(di, m, s)
    if os.path.exists(f): return 0
    t1 = pd.Timestamp(f"{di//10000}-{di//100%100:02d}-{di%100:02d}", tz=NY) + pd.Timedelta(minutes=int(m)); a, b = t1 - pd.Timedelta(seconds=80), t1 + pd.Timedelta(seconds=10)   # the touch minute is (m-1, m]
    iso = lambda t: t.tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%SZ")  # noqa: E731
    tr, _ = A.get("SPY", iso(a), iso(b), "trades"); ts = lambda x: (pd.to_datetime([v["t"] for v in x], utc=True, format="ISO8601").tz_convert(NY) - a).total_seconds().to_numpy() if x else np.zeros(0)  # noqa: E731
    tt = ts(tr); tp0 = np.array([v["p"] for v in tr], float); gd = np.array([not (set("".join(v.get("c") or [])) & BAD) for v in tr], bool) if tr else np.zeros(0, bool)
    h = np.where(gd & (tt >= 20) & (tt < 80) & (s * (tp0 - lv) >= -1e-4))[0]                    # the touch second, found from the trades; quotes are fetched only around it
    q = A.get("SPY", iso(a + pd.Timedelta(seconds=float(np.floor(tt[h[0]])) - 24)), iso(a + pd.Timedelta(seconds=float(np.ceil(tt[h[0]])) + 9)))[0] if len(h) else []
    t = ts(q); g = lambda k, x=q: np.array([v[k] for v in x], float)  # noqa: E731
    if len(t): assert (np.diff(t) >= -1e-6).all(), "quotes out of order"
    if len(tt): assert (np.diff(tt) >= -1e-6).all(), "trades out of order"
    np.savez_compressed(f + ".tmp.npz", t=t.astype(np.float64), bp=g("bp"), ap=g("ap"), bs=g("bs"), as_=g("as"), tt=tt, tp=g("p", tr), tv=g("s", tr), cond=np.array(["".join(v.get("c") or []) for v in tr]), di=di, m=m, side=s, level=lv); os.replace(f + ".tmp.npz", f); return 1


ev = list(zip(E["di"], E["m"], E["side"], E["price"])); ev = ev[: int(sys.argv[2])] if len(sys.argv) > 2 else ev; t0 = time.time(); n = err = 0
with ThreadPoolExecutor(14) as ex:
    for k, fu in enumerate([ex.submit(one, e) for e in ev]):
        try: n += fu.result()
        except Exception as x:  # noqa: BLE001
            err += 1; print("err", k, type(x).__name__, str(x)[:120], flush=True)
        if k % 200 == 0: print(k, "of", len(ev), "events", n, "new", err, "errors", round(time.time() - t0), "s", flush=True)
print("QR_DL_END", n, "errors", err)
