"""Z12 pull (owner-approved 26 Nov 2026): SPY same-day option quotes for 4 fear mornings and 15 Fed days of 2024-25
(PREREG_2026-11-26_zdte-search_v1.md, section Z12). Databento OPRA cbbo-1m, small windows only.
Own ledger <out>/spend.json: US$0.10 in total, US$0.01 a request; free cost check first; cost written BEFORE each paid request,
never refunded; a day already saved is never bought again; any paid failure stops the run. The key is read from ~/.databento_key
by the reviewed loader in ~/fwdQ/fwd_realquotes_v1.py and never printed.
train2:  nice -n 10 ~/mm/venv/bin/python -I zdte_z12_pull_v1.py <z12_plan.json> <out dir> [--dry-run]"""
import json, math, os, sys, time
import pandas as pd

PLAN, OUT = sys.argv[1:3]; DRY = "--dry-run" in sys.argv[3:]; os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, os.path.join(os.path.expanduser("~"), "fwdQ"))
import fwd_realquotes_v1 as base  # noqa: E402

CAP_TOTAL, MAX_REQ = 0.10, 0.01; DATASET, SCHEMA = "OPRA.PILLAR", "cbbo-1m"; NY = "America/New_York"
LED = os.path.join(OUT, "spend.json"); LOG = open(os.path.join(OUT, "pull.log"), "a")


def P(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S ") + " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


def occ(day, right, K):
    return f"{'SPY':<6s}{day[2:4]}{day[5:7]}{day[8:10]}{right}{int(K) * 1000:08d}"


def ts(day, hm):
    return pd.Timestamp(f"{day} {hm}", tz=NY).tz_convert("UTC").isoformat()


assert base.DATASET == DATASET and base.SCHEMA == SCHEMA, "dataset / schema differ from the reviewed recorder"
L = json.load(open(LED)) if os.path.exists(LED) else dict(total_usd=0.0, requests=[])
assert isinstance(L.get("total_usd"), (int, float)) and math.isfinite(L["total_usd"]) and isinstance(L.get("requests"), list), "ledger damaged"
plan = json.load(open(PLAN))
import databento as db  # noqa: E402
client = db.Historical(base.load_key())
for it in plan:
    day = it["day"]; f = os.path.join(OUT, f"{day}.parquet")
    if os.path.exists(f):
        P(day, "already saved"); continue
    syms = [occ(day, r, K) for K in it["strikes"] for r in ("C", "P")]
    res = client.symbology.resolve(dataset=DATASET, symbols=syms, stype_in="raw_symbol", stype_out="instrument_id", start_date=day,
                                   end_date=(pd.Timestamp(day) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
    ok = [s for s in syms if s in (res.get("result") or {})]
    if len(ok) < 10:
        P(day, f"only {len(ok)} of {len(syms)} symbols listed: skipped"); continue
    parts = []
    for t0, t1 in it["windows"]:
        kw = dict(dataset=DATASET, symbols=ok, schema=SCHEMA, stype_in="raw_symbol", start=ts(day, t0), end=ts(day, t1))
        cost = float(client.metadata.get_cost(**kw))
        if not (math.isfinite(cost) and 0 <= cost <= MAX_REQ):
            P(day, t0, f"cost {cost} outside the per-request limit: STOP"); sys.exit(1)
        if L["total_usd"] + cost > CAP_TOTAL:
            P(day, t0, f"cost {cost:.8f} would cross the US${CAP_TOTAL} cap: STOP"); sys.exit(1)
        if DRY:
            L["total_usd"] += cost; P("dry run:", day, t0, f"${cost:.8f}"); continue
        L["total_usd"] += cost; L["requests"].append(dict(at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), usd=cost, what=f"{day} {t0}-{t1} {len(ok)} symbols"))
        base.save_json(LED, L)                                                  # written BEFORE the paid call
        try:
            df = client.timeseries.get_range(**kw).to_df()
        except Exception as ex_:
            P(day, t0, "paid request FAILED:", repr(ex_)[:160], "- stopping"); sys.exit(1)
        if len(df):
            parts.append(df.reset_index()[["ts_recv", "symbol", "bid_px_00", "ask_px_00"]])
    if DRY:
        continue
    q = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"])
    q.to_parquet(f + ".tmp", index=False); os.replace(f + ".tmp", f); P(day, f"saved {len(q)} rows; ledger ${L['total_usd']:.8f}")
P(("DRY RUN total would be" if DRY else "ledger total"), f"${L['total_usd']:.8f} of ${CAP_TOTAL}")
