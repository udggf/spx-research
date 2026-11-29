"""Databento OPRA pull for SPY 0DTE option QUOTES (cbbo-1m), 2016-2023 only, with a hard dollar cap (owner: "only 30 dollar").

Safety:
- The API key is read from the environment variable DATABENTO_API_KEY only; it is never printed or written.
- Default mode is --estimate-only: free metadata calls (dataset range, symbol resolution, get_cost) and nothing is downloaded.
- --download needs --confirm-spend and stops BEFORE any request that would take the running estimated total above --max-usd (default 30).
- Hard seal: every request ends <= 2024-01-01T00:00Z (NY dates <= 2023-12-31). The 2024-25 lockbox is never requested.

What is requested, per 0DTE day (from our free SPY option trade bars: days with an option expiring that day):
- SPY options expiring that day, calls and puts, strikes from floor(day low) - PAD to ceil(day high) + PAD (PAD default 2, so every
  at-the-money / 1-strike-out contract at any minute is covered), 09:30-16:00 NY, schema cbbo-1m (1-minute consolidated bid / ask).
- Using the day's range only decides which contracts to DOWNLOAD (so no needed contract is missing); models choose strikes causally.

python -I databento_opra_0dte_v1.py --mm-dir ~/mm --opts-dir ~/spy_opts --out-dir ~/mm/in/opra_0dte [--estimate-only | --download --confirm-spend]
"""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd

HARD_END_UTC = pd.Timestamp("2024-01-01T00:00:00Z")
DATASET, SCHEMA = "OPRA.PILLAR", "cbbo-1m"


def osi(day: str, right: str, k: float) -> str:
    yymmdd = day[2:4] + day[5:7] + day[8:10]
    return f"SPY   {yymmdd}{right}{int(round(k * 1000)):08d}"


def plan_days(mm_dir: str, opts_dir: str, pad: int):
    sys.path.insert(0, mm_dir)
    from antigravity_replay.market_data import load_market_world  # noqa: E402
    W = load_market_world(cut="2023-12-31", panel_path=f"{mm_dir}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{mm_dir}/in/spy_daily_to2023.csv",
                          vix_path=f"{mm_dir}/in/VIX_History_to2023.csv", div_path=f"{mm_dir}/in/spy_dividends_to2023.csv")
    tix = {str(d): i for i, d in enumerate(W.dates)}
    plan = []
    for y in range(2016, 2024):
        import pyarrow.parquet as pq                       # vectorized: 157M rows in seconds (strftime per row took > 10 min)
        t = pq.read_table(os.path.join(opts_dir, f"{y}.parquet"), columns=["ts", "expiry"])
        day = t["ts"].to_pandas().dt.tz_convert("America/New_York").dt.tz_localize(None).values.astype("datetime64[D]")
        exp = t["expiry"].combine_chunks().to_numpy(zero_copy_only=False).astype("datetime64[D]")
        zdays = [str(x) for x in np.unique(day[day == exp])]
        del t, day, exp
        for dd in zdays:
            if dd > "2023-12-31" or dd not in tix or W.panel_idx[tix[dd]] < 0:
                continue
            pi = int(W.panel_idx[tix[dd]])
            lo, hi = float(np.nanmin(W.m_low[pi])), float(np.nanmax(W.m_high[pi]))
            ks = np.arange(np.floor(lo) - pad, np.ceil(hi) + pad + 1, 1.0)
            syms = [osi(dd, r, k) for k in ks for r in ("C", "P")]
            start = pd.Timestamp(f"{dd} 09:30", tz="America/New_York").tz_convert("UTC")
            end = pd.Timestamp(f"{dd} 16:00", tz="America/New_York").tz_convert("UTC")
            assert end <= HARD_END_UTC, "SEAL"
            plan.append(dict(date=dd, year=dd[:4], symbols=syms, start=start.isoformat(), end=end.isoformat()))
    return plan


def load_plan(mm_dir: str, opts_dir: str, pad: int, out_dir: str):
    """The list of days is slow to build (reads 8 years of option bars): built once, then read from plan_pad<N>.json."""
    fn = os.path.join(out_dir, f"plan_pad{pad}.json")
    if os.path.exists(fn):
        plan = json.load(open(fn))
        print(f"list of days read from {fn} ({len(plan)} days)", flush=True)
    else:
        print("building the list of 0DTE days (first run only; takes several minutes, nothing is requested yet) ...", flush=True)
        plan = plan_days(mm_dir, opts_dir, pad)
        tmp = fn + ".tmp"
        json.dump(plan, open(tmp, "w")); os.replace(tmp, fn)
        print(f"list of days saved to {fn} ({len(plan)} days)", flush=True)
    for p in plan:                                           # the seal is re-checked on every load
        assert pd.Timestamp(p["end"]) <= HARD_END_UTC and p["date"] <= "2023-12-31", "SEAL"
    return plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mm-dir", required=True); ap.add_argument("--opts-dir", required=True); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--pad", type=int, default=2); ap.add_argument("--max-usd", type=float, default=30.0)
    ap.add_argument("--sample-per-year", type=int, default=8)
    ap.add_argument("--years", default="2016-2023", help="e.g. 2022-2023 to pull only those years")
    ap.add_argument("--estimate-only", action="store_true"); ap.add_argument("--download", action="store_true")
    ap.add_argument("--confirm-spend", action="store_true")
    ap.add_argument("--workers", type=int, default=4, help="parallel download requests")
    ap.add_argument("--skip-estimate", action="store_true", help="go straight to the download (the per-request cap still applies)")
    ap.add_argument("--plan-only", action="store_true", help="build and save the list of days (no key, no network), then exit")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    y0, y1 = (int(x) for x in a.years.split("-"))
    if a.plan_only:
        plan = load_plan(a.mm_dir, a.opts_dir, a.pad, a.out_dir)
        print(f"plan: {len(plan)} 0DTE days, {sum(len(p['symbols']) for p in plan):,} contract-days; nothing requested, nothing spent", flush=True); return
    key = os.environ.get("DATABENTO_API_KEY", "").strip()
    if not key:
        sys.exit("DATABENTO_API_KEY is not set in this shell (set it yourself; it is never stored).")
    try:                                                    # checked before the slow planning step
        import databento as db  # noqa: E402
    except ModuleNotFoundError:
        sys.exit("The 'databento' package is not installed in this Python. Install it first:  ~/mm/venv/bin/pip install databento")
    plan = [p for p in load_plan(a.mm_dir, a.opts_dir, a.pad, a.out_dir) if y0 <= int(p["year"]) <= y1]
    client = db.Historical(key)
    rng_info = client.metadata.get_dataset_range(dataset=DATASET)
    print(f"{DATASET} available range: {rng_info}", flush=True)
    # symbol check on one day (free)
    p0 = plan[len(plan) // 2]
    res = client.symbology.resolve(dataset=DATASET, symbols=p0["symbols"], stype_in="raw_symbol", stype_out="instrument_id",
                                   start_date=p0["date"], end_date=(pd.Timestamp(p0["date"]) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
    n_ok = len(res.get("result", {})); n_bad = len(res.get("not_found", []))
    print(f"symbol check {p0['date']}: {n_ok} resolved, {n_bad} not found (example {p0['symbols'][0]!r})", flush=True)
    if n_ok == 0:
        sys.exit("No symbols resolved - the symbol format is wrong; nothing spent. Stop and report.")
    # cost estimate: sampled days per year, scaled to all days of that year (free get_cost)
    rng = np.random.default_rng(0); est = {}
    for y in ([] if a.skip_estimate else sorted({p["year"] for p in plan})):
        days = [p for p in plan if p["year"] == y]
        samp = [days[i] for i in rng.choice(len(days), min(a.sample_per_year, len(days)), replace=False)]
        c = [float(client.metadata.get_cost(dataset=DATASET, symbols=p["symbols"], schema=SCHEMA, stype_in="raw_symbol",
                                              start=p["start"], end=p["end"])) for p in samp]
        est[y] = dict(days=len(days), sampled=len(samp), usd_per_day=round(float(np.mean(c)), 4), usd_year=round(float(np.mean(c)) * len(days), 2),
                      contracts_per_day=int(np.median([len(p["symbols"]) for p in days])))
        print(f"{y}: {len(days)} 0DTE days, ~{est[y]['contracts_per_day']} contracts/day, ~${est[y]['usd_per_day']:.4f}/day -> ~${est[y]['usd_year']:.2f}", flush=True)
    tot = sum(v["usd_year"] for v in est.values())
    if not a.skip_estimate:
        print(f"TOTAL estimate {a.years}: ~${tot:.2f} (cap ${a.max_usd:.2f})", flush=True)
    if not a.skip_estimate:
        json.dump(dict(dataset=DATASET, schema=SCHEMA, pad=a.pad, years=a.years, estimate=est, total_usd=round(tot, 2), cap_usd=a.max_usd),
                  open(os.path.join(a.out_dir, f"opra_0dte_estimate_{a.years}.json"), "w"), indent=1)
    if not a.download:
        print("estimate only - nothing downloaded", flush=True); return
    if not a.confirm_spend:
        sys.exit("--download needs --confirm-spend")
    spent, n_ok, n_err = download(plan, a.out_dir, a.max_usd, a.workers, lambda: db.Historical(key))
    print(f"done: {n_ok} days saved, {n_err} errors (re-run the same command to retry them), ~${spent:.2f} estimated spend", flush=True)


def download(plan, out_dir, max_usd, workers, make_client):
    """Per day: free cost check -> reserve it against the cap (under a lock, BEFORE the paid request) -> request -> save the raw
    DBN file first (paid data is never lost), then a parquet copy. A failed day is left for a re-run. Returns (spent, ok, errors)."""
    import threading
    from concurrent.futures import ThreadPoolExecutor
    lock = threading.Lock(); tl = threading.local(); st = dict(spent=0.0, ok=0, err=0, stop=False)
    todo = [p for p in plan if not (os.path.exists(os.path.join(out_dir, f"{p['date']}.parquet")) or os.path.exists(os.path.join(out_dir, f"{p['date']}.dbn.zst")))]
    print(f"{len(plan) - len(todo)} days already on disk; {len(todo)} to download with {workers} workers; cap ${max_usd:.2f}", flush=True)

    def one(p):
        if st["stop"]:
            return
        fn = os.path.join(out_dir, f"{p['date']}.parquet"); raw = os.path.join(out_dir, f"{p['date']}.dbn.zst")
        try:
            assert pd.Timestamp(p["end"]) <= HARD_END_UTC, "SEAL"
            if not hasattr(tl, "c"):
                tl.c = make_client()
            kw = dict(dataset=DATASET, symbols=p["symbols"], schema=SCHEMA, stype_in="raw_symbol", start=p["start"], end=p["end"])
            c = float(tl.c.metadata.get_cost(**kw))
            with lock:
                if st["stop"]:
                    return
                if st["spent"] + c > max_usd:
                    st["stop"] = True
                    print(f"STOP before {p['date']}: next request ${c:.4f} would take the total above the cap (${st['spent']:.2f} so far)", flush=True); return
                st["spent"] += c
            data = tl.c.timeseries.get_range(**kw)
            data.to_file(raw + ".tmp"); os.replace(raw + ".tmp", raw)          # raw copy first
            n = -1
            try:
                df = data.to_df()
                if len(df):
                    ts = pd.to_datetime(df.index if "ts_recv" not in df.columns else df["ts_recv"], utc=True)
                    assert ts.max() < HARD_END_UTC, "SEAL"
                df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn); n = len(df)
            except AssertionError:
                raise
            except Exception as exc:  # noqa: BLE001 - the raw file is on disk; the parquet copy can be made later without a key
                print(f"{p['date']}: parquet copy failed ({exc!r}); raw file kept"[:300], flush=True)
            with lock:
                st["ok"] += 1
                print(f"{p['date']}: {n:,} rows, ~${c:.4f} (total ~${st['spent']:.2f}, {st['ok']} days done)", flush=True)
        except Exception as exc:  # noqa: BLE001
            with lock:
                st["err"] += 1
                print(f"{p['date']}: ERROR {exc!r}"[:400], flush=True)
                if st["err"] >= 25 and not st["stop"]:
                    st["stop"] = True; print("STOP: 25 errors - something is wrong; nothing more is requested", flush=True)

    with ThreadPoolExecutor(max_workers=max(1, int(workers))) as ex:
        list(ex.map(one, todo))
    return st["spent"], st["ok"], st["err"]


if __name__ == "__main__":
    main()
