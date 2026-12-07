#!/usr/bin/env python3
"""Parity test of fwd_ecr_tags_v1.derive(): fact rows built from the 2016-2025 backtest arrays, the backtest's convention (strict7), must reproduce
the frozen rule's 79 trades (ecrx_train2_v1.run) and the two removed-night cells of ecrg_result_v1.json (11 and 5 trades), day for day and return for return.
No new number is produced: every figure compared is already in the record.   train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I fwd_ecr_tags_parity_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ecrx_train2_v1 as X
import ecrg_train2_v1 as G
import fwd_ecr_tags_v1 as TG
S, I56, I57 = X.S, X.I56, X.I57; iso = lambda x: f"{x // 10000}-{x // 100 % 100:02d}-{x % 100:02d}"; num = lambda s: int(s.replace("-", ""))      # noqa: E731

days, O, Hh, L, C = S.load_min("SPY"); core = X.run("SPY"); n = len(days); dc, dh, dl = C[:, -1], Hh.max(1), L.min(1); assert (core["days"] == days).all()
seg = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]
sma = pd.Series(dc).groupby(seg).transform(lambda s: s.rolling(200).mean()).to_numpy(); pos = {x: i for i, x in enumerate(S.SES)}
P = json.load(open(os.path.join(X.H, "dipq", "plan.json"))); V1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
V1 |= {int(x.replace("-", "")) for x in json.load(open(os.path.join(X.H, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"]}
R = []
for d in range(n):
    day = int(days[d]); nx = S.NEXT_SES.get(day); ev = "+".join(sorted(({"FOMC"} if nx in X.FOMC else set()) | G.KIND.get(nx, set()))) if nx else ""
    R.append(dict(day=iso(day), prev_session=iso(S.SES[pos[day] - 1]) if pos[day] else "", x=iso(nx) if nx else "", ev=ev, half=False, v1_day=day in V1, div=float(core["DIV"].get(day, 0.0)),
                  sma200=float(sma[d - 1]) if d else np.nan, prev_low=float(dl[d - 1]) if d else np.nan, prev_high=float(dh[d - 1]) if d else np.nan, prev_close=float(dc[d - 1]) if d else np.nan,
                  min6=float(dc[d - 6:d].min()) if d >= 6 else np.nan, vix_prev=float(X.VIX.get(int(days[d - 1]), np.nan)) if d else np.nan,
                  o0930=float(O[d, 0]), hi=float(Hh[d, :I56 + 1].max()), lo=float(L[d, :I56 + 1].min()), c1556=float(C[d, I56]), c1557=float(C[d, I57])))
tags, frozen, _raw = TG.derive(R, iso(X.LO), strict7=True); cut = iso(int(days[n - 6]))                       # the backtest takes no entry in the last 6 rows
ok = True


def cmp(name, mine, ref):
    global ok
    a = [(num(t["day"]), num(t["exit_day"]), round(t["ret_bp"], 1)) for t in mine if t["status"] == "closed" and t["day"] < cut]
    b = [(int(t["d"]), int(t["x"]), round(float(t["ret"]), 1)) for t in ref]
    same = len(a) == len(b) and all(x[0] == y[0] and x[1] == y[1] and abs(x[2] - y[2]) <= 0.11 for x, y in zip(a, b)); ok &= same
    print(f"{name}: here {len(a)} trades, record {len(b)}: {'SAME' if same else 'DIFFERENT'}")
    if not same: print("  here only:", sorted(set(x[:2] for x in a) - set(y[:2] for y in b)), "| record only:", sorted(set(y[:2] for y in b) - set(x[:2] for x in a)))


ref = json.load(open(os.path.join(HERE, "ecrg_result_v1.json")))
cmp("frozen rule", frozen, core["T"].to_dict("records"))
for c, k in zip(TG.CELLS, ("a", "b")):
    T = [t for t in tags if t["cell"] == c]; cmp(c, T, ref["trade_list_" + k]); blk = ref[c]
    cnt = lambda s: sum(1 for t in T if t["status"] == s and t["day"] < cut)      # noqa: E731
    same = (cnt("blocked"), cnt("skipped_own_trade_open"), cnt("dropped_no_full_session")) == (blk["blocked_nights"], blk["skipped_while_open"], blk["dropped_no_exit"]); ok &= same   # review 14
    print("  status here:", {s: sum(1 for t in T if t["status"] == s) for s in sorted({t["status"] for t in T})},
          "| record: blocked", blk["blocked_nights"], "skipped while open", blk["skipped_while_open"], "dropped", blk["dropped_no_exit"], "SAME" if same else "DIFFERENT")
print("PARITY", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
