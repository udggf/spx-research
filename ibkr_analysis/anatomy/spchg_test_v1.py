#!/usr/bin/env python3
"""PREREG_2026-12-07_carbon-r2-index-change-flow_v1.md, test step: SPY into the close of T-1 (the last session before an S&P 500 change takes effect), by the
size of the value gap between the added and the removed companies (cid/spchg/dates_v1.csv from spchg_caps_v1.py). Writes cid/spchg_result_v1.json.
train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I spchg_test_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import hss_train2_v1 as S
D = os.path.join(HERE, "cid", "spchg"); LO, HI = 20160104, 20251119
col = lambda hhmm: (hhmm // 100) * 60 + hhmm % 100 - 571                                            # noqa: E731  column of the 1-minute bar ENDING at that clock time
WINS = [(1400, 1415), (1415, 1430), (1430, 1445), (1445, 1500), (1500, 1515), (1515, 1530), (1530, 1545), (1545, 1559), (1545, 1600)]


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    return dict(n=int(len(a)), mean_bp=round(float(a.mean()), 2), t=round(float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))), 2), down_share=round(float((a > 0).mean()), 3))


if __name__ == "__main__":
    d, O, H, L, C = S.load_min("SPY"); d = d.astype(np.int64); assert HO.keep(d).all(); ix = {int(x): i for i, x in enumerate(d)}; pos = {x: i for i, x in enumerate(S.SES)}
    sig = lambda i, a, b: -(C[i, col(b)] / C[i, col(a)] - 1) * 1e4                                    # noqa: E731  signed return of a SHORT from clock a to clock b, bp
    Dt = pd.read_csv(os.path.join(D, "dates_v1.csv")); Dt = Dt[(Dt.T1 >= LO) & (Dt.T1 <= HI)].copy(); Dt[["adds", "rems"]] = Dt[["adds", "rems"]].fillna("")     # review 6
    Dt["held"] = Dt.T1.isin(ix); Dt["r"] = [sig(ix[t], 1545, 1559) if t in ix else np.nan for t in Dt.T1]
    t1 = pd.to_datetime(Dt.T1.astype(str)); Dt["third_friday"] = (t1.dt.dayofweek == 4) & (t1.dt.day >= 15) & (t1.dt.day <= 21)
    Dt["bucket"] = np.where(Dt.gap_bn >= 30, "30+", np.where(Dt.gap_bn >= 10, "10-30", np.where(Dt.gap_bn >= 0, "0-10", "neg")))
    Ev = pd.read_csv(os.path.join(D, "events_v1.csv")); spin = set(Ev.T1[Ev.reason.astype(str).str.contains("spin|spun", case=False)])
    Dt["spinoff"] = Dt.T1.isin(spin)                                                                    # amendment 2: a spin-off is handed to holders, nothing is bought
    V = Dt[Dt.complete & Dt.held & (Dt.gap_bn >= 30)]

    def day_raw(X, off):                                                                                # the 15:45-15:59 window `off` sessions from the effective day T (T-1 is -1)
        v = []
        for t in X.T1:
            j = pos[int(t)] + 1 + off
            if 0 <= j < len(S.SES) and S.SES[j] in ix and LO <= S.SES[j] <= HI: v.append(sig(ix[S.SES[j]], 1545, 1559))
        return np.array(v, float)
    day_profile = lambda X: {f"T{off:+d}": st(day_raw(X, off)) for off in range(-5, 3)}               # noqa: E731
    bk = {b: Dt[Dt.complete & Dt.held & (Dt.bucket == b)].r.to_numpy(dtype=float) for b in ("neg", "0-10", "10-30", "30+")}
    allr = np.array([sig(i, 1545, 1559) for i in range(len(d)) if LO <= d[i] <= HI])
    out = dict(coverage=dict(dates_in_window=int(len(Dt)), held=int(Dt.held.sum()), complete_and_held=int((Dt.complete & Dt.held).sum()), gap30_held=int(((Dt.gap_bn >= 30) & Dt.held).sum()),
                             gap30_complete_held=int(len(V))),                                          # review 7
               all_sessions_same_window=st(allr), verdict_cell=st(V.r), verdict_by_year={str(int(y)): [int(len(g)), round(float(g.r.mean()), 1)] for y, g in V.groupby(V.T1 // 10000)},
               buckets_complete={b: st(v) for b, v in bk.items()},
               incomplete_dates=st(Dt[~Dt.complete & Dt.held].r), incomplete_gap30_known_values=st(Dt[~Dt.complete & Dt.held & (Dt.gap_bn >= 30)].r),
               verdict_without_spinoffs_info=st(V[~V.spinoff].r), known_gap30_all_no_spinoffs_info=st(Dt[Dt.held & ~Dt.spinoff & (Dt.gap_bn >= 30)].r),
               verdict_third_friday=st(V[V.third_friday].r), verdict_other_days=st(V[~V.third_friday].r), all_change_dates=st(Dt[Dt.held].r),
               day_profile_verdict=day_profile(V), day_profile_all_change_dates=day_profile(Dt[Dt.held]),
               window_profile_verdict={f"{a}-{b}": st([sig(ix[t], a, b) for t in V.T1]) for a, b in WINS})
    r = V.r.to_numpy(dtype=float); rm = lambda a: float(np.mean(a)) if len(a) >= 3 else np.inf          # noqa: E731  review 5: unrounded means; a cell under 3 dates cannot be beaten
    ok = len(r) >= 12 and r.mean() >= 6 and r.mean() / (r.std(ddof=1) / np.sqrt(len(r))) >= 2
    out["FOUND"] = bool(ok and r.mean() > rm(day_raw(V, -2)) and r.mean() > rm(day_raw(V, 0)) and rm(bk["0-10"]) < rm(bk["10-30"]) < r.mean())
    keep = ["T1", "E", "gap_bn", "adds", "rems", "flags", "third_friday", "spinoff", "r"]
    out["verdict_dates"] = V[keep].round(1).to_dict("records"); out["incomplete_gap30_dates"] = Dt[~Dt.complete & Dt.held & (Dt.gap_bn >= 30)][keep].round(1).to_dict("records")
    json.dump(out, open(os.path.join(HERE, "cid", "spchg_result_v1.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k not in ("verdict_dates", "incomplete_gap30_dates")}, indent=1, default=float))
