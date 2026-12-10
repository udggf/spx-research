#!/usr/bin/env python3
"""PREREG_2026-12-06_late-selloff-overnight_v1.md: SPY down >= 1.0% open->15:30 and a further >= 0.25% 15:00->15:55; measure 15:55 -> next open (bp);
SPX next-day call 16:01 -> 09:36 (cycle 38 pricing); QQQ / DIA / IWM information; overlap with Model V1. Writes lso_result_v1.json."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/mm/conf_v1"))
import holdout_2021 as HO
import hss_train2_v1 as S
H = os.path.expanduser("~")


def signals(f, lo, hi):
    days, O, Hh, L, C = S.load_min(f); w = (days >= lo) & (days <= hi); days, O, C = days[w], O[w], C[w]; rows = []
    for d in range(len(days) - 1):
        if S.NEXT_SES.get(int(days[d])) != int(days[d + 1]): continue                                  # next array day = next session
        op = O[d, 0]; r1 = C[d, 930 - 571] / op - 1; r2 = C[d, 955 - 571] / C[d, 900 - 571] - 1      # 15:30 close (bar 930 = index 359), 15:55 vs 15:00
        x0 = C[d, 955 - 571]; dv = DIV.get(f, {}).get(int(days[d + 1]), 0.0)                              # review 4: dividend added back on an ex-date overnight
        on = ((O[d + 1, 0] + dv) / x0 - 1) * 1e4; t1030 = ((C[d + 1, 630 - 571] + dv) / x0 - 1) * 1e4; tcl = ((C[d + 1, 389] + dv) / x0 - 1) * 1e4
        rows.append(dict(d=int(days[d]), sig=bool(r1 <= -0.010 and r2 <= -0.0025), on=on, t1030=t1030, tclose=tcl, exdiv=dv > 0))
    return pd.DataFrame(rows)


DIV = {}
for _f in ("SPY", "QQQ", "DIA"):
    _p = os.path.join(H, "fwdD", "data", f"{_f}_div_current.csv")
    if os.path.exists(_p):
        _x = pd.read_csv(_p); DIV[_f] = dict(zip(pd.to_datetime(_x.ex_date).dt.strftime("%Y%m%d").astype(int), _x.amount.astype(float)))


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    sd = a.std(ddof=1); return dict(n=int(len(a)), mean=round(float(a.mean()), 2), t=round(float(a.mean() / (sd / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean()), 2),
                                    median=round(float(np.median(a)), 2), without_best_3=round(float(np.sort(a)[:-3].mean()), 2))


if __name__ == "__main__":
    out = {}
    T = signals("SPY", 20160104, 20251119); assert HO.keep(T.d.to_numpy()).all()
    sg, ct = T[T.sig], T[~T.sig]
    out["A_spy"] = {c: dict(signal=st(sg[c]), control=st(ct[c])) for c in ("on", "t1030", "tclose")}
    out["A_spy"]["by_year"] = {str(y): [int(len(g)), round(float(g.on.mean()), 1)] for y, g in sg.groupby(sg.d // 10000)}
    out["A_spy"]["signal_days"] = [int(x) for x in sg.d]
    for f in ("QQQ", "DIA", "IWM"):
        Tf = signals(f, 20181120, 20251119); s_ = Tf[Tf.sig]; out["C_" + f] = dict(signal=st(s_.on), control=st(Tf[~Tf.sig].on), n=int(len(s_)))
    out["A_spy"]["signal_exdiv_overnights"] = int(sg.exdiv.sum())
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); F1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
    F1 = {d for d in F1 if HO.keep(np.array([d]))[0]}                                                   # review 5
    pos = {d: i for i, d in enumerate(S.SES)}; F1i = {pos[d] for d in F1 if d in pos}
    out["C_overlap_F1_within_1_session"] = int(sum(1 for d in sg.d if d in pos and any(pos[d] + k in F1i for k in (-1, 0, 1))))
    import cycle38_exit_time_v1 as c38                                                                  # B: SPX options, 2022-05 .. 2025-11-18
    c38.EXITS = dict(X0936=576, X1030=630); c38.STAMPS = [961, 962, 963] + [m + j for m in c38.EXITS.values() for j in range(4)]
    days = [d for d in c38.DAYS[:-1] if "2022-05-02" <= d <= "2025-11-18" and c38.NEXT[d] <= "2025-11-19"]
    sigs = {f"{d // 10000}-{d // 100 % 100:02d}-{d % 100:02d}" for d in sg.d}; rows = []
    days = [d for d in days if int(c38.NEXT[d].replace("-", "")) == S.NEXT_SES.get(int(d.replace("-", "")))]    # review 1: no missing quote file in between
    from multiprocessing import Pool
    need = sorted(set(days) | {c38.NEXT[d] for d in days})
    with Pool(4) as pl: RQ = dict(zip(need, pl.map(c38.one, need, chunksize=8)))                          # review 2: each file read once
    for d in days:
        if d in c38.HALF or c38.NEXT[d] in c38.HALF: continue
        a = RQ[d]
        if "E1" not in a: continue
        b = RQ[c38.NEXT[d]]; ex, K, ask, F = a["E1"]; r = dict(d=d, sig=d in sigs)
        for xn in c38.EXITS:
            bid = b["exit"][xn].get((ex, K)); r[xn] = None if bid is None else (bid - ask - c38.COMM) / ask * 100
        rows.append(r)
    B = pd.DataFrame(rows); out["B_spx"] = {xn: dict(signal=st(B[B.sig][xn].dropna()), control=st(B[~B.sig][xn].dropna())) for xn in c38.EXITS}
    out["B_spx"]["trades"] = B[B.sig][["d", "X0936", "X1030"]].round(1).to_dict("records")
    out["B_spx"]["signal_days_in_window_without_a_trade"] = int(sum(1 for s in sigs if "2022-05-02" <= s <= "2025-11-18") - int(B.sig.sum()))   # review 3
    a = out["A_spy"]["on"]["signal"]; yrs = [v for v in out["A_spy"]["by_year"].values() if v[0] >= 3]; b = out["B_spx"]["X0936"]["signal"]
    out["PASS"] = bool(a.get("mean", -1) >= 8 and a.get("t", 0) >= 2 and a.get("mean", -1) > out["A_spy"]["on"]["control"].get("mean", 0)
                       and (sum(1 for v in yrs if v[1] > 0) >= 0.6 * len(yrs) if yrs else False) and b.get("mean", -1) > 0 and b.get("without_best_3", -1) > 0)
    json.dump(out, open(os.path.join(HERE, "lso_result_v1.json"), "w"), indent=1, default=float); print(json.dumps({k: v for k, v in out.items() if k not in ("B_spx",)} | {"B": {k: v for k, v in out["B_spx"].items() if k != "trades"}}, indent=1, default=float))
