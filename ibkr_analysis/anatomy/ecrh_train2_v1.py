#!/usr/bin/env python3
"""PREREG_2026-12-07_exhaustion-close-hold-nights_v1.md: the later nights of an open exhaustion close trade. SPY shares, 15:57 close to the next 15:57 close.
Reuses ecrx_train2_v1.py (reviewed) for the frozen rule. Writes ecrh_result_v1.json.   train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrh_train2_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ecrx_train2_v1 as X
S, I57 = X.S, X.I57; I1030 = 1030 // 100 * 60 + 30 - 571                                              # column of the bar ENDING 10:30


def passes(d, r):
    d, r = np.asarray(d, dtype=np.int64), np.asarray(r, float)
    if len(r) < 20: return False
    t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r))); a, b = r[d < 20210101], r[d > 20210101]
    return bool(r.mean() >= 20 and (r > 0).mean() >= 0.60 and t >= 2 and len(a) > 0 and len(b) > 0 and a.mean() > 0 and b.mean() > 0)


if __name__ == "__main__":
    H = X.H; days, O, Hh, L, C = S.load_min("SPY"); core = X.run("SPY"); assert (core["days"] == days).all(); T = core["T"]; assert len(T) == 79
    n = len(days); ix = {int(x): i for i, x in enumerate(days)}; nxt, DIV = core["nxt"], core["DIV"]
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); V1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
    V1 |= {int(x.replace("-", "")) for x in json.load(open(os.path.join(H, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"]}
    night = lambda m, col: ((C[m + 1, col] + DIV.get(int(days[m + 1]), 0.0)) / C[m, I57] - 1) * 1e4     # noqa: E731  15:57 of m to a clock time of the next session
    rows = []
    for t in T.itertuples():
        d, k = ix[int(t.d)], ix[int(t.x)]; assert k - d == t.hold
        for m in range(d + 1, k):                                                                       # entry day < m < exit day
            assert nxt[m] and m + 1 <= k
            dm = int(days[m]); nd = int(days[m + 1]); why = []
            if dm in core["raw"]: why.append("frozen_signal")
            if dm in V1: why.append("model_v1_day")
            if nd in X.FOMC or nd in X.MACRO: why.append("event_next")
            rows.append(dict(d=dm, entry_d=int(t.d), exit_d=int(t.x), j=m - d + 1, how=t.how, excluded="+".join(why), ret=float(night(m, I57)),
                             to_open=float(((O[m + 1, 0] + DIV.get(nd, 0.0)) / C[m, I57] - 1) * 1e4), to_1030=float(night(m, I1030))))
    R = pd.DataFrame(rows); assert R.d.is_unique and core["dropped"] == 0 and len(R) == int((T.hold - 1).sum()) == 61; V = R[R.excluded == ""]      # review 5
    first = [float(night(ix[int(t.d)], I57)) for t in T.itertuples() if t.hold >= 2 and nxt[ix[int(t.d)]]]
    es = set(core["elig"]); elig = [i for i in range(n - 1) if nxt[i] and int(days[i]) in es]; ctrl = [float(night(i, I57)) for i in elig]
    pt = V.groupby("entry_d").ret.mean().to_numpy()                                                    # review 10: one mean per trade (nights of one trade are not independent)
    out = dict(self_check="frozen rule: 79 trades, none dropped, 61 hold nights", hold_nights_all=int(len(R)), verdict_cell=X.st(V.ret), PASS=passes(V.d, V.ret),
               verdict=("too few" if len(V) < 20 else ("PASS" if passes(V.d, V.ret) else "FAIL")), per_trade_mean_info=X.st(pt),
               note="setup 1 days exist from Nov 2022 only, so in 2016-2020 a Model V1 day means an F1 day (review 3)",
               by_period={"2016_2020": X.st(V.ret[V.d < 20210101]), "2022_2025": X.st(V.ret[V.d > 20210101])}, by_year=X.by_year(V.d, V.ret) if len(V) else {},
               by_night={str(int(j)): X.st(g.ret) | dict(n=int(len(g))) for j, g in V.groupby("j")}, to_open=X.st(V.to_open), to_1030=X.st(V.to_1030),
               excluded={k: X.st(g.ret) | dict(n=int(len(g))) for k, g in R[R.excluded != ""].groupby("excluded")}, all_hold_nights_info=X.st(R.ret),
               first_night_of_trades_that_held_info=X.st(first), control_eligible_nights=X.st(ctrl), list=R.round(1).to_dict("records"))
    json.dump(out, open(os.path.join(X.HERE, "ecrh_result_v1.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k != "list"}, indent=1, default=float))
