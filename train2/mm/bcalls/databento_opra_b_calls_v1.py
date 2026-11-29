"""Databento OPRA cbbo-1m quotes for the B-with-calls test (PREREG_2026-11-24_B-calls_v1.md).
Per B trade:
- SPY CALLS at the first listed expiry >= entry + 21 calendar days;
- every strike from entry close x 0.975 to x 1.005;
- two short windows, 15:50-16:00 ET on the entry day and on the exit day.

Trades:
- the 2016-23 v2.1 blotter (BASE);
- the lockbox and Massive trade files;
- the forward-paper trades (closed only).

Safety as in databento_opra_e_overnight_v1.py:
- the key comes from DATABENTO_API_KEY only;
- --plan-only and --estimate-only spend nothing;
- --download needs --confirm-spend and checks each request's cost before paying, with a hard --max-usd cap;
- every request ends before 2026-11-25 (both holdouts were opened by the owner on 24 Nov 2026).
python -I databento_opra_b_calls_v1.py --anatomy <dir> --fwd-trades <paper_B_trades.csv> --daily <spy_daily.csv> --opts-dir ~/spy_opts
       --out-dir <dir> [--plan-only | --estimate-only | --download --confirm-spend] [--max-usd X]"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HARD_END_UTC = pd.Timestamp("2026-11-25T05:00:00Z")
DATASET, SCHEMA = "OPRA.PILLAR", "cbbo-1m"
TENOR_DAYS, K_LO, K_HI = 21, 0.975, 1.005


def osi(expiry, k):
    return f"SPY   {expiry[2:4]}{expiry[5:7]}{expiry[8:10]}C{int(round(k * 1000)):08d}"


def trades(anatomy, fwd):
    B = pd.read_csv(os.path.join(anatomy, "playbook_B_blotter_unit_v1.csv")); B = B[B.config.str.startswith("BASE")].assign(period="2016-23")
    L = pd.read_csv(os.path.join(anatomy, "lockbox_BE_out_v1", "lockbox_B_base_trades_v1.csv")).assign(period="lockbox 2024-25")
    M = pd.read_csv(os.path.join(anatomy, "massive_BE_out_v1", "B_base_trades_v1.csv")).assign(period="massive 2025-26")
    F = pd.read_csv(fwd) if fwd and os.path.exists(fwd) else pd.DataFrame()
    if len(F):
        F = F[F.exit_reason != "end of data"].assign(period=np.where(F.entry_date >= "2026-11-25", "forward", "catch-up"))
    T = pd.concat([x[["entry_date", "exit_date", "entry_px", "exit_px", "period"]] for x in (B, L, M, F) if len(x)], ignore_index=True)
    return T[T.exit_reason.ne("end of data")] if "exit_reason" in T else T


def build_plan(anatomy, fwd, daily, opts_dir):
    T = trades(anatomy, fwd)
    sessions = np.array(sorted(pd.read_csv(daily, usecols=["date"]).date.astype(str).str[:10]))
    exps = set()
    for y in range(2016, 2024):
        f = os.path.join(opts_dir, f"{y}.parquet")
        if os.path.exists(f):
            exps |= set(pd.Series(pq.read_table(f, columns=["expiry"])["expiry"].to_pandas()).astype("datetime64[ns]").dt.strftime("%Y-%m-%d"))
    exps = np.array(sorted(exps)); plan = []
    for r in T.itertuples():
        due = (pd.Timestamp(r.entry_date) + pd.Timedelta(days=TENOR_DAYS)).strftime("%Y-%m-%d")
        if r.entry_date < "2023-01-01":
            k = np.searchsorted(exps, due); exp = exps[k] if k < len(exps) else None
        else:                                               # SPY has had an expiry every trading day since Nov 2022
            k = np.searchsorted(sessions, due)
            exp = sessions[k] if k < len(sessions) else pd.bdate_range(due, periods=1)[0].strftime("%Y-%m-%d")  # beyond the file: next weekday
        if exp is None or exp <= r.exit_date:
            continue
        S = float(r.entry_px)
        ks = [s / 2 for s in range(int(np.floor(S * K_LO * 2)), int(np.ceil(S * K_HI * 2)) + 1) if S * K_LO <= s / 2 <= S * K_HI]
        win = []
        for d in (r.entry_date, r.exit_date):
            a = pd.Timestamp(f"{d} 15:50", tz="America/New_York").tz_convert("UTC"); b = pd.Timestamp(f"{d} 16:01", tz="America/New_York").tz_convert("UTC")
            win.append((a.isoformat(), b.isoformat()))
        plan.append(dict(entry=r.entry_date, exit=r.exit_date, period=r.period, expiry=exp, spot=S, symbols=[osi(exp, k) for k in ks], windows=win))
    return plan


def main():
    ap = argparse.ArgumentParser()
    for a in ("--anatomy", "--fwd-trades", "--daily", "--opts-dir", "--out-dir"):
        ap.add_argument(a, required=a != "--fwd-trades")
    ap.add_argument("--plan-only", action="store_true"); ap.add_argument("--estimate-only", action="store_true")
    ap.add_argument("--download", action="store_true"); ap.add_argument("--confirm-spend", action="store_true")
    ap.add_argument("--max-usd", type=float, default=1.0)
    a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True)
    plan = build_plan(a.anatomy, a.fwd_trades, a.daily, a.opts_dir)
    json.dump(plan, open(os.path.join(a.out_dir, "plan_b_calls_v1.json"), "w"), indent=1)
    by = pd.Series([p["period"] for p in plan]).value_counts().to_dict()
    print(f"plan: {len(plan)} trades {by}, {sum(len(p['symbols']) for p in plan):,} contract-trades x 2 windows", flush=True)
    if a.plan_only:
        print("plan only - nothing requested, nothing spent"); return
    key = os.environ.get("DATABENTO_API_KEY", "").strip()
    if not key:
        sys.exit("DATABENTO_API_KEY is not set in this shell (set it yourself; it is never stored).")
    import databento as db
    client = db.Historical(key); spent = 0.0; est = 0.0; ok = err = 0

    def retry(fn, **kw):
        for k in range(6):
            try:
                time.sleep(0.4)                              # stay under Databento's request-rate limit
                return fn(**kw)
            except Exception as exc:  # noqa: BLE001
                if k == 5 or "40" in str(getattr(exc, "http_status", "")):
                    raise
                print(f"  retry {k + 1}: {type(exc).__name__}", flush=True); time.sleep(5 * 2 ** k)
    for p in plan:
        try:
            res = retry(client.symbology.resolve, dataset=DATASET, symbols=p["symbols"], stype_in="raw_symbol", stype_out="instrument_id",
                        start_date=p["entry"], end_date=(pd.Timestamp(p["exit"]) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
        except Exception as exc:  # noqa: BLE001
            err += 1; print(f"{p['entry']}: symbol check failed ({type(exc).__name__})", flush=True); continue
        syms = sorted(res.get("result", {}).keys())
        if not syms:
            print(f"{p['entry']}: no symbol resolved (expiry {p['expiry']})", flush=True); continue
        for wi, (s0, s1) in enumerate(p["windows"]):
            assert pd.Timestamp(s1) <= HARD_END_UTC, "date limit"
            kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=s0, end=s1)
            try:
                c = float(retry(client.metadata.get_cost, **kw))
            except Exception as exc:  # noqa: BLE001
                err += 1; print(f"{p['entry']} w{wi}: cost check failed ({type(exc).__name__})", flush=True); continue
            est += c
            if not a.download:
                continue
            if not a.confirm_spend:
                sys.exit("--download needs --confirm-spend")
            fn = os.path.join(a.out_dir, f"{p['entry']}_w{wi}.parquet")
            if os.path.exists(fn):
                continue
            if spent + c > a.max_usd:
                print(f"STOP: ${c:.4f} would pass the cap (${spent:.2f} so far)", flush=True); break
            spent += c
            try:
                data = retry(client.timeseries.get_range, **kw); data.to_file(fn + ".dbn.zst")
                data.to_df().to_parquet(fn); ok += 1
            except Exception as exc:  # noqa: BLE001
                err += 1; print(f"{p['entry']} w{wi}: error {type(exc).__name__}: {exc}", flush=True)
    print(f"estimated cost: ${est:.2f} (cap ${a.max_usd:.2f})", flush=True)
    print(f"done: {ok} windows saved, {err} errors, ~${spent:.2f} spent" if a.download else "estimate only - nothing downloaded", flush=True)


if __name__ == "__main__":
    main()
