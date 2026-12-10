#!/usr/bin/env python3
"""PREREG_2026-12-07_exhaustion-close-qqq-dia-iwm-shares_v1.md: the frozen exhaustion close rule (ecr_train2_v1.py) on QQQ / DIA / IWM shares, and the nights
it adds that SPY's rule and Trading Model V1 do not already trade. The rule loop is a copy of ecr_train2_v1.py; run on SPY it must reproduce ecr_result_v1.json.
Writes ecrx_result_v1.json.   train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrx_train2_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/mm/conf_v1"))
import holdout_2021 as HO
import hss_train2_v1 as S
H = os.path.expanduser("~"); LO, HI = 20160104, 20251119; FUNDS = ("QQQ", "DIA", "IWM")
DIVP = dict(SPY=os.path.join(H, "fwdD", "data", "SPY_div_current.csv"), QQQ=os.path.join(H, "fwdD", "data", "QQQ_div_current.csv"),
            DIA=os.path.join(H, "fwdD", "data", "DIA_div_current.csv"), IWM=os.path.join(H, "mm", "betf_out", "IWM_div.csv"))
vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_History_ext.csv")); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(int); VIX = dict(zip(vx.d, vx.CLOSE))
CAL = json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json"))); FOMC = {int(x.replace("-", "")) for x in CAL["fomc"]}
MAC = json.load(open(os.path.join(H, "mm", "gex", "cal", "macro_2021_2026.json"))); MACRO = {int(e["date"].replace("-", "")) for e in MAC if e["kind"] in ("CPI", "NFP", "FOMC")}
I56, I57 = 956 - 571, 957 - 571


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    sd = a.std(ddof=1); return dict(n=int(len(a)), mean=round(float(a.mean()), 2), t=round(float(a.mean() / (sd / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean()), 3),
                                    median=round(float(np.median(a)), 2))


def by_year(d, r):
    g = pd.DataFrame(dict(y=np.asarray(d) // 10000, r=np.asarray(r, float))).groupby("y").r
    return {str(int(y)): [int(len(x)), round(float(x.mean()), 1), round(float((x > 0).mean()), 2)] for y, x in g}


def bars(d, r, min_win, per_year=None, min_per_year=None):
    """The prereg's bars on unrounded values: winners, mean >= +20 bp, t >= 2, positive in >= 60% of the years with >= 3."""
    r = np.asarray(r, float); d = np.asarray(d)
    if len(r) < 3: return False
    t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r))); ym = [r[d // 10000 == y].mean() for y in np.unique(d // 10000) if (d // 10000 == y).sum() >= 3]
    ok = (r > 0).mean() >= min_win and r.mean() >= 20 and t >= 2 and len(ym) > 0 and sum(1 for v in ym if v > 0) >= 0.6 * len(ym)
    return bool(ok and (min_per_year is None or per_year >= min_per_year))


def run(sym):
    """ecr_train2_v1.py's loop for one fund. Returns the trades, the raw signal days (rule true, before the veto and the one-trade-at-a-time skip) and the eligible days."""
    x = pd.read_csv(DIVP[sym]); DIV = dict(zip(pd.to_datetime(x.ex_date.astype(str)).dt.strftime("%Y%m%d").astype(int), x.amount.astype(float)))
    assert sum(1 for k in DIV if 20190101 <= k <= 20251231) >= 12, f"{sym}: dividend file not read"                # review 5
    days, O, Hh, L, C = S.load_min(sym); n = len(days); dc, dh, dl = C[:, -1], Hh.max(1), L.min(1)
    seg = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]
    sma = pd.Series(dc).groupby(seg).transform(lambda s: s.rolling(200).mean()).to_numpy()
    nxt = np.array([i + 1 < n and S.NEXT_SES.get(int(days[i])) == int(days[i + 1]) for i in range(n)])
    trades, raw, elig = [], [], []; busy_until = -1; dropped = 0; skipped_open = 0
    for d in range(7, n - 6):
        if not (nxt[d - 1] and np.isfinite(sma[d - 1]) and all(nxt[d - 7:d]) and seg[d - 7] == seg[d]): continue
        inw = LO <= int(days[d]) <= HI
        if inw: elig.append(int(days[d]))
        last = C[d, I56]; hi, lo = Hh[d, :I56 + 1].max(), L[d, :I56 + 1].min()
        if hi <= lo: continue
        ibs = (last - lo) / (hi - lo); pv = VIX.get(int(days[d - 1]), np.nan)
        reg = last > sma[d - 1] or (np.isfinite(pv) and pv > 28)
        sa = last < dl[d - 1] and last / dc[d - 1] - 1 <= -0.0075; sb = last < dc[d - 6:d].min()
        if not (reg and ibs <= 0.15 and (sa or sb)): continue
        if inw: raw.append(int(days[d]))
        if not nxt[d] or int(days[d + 1]) in FOMC or int(days[d + 1]) in MACRO: continue
        if d <= busy_until or not inw: skipped_open += int(d <= busy_until); continue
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
        trades.append(dict(d=int(days[d]), x=int(days[k]), ret=((ex + dv) / e - 1) * 1e4, how=how, hold=k - d, A=bool(sa), B=bool(sb), above=bool(last > sma[d - 1])))
    T = pd.DataFrame(trades, columns=["d", "x", "ret", "how", "hold", "A", "B", "above"]); assert HO.keep(T.d.to_numpy(dtype=np.int64)).all()   # review 6: a fund with no trade
    es = set(elig); r1 = np.array([dc[i + 1] / dc[i] - 1 for i in range(n - 1) if nxt[i] and int(days[i]) in es]) * 1e4
    return dict(T=T, raw=set(raw), elig=elig, dropped=dropped, skipped=skipped_open, bench1=float(r1.mean()), days=days, C=C, nxt=nxt, DIV=DIV)


def years_of(elig, pos):
    """Review 3: years = exchange sessions (half days included) between each segment's first and last eligible day, over 252."""
    p = np.array([pos[x] for x in elig]); cut = np.r_[0, np.where(np.diff(p) > 20)[0] + 1, len(p)]
    return float(sum(p[b - 1] - p[a] + 1 for a, b in zip(cut[:-1], cut[1:])) / 252.0)


def pooled(A, col, yrs, pos, spy1_of):
    NN = A[A[col]].groupby("d").agg(ret=("ret", "mean"), k=("fund", "count"), funds=("fund", lambda v: "+".join(v))).reset_index()
    d, r = NN.d.to_numpy(dtype=np.int64), NN.ret.to_numpy(dtype=float); p = np.array([pos[x] for x in d], dtype=int)
    cl = np.r_[0, np.cumsum(np.diff(p) > 5)] if len(p) else np.array([], int); rc = pd.Series(r).groupby(cl).mean().to_numpy() if len(p) else r   # review 4
    o = dict(nights=st(r), per_year=round(len(NN) / yrs, 1), by_year=by_year(d, r) if len(d) else {}, seg_2019_2020=st(r[d < 20210101]), seg_2022_2025=st(r[d > 20210101]),
             clusters_within_5_sessions_info=st(rc), funds_per_night={str(int(k)): int(v) for k, v in NN.k.value_counts().sort_index().items()},
             spy_shares_next_close_info=st([spy1_of(x) for x in d]))
    return NN, o, bars(d, r, 0.60, per_year=len(NN) / yrs, min_per_year=5)


if __name__ == "__main__":
    R = {s: run(s) for s in ("SPY",) + FUNDS}
    ref = json.load(open(os.path.join(HERE, "ecr_result_v1.json")))["trade_list"]; Ts = R["SPY"]["T"]
    assert len(ref) == len(Ts) and all(a["d"] == b.d and a["how"] == b.how and a["hold"] == b.hold and abs(a["ret"] - b.ret) < 0.06 for a, b in zip(ref, Ts.itertuples())), "SPY self-check failed"
    pos = {x: i for i, x in enumerate(S.SES)}
    spy_raw = {pos[x] for x in R["SPY"]["raw"]}; spy_open = {i for t in Ts.itertuples() for i in range(pos[t.d], pos[t.x])}       # nights with entry <= D < exit
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); F1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
    S1 = {int(x.replace("-", "")) for x in json.load(open(os.path.join(H, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"]}
    v1 = {pos[x] for x in F1 | S1 if x in pos}
    near = lambda i, s, qs: any(i + q in s for q in qs)                                                    # noqa: E731
    # Amendment 1 (review 1): the VERDICT label uses only what is known at the close of D (D-1 and D). The prereg's first label also looked at D+1, which drops
    # nights whose next day was weak and so flatters the kept nights; it is kept as information only.
    new_k = lambda d: not (near(pos[d], spy_raw, (-1, 0)) or pos[d] in spy_open or near(pos[d], v1, (-1, 0)))            # noqa: E731
    new_p = lambda d: not (near(pos[d], spy_raw, (-1, 0, 1)) or pos[d] in spy_open or near(pos[d], v1, (-1, 0, 1)))      # noqa: E731
    out = dict(self_check="SPY reproduces ecr_result_v1.json: %d trades" % len(Ts), f1_days=[int(min(F1)), int(max(F1)), len(F1)], setup1_days=[int(min(S1)), int(max(S1)), len(S1)],
               note="setup 1 days are known from Nov 2022 only: in 2019-2020 a new night is judged against SPY's rule and F1 alone", funds={}); parts = []
    for s in FUNDS:
        r = R[s]; T = r["T"].copy(); T["new"] = [new_k(x) for x in T.d]; T["new_prereg_label"] = [new_p(x) for x in T.d]; T["fund"] = s; yrs = years_of(r["elig"], pos); N = T[T.new]; parts.append(T)
        out["funds"][s] = dict(first_day=r["elig"][0], last_day=r["elig"][-1], years=round(yrs, 2), trades=st(T.ret), per_year=round(len(T) / yrs, 1), mean_hold=round(float(T.hold.mean()), 2),
                               bench_mean_bp=round(r["bench1"] * float(T.hold.mean()), 2), by_year=by_year(T.d, T.ret), above_sma=st(T[T.above].ret), below_sma_vix28=st(T[~T.above].ret),
                               by_exit={k: [int(len(g)), round(float(g.ret.mean()), 1)] for k, g in T.groupby("how")}, raw_signals=len(r["raw"]), dropped_no_exit=r["dropped"],
                               skipped_while_open=r["skipped"], new_nights=st(N.ret), new_per_year=round(len(N) / yrs, 1), new_by_year=by_year(N.d, N.ret),
                               on_spy_or_v1_nights=st(T[~T.new].ret), FUND_HOLDS=bars(T.d.to_numpy(dtype=np.int64), T.ret.to_numpy(dtype=float), 0.65))
    A = pd.concat(parts, ignore_index=True); eligU = sorted(set().union(*[set(R[s]["elig"]) for s in FUNDS])); yrsU = years_of(eligU, pos)
    d_, C_, nx_, dv_ = R["SPY"]["days"], R["SPY"]["C"], R["SPY"]["nxt"], R["SPY"]["DIV"]; ip = {int(x): i for i, x in enumerate(d_)}
    spy1_of = lambda x: ((C_[ip[x] + 1, I57] + dv_.get(int(d_[ip[x] + 1]), 0.0)) / C_[ip[x], I57] - 1) * 1e4 if x in ip and nx_[ip[x]] else np.nan   # noqa: E731
    NN, o, ok = pooled(A, "new", yrsU, pos, spy1_of); o.update(first_day=eligU[0], last_day=eligU[-1], years=round(yrsU, 2)); out["pooled_new_nights"] = o
    NP, op, okp = pooled(A, "new_prereg_label", yrsU, pos, spy1_of); op["would_pass"] = okp; out["pooled_prereg_label_with_D_plus_1_info"] = op
    only = A[A.new & ~A.new_prereg_label].groupby("d").ret.mean(); out["nights_removed_only_by_D_plus_1_info"] = st(only.to_numpy()) | dict(n=int(len(only)))
    w = (Ts.d >= eligU[0]) & (Ts.d <= eligU[-1]); out["spy_own_rule_same_window_info"] = dict(trades=st(Ts[w].ret), per_year=round(int(w.sum()) / yrsU, 1))
    out["all_fund_trade_dates_info"] = dict(dates=int(A.d.nunique()), new_dates=int(len(NN)), share_new=round(len(NN) / max(1, A.d.nunique()), 3))
    out["NEW_NIGHTS_PASS"] = ok
    out["new_night_list"] = NN.round(1).to_dict("records"); out["trade_list"] = A.drop(columns=["A", "B"]).round(1).to_dict("records")
    json.dump(out, open(os.path.join(HERE, "ecrx_result_v1.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if k not in ("trade_list", "new_night_list")}, indent=1, default=float))
