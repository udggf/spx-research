"""Re-plan the B-calls trades whose quotes failed because the chosen expiry was not yet LISTED on the entry day
(PREREG_2026-11-24_B-calls_v1.md says "first listed expiry >= entry + 21 calendar days"; since 2023 the Tue/Thu SPY expiries are listed
only a few weeks ahead, so the first SESSION >= entry + 21 days is often not listed yet).

For each plan trade missing <entry>_w0.parquet or <entry>_w1.parquet:
- step through the sessions from entry + 21 days (at most 10), and take the first expiry whose strikes resolve on the entry day itself;
- move any window file saved under the old expiry aside (.old_expiry);
- download both windows under the new expiry;
- update the plan JSON.

Safety as in databento_opra_b_calls_v1.py: the key comes only from DATABENTO_API_KEY; every request's cost is checked before paying;
hard --max-usd cap; nothing ends after 2026-11-25.
python -I databento_opra_b_calls_fix_v1.py --plan <plan json> --daily <spy_daily.csv> --out-dir <quote dir> [--download --confirm-spend] [--max-usd 0.5]"""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HARD_END_UTC = pd.Timestamp("2026-11-25T05:00:00Z")
DATASET, SCHEMA, TENOR_DAYS, K_LO, K_HI = "OPRA.PILLAR", "cbbo-1m", 21, 0.975, 1.005


def osi(expiry, k):
    return f"SPY   {expiry[2:4]}{expiry[5:7]}{expiry[8:10]}C{int(round(k * 1000)):08d}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True); ap.add_argument("--daily", required=True); ap.add_argument("--out-dir", required=True)
    ap.add_argument("--download", action="store_true"); ap.add_argument("--confirm-spend", action="store_true")
    ap.add_argument("--max-usd", type=float, default=0.5)
    a = ap.parse_args()
    plan = json.load(open(a.plan))
    todo = [p for p in plan if not all(os.path.exists(os.path.join(a.out_dir, f"{p['entry']}_w{i}.parquet")) for i in (0, 1))]
    print(f"plan {len(plan)} trades; {len(todo)} missing a window: {[p['entry'] for p in todo]}", flush=True)
    key = os.environ.get("DATABENTO_API_KEY", "").strip()
    if not key:
        sys.exit("DATABENTO_API_KEY is not set in this shell (set it yourself; it is never stored).")
    import databento as db
    client = db.Historical(key)
    sessions = np.array(sorted(pd.read_csv(a.daily, usecols=["date"]).date.astype(str).str[:10]))
    spent = 0.0; ok = err = 0

    def call(fn, **kw):
        for k in range(4):
            try:
                time.sleep(0.5)
                return fn(**kw)
            except Exception as exc:  # noqa: BLE001
                s = str(getattr(exc, "http_status", ""))
                if k == 3 or s.startswith("4"):
                    raise
                time.sleep(5 * 2 ** k)
    for p in todo:
        due = (pd.Timestamp(p["entry"]) + pd.Timedelta(days=TENOR_DAYS)).strftime("%Y-%m-%d")
        k0 = np.searchsorted(sessions, due)
        cands = list(sessions[k0:k0 + 10]) or [d.strftime("%Y-%m-%d") for d in pd.bdate_range(due, periods=10)]
        S = float(p["spot"])
        ks = [s / 2 for s in range(int(np.floor(S * K_LO * 2)), int(np.ceil(S * K_HI * 2)) + 1) if S * K_LO <= s / 2 <= S * K_HI]
        chosen = None
        for exp in cands:
            if exp <= p["exit"]:
                continue
            syms = [osi(exp, k) for k in ks]
            try:
                res = call(client.symbology.resolve, dataset=DATASET, symbols=syms, stype_in="raw_symbol", stype_out="instrument_id",
                           start_date=p["entry"], end_date=(pd.Timestamp(p["entry"]) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
            except Exception as exc:  # noqa: BLE001
                print(f"{p['entry']} {exp}: resolve failed ({type(exc).__name__})", flush=True); continue
            found = sorted(s for s, v in res.get("result", {}).items() if v)
            if len(found) >= max(3, len(syms) // 2):
                chosen = (exp, found); break
        if chosen is None:
            err += 1; print(f"{p['entry']}: no listed expiry found in {cands[:3]}..", flush=True); continue
        exp, syms = chosen
        print(f"{p['entry']}: expiry {p['expiry']} -> {exp} ({len(syms)} strikes listed on the entry day)", flush=True)
        if not a.download:
            continue
        if not a.confirm_spend:
            sys.exit("--download needs --confirm-spend")
        for wi in (0, 1):
            fn = os.path.join(a.out_dir, f"{p['entry']}_w{wi}.parquet")
            if os.path.exists(fn):
                os.replace(fn, fn + ".old_expiry")
        got = 0
        for wi, (s0, s1) in enumerate(p["windows"]):
            assert pd.Timestamp(s1) <= HARD_END_UTC, "date limit"
            kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=s0, end=s1)
            try:
                c = float(call(client.metadata.get_cost, **kw))
            except Exception as exc:  # noqa: BLE001
                err += 1; print(f"{p['entry']} w{wi}: cost check failed ({type(exc).__name__}: {str(exc)[:120]})", flush=True); continue
            if spent + c > a.max_usd:
                print(f"STOP: ${c:.4f} would pass the cap (${spent:.2f} so far)", flush=True); break
            spent += c
            fn = os.path.join(a.out_dir, f"{p['entry']}_w{wi}.parquet")
            try:
                data = call(client.timeseries.get_range, **kw); data.to_file(fn + ".dbn.zst"); data.to_df().to_parquet(fn); ok += 1; got += 1
            except Exception as exc:  # noqa: BLE001
                err += 1; print(f"{p['entry']} w{wi}: error {type(exc).__name__}: {str(exc)[:120]}", flush=True)
        if got == 2:
            p.update(expiry=exp, symbols=syms, expiry_fix="first expiry listed on the entry day")
        if spent >= a.max_usd:
            break
    json.dump(plan, open(a.plan, "w"), indent=1)
    print(f"done: {ok} windows saved, {err} errors, ~${spent:.2f} spent", flush=True)


if __name__ == "__main__":
    main()
