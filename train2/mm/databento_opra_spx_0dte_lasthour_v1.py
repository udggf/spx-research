"""Databento OPRA pull: SPX (root SPXW) SAME-DAY-EXPIRY call and put quotes for the LAST HOUR of the session, 2016-01-04 to 2026-07-09.
Why: the 0DTE price map (PREREG_2026-11-25_0dte-price-map_v1.md) priced the late-day short butterfly with SPY quotes and settled it the
SPX way. SPY options still hold time value at the bell, SPX options do not. Only SPX's own quotes can say what the trade earns.

Three steps:
1. LAPTOP (no key, no network): the list of days and contracts.
   py -3.14 -I -X utf8 databento_opra_spx_0dte_lasthour_v1.py --build-plan --gspc optB_out_v1\\spx\\GSPC.json
       --spy-minutes D:\\0dte\\ibkr_analysis\\minute_matrix\\holdout_work_massive\\panel_massive_2025_26.parquet --out zdte_spx_out_v1\\spx_0dte_lasthour_plan_v1.json
2. TRAIN2, free: python -I databento_opra_spx_0dte_lasthour_v1.py --plan <plan> --out-dir ~/mm/in/spx_0dte_lasthour --estimate-only
3. TRAIN2, paid, only after the owner's OK on the amount:
   python -I databento_opra_spx_0dte_lasthour_v1.py --plan <plan> --out-dir ~/mm/in/spx_0dte_lasthour --download --confirm-spend --max-usd N --workers 2

What is requested, per trading day:
- root SPXW, expiry = that day, calls and puts, every 5-point strike from 40 points under the last hour's low to 40 points over its high
  (SPX level = SPY 1-minute price x that day's SPX close / SPY close); contracts that do not exist are dropped by the free symbol check,
  so a day with no same-day SPXW expiry costs nothing;
- 14:55 to 16:05 New York, schema cbbo-1m (1-minute consolidated bid / ask). Early-close days have no rows in that window and cost nothing.
Two groups, saved apart: A = 2016-2023 (the years of the SPY price map) in <out-dir>/a_2016_2023; B = 2024 to 9 Jul 2026 in
<out-dir>/b_2024_2026_sealed. GROUP B IS NOT TO BE READ until a confirmation plan is written (it is the only untouched sample for this question).
Before each paid request: free symbol check + free cost check, reserved against the cap under a lock; the request that would cross the cap is
never sent. The key comes from DATABENTO_API_KEY or the owner's private file ~/.databento_key; it is never printed, logged or copied.
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

DATASET, SCHEMA = "OPRA.PILLAR", "cbbo-1m"
FIRST, LAST = "2016-01-04", "2026-07-09"
PAD, T0, T1 = 40.0, "14:55", "16:05"
KEYFILE = os.path.expanduser("~/.databento_key")


def osi(exp, right, k):
    return f"{'SPXW':<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}{right}{int(round(k * 1000)):08d}"


def group_of(date):
    return "a_2016_2023" if date <= "2023-12-31" else "b_2024_2026_sealed"


def likely_expiry_day(date, last_of_month):
    """Rough SPXW listing history, used ONLY to pick the days sampled for the estimate (every trading day is requested):
    Fridays always; Wednesdays from Feb 2016; Mondays from Aug 2016; Tuesdays from Apr 2022; Thursdays from May 2022; month ends."""
    wd = pd.Timestamp(date).weekday()
    return (wd == 4 or (wd == 2 and date >= "2016-02-22") or (wd == 0 and date >= "2016-08-15") or (wd == 1 and date >= "2022-04-18")
            or (wd == 3 and date >= "2022-05-11") or date in last_of_month)


def build_plan(a):
    import pyarrow.dataset as ds
    r = json.load(open(a.gspc))["chart"]["result"][0]
    gd = pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert("America/New_York").strftime("%Y-%m-%d")
    spx = {k: float(v) for k, v in zip(gd, r["indicators"]["quote"][0]["close"]) if v is not None}
    m = ds.dataset(a.spy_minutes, format="parquet").to_table(columns=["d", "m", "high", "low", "close"],
                                                              filter=(ds.field("m") >= 570) & (ds.field("m") <= 959)).to_pandas()
    m["d"] = m["d"].astype(str).str[:10]
    m = m[(m.d >= FIRST) & (m.d <= LAST)].sort_values(["d", "m"], kind="mergesort")
    days = sorted(m.d.unique())
    lom = set(pd.Series(days).groupby(pd.Series(days).str[:7]).max())
    plan, skipped = [], []
    for dt, g in m.groupby("d", sort=True):
        lh = g[g.m >= 895]  # bars 14:55 to 15:59
        if dt not in spx or not len(lh) or g.m.max() < 955:  # no SPX close, or an early-close day (no last hour at 15:00)
            skipped.append(dt); continue
        ratio = spx[dt] / float(g.close.iloc[-1])
        lo, hi = float(lh.low.min()) * ratio, float(lh.high.max()) * ratio
        ks = np.arange(np.floor((lo - PAD) / 5) * 5, np.ceil((hi + PAD) / 5) * 5 + 1, 5.0)
        s = pd.Timestamp(f"{dt} {T0}", tz="America/New_York").tz_convert("UTC"); e = pd.Timestamp(f"{dt} {T1}", tz="America/New_York").tz_convert("UTC")
        plan.append(dict(date=dt, group=group_of(dt), likely=bool(likely_expiry_day(dt, lom)), spx_lo=round(lo, 2), spx_hi=round(hi, 2),
                         symbols=[osi(dt, rt, k) for k in ks for rt in "CP"], start=s.isoformat(), end=e.isoformat()))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(dict(made="databento_opra_spx_0dte_lasthour_v1.py", pad_points=PAD, window=[T0, T1],
                   spx_close={p["date"]: spx[p["date"]] for p in plan}, skipped=skipped, plan=plan), open(a.out, "w"))
    ns = [len(p["symbols"]) for p in plan]
    for gname in ("a_2016_2023", "b_2024_2026_sealed"):
        gp = [p for p in plan if p["group"] == gname]
        print(f"{gname}: {len(gp)} trading days, {sum(p['likely'] for p in gp)} likely expiry days, {sum(len(p['symbols']) for p in gp):,} contract-days", flush=True)
    print(f"plan: {len(plan)} days ({len(skipped)} skipped: early close or no SPX close), contracts a day median {int(np.median(ns))}, max {max(ns)} -> {a.out}; "
          f"nothing requested, nothing spent", flush=True)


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


def resolved(client, syms, date):
    res = client.symbology.resolve(dataset=DATASET, symbols=syms, stype_in="raw_symbol", stype_out="instrument_id", start_date=date,
                                   end_date=(pd.Timestamp(date) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
    out = res.get("result", {})
    return [s for s in syms if out.get(s) and any(str(m.get("s", "")).strip() for m in out[s])]


def cost_of(client, syms, p):
    """Free cost check. 0.0 when the service says none of the contracts exist in that window (a day without a same-day expiry)."""
    if not syms:
        return 0.0
    try:
        return float(retry(lambda: client.metadata.get_cost(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=p["start"], end=p["end"])))
    except Exception as exc:  # noqa: BLE001
        if "symbology_invalid_request" in repr(exc) or "could be resolved" in repr(exc):
            return 0.0
        raise


def retry(fn, tries=4):
    import time
    for k in range(tries):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            if k == tries - 1 or " 4" in repr(exc)[:60] or "symbology" in repr(exc):  # a client error (4xx) is not retried
                raise
            time.sleep(3 * (k + 1))


def estimate(client, plan, out_dir, per_year, cap):
    rng = np.random.default_rng(0); rows = []
    for y in sorted({p["date"][:4] for p in plan}):
        yp = [p for p in plan if p["date"][:4] == y]; lk = [p for p in yp if p["likely"]]; un = [p for p in yp if not p["likely"]]
        pick = [lk[i] for i in sorted(rng.choice(len(lk), min(per_year, len(lk)), replace=False))]
        pick_un = [un[i] for i in sorted(rng.choice(len(un), min(2, len(un)), replace=False))] if un else []
        cs, ex, cu = [], [], []
        for p, bucket in [(p, cs) for p in pick] + [(p, cu) for p in pick_un]:
            s = retry(lambda: resolved(client, p["symbols"], p["date"]))
            c = cost_of(client, s, p)
            bucket.append(c)
            if bucket is cs:
                ex.append(len(s) / len(p["symbols"]))
            print(f"  {p['date']} ({'likely' if p['likely'] else 'other'}): {len(s)} of {len(p['symbols'])} contracts exist, ${c:.5f}", flush=True)
        usd = float(np.mean(cs)) * len(lk) + (float(np.mean(cu)) * len(un) if cu else 0.0)
        rows.append(dict(year=y, group=yp[0]["group"], days=len(yp), likely_days=len(lk), usd_likely_day=round(float(np.mean(cs)), 5),
                         usd_other_day=round(float(np.mean(cu)), 5) if cu else 0.0, share_exist=round(float(np.mean(ex)), 3), usd=round(usd, 3)))
        print(f"{y}: {len(lk)} likely expiry days x ${np.mean(cs):.5f} + {len(un)} other days x ${(np.mean(cu) if cu else 0):.5f} = ~${usd:.2f}", flush=True)
    tot = {g: round(sum(r["usd"] for r in rows if r["group"] == g), 2) for g in ("a_2016_2023", "b_2024_2026_sealed")}
    print(f"ESTIMATE: A (2016-2023) ~${tot['a_2016_2023']:.2f}; B (2024 to Jul 2026, sealed) ~${tot['b_2024_2026_sealed']:.2f}; "
          f"both ~${sum(tot.values()):.2f} (cap given ${cap:.2f})", flush=True)
    json.dump(dict(by_year=rows, total=tot, both=round(sum(tot.values()), 2)), open(os.path.join(out_dir, "estimate.json"), "w"), indent=1)
    return sum(tot.values())


def download(plan, out_dir, max_usd, workers, make_client):
    import threading
    from concurrent.futures import ThreadPoolExecutor
    lock = threading.Lock(); tl = threading.local(); st = dict(spent=0.0, ok=0, empty=0, err=0, stop=False)
    for g in ("a_2016_2023", "b_2024_2026_sealed"):
        os.makedirs(os.path.join(out_dir, g), exist_ok=True)
    fn_of = lambda p, ext: os.path.join(out_dir, p["group"], f"{p['date']}{ext}")  # noqa: E731
    todo = [p for p in plan if not os.path.exists(fn_of(p, ".parquet")) and not os.path.exists(fn_of(p, ".none"))]
    print(f"{len(plan) - len(todo)} days already done; {len(todo)} to do; cap ${max_usd:.2f}", flush=True)

    def one(p):
        if st["stop"]:
            return
        try:
            if not hasattr(tl, "c"):
                tl.c = make_client()
            syms = retry(lambda: resolved(tl.c, p["symbols"], p["date"]))
            kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=p["start"], end=p["end"])
            c = cost_of(tl.c, syms, p)
            if c <= 0:
                open(fn_of(p, ".none"), "w").write(f"{len(syms)} contracts, no rows\n")
                with lock:
                    st["empty"] += 1
                return
            with lock:
                if st["stop"]:
                    return
                if st["spent"] + c > max_usd:
                    st["stop"] = True; print(f"STOP before {p['date']}: ${c:.4f} would cross the cap (${st['spent']:.2f} so far)", flush=True); return
                st["spent"] += c
            data = tl.c.timeseries.get_range(**kw)  # the paid request: sent once, never retried blindly
            raw = fn_of(p, ".dbn.zst"); data.to_file(raw + ".tmp"); os.replace(raw + ".tmp", raw)
            df = data.to_df(); fn = fn_of(p, ".parquet"); df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
            with lock:
                st["ok"] += 1
                if st["ok"] % 25 == 0 or st["ok"] <= 3:
                    print(f"{p['date']}: {len(syms)} contracts, {len(df):,} rows (total ~${st['spent']:.3f}, {st['ok']} days saved, {st['empty']} without an expiry)", flush=True)
        except Exception as exc:  # noqa: BLE001
            with lock:
                st["err"] += 1; print(f"{p['date']}: ERROR {exc!r}"[:300], flush=True)
                if st["err"] >= 40:
                    st["stop"] = True; print("STOP: 40 errors - nothing more is requested", flush=True)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        list(ex.map(one, todo))
    print(f"done: {st['ok']} days saved, {st['empty']} days without a same-day expiry or rows, {st['err']} errors (re-run the same command to retry), "
          f"~${st['spent']:.3f} estimated spend", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--build-plan", action="store_true"); ap.add_argument("--gspc"); ap.add_argument("--spy-minutes"); ap.add_argument("--out")
    ap.add_argument("--plan"); ap.add_argument("--out-dir"); ap.add_argument("--max-usd", type=float, default=0.0)
    ap.add_argument("--estimate-only", action="store_true"); ap.add_argument("--download", action="store_true"); ap.add_argument("--confirm-spend", action="store_true")
    ap.add_argument("--per-year", type=int, default=4); ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--groups", default="a_2016_2023,b_2024_2026_sealed")
    a = ap.parse_args()
    if a.build_plan:
        build_plan(a); return
    key = load_key()
    import databento as db  # noqa: E402
    plan = [p for p in json.load(open(a.plan))["plan"] if p["group"] in a.groups.split(",")]
    os.makedirs(a.out_dir, exist_ok=True)
    if a.estimate_only:
        estimate(db.Historical(key), plan, a.out_dir, a.per_year, a.max_usd)
        print("estimate only - nothing downloaded, nothing spent", flush=True); return
    if not (a.download and a.confirm_spend and a.max_usd > 0):
        sys.exit("a download needs --download --confirm-spend --max-usd N")
    download(plan, a.out_dir, a.max_usd, a.workers, lambda: db.Historical(key))


if __name__ == "__main__":
    main()
