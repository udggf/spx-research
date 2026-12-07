#!/usr/bin/env python3
"""PREREG_2026-12-07_exhaustion-close-near-miss-spy_v1.md: SPY nights whose 15:56 close position (IBS) is above 0.15 and at most 0.30, the rest of the frozen
exhaustion close rule unchanged, taken only on nights Trading Model V1 does not trade. Reuses ecrx_train2_v1.py (reviewed) for the frozen rule and the helpers.
Writes ecrn_result_v1.json.   train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrn_train2_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))                                   # review 1: the script runs with python -I
import ecrx_train2_v1 as X
S, HO, I56, I57 = X.S, X.HO, X.I56, X.I57


def ring(core, blocked, lo_, hi_):
    """The loop of ecrx_train2_v1.run with two changes: lo_ < IBS <= hi_, and a night in `blocked` (known at the close of D) is not taken."""
    days, C, nxt, DIV = core["days"], core["C"], core["nxt"], core["DIV"]; O, Hh, L = core["O"], core["Hh"], core["L"]; n = len(days); dc, dh, dl = C[:, -1], Hh.max(1), L.min(1)
    seg = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]
    sma = pd.Series(dc).groupby(seg).transform(lambda s: s.rolling(200).mean()).to_numpy()
    trades = []; busy_until = -1; dropped = 0; skipped_open = 0; n_blocked = 0
    for d in range(7, n - 6):
        if not (nxt[d - 1] and np.isfinite(sma[d - 1]) and all(nxt[d - 7:d]) and seg[d - 7] == seg[d]): continue
        inw = X.LO <= int(days[d]) <= X.HI
        last = C[d, I56]; hi, lo = Hh[d, :I56 + 1].max(), L[d, :I56 + 1].min()
        if hi <= lo: continue
        ibs = (last - lo) / (hi - lo); pv = X.VIX.get(int(days[d - 1]), np.nan)
        reg = last > sma[d - 1] or (np.isfinite(pv) and pv > 28)
        sa = last < dl[d - 1] and last / dc[d - 1] - 1 <= -0.0075; sb = last < dc[d - 6:d].min()
        if not (reg and lo_ < ibs <= hi_ and (sa or sb)): continue
        if not nxt[d] or int(days[d + 1]) in X.FOMC or int(days[d + 1]) in X.MACRO: continue
        if not inw: continue
        if int(days[d]) in blocked: n_blocked += 1; continue
        if d <= busy_until: skipped_open += 1; continue
        e = C[d, I57]; dv = 0.0; ex, how, k = None, None, d
        for j in range(1, 6):
            k = d + j
            if k >= n or not nxt[k - 1]: break
            dv += DIV.get(int(days[k]), 0.0)
            if j == 1 and O[k, 0] + dv >= e * 1.0035: ex, how = O[k, 0], "gap_open"; break
            p = C[k, I56]; hk, lk = Hh[k, :I56 + 1].max(), L[k, :I56 + 1].min(); ibk = (p - lk) / (hk - lk) if hk > lk else 0.5
            if p > dh[k - 1] or ibk > 0.75: ex, how = C[k, I57], f"close_d{j}"; break
            if j == 5: ex, how = C[k, I57], "time_5d"
        if ex is None: dropped += 1; continue
        busy_until = k
        trades.append(dict(d=int(days[d]), x=int(days[k]), ret=((ex + dv) / e - 1) * 1e4, how=how, hold=k - d, ibs=float(ibs), A=bool(sa), B=bool(sb), above=bool(last > sma[d - 1])))
    T = pd.DataFrame(trades, columns=["d", "x", "ret", "how", "hold", "ibs", "A", "B", "above"]); assert HO.keep(T.d.to_numpy(dtype=np.int64)).all()
    return T, dict(dropped_no_exit=dropped, skipped_while_open=skipped_open, blocked_model_v1_nights=n_blocked)


def block(T, yrs, bench1, info):
    o = dict(trades=X.st(T.ret), per_year=round(len(T) / yrs, 1), by_year=X.by_year(T.d, T.ret) if len(T) else {}, **info)
    if len(T):
        o.update(mean_hold=round(float(T.hold.mean()), 2), bench_mean_bp=round(bench1 * float(T.hold.mean()), 2), by_exit={k: [int(len(g)), round(float(g.ret.mean()), 1)] for k, g in T.groupby("how")},
                 A_only=X.st(T[T.A & ~T.B].ret), B_only=X.st(T[T.B & ~T.A].ret), both=X.st(T[T.A & T.B].ret))
    return o


if __name__ == "__main__":
    H, HERE = X.H, X.HERE
    days, O, Hh, L, C = S.load_min("SPY"); core = X.run("SPY"); core.update(O=O, Hh=Hh, L=L); assert (core["days"] == days).all()
    ref = json.load(open(os.path.join(HERE, "ecr_result_v1.json")))["trade_list"]; Ts = core["T"]
    assert len(ref) == len(Ts) and all(a["d"] == b.d and a["how"] == b.how and a["hold"] == b.hold and abs(a["ret"] - b.ret) < 0.06 for a, b in zip(ref, Ts.itertuples())), "SPY self-check failed"
    pos = {x: i for i, x in enumerate(S.SES)}; ses = S.SES
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); F1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
    S1 = {int(x.replace("-", "")) for x in json.load(open(os.path.join(H, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"]}
    # nights not taken, all known at the close of D: a frozen-rule trade open over the night of D (entry <= D < exit); a frozen-rule raw signal on D-1 (or D);
    # a Trading Model V1 day on D-1 or D
    b_open = {ses[i] for t in Ts.itertuples() for i in range(pos[t.d], pos[t.x])}
    b_raw = {ses[pos[x] + q] for x in core["raw"] for q in (0, 1) if pos[x] + q < len(ses)}
    b_v1 = {ses[pos[x] + q] for x in F1 | S1 if x in pos for q in (0, 1) if pos[x] + q < len(ses)}
    blocked = b_open | b_raw | b_v1; yrs = X.years_of(core["elig"], pos)
    T0, _ = ring(core, set(), -np.inf, 0.15)                                                              # review 2: the copied loop reproduces the frozen rule
    assert T0.d.tolist() == Ts.d.tolist() and T0.x.tolist() == Ts.x.tolist() and np.allclose(T0.ret, Ts.ret), "ring() self-check failed"
    T, info = ring(core, blocked, 0.15, 0.30); T2, info2 = ring(core, blocked, 0.30, 0.50)
    # review 3: a Model V1 day on D itself is fixed at 16:00, three minutes after this entry; nights the D leg alone blocks are counted (information)
    Tn, _ = ring(core, b_open | b_raw | {ses[pos[x] + 1] for x in F1 | S1 if x in pos and pos[x] + 1 < len(ses)}, 0.15, 0.30)
    info["extra_trades_if_v1_day_on_D_not_blocked_info"] = X.st(Tn[~Tn.d.isin(T.d)].ret) | dict(n=int((~Tn.d.isin(T.d)).sum()))
    # review 4: the block applies on the entry night only; trades whose hold runs into a later frozen-rule entry or Model V1 day (information)
    later = {x for x in set(Ts.d) | F1 | S1}; ov = np.array([any(t.d < y <= t.x for y in later) for t in T.itertuples()], dtype=bool)
    info["hold_runs_into_later_v1_entry_info"] = X.st(T.ret[ov]) | dict(n=int(ov.sum())); info["hold_clear_of_v1_info"] = X.st(T.ret[~ov])
    out = dict(self_check="frozen rule reproduced: %d trades" % len(Ts), first_day=core["elig"][0], last_day=core["elig"][-1], years=round(yrs, 2),
               near_ring_015_030=block(T, yrs, core["bench1"], info), far_ring_030_050_info=block(T2, yrs, core["bench1"], info2),
               frozen_rule_info=dict(trades=X.st(Ts.ret), per_year=round(len(Ts) / yrs, 1)))
    out["PASS"] = X.bars(T.d.to_numpy(dtype=np.int64), T.ret.to_numpy(dtype=float), 0.65, per_year=len(T) / yrs, min_per_year=4)
    out["trade_list"] = T.round(2).to_dict("records")
    json.dump(out, open(os.path.join(HERE, "ecrn_result_v1.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k != "trade_list"}, indent=1, default=float))
