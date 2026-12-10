#!/usr/bin/env python3
"""PREREG_2026-12-06_gap-down-buy-uptrend_v1.md: SPY gap down 0.30-0.85% above the 200-day average -> buy the open, sell 10:30; SPXW same-day call 09:32 -> 10:31."""
import os, sys, json
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import hss_train2_v1 as S
import rdf_train2_v1 as D
H = os.path.expanduser("~")
_x = pd.read_csv(os.path.join(H, "fwdD", "data", "SPY_div_current.csv")); DIV = dict(zip(pd.to_datetime(_x.ex_date).dt.strftime("%Y%m%d").astype(int), _x.amount.astype(float)))
STAMPS = [571, 572, 573, 574, 631, 632, 633, 634]


def one(d):
    Q = pd.read_parquet(D.FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(D.NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin(STAMPS) & (s.str[:6].str.strip() == "SPXW"); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"])
    e = D.osi(d); lv = D.level(Q, e, 571)
    if lv is None: return dict(date=d)
    g = D.valid(Q[(Q.exp == e) & (Q.qm == 571) & (Q.cp == "C")])
    if not len(g): return dict(date=d)
    ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
    en = D.valid(Q[(Q.exp == e) & (Q.cp == "C") & (Q.K == K) & Q.qm.isin([572, 573, 574])]).sort_values("qm", kind="stable")
    if not len(en): return dict(date=d)
    x = Q[(Q.exp == e) & (Q.cp == "C") & (Q.K == K) & (Q.qm >= 631) & (Q.qm <= 634)].sort_values("qm", kind="stable")
    bid = None if not len(x) else (float(x.bid.iloc[0]) if np.isfinite(x.bid.iloc[0]) and x.bid.iloc[0] > 0 else 0.0)
    return dict(date=d, ask=float(en.ask.iloc[0]), bid=bid)


if __name__ == "__main__":
    days, O, Hh, L, C = S.load_min("SPY"); n = len(days); dc = C[:, -1]; rows = []
    seg = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]   # review: the SMA restarts after the reserved gap
    sma = pd.Series(dc).groupby(seg).transform(lambda s: s.rolling(200).mean()).to_numpy()
    yrs_div = pd.Series([k // 10000 for k in DIV]).value_counts(); assert all(yrs_div.get(y, 0) >= 4 for y in range(2016, 2026)), yrs_div   # review: dividend file coverage
    for i in range(1, n):
        if S.NEXT_SES.get(int(days[i - 1])) != int(days[i]) or not np.isfinite(sma[i - 1]): continue
        pc = dc[i - 1] - DIV.get(int(days[i]), 0.0); gap = O[i, 0] / pc - 1; op = O[i, 0]
        rows.append(dict(d=int(days[i]), sig=bool(dc[i - 1] > sma[i - 1] and -0.0085 <= gap <= -0.0030), gap=gap,
                         r1030=(C[i, 59] / op - 1) * 1e4, r1100=(C[i, 89] / op - 1) * 1e4, rclose=(C[i, 389] / op - 1) * 1e4))
    T = pd.DataFrame(rows); assert HO.keep(T.d.to_numpy()).all(); sg, ct = T[T.sig], T[~T.sig]; out = {}
    for c in ("r1030", "r1100", "rclose"): out["A_" + c] = dict(signal=D.st(sg[c]), control=D.st(ct[c]), welch=D.welch(sg[c], ct[c]))
    out["A_by_year"] = {str(y): [int(len(g)), round(float(g.r1030.mean()), 1), round(float((g.r1030 > 0).mean()), 2)] for y, g in sg.groupby(sg.d // 10000)}
    bdays = [d for d in D.DAYS if "2022-05-02" <= d <= "2025-11-19" and d not in D.HALF]
    with Pool(4) as p: R = {r["date"]: r for r in p.map(one, bdays, chunksize=8)}
    sigs = {f"{d // 10000}-{d // 100 % 100:02d}-{d % 100:02d}" for d in sg.d}; B = []
    for d, r in R.items():
        if "ask" not in r: continue
        b = r["bid"]; B.append(dict(d=d, sig=d in sigs, missing_exit=b is None, ret=((0.0 if b is None else b) - r["ask"] - D.COMM) / r["ask"] * 100))   # review: missing exit = $0
    B = pd.DataFrame(B); out["B_spx_call_0932_1031"] = dict(signal=D.st(B[B.sig].ret), control=D.st(B[~B.sig].ret), signal_days_in_window=int(sum(1 for s in sigs if "2022-05-02" <= s <= "2025-11-19")))
    a = out["A_r1030"]["signal"]; yrs = [v for v in out["A_by_year"].values() if v[0] >= 5]; b = out["B_spx_call_0932_1031"]["signal"]
    out["PASS"] = bool(a.get("mean", -1) >= 8 and a.get("t", 0) >= 2 and a.get("win", 0) >= 0.58 and (sum(1 for v in yrs if v[1] > 0) >= 0.6 * len(yrs) if yrs else False)
                       and a.get("mean", -1) > out["A_r1030"]["control"].get("mean", 0) and b.get("mean", -1) > 0 and b.get("without_best_3", -1) > 0)
    json.dump(out, open(os.path.join(HERE, "gfo_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
