#!/usr/bin/env python3
"""PAID pull for PREREG_2026-12-08_busy-hour-buy-next-expiry-call_v1.md. Owner: "Approved 50 dollars" (8 Dec 2026); own cap MAX_USD below.
Whole SPY chain (parent symbol), cbbo-1m, only the stamps t..t+3 and t+61..t+64 of each trade in hbq_trades_v1.csv.
Modes: estimate (free: prices every request, buys nothing) | pull. The key is loaded by friend2_db_key_v1.load_key() and never printed."""
import fcntl, json, os, sys, time
import pandas as pd
import databento as db
MAX_USD = 5.0; MM = os.path.expanduser("~/mm"); sys.path.insert(0, os.path.join(MM, "gex")); HERE = os.path.dirname(os.path.abspath(__file__))
from friend2_db_key_v1 import load_key
OUT = os.path.join(MM, "in", "opra_spy_nextexp_busy"); F2 = os.path.join(MM, "gex", "friend2_spend.json"); LP = os.path.join(OUT, "spend.json"); MODE = sys.argv[1] if len(sys.argv) > 1 else ""


def f2_add(entry):
    with open(F2 + ".lock", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); L = json.load(open(F2)); L.setdefault("requests", []).append(entry); L["total_usd"] = float(L.get("total_usd", 0.0)) + entry["usd"]
        with open(F2 + ".tmp", "w") as fh: json.dump(L, fh, indent=1)
        os.replace(F2 + ".tmp", F2)


def windows(day, ts):
    out = []
    for t in ts:
        for a, b in ((t, t + 3), (t + 61, t + 64)):
            s = pd.Timestamp(day) + pd.Timedelta(minutes=a) - pd.Timedelta(seconds=30); e = pd.Timestamp(day) + pd.Timedelta(minutes=b) + pd.Timedelta(seconds=30)
            out.append((s.tz_localize("America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S"), e.tz_localize("America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")))
    return out


if __name__ == "__main__":
    assert MODE in ("estimate", "pull"); T = pd.read_csv(os.path.join(HERE, "hbq_trades_v1.csv"), usecols=["d", "t", "ds"]); assert len(T) == 200 and T.d.max() <= 20231229 and not T.ds.str.startswith("2021").any()
    assert isinstance(json.load(open(F2))["requests"], list); os.makedirs(OUT, exist_ok=True); L = json.load(open(LP)) if os.path.exists(LP) else dict(total_usd=0.0, n=0); cl = db.Historical(load_key()); est = 0.0; failed = {}
    for day, g in T.groupby("ds"):
        fn = os.path.join(OUT, day + ".parquet")
        if os.path.exists(fn): continue
        parts = []; bad = False
        for s, e in windows(day, sorted(g.t.astype(int))):
            kw = dict(dataset="OPRA.PILLAR", symbols=["SPY.OPT"], stype_in="parent", schema="cbbo-1m", start=s, end=e)
            try:
                c = float(cl.metadata.get_cost(**kw)); est += c
                if MODE == "estimate": continue
                if L["total_usd"] + c > MAX_USD: print("STOP at %s: US$%.4f would cross the cap (US$%.4f reserved)" % (day, c, L["total_usd"]), flush=True); json.dump(dict(failed=failed), open(os.path.join(OUT, "pull_report.json"), "w")); sys.exit(0)
                L["total_usd"] += c; L["n"] += 1; json.dump(L, open(LP, "w")); f2_add(dict(day="%s spy chain cbbo-1m %s..%s" % (day, s[11:], e[11:]), usd=c, n=1, note="hbn_pull_train2_v1", at=time.strftime("%Y-%m-%dT%H:%M:%S")))
                if c > 0: parts.append(cl.timeseries.get_range(**kw).to_df().reset_index()[["ts_recv", "symbol", "bid_px_00", "ask_px_00"]])
            except Exception as exc:
                failed[day] = "%s: %s" % (type(exc).__name__, str(exc)[:160]); print("FAILED", day, failed[day], flush=True); bad = True; break
        if MODE == "pull" and not bad and parts:
            pd.concat(parts, ignore_index=True).to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
    json.dump(dict(failed=failed), open(os.path.join(OUT, "pull_report.json"), "w"))
    print("%s: requests priced US$%.4f | reserved so far US$%.4f in %d requests | days failed %d | files %d" % (MODE, est, L["total_usd"], L["n"], len(failed), len([f for f in os.listdir(OUT) if f.endswith(".parquet")])), flush=True)
