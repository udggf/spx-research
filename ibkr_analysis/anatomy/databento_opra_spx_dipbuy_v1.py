"""Databento OPRA pull of SPX / SPXW CALL quotes for the dip-buy option tests (Parts AH-AN on real SPX instead of SPY stand-in).
Owner 25 Nov 2026: about US$10 left on the Databento account -> default hard cap US$3.

Two steps:
1. LAPTOP (no key, no network):  build the list of days and contracts from our own signals.
   py -3.14 -I -X utf8 databento_opra_spx_dipbuy_v1.py --build-plan --anatomy D:\\0dte\\ibkr_analysis\\anatomy
       --gspc optB_out_v1\\spx\\GSPC.json --kaggle <spy option parquet> --out optB_out_v1\\spx\\spx_plan_v1.json
2. TRAIN2 (the owner's own terminal, key typed by the owner, never stored or printed):
   python -I databento_opra_spx_dipbuy_v1.py --plan ~/spxopt/spx_plan_v1.json --out-dir ~/spxopt/data --estimate-only
   python -I databento_opra_spx_dipbuy_v1.py --plan ~/spxopt/spx_plan_v1.json --out-dir ~/spxopt/data --download --confirm-spend --max-usd 3

What is requested, per trading day that some dip-buy trade (any tested line, 2014-2025) is open:
- calls on root SPXW (and SPX on third Fridays), strikes on the 5-point grid from 0.955 x to 1.035 x the SPX close on the trade's entry day,
  for each min-days rule {7, 14, 21, 45}: the nearest expiry at or beyond it and the next one (expiry dates taken from the SPY chain
  on the entry day, a stand-in for the SPXW calendar; contracts that do not exist are dropped by the free symbol check);
- 15:50-16:00 New York, schema cbbo-1m (1-minute consolidated bid / ask). The last row before 16:00 is the closing quote.
Every request ends <= 2026-01-01 (nothing from 2026 is requested). Before each paid request: free symbol check + free cost check,
reserved against the cap under a lock; the request that would cross the cap is never sent.
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

DATASET, SCHEMA = "OPRA.PILLAR", "cbbo-1m"
HARD_END_UTC = pd.Timestamp("2026-01-01T00:00:00Z")
CHUNK = 1500


def osi(root, exp, k):
    return f"{root:<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}C{int(round(k * 1000)):08d}"


def third_friday(e):
    t = pd.Timestamp(e)
    return t.weekday() == 4 and 15 <= t.day <= 21


def build_plan(a):
    import pyarrow.dataset as ds
    an = os.path.join(a.anatomy, "optB_partAN_bigday_calls_v1.py")
    src = open(an, encoding="utf-8").read().split("# ---- supporting check")[0]
    argv0 = sys.argv; sys.argv = ["x", a.anatomy, "none"]; G = {}; exec(compile(src, "partAN_prep", "exec"), G); sys.argv = argv0
    d, MASKS, trades = G["d"], G["MASKS"], G["trades"]
    g = json.load(open(a.gspc)); r = g["chart"]["result"][0]
    gd = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d")
    spx = dict(zip(gd, r["indicators"]["quote"][0]["close"]))
    TR = sorted({tr for m in MASKS.values() for tr in trades(m, "2014-01-02", "2025-12-23")})
    ent = sorted({d[i] for i, _ in TR})
    E = ds.dataset(a.kaggle, format="parquet").to_table(columns=["date", "expiry"], filter=ds.field("date").isin(ent)).to_pandas()
    E["date"] = E.date.astype(str).str[:10]; E["expiry"] = E.expiry.astype(str).str[:10]
    EX = E.drop_duplicates().groupby("date").expiry.apply(lambda s: sorted(set(s))).to_dict()
    perday, miss = {}, 0
    for i, x in TR:
        e0, S = d[i], spx.get(d[i])
        if S is None or e0 not in EX:
            miss += 1; continue
        exps = set()
        for th in (7, 14, 21, 45):
            later = [e for e in EX[e0] if (pd.Timestamp(e) - pd.Timestamp(e0)).days >= th]
            exps |= set(later[:2])
        ks = np.arange(np.floor(0.955 * S / 5) * 5, np.ceil(1.035 * S / 5) * 5 + 1, 5.0)
        syms = {osi("SPXW", e, k) for e in exps for k in ks} | {osi("SPX", e, k) for e in exps if third_friday(e) for k in ks}
        last = max(exps)
        for t in range(i, x + 1):
            if d[t] > last:
                break
            perday.setdefault(d[t], set()).update(syms)
    plan = []
    for dt in sorted(perday):
        assert dt <= "2025-12-31"
        start = pd.Timestamp(f"{dt} 15:50", tz="America/New_York").tz_convert("UTC"); end = pd.Timestamp(f"{dt} 16:00", tz="America/New_York").tz_convert("UTC")
        plan.append(dict(date=dt, symbols=sorted(perday[dt]), start=start.isoformat(), end=end.isoformat()))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(dict(spx_close={k: spx[k] for k in sorted(spx) if "2013-12-01" <= k <= "2026-01-31"}, trades_used=len(TR), skipped=miss, plan=plan),
              open(a.out, "w"))
    nsym = [len(p["symbols"]) for p in plan]
    print(f"plan: {len(TR)} distinct trades ({miss} skipped: no SPX close or chain), {len(plan)} days, contract-days {sum(nsym):,} "
          f"(median {int(np.median(nsym))}, max {max(nsym)} a day) -> {a.out}; nothing requested, nothing spent", flush=True)


KEYFILE = os.path.expanduser("~/.databento_key")


def load_key():
    """The owner's key: from DATABENTO_API_KEY, else from ~/.databento_key (owner 25 Nov 2026, "Do 3"). The file must be private
    (no group / other permission bits). The key is never printed, logged or written anywhere else."""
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


def resolved(client, syms, date):
    ok = []
    for k in range(0, len(syms), CHUNK):
        part = syms[k:k + CHUNK]
        res = client.symbology.resolve(dataset=DATASET, symbols=part, stype_in="raw_symbol", stype_out="instrument_id", start_date=date,
                                       end_date=(pd.Timestamp(date) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
        ok += [s for s in part if s in res.get("result", {})]
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-plan", action="store_true"); ap.add_argument("--anatomy"); ap.add_argument("--gspc"); ap.add_argument("--kaggle"); ap.add_argument("--out")
    ap.add_argument("--plan"); ap.add_argument("--out-dir"); ap.add_argument("--max-usd", type=float, default=3.0)
    ap.add_argument("--estimate-only", action="store_true"); ap.add_argument("--download", action="store_true"); ap.add_argument("--confirm-spend", action="store_true")
    ap.add_argument("--sample", type=int, default=24); ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.build_plan:
        build_plan(a); return
    key = load_key()
    import databento as db  # noqa: E402
    plan = json.load(open(a.plan))["plan"]
    for p in plan:
        assert pd.Timestamp(p["end"]) <= HARD_END_UTC, "END"
    os.makedirs(a.out_dir, exist_ok=True)
    client = db.Historical(key)
    p0 = plan[len(plan) // 2]; ok0 = resolved(client, p0["symbols"], p0["date"])
    print(f"symbol check {p0['date']}: {len(ok0)} of {len(p0['symbols'])} exist (example {p0['symbols'][0]!r})", flush=True)
    if not ok0:
        sys.exit("No SPX / SPXW symbols resolved - symbol format or dataset coverage is wrong; nothing spent. Stop and report.")
    rng = np.random.default_rng(0); samp = [plan[i] for i in sorted(rng.choice(len(plan), min(a.sample, len(plan)), replace=False))]
    cs = []
    for p in samp:
        s = resolved(client, p["symbols"], p["date"])
        cs.append(sum(float(client.metadata.get_cost(dataset=DATASET, symbols=s[k:k + CHUNK], schema=SCHEMA, stype_in="raw_symbol", start=p["start"], end=p["end"]))
                      for k in range(0, len(s), CHUNK)) if s else 0.0)
    tot = float(np.mean(cs)) * len(plan)
    print(f"estimate: ~${np.mean(cs):.5f} a day x {len(plan)} days = ~${tot:.2f} (cap ${a.max_usd:.2f}; sampled {len(samp)} days)", flush=True)
    json.dump(dict(days=len(plan), usd_per_day=float(np.mean(cs)), total_usd=round(tot, 3), cap=a.max_usd), open(os.path.join(a.out_dir, "estimate.json"), "w"), indent=1)
    if not a.download:
        print("estimate only - nothing downloaded", flush=True); return
    if not a.confirm_spend:
        sys.exit("--download needs --confirm-spend")
    if tot > a.max_usd:
        sys.exit(f"estimate ${tot:.2f} is above the cap ${a.max_usd:.2f}: nothing downloaded")
    download(plan, a.out_dir, a.max_usd, a.workers, lambda: db.Historical(key))


def download(plan, out_dir, max_usd, workers, make_client):
    import threading
    from concurrent.futures import ThreadPoolExecutor
    lock = threading.Lock(); tl = threading.local(); st = dict(spent=0.0, ok=0, err=0, stop=False)
    todo = [p for p in plan if not os.path.exists(os.path.join(out_dir, f"{p['date']}.parquet"))]
    print(f"{len(plan) - len(todo)} days already on disk; {len(todo)} to download; cap ${max_usd:.2f}", flush=True)

    def one(p):
        if st["stop"]:
            return
        fn = os.path.join(out_dir, f"{p['date']}.parquet")
        try:
            if not hasattr(tl, "c"):
                tl.c = make_client()
            syms = resolved(tl.c, p["symbols"], p["date"]); dfs = []
            for k in range(0, len(syms), CHUNK):
                kw = dict(dataset=DATASET, symbols=syms[k:k + CHUNK], schema=SCHEMA, stype_in="raw_symbol", start=p["start"], end=p["end"])
                c = float(tl.c.metadata.get_cost(**kw))
                with lock:
                    if st["stop"]:
                        return
                    if st["spent"] + c > max_usd:
                        st["stop"] = True; print(f"STOP before {p['date']}: ${c:.4f} would cross the cap (${st['spent']:.2f} so far)", flush=True); return
                    st["spent"] += c
                data = tl.c.timeseries.get_range(**kw)
                raw = os.path.join(out_dir, f"{p['date']}_{k // CHUNK}.dbn.zst"); data.to_file(raw + ".tmp"); os.replace(raw + ".tmp", raw)
                dfs.append(data.to_df())
            df = pd.concat(dfs) if dfs else pd.DataFrame()
            df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
            with lock:
                st["ok"] += 1
                print(f"{p['date']}: {len(syms)} contracts, {len(df):,} rows (total ~${st['spent']:.3f}, {st['ok']} days)", flush=True)
        except Exception as exc:  # noqa: BLE001
            with lock:
                st["err"] += 1; print(f"{p['date']}: ERROR {exc!r}"[:400], flush=True)
                if st["err"] >= 25:
                    st["stop"] = True; print("STOP: 25 errors - nothing more is requested", flush=True)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        list(ex.map(one, todo))
    print(f"done: {st['ok']} days saved, {st['err']} errors (re-run the same command to retry), ~${st['spent']:.3f} estimated spend", flush=True)


if __name__ == "__main__":
    main()
