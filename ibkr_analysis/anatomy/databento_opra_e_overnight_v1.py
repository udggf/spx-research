"""Databento OPRA cbbo-1m quotes for the E high-VIX OTM-option study (PREREG_2026-11-24_E-highVIX-options-study_v1.md), 2016-23 ONLY.
Per E night (E_base v2.1, prior VIX >= 15; owner 24 Nov: "try lower vix interval"): SPY options in E's direction, first expiry on/after the next session, every listed
strike from 0.5% to 3.5% out of the money; quotes 15:50 on the signal day through the whole next session (to 16:00) (no overnight quotes
exist for SPY options, so the window costs the same as the two short windows).

Safety, copied from databento_opra_0dte_v1.py:
- the key comes only from the environment variable DATABENTO_API_KEY (never printed or stored);
- --plan-only needs no key and spends nothing;
- --estimate-only makes free metadata calls only;
- --download needs --confirm-spend, checks each request's cost (free) BEFORE paying, and stops before the running total passes
  --max-usd (default 3);
- hard seal: every request ends before 2024-01-01 00:00 UTC.

python -I databento_opra_e_overnight_v1.py --e-blotter <playbook_E_blotter_unit_v1.csv> --opts-dir ~/spy_opts --out-dir <dir>
       [--plan-only | --estimate-only | --download --confirm-spend] [--max-usd 3]"""
import argparse
import json
import os
import sys
import time
import threading

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HOLDOUT = os.environ.get("E_HOLDOUT_OPENED") == "1"          # both holdouts opened by the owner on 24 Nov 2026
HARD_END_UTC = pd.Timestamp("2026-11-25T05:00:00Z") if HOLDOUT else pd.Timestamp("2024-01-01T00:00:00Z")
DATASET, SCHEMA = "OPRA.PILLAR", "cbbo-1m"
VIX_MIN, X_LO, X_HI = 15.0, 0.005, 0.035


def osi(expiry: str, right: str, k: float) -> str:
    return f"SPY   {expiry[2:4]}{expiry[5:7]}{expiry[8:10]}{right}{int(round(k * 1000)):08d}"


def build_plan(e_blotter, opts_dir, variant="main"):
    E = pd.read_csv(e_blotter); E = E[(E.config == "L1=OFF L2=OFF L3=OFF") & (E.vix_prev >= VIX_MIN)].copy()
    E = E[E.entry_date <= ("2026-11-24" if HOLDOUT else "2023-12-31")]
    exps = set()
    for y in range(2016, 2025):
        f = os.path.join(opts_dir, f"{y}.parquet")
        if os.path.exists(f) and y <= 2023:
            exps |= set(pd.Series(pq.read_table(f, columns=["expiry"])["expiry"].to_pandas()).astype("datetime64[ns]").dt.strftime("%Y-%m-%d"))
    exps = np.array(sorted(exps)); plan = []
    for r in E.itertuples():
        nxt = str(r.exit_date)[:10]
        k = np.searchsorted(exps, nxt)
        if HOLDOUT and nxt >= "2023-01-01":                 # SPY has an expiry every weekday since Nov 2022
            exp = nxt
        elif k >= len(exps) or nxt > "2023-12-31":
            continue
        else:
            exp = exps[k]
        S = float(r.price_1559); side = 1 if str(r.side).startswith("l") else -1
        def rng_(lo, hi):
            return [s / 2 for s in range(int(np.floor(lo * 2)), int(np.ceil(hi * 2)) + 1) if lo <= s / 2 <= hi]
        if variant == "main":                                   # E's side, 0.5-3.5% out of the money
            lo, hi = (S * (1 + X_LO), S * (1 + X_HI)) if side > 0 else (S * (1 - X_HI), S * (1 - X_LO))
            pairs = [("C" if side > 0 else "P", k) for k in rng_(lo, hi)]
        else:                                                   # AMENDMENT 2: placebo (opposite side, 0.5-3.5% OTM) + reference
            olo, ohi = (S * (1 - X_HI), S * (1 - X_LO)) if side > 0 else (S * (1 + X_LO), S * (1 + X_HI))
            plac = [("P" if side > 0 else "C", k) for k in rng_(olo, ohi)]
            rlo, rhi = (S - 2.5, S * (1 + X_LO)) if side > 0 else (S * (1 - X_LO), S + 2.5)   # E's side: ~$2.5 in the money .. at the money
            ref = [("C" if side > 0 else "P", k) for k in rng_(rlo, rhi) if not (S * (1 + X_LO) <= k if side > 0 else k <= S * (1 - X_LO))]
            pairs = plac + ref
        start = pd.Timestamp(f"{r.entry_date} 15:50", tz="America/New_York").tz_convert("UTC")
        end = pd.Timestamp(f"{nxt} 16:01", tz="America/New_York").tz_convert("UTC")
        if end > HARD_END_UTC:
            continue
        plan.append(dict(date=str(r.entry_date), next=nxt, expiry=exp, side=side, spot=S, vix_prev=float(r.vix_prev),
                         symbols=[osi(exp, r_, k) for r_, k in pairs], start=start.isoformat(), end=end.isoformat()))
    return plan


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--e-blotter", required=True); ap.add_argument("--opts-dir", required=True); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--plan-only", action="store_true"); ap.add_argument("--estimate-only", action="store_true")
    ap.add_argument("--download", action="store_true"); ap.add_argument("--confirm-spend", action="store_true")
    ap.add_argument("--max-usd", type=float, default=3.0)
    ap.add_argument("--variant", choices=("main", "extra"), default="main", help="extra = AMENDMENT 2 placebo + reference strikes")
    a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True)
    plan = build_plan(a.e_blotter, a.opts_dir, a.variant)
    json.dump(plan, open(os.path.join(a.out_dir, f"plan_e_overnight_{a.variant}_v1.json"), "w"), indent=1)
    by = pd.Series([p["date"][:4] for p in plan]).value_counts().sort_index().to_dict()
    print(f"plan: {len(plan)} nights (prior VIX >= {VIX_MIN}), {sum(len(p['symbols']) for p in plan):,} contract-nights; by year {by}", flush=True)
    if a.plan_only:
        print("plan only - no key used, nothing requested, nothing spent"); return
    key = os.environ.get("DATABENTO_API_KEY", "").strip()
    if not key:
        sys.exit("DATABENTO_API_KEY is not set in this shell (set it yourself; it is never stored).")
    try:
        import databento as db
    except ModuleNotFoundError:
        sys.exit("Install the databento package first:  ~/mm/venv/bin/pip install databento")
    client = db.Historical(key); spent = 0.0; ok = err = 0; est = []
    import time as _t

    def retry(fn, **kw):                                    # transient server errors (e.g. 504 gateway timeout): back off and retry
        for k in range(6):
            try:
                time.sleep(0.4)                              # stay under Databento's request-rate limit
                return fn(**kw)
            except Exception as exc:  # noqa: BLE001
                if k == 5 or "40" in str(getattr(exc, "http_status", "")):
                    raise
                print(f"  retry {k + 1} after {type(exc).__name__}: {str(exc)[:80]}", flush=True); _t.sleep(5 * 2 ** k)
    for p in plan:
        try:
            res = retry(client.symbology.resolve, dataset=DATASET, symbols=p["symbols"], stype_in="raw_symbol", stype_out="instrument_id",
                        start_date=p["date"], end_date=(pd.Timestamp(p["next"]) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
        except Exception as exc:  # noqa: BLE001
            err += 1; print(f"{p['date']}: symbol check failed ({type(exc).__name__}) - left for a re-run", flush=True); continue
        p["symbols_ok"] = sorted(res.get("result", {}).keys())
        if not p["symbols_ok"]:
            print(f"{p['date']}: no symbol resolved (expiry {p['expiry']}) - skipped", flush=True); continue
        kw = dict(dataset=DATASET, symbols=p["symbols_ok"], schema=SCHEMA, stype_in="raw_symbol", start=p["start"], end=p["end"])
        assert pd.Timestamp(p["end"]) <= HARD_END_UTC, "SEAL"
        try:
            c = float(retry(client.metadata.get_cost, **kw)); est.append(c)
        except Exception as exc:  # noqa: BLE001
            err += 1; print(f"{p['date']}: cost check failed ({type(exc).__name__}) - left for a re-run", flush=True); continue
        if not a.download:
            continue
        if not a.confirm_spend:
            sys.exit("--download needs --confirm-spend")
        fn = os.path.join(a.out_dir, f"{p['date']}.parquet"); raw = os.path.join(a.out_dir, f"{p['date']}.dbn.zst")
        if os.path.exists(fn) or os.path.exists(raw):
            continue
        if spent + c > a.max_usd:
            print(f"STOP before {p['date']}: ${c:.4f} would pass the cap (${spent:.2f} so far)", flush=True); break
        spent += c
        try:
            data = retry(client.timeseries.get_range, **kw); data.to_file(raw + ".tmp"); os.replace(raw + ".tmp", raw)
            df = data.to_df()
            if len(df):
                ts = pd.to_datetime(df["ts_recv"] if "ts_recv" in df.columns else df.index, utc=True)
                assert ts.max() < HARD_END_UTC, "SEAL"
            df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn); ok += 1
        except AssertionError:
            raise
        except Exception as exc:  # noqa: BLE001 - leave the night for a re-run
            err += 1; print(f"{p['date']}: error {type(exc).__name__}: {exc}", flush=True)
    print(f"estimated cost of all planned nights: ${sum(est):.2f} (cap ${a.max_usd:.2f})", flush=True)
    if a.download:
        print(f"done: {ok} nights saved, {err} errors (re-run to retry), ~${spent:.2f} spent", flush=True)
    else:
        print("estimate only - nothing downloaded", flush=True)


if __name__ == "__main__":
    main()
