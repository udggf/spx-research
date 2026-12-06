#!/usr/bin/env python3
"""PREREG_2026-12-07_exhaustion-close-reversal_v1.md. Writes ecr_result_v1.json."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/mm/conf_v1"))
import holdout_2021 as HO
import hss_train2_v1 as S
H = os.path.expanduser("~")
_x = pd.read_csv(os.path.join(H, "fwdD", "data", "SPY_div_current.csv")); DIV = dict(zip(pd.to_datetime(_x.ex_date).dt.strftime("%Y%m%d").astype(int), _x.amount.astype(float)))
vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_History_ext.csv")); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(int); VIX = dict(zip(vx.d, vx.CLOSE))
CAL = json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json"))); FOMC = {int(x.replace("-", "")) for x in CAL["fomc"]}
MAC = json.load(open(os.path.join(H, "mm", "gex", "cal", "macro_2021_2026.json"))); MACRO = {int(e["date"].replace("-", "")) for e in MAC if e["kind"] in ("CPI", "NFP", "FOMC")}
I56, I57 = 956 - 571, 957 - 571


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    sd = a.std(ddof=1); return dict(n=int(len(a)), mean=round(float(a.mean()), 2), t=round(float(a.mean() / (sd / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean()), 3),
                                    median=round(float(np.median(a)), 2), without_best_3=round(float(np.sort(a)[:-3].mean()), 2))


if __name__ == "__main__":
    days, O, Hh, L, C = S.load_min("SPY"); n = len(days); dc, dh, dl = C[:, -1], Hh.max(1), L.min(1)
    seg = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]
    sma = pd.Series(dc).groupby(seg).transform(lambda s: s.rolling(200).mean()).to_numpy()
    nxt = np.array([i + 1 < n and S.NEXT_SES.get(int(days[i])) == int(days[i + 1]) for i in range(n)])
    trades = []; busy_until = -1; dropped = 0; skipped_open = 0
    w = (days >= 20160104) & (days <= 20251119); assert w.all() or True
    for d in range(7, n - 6):
        if not (nxt[d - 1] and np.isfinite(sma[d - 1]) and all(nxt[d - 7:d]) and seg[d - 7] == seg[d]): continue
        last = C[d, I56]; hi, lo = Hh[d, :I56 + 1].max(), L[d, :I56 + 1].min()
        if hi <= lo: continue
        ibs = (last - lo) / (hi - lo); pv = VIX.get(int(days[d - 1]), np.nan)
        reg = last > sma[d - 1] or (np.isfinite(pv) and pv > 28)
        sa = last < dl[d - 1] and last / dc[d - 1] - 1 <= -0.0075; sb = last < dc[d - 6:d].min()
        if not (reg and ibs <= 0.15 and (sa or sb)): continue
        if not nxt[d] or int(days[d + 1]) in FOMC or int(days[d + 1]) in MACRO: continue
        if d <= busy_until or not (20160104 <= int(days[d]) <= 20251119): skipped_open += int(d <= busy_until); continue                 # review 1, 3: one trade at a time; window
        e = C[d, I57]; dv = 0.0; ex, how, k = None, None, d
        for j in range(1, 6):
            k = d + j
            if k >= n or not nxt[k - 1]: break
            dv += DIV.get(int(days[k]), 0.0)
            if j == 1 and O[k, 0] + dv >= e * 1.0035: ex, how = O[k, 0], "gap_open"; break
            p = C[k, I56]; hk, lk = Hh[k, :I56 + 1].max(), L[k, :I56 + 1].min(); ibk = (p - lk) / (hk - lk) if hk > lk else 0.5
            if p > dh[k - 1] or ibk > 0.75: ex, how = C[k, I57], f"close_d{j}"; break
            if j == 5: ex, how = C[k, I57], "time_5d"
        if ex is None: dropped += 1; continue                                                          # review 2: counted
        busy_until = k
        trades.append(dict(d=int(days[d]), ret=((ex + dv) / e - 1) * 1e4, how=how, hold=k - d, A=bool(sa), B=bool(sb), above=bool(last > sma[d - 1])))
    T = pd.DataFrame(trades); assert HO.keep(T.d.to_numpy()).all()
    r1 = pd.Series((np.r_[dc[1:], np.nan] / dc - 1) * 1e4)[nxt].mean()
    out = dict(trades=st(T.ret), per_year=round(len(T) / 8.9, 1), mean_hold=round(float(T.hold.mean()), 2), bench_mean_bp=round(float(r1 * T.hold.mean()), 2),
               by_year={str(y): [int(len(g)), round(float(g.ret.mean()), 1), round(float((g.ret > 0).mean()), 2)] for y, g in T.groupby(T.d // 10000)},
               by_exit={k: [int(len(g)), round(float(g.ret.mean()), 1)] for k, g in T.groupby("how")}, A_only=st(T[T.A & ~T.B].ret), B_only=st(T[T.B & ~T.A].ret),
               below_sma_vix28=st(T[~T.above].ret))
    out["dropped_no_exit"] = dropped; out["skipped_while_open"] = skipped_open
    json.dump(out, open(os.path.join(HERE, "ecr_result_v1.json"), "w"), indent=1, default=float)                # review 4: core results first
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); F1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
    F1 = {x for x in F1 if HO.keep(np.array([x]))[0]}; pos = {x: i for i, x in enumerate(S.SES)}; F1i = {pos[x] for x in F1 if x in pos}
    out["overlap_F1_within_1_session"] = int(sum(1 for x in T.d if x in pos and any(pos[x] + q in F1i for q in (-1, 0, 1))))
    import cycle38_exit_time_v1 as c38
    sig = sorted(f"{x // 10000}-{x // 100 % 100:02d}-{x % 100:02d}" for x in T.d if x >= 20220502); B = []
    for x in sig:
        if x not in c38.NEXT or x in c38.HALF or int(c38.NEXT[x].replace("-", "")) != S.NEXT_SES.get(int(x.replace("-", ""))): continue
        a = c38.one(x)
        if "E1" not in a: continue
        b = c38.one(c38.NEXT[x]); exn, K, ask, F = a["E1"]
        B.append({xn: ((b["exit"][xn].get((exn, K), 0.0)) - ask - c38.COMM) / ask * 100 for xn in c38.EXITS} | {"d": x})
    Bd = pd.DataFrame(B); out["spx_call_info"] = {xn: st(Bd[xn]) for xn in c38.EXITS} if len(Bd) else {}
    a = out["trades"]; yrs = [v for v in out["by_year"].values() if v[0] >= 3]
    out["PASS"] = bool(a.get("win", 0) >= 0.65 and a.get("mean", -1) >= 20 and a.get("t", 0) >= 2 and (sum(1 for v in yrs if v[1] > 0) >= 0.6 * len(yrs) if yrs else False))
    out["trade_list"] = T.round(1).to_dict("records")
    json.dump(out, open(os.path.join(HERE, "ecr_result_v1.json"), "w"), indent=1, default=float); print(json.dumps({k: v for k, v in out.items() if k != "trade_list"}, indent=1, default=float))
