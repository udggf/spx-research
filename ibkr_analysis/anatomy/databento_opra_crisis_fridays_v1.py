"""Databento OPRA cbbo-1m quotes for the crisis-Friday study, part A (PREREG_2026-11-24_crisis-friday-options_v1.md).
Nights: every session 2016-01 .. 2026-11-20 whose next session is >= 3 calendar days away and whose prior-day VIX close is >= 25.
Per night: SPY calls (spot .. spot x 1.015) and puts (spot x 0.985 .. spot), first expiry on/after the next session, one window from
15:50 on the night to 16:01 on the next session (no overnight quotes exist, so this costs the same as two short windows).

Safety as databento_opra_e_overnight_v1.py: key from DATABENTO_API_KEY only; --plan-only spends nothing; --download needs
--confirm-spend, checks each request's cost first, and stops at --max-usd; nothing ends after 2026-11-25.
python -I databento_opra_crisis_fridays_v1.py --daily <spy_daily_current.csv> --vix <VIX_current.csv> --opts-dir ~/spy_opts
       --out-dir <dir> [--plan-only | --download --confirm-spend] [--max-usd 0.5]"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

HARD_END_UTC = pd.Timestamp("2026-11-25T05:00:00Z")
DATASET, SCHEMA, VIX_MIN, X = "OPRA.PILLAR", "cbbo-1m", 25.0, 0.015


def osi(expiry, right, k):
    return f"SPY   {expiry[2:4]}{expiry[5:7]}{expiry[8:10]}{right}{int(round(k * 1000)):08d}"


def nights(daily, vix):
    S = pd.read_csv(daily); S["date"] = S.date.astype(str).str[:10]; S = S.sort_values("date").reset_index(drop=True)
    V = pd.read_csv(vix); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d"); V = V.sort_values("d")
    S["next"] = S.date.shift(-1)
    S["gap"] = (pd.to_datetime(S.next) - pd.to_datetime(S.date)).dt.days
    vd, vc = V.d.values, V.CLOSE.values
    S["vix_prev"] = [vc[np.searchsorted(vd, d) - 1] if np.searchsorted(vd, d) > 0 else np.nan for d in S.date]
    return S[(S.gap >= 3) & (S.vix_prev >= VIX_MIN) & (S.date >= "2016-01-01") & (S.date <= "2026-11-20")].copy()


def build_plan(daily, vix, opts_dir):
    N = nights(daily, vix); exps = set()
    for y in range(2016, 2024):
        f = os.path.join(opts_dir, f"{y}.parquet")
        if os.path.exists(f):
            exps |= set(pd.Series(pq.read_table(f, columns=["expiry"])["expiry"].to_pandas()).astype("datetime64[ns]").dt.strftime("%Y-%m-%d"))
    exps = np.array(sorted(exps)); plan = []

    def rng_(lo, hi):
        return [s / 2 for s in range(int(np.floor(lo * 2)), int(np.ceil(hi * 2)) + 1) if lo <= s / 2 <= hi]
    for r in N.itertuples():
        nxt = r.next
        if nxt >= "2023-01-01":
            exp = nxt
        else:
            k = np.searchsorted(exps, nxt)
            if k >= len(exps):
                continue
            exp = exps[k]
        S = float(r.close)
        pairs = [("C", k) for k in rng_(S - 1.0, S * (1 + X) + 1.0)] + [("P", k) for k in rng_(S * (1 - X) - 1.0, S + 1.0)]
        start = pd.Timestamp(f"{r.date} 15:50", tz="America/New_York").tz_convert("UTC")
        end = pd.Timestamp(f"{nxt} 16:01", tz="America/New_York").tz_convert("UTC")
        if end > HARD_END_UTC:
            continue
        plan.append(dict(date=r.date, next=nxt, expiry=exp, close=S, open=float(r.open), vix_prev=float(r.vix_prev),
                         symbols=[osi(exp, r_, k) for r_, k in pairs], start=start.isoformat(), end=end.isoformat()))
    return plan


def main():
    ap = argparse.ArgumentParser()
    for a in ("--daily", "--vix", "--opts-dir", "--out-dir"):
        ap.add_argument(a, required=True)
    ap.add_argument("--plan-only", action="store_true"); ap.add_argument("--download", action="store_true")
    ap.add_argument("--confirm-spend", action="store_true"); ap.add_argument("--max-usd", type=float, default=0.5)
    a = ap.parse_args(); os.makedirs(a.out_dir, exist_ok=True)
    plan = build_plan(a.daily, a.vix, a.opts_dir)
    json.dump(plan, open(os.path.join(a.out_dir, "plan_crisis_fridays_v1.json"), "w"), indent=1)
    by = pd.Series([p["date"][:4] for p in plan]).value_counts().sort_index().to_dict()
    print(f"plan: {len(plan)} nights, {sum(len(p['symbols']) for p in plan):,} contract-nights; by year {by}", flush=True)
    if a.plan_only:
        print("plan only - nothing requested, nothing spent"); return
    key = os.environ.get("DATABENTO_API_KEY", "").strip()
    if not key:
        sys.exit("DATABENTO_API_KEY is not set in this shell (set it yourself; it is never stored).")
    import databento as db
    client = db.Historical(key); spent = est = 0.0; ok = err = 0

    def call(fn, **kw):
        for k in range(4):
            try:
                time.sleep(0.5)
                return fn(**kw)
            except Exception as exc:  # noqa: BLE001
                if k == 3 or str(getattr(exc, "http_status", "")).startswith("4"):
                    raise
                time.sleep(5 * 2 ** k)
    for p in plan:
        fn = os.path.join(a.out_dir, f"{p['date']}.parquet")
        if os.path.exists(fn):
            continue
        try:
            res = call(client.symbology.resolve, dataset=DATASET, symbols=p["symbols"], stype_in="raw_symbol", stype_out="instrument_id",
                       start_date=p["date"], end_date=(pd.Timestamp(p["date"]) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
            syms = sorted(s for s, v in res.get("result", {}).items() if v)
        except Exception as exc:  # noqa: BLE001
            err += 1; print(f"{p['date']}: symbol check failed ({type(exc).__name__}: {str(exc)[:100]})", flush=True); continue
        if not syms:
            err += 1; print(f"{p['date']}: no symbol listed (expiry {p['expiry']})", flush=True); continue
        kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=p["start"], end=p["end"])
        assert pd.Timestamp(p["end"]) <= HARD_END_UTC, "date limit"
        try:
            c = float(call(client.metadata.get_cost, **kw)); est += c
        except Exception as exc:  # noqa: BLE001
            err += 1; print(f"{p['date']}: cost check failed ({type(exc).__name__}: {str(exc)[:100]})", flush=True); continue
        if not a.download:
            continue
        if not a.confirm_spend:
            sys.exit("--download needs --confirm-spend")
        if spent + c > a.max_usd:
            print(f"STOP before {p['date']}: ${c:.4f} would pass the cap (${spent:.2f} so far)", flush=True); break
        spent += c
        try:
            data = call(client.timeseries.get_range, **kw); data.to_file(fn + ".dbn.zst"); data.to_df().to_parquet(fn); ok += 1
        except Exception as exc:  # noqa: BLE001
            err += 1; print(f"{p['date']}: error {type(exc).__name__}: {str(exc)[:100]}", flush=True)
    print(f"estimated cost: ${est:.2f} (cap ${a.max_usd:.2f})", flush=True)
    print(f"done: {ok} nights saved, {err} errors, ~${spent:.2f} spent" if a.download else "estimate only", flush=True)


if __name__ == "__main__":
    main()
