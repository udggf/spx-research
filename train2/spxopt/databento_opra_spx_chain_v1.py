"""Databento OPRA pull of the WHOLE SPX + SPXW option chain (calls and puts, every strike and expiry) at the CLOSE, every trading day
2014-2025: one 1-minute consolidated bid / ask snapshot per contract a day (cbbo-1m, the 15:59-16:00 NY minute; 12:59-13:00 on early-close
days). Owner 25 Nov 2026: "i do have 30 for you to spare" -> this pull's default cap US$25 (the dip-buy pull is capped at US$3 apart).

Run on train2 only. Key: DATABENTO_API_KEY or the private file ~/.databento_key (never printed).
python -I databento_opra_spx_chain_v1.py --gspc ~/fwdD/hist/GSPC.json --out-dir ~/spxopt/chain --estimate-only
python -I databento_opra_spx_chain_v1.py --gspc ~/fwdD/hist/GSPC.json --out-dir ~/spxopt/chain --download --confirm-spend --max-usd 25
Before each paid request: a free cost check, reserved against the cap under a lock; the request that would cross the cap is never sent.
"""
import argparse
import json
import os
import sys
import threading
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd

DATASET, SCHEMA, PARENTS = "OPRA.PILLAR", "cbbo-1m", ["SPX.OPT", "SPXW.OPT"]
HARD_END_UTC = pd.Timestamp("2026-01-01T00:00:00Z")
KEYFILE = os.path.expanduser("~/.databento_key")


def load_key():
    key = os.environ.get("DATABENTO_API_KEY", "").strip()
    if key:
        return key
    if not os.path.exists(KEYFILE):
        sys.exit(f"No key: DATABENTO_API_KEY is not set and {KEYFILE} does not exist.")
    if os.stat(KEYFILE).st_mode & 0o077:
        sys.exit(f"{KEYFILE} is readable by others; run: chmod 600 {KEYFILE}")
    key = open(KEYFILE).read().strip()
    if not key:
        sys.exit(f"{KEYFILE} is empty.")
    return key


def window(day, hhmm):
    s = pd.Timestamp(f"{day} {hhmm}", tz="America/New_York").tz_convert("UTC")
    e = s + pd.Timedelta(minutes=1)
    assert e <= HARD_END_UTC
    return s.isoformat(), e.isoformat()


def trading_days(gspc, lo, hi):
    g = json.load(open(os.path.expanduser(gspc)))["chart"]["result"][0]
    d = pd.to_datetime(g["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d")
    return sorted(x for x in set(d) if lo <= x <= hi)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--gspc", required=True); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--from", dest="lo", default="2014-01-02"); ap.add_argument("--to", dest="hi", default="2025-12-31")
    ap.add_argument("--max-usd", type=float, default=25.0); ap.add_argument("--sample", type=int, default=24); ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--estimate-only", action="store_true"); ap.add_argument("--download", action="store_true"); ap.add_argument("--confirm-spend", action="store_true")
    a = ap.parse_args()
    import databento as db  # noqa: E402
    key = load_key(); os.makedirs(a.out_dir, exist_ok=True)
    days = trading_days(a.gspc, a.lo, a.hi); client = db.Historical(key)
    print(f"{len(days)} trading days {days[0]} .. {days[-1]}", flush=True)
    idx = np.linspace(0, len(days) - 1, min(a.sample, len(days))).round().astype(int)
    cs = []
    for i in idx:
        s, e = window(days[i], "15:59")
        c = float(client.metadata.get_cost(dataset=DATASET, symbols=PARENTS, schema=SCHEMA, stype_in="parent", start=s, end=e)); cs.append(c)
        print(f"   cost check {days[i]}: ${c:.5f}", flush=True)
    # cost grows over time (more strikes / expiries): estimate per year from the samples by linear interpolation over the day index
    est = float(np.interp(np.arange(len(days)), idx, cs).sum())
    print(f"estimate: ~${est:.2f} for {len(days)} days (cap ${a.max_usd:.2f})", flush=True)
    json.dump(dict(days=len(days), sample_days=[days[i] for i in idx], sample_usd=cs, total_usd=round(est, 2), cap=a.max_usd),
              open(os.path.join(a.out_dir, "estimate.json"), "w"), indent=1)
    if not a.download:
        print("estimate only - nothing downloaded", flush=True); return
    if not a.confirm_spend:
        sys.exit("--download needs --confirm-spend")
    if est > a.max_usd:
        sys.exit(f"estimate ${est:.2f} is above the cap ${a.max_usd:.2f}: nothing downloaded")
    lock = threading.Lock(); tl = threading.local(); st = dict(spent=0.0, ok=0, err=0, stop=False)
    todo = [x for x in days if not os.path.exists(os.path.join(a.out_dir, f"{x}.parquet"))]
    print(f"{len(days) - len(todo)} days on disk; {len(todo)} to download with {a.workers} workers", flush=True)

    def get(cl, day, hhmm):
        s, e = window(day, hhmm)
        kw = dict(dataset=DATASET, symbols=PARENTS, schema=SCHEMA, stype_in="parent", start=s, end=e)
        c = float(cl.metadata.get_cost(**kw))
        with lock:
            if st["stop"]:
                return None
            if st["spent"] + c > a.max_usd:
                st["stop"] = True; print(f"STOP before {day}: ${c:.4f} would cross the cap (${st['spent']:.2f} so far)", flush=True); return None
            st["spent"] += c
        data = cl.timeseries.get_range(**kw)
        raw = os.path.join(a.out_dir, f"{day}_{hhmm.replace(':', '')}.dbn.zst"); data.to_file(raw + ".tmp"); os.replace(raw + ".tmp", raw)
        return data.to_df()

    def one(day):
        if st["stop"]:
            return
        try:
            if not hasattr(tl, "c"):
                tl.c = db.Historical(key)
            df = get(tl.c, day, "15:59")
            if df is not None and not len(df):                       # early-close day (13:00)
                df = get(tl.c, day, "12:59")
            if df is None:
                return
            fn = os.path.join(a.out_dir, f"{day}.parquet"); df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
            with lock:
                st["ok"] += 1
                if st["ok"] % 25 == 0 or st["ok"] < 5:
                    print(f"{day}: {len(df):,} contracts (total ~${st['spent']:.3f}, {st['ok']} days)", flush=True)
        except Exception as exc:  # noqa: BLE001
            with lock:
                st["err"] += 1; print(f"{day}: ERROR {exc!r}"[:400], flush=True)
                if st["err"] >= 25:
                    st["stop"] = True; print("STOP: 25 errors - nothing more is requested", flush=True)

    with ThreadPoolExecutor(max_workers=max(1, a.workers)) as ex:
        list(ex.map(one, todo))
    print(f"done: {st['ok']} days saved, {st['err']} errors (re-run to retry), ~${st['spent']:.3f} estimated spend", flush=True)


if __name__ == "__main__":
    main()
