#!/usr/bin/env python3
"""Option-chain data pull (`ag_oc1_databento_pull_train2_v1.py`), PAID: owner "Yes" on 2 Dec 2026 to US$4.36 (exact free quote US$4.3579).
Exactly what `ag_a17_databento_full_quote_v1.py` quoted, nothing wider:
  OPRA.PILLAR `cbbo-1m` (best bid / ask by minute), SPY calls and puts expiring the same day (0DTE) and the next trading
  day (1DTE), 21 strikes around the 09:36 close (so the strike list uses nothing later in the day), 09:30-16:00 New York,
  every trading day 3 Jan 2022 to 30 Oct 2025 (961 days). Nothing after 31 Oct 2025 is requested.
Spend control:
  - hard cap MAX_USD = 4.36 for the whole pull; each request is priced (free) and reserved in `spend.json` and in the second
    friend's shared ledger BEFORE the paid call; a reservation is never refunded;
  - a failed day is logged and not retried in the same run; a rerun skips days already on disk and stops at the cap.
The key comes from the environment (DATABENTO_API_KEY) and is never printed, logged or stored.
Output: `~/mm/in/opra_spy_01dte_cbbo1m/<day>.parquet` (a row is the quote at the END of its minute)."""
import fcntl, glob, json, os, sys, time
import pandas as pd
import databento as db

MAX_USD = 4.36
MM = os.path.expanduser("~/mm")
OUT = os.path.join(MM, "in", "opra_spy_01dte_cbbo1m")
F2LEDGER = os.path.join(MM, "gex", "friend2_spend.json")
QUOTE = os.path.join(MM, "ag_work", "a17_fwd", "databento_full_quote.json")


def f2_add(entry):
    """Add one request to the second friend's shared ledger: locked read-modify-write, then an atomic replace."""
    with open(F2LEDGER + ".lock", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        L = json.load(open(F2LEDGER)) if os.path.exists(F2LEDGER) else dict(total_usd=0.0, requests=[])
        L.setdefault("requests", []).append(entry); L["total_usd"] = float(L.get("total_usd", 0.0)) + entry["usd"]
        with open(F2LEDGER + ".tmp", "w") as fh:
            json.dump(L, fh, indent=1)
        os.replace(F2LEDGER + ".tmp", F2LEDGER)


def occ(exp, cp, k):
    return "%-6s%s%s%08d" % ("SPY", exp[2:4] + exp[5:7] + exp[8:10], cp, int(round(k * 1000)))


def main():
    key = os.environ.get("DATABENTO_API_KEY")
    if not key:
        sys.exit("no key in the environment")
    try:
        assert isinstance(json.load(open(F2LEDGER))["requests"], list)
    except Exception as exc:
        sys.exit("friend2 ledger unreadable (%s): nothing reserved or bought" % type(exc).__name__)
    quoted = json.load(open(QUOTE))["per_day"]
    fs = [f for f in sorted(glob.glob(os.path.join(MM, "in", "moomoo", "1m", "SPY", "*.parquet"))) if "2022-01" <= os.path.basename(f)[:7] <= "2025-10"]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "close"]) for f in fs], ignore_index=True)
    raw["time_key"] = raw["time_key"].astype(str); raw["date"] = raw["time_key"].str[:10]
    px = raw[raw["time_key"].str[11:] == "09:36:00"].drop_duplicates("date").set_index("date")["close"]
    days = sorted(px.index)
    assert days[:-1] == sorted(quoted), "the day list differs from the quoted one"
    os.makedirs(OUT, exist_ok=True)
    LP = os.path.join(OUT, "spend.json"); L = json.load(open(LP)) if os.path.exists(LP) else dict(total_usd=0.0, n=0)
    failed, nodata = {}, []
    cl = db.Historical(key)
    for i, day in enumerate(days[:-1]):
        fn = os.path.join(OUT, day + ".parquet")
        if os.path.exists(fn):
            continue
        nd = days[i + 1]; atm = round(float(px[day]))
        syms = [occ(e, cp, atm + j) for e in (day, nd) for cp in ("C", "P") for j in range(-10, 11)]
        s = pd.Timestamp(day + " 09:30", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")
        e = pd.Timestamp(day + " 16:00", tz="America/New_York").tz_convert("UTC").strftime("%Y-%m-%dT%H:%M:%S")
        kw = dict(dataset="OPRA.PILLAR", symbols=syms, stype_in="raw_symbol", schema="cbbo-1m", start=s, end=e)
        try:
            c = float(cl.metadata.get_cost(**kw))
            if c == 0:
                nodata.append(day); continue
            if L["total_usd"] + c > MAX_USD:
                print("STOP at %s: US$%.6f would cross the cap (US$%.6f reserved)" % (day, c, L["total_usd"]), flush=True)
                break
            L["total_usd"] += c; L["n"] += 1; json.dump(L, open(LP, "w"))   # reserved before the paid call, never refunded
            f2_add(dict(day="%s spy 0dte+1dte cbbo-1m 09:30-16:00" % day, usd=c, n=len(syms), note="ag_oc1_databento_pull_train2_v1", at=time.strftime("%Y-%m-%dT%H:%M:%S")))
            df = cl.timeseries.get_range(**kw).to_df().reset_index()
            df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
        except Exception as exc:
            failed[day] = "%s: %s" % (type(exc).__name__, str(exc)[:200])
            print("FAILED %s: %s" % (day, failed[day]), flush=True)
            continue
        if L["n"] % 100 == 0:
            print("%s: US$%.4f reserved (%d requests)" % (day, L["total_usd"], L["n"]), flush=True)
    json.dump(dict(failed=failed, nodata=nodata), open(os.path.join(OUT, "pull_report.json"), "w"), indent=1)
    print("PULL DONE: US$%.4f reserved, %d requests, %d days failed, %d days with no data, files %d" % (
        L["total_usd"], L["n"], len(failed), len(nodata), len(glob.glob(os.path.join(OUT, "*.parquet")))), flush=True)


if __name__ == "__main__":
    main()
