#!/usr/bin/env python3
"""Cost quote ONLY (no data requested): SPY next-day call quotes for the 90 goal-case days (INFO_2026-12-07_goal-case-v1-plus-ecr_v1.md).
Per day: entry chain on d 15:55-16:04 (strikes +-18 around the close, calls and puts), exits on the next session 09:36-12:04 and 15:55-15:59 (calls +-5).
Uses metadata.get_cost only; writes gcq_cost_v1.json. Does not touch ~/fwdQ/out/spend.json."""
import os, sys, json
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/mm/conf_v1")); sys.path.insert(0, os.path.expanduser("~/fwdQ")); sys.path.insert(0, os.path.expanduser("~/fwdV"))
import hss_train2_v1 as S
import cycle38_exit_time_v1 as c38
import fwd_realquotes_v1 as base
import fwd_v20_tracker_v1 as trk
import databento as db
H = os.path.expanduser("~"); NY = "America/New_York"
iso = lambda x: f"{x // 10000}-{x // 100 % 100:02d}-{x % 100:02d}"
ts = lambda day, hm: pd.Timestamp(f"{day} {hm}", tz=NY).tz_convert("UTC").isoformat()
sym = lambda exp, r, K: f"{'SPY':<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}{r}{int(round(K * 1000)):08d}"
P = json.load(open(os.path.join(H, "dipq", "plan.json"))); F1 = {v["date"] for v in P.values() if v["fund"] == "SPY"}
S1 = set(json.load(open(os.path.join(H, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"])
EC = {iso(t["d"]) for t in json.load(open(os.path.join(HERE, "ecr_result_v1.json")))["trade_list"]}
days = [d for d in c38.DAYS[:-1] if "2022-05-02" <= d <= "2025-11-18" and c38.NEXT[d] <= "2025-11-19" and d in (F1 | S1 | EC)
        and d not in c38.HALF and c38.NEXT[d] not in c38.HALF and int(c38.NEXT[d].replace("-", "")) == S.NEXT_SES.get(int(d.replace("-", "")))]
Y = trk.yahoo_close("SPY", start="2022-04-01"); CL = dict(zip(Y.date, Y.close))
cl = db.Historical(base.load_key()); tot = 0.0; rows = []; errs = []
for d in days:
    X = c38.NEXT[d]; K0 = round(CL[d]); c = 0.0
    try:
        for syms, a, b, day in (([sym(X, r, K0 + j) for j in range(-18, 19) for r in "CP"], "15:55", "16:04", d),
                                ([sym(X, "C", K0 + j) for j in range(-5, 6)], "09:36", "12:04", X), ([sym(X, "C", K0 + j) for j in range(-5, 6)], "15:55", "15:59", X)):
            c += float(cl.metadata.get_cost(dataset=base.DATASET, schema=base.SCHEMA, symbols=syms, stype_in="raw_symbol", start=ts(day, a), end=ts(day, b)))
    except Exception as e:
        errs.append([d, repr(e)[:120]]); continue
    tot += c; rows.append([d, round(c, 6)])
out = dict(days=len(days), priced=len(rows), errors=errs, total_usd=round(tot, 4), max_day_usd=max(r[1] for r in rows) if rows else None)
json.dump(out, open(os.path.join(HERE, "gcq_cost_v1.json"), "w"), indent=1); print(json.dumps({k: v for k, v in out.items() if k != "errors"} | {"n_errors": len(errs), "first_errors": errs[:3]}, indent=1))
