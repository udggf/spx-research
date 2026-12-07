#!/usr/bin/env python3
"""PREREG_2026-12-07_exhaustion-close-daily-1993-2015_v1.md: the exhaustion close rule in a daily form (the day's close / high / low for every 15:56 reading)
on SPY 1993 - 2015, by leg. Step 1 is a gate on seen data: the daily form against the minute form's 76 trades (calendar K) on 2016 - Nov 2025.
Step 2, only if the gate passes: signal days to 31 Dec 2015, no event veto (dates not on file). Writes ecrd93_result_v1.json.
train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrd93_train2_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
assert os.environ.get("HOLDOUT_READ") != "1", "this script reads no reserved day"
os.environ["REHEARSAL"] = "1"                                 # ecr21's import guard; only its set_calendar_K, run_with(KEEP0) and reading are used here
import holdout_2021 as HO
import ecr21_train2_v1 as E
X = E.X; H = X.H; di = lambda t: (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(np.int64)     # noqa: E731
COLS = ["d", "open", "high", "low", "close"]; READ_HI = 20151231


def daily():
    a = pd.read_csv(os.path.join(H, "mm", "in", "long_hist", "spy_daily_1993_2014_yahoo.csv")); a["d"] = di(pd.to_datetime(a["date"]))
    m = pd.read_parquet(os.path.join(H, "mm", "in", "moomoo", "daily", "SPY_none.parquet"), columns=["time_key", "open", "high", "low", "close"]); m["d"] = di(pd.to_datetime(m["time_key"]))
    m = m[HO.keep(m["d"].to_numpy())]; assert HO.keep is E.KEEP0 and int(m["d"].max()) < HO.Y2_PURGE_FIRST and not ((m["d"] >= HO.PURGE_FIRST) & (m["d"] <= HO.PURGE_LAST)).any()
    j = a.merge(m, on="d", suffixes=("_y", "_m")); j = j[(j.d >= 20130101) & (j.d <= 20141231)]; assert len(j) == 504 and int((m.d // 10000 == 2015).sum()) == 252, len(j)   # amendment 2: moomoo daily has holes in 2010-2012 (used here from 2015 only)
    chk = dict(shared_days_2013_2014=int(len(j)), high_low_within_10c=round(float((((j.high_y - j.high_m).abs() <= 0.101) & ((j.low_y - j.low_m).abs() <= 0.101)).mean()), 4), close_within_1c=round(float(((j.close_y - j.close_m).abs() <= 0.011).mean()), 4),
               open_within_3c=round(float(((j.open_y - j.open_m).abs() <= 0.031).mean()), 4),
               high_low_within_3c=round(float((((j.high_y - j.high_m).abs() <= 0.031) & ((j.low_y - j.low_m).abs() <= 0.031)).mean()), 4))
    assert chk["close_within_1c"] >= 0.98, chk
    D = pd.concat([a[a.d <= 20141231][COLS], m[m.d >= 20150101][COLS]], ignore_index=True).sort_values("d").reset_index(drop=True); assert D.d.is_unique and (D.high >= D.low).all() and D[COLS].notna().all().all() and (D.low > 0).all()
    y = pd.read_csv(os.path.join(H, "mm", "in", "long_hist", "spy_dividends_1993_2014_yahoo.csv")); c = pd.read_csv(X.DIVP["SPY"])
    DIV = {int(k): float(v) for k, v in zip(di(pd.to_datetime(y.ex_date.astype(str))), y.amount)}; n0 = len(DIV)
    DIV.update({int(k): float(v) for k, v in zip(di(pd.to_datetime(c.ex_date.astype(str))), c.amount) if int(k) >= 20150101})
    assert y.ex_date.is_unique and c.ex_date.is_unique and n0 >= 85, "dividend rows"                     # review 3
    assert all(sum(1 for k in DIV if k // 10000 == yr) == (5 if yr == 2004 else 4) for yr in range(1993, 2026)), (   # 15 Nov 2004: the special payout passed on from Microsoft
        "dividends: 4 a year expected", {yr: sum(1 for k in DIV if k // 10000 == yr) for yr in range(1993, 2026)})
    return D, DIV, chk


def run_daily(D, DIV, veto, lo, hi):
    """ecrx_train2_v1.run with the day's own close / high / low in place of the 15:56 readings; entry and close exits at the daily close."""
    days = D.d.to_numpy(dtype=np.int64); O, Hh, L, C = (D[k].to_numpy(dtype=float) for k in ("open", "high", "low", "close")); n = len(days)
    seg = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]
    sma = pd.Series(C).groupby(seg).transform(lambda s: s.rolling(200).mean()).to_numpy(); trades, elig = [], []; busy = -1
    for d in range(7, n - 6):
        if not (np.isfinite(sma[d - 1]) and seg[d - 7] == seg[d]): continue
        inw = lo <= days[d] <= hi
        if inw: elig.append(d)
        if Hh[d] <= L[d]: continue
        ibs = (C[d] - L[d]) / (Hh[d] - L[d]); pv = X.VIX.get(int(days[d - 1]), np.nan); above = C[d] > sma[d - 1]
        sa = C[d] < L[d - 1] and C[d] / C[d - 1] - 1 <= -0.0075; sb = C[d] < C[d - 6:d].min()
        if not ((above or (np.isfinite(pv) and pv > 28)) and ibs <= 0.15 and (sa or sb)): continue
        if seg[d + 1] != seg[d] or int(days[d + 1]) in veto: continue
        if d <= busy or not inw: continue
        e = C[d]; dv = 0.0; ex, how, k = None, None, d
        for j in range(1, 6):
            k = d + j
            if k >= n or seg[k] != seg[d]: break
            dv += DIV.get(int(days[k]), 0.0)
            if j == 1 and O[k] + dv >= e * 1.0035: ex, how = O[k], "gap_open"; break
            ibk = (C[k] - L[k]) / (Hh[k] - L[k]) if Hh[k] > L[k] else 0.5
            if C[k] > Hh[k - 1] or ibk > 0.75: ex, how = C[k], f"close_d{j}"; break
            if j == 5: ex, how = C[k], "time_5d"
        if ex is None: continue
        busy = k; trades.append(dict(d=int(days[d]), x=int(days[k]), ret=((ex + dv) / e - 1) * 1e4, how=how, hold=k - d, above=bool(above), A=bool(sa)))
    T = pd.DataFrame(trades, columns=["d", "x", "ret", "how", "hold", "above", "A"])
    b1 = float(np.mean([C[i + 1] / C[i] - 1 for i in elig if seg[i + 1] == seg[i]]) * 1e4)
    return T, dict(first_eligible=int(days[elig[0]]), last_eligible=int(days[elig[-1]]), eligible_nights=len(elig), bench_night_bp=round(b1, 2))


def leg(T, info):
    r = T.ret.to_numpy(dtype=float); d = T.d.to_numpy(dtype=np.int64); o = dict(trades=X.st(r) | dict(n=int(len(T))), reading=E.reading(r))
    if len(T):
        o.update(mean_hold=round(float(T.hold.mean()), 2), bench_for_hold_bp=round(info["bench_night_bp"] * float(T.hold.mean()), 1), rules_own_bars_all_four=X.bars(d, r, 0.65),
                 by_year=X.by_year(d, r), by_exit={k: [int(len(g)), round(float(g.ret.mean()), 1)] for k, g in T.groupby("how")})
    return o


def legs(T, info, eras):
    o = dict(all=leg(T, info), ordinary_leg=leg(T[T.above], info), vix28_leg=leg(T[~T.above], info), per_252_eligible_nights=round(len(T) / (info["eligible_nights"] / 252.0), 1), **info)
    for a, b in eras:
        g = T[(T.d // 10000 >= a) & (T.d // 10000 <= b)]
        o[f"era_{a}_{b}"] = dict(ordinary_leg=X.st(g[g.above].ret) | dict(n=int(g.above.sum()), reading=E.reading(g[g.above].ret)),
                                 vix28_leg=X.st(g[~g.above].ret) | dict(n=int((~g.above).sum()), reading=E.reading(g[~g.above].ret)))
    return o


if __name__ == "__main__":
    D, DIV, chk = daily(); chk["sessions_without_a_vix_close"] = [int(v) for v in D.d if not np.isfinite(X.VIX.get(int(v), np.nan))]; assert len(chk["sessions_without_a_vix_close"]) <= 5, "VIX missing"
    E.set_calendar_K(); c = E.run_with(E.KEEP0); Tm = c["T"]; assert len(Tm) == 76 and HO.keep is E.KEEP0, "the minute form's 76 trades are not reproduced"
    em = set(c["elig"]); e0 = int(min(em))                                                                # review 1, 2: the minute form needs 200 minute-bar days and is blind around half days
    Tall, i1 = run_daily(D, DIV, X.FOMC | X.MACRO, max(X.LO, e0), X.HI); Td = Tall[Tall.d.isin(em)]      # the gate compares on nights the minute form could trade
    sm, sd = float(Tm.d.isin(Td.d).mean()), float(Td.d.isin(Tm.d).mean()); dm = float(Td.ret.mean() - Tm.ret.mean()); dw = float((Td.ret > 0).mean() - (Tm.ret > 0).mean())
    gate = bool(sm >= 0.60 and sd >= 0.60 and abs(dm) <= 20 and abs(dw) <= 0.08)
    both = Tm.merge(Td, on="d", suffixes=("_m", "_d"))
    out = dict(sources_2013_2014=chk, gate=dict(PASS=gate, minute_first_eligible=e0, minute_eligible_nights=len(em), daily_first_eligible=i1["first_eligible"], daily_eligible_nights=i1["eligible_nights"],
                                                daily_trades_on_nights_the_minute_form_could_not_trade=X.st(Tall[~Tall.d.isin(em)].ret) | dict(n=int((~Tall.d.isin(em)).sum())),
                                                minute_form=X.st(Tm.ret), daily_form_with_veto=X.st(Td.ret), minute_days_also_daily=round(sm, 3), daily_days_also_minute=round(sd, 3),
                                                mean_diff_bp=round(dm, 1), winners_diff=round(dw, 3), shared_trades=int(len(both)),
                                                shared_trades_ret_minute=X.st(both.ret_m), shared_trades_ret_daily=X.st(both.ret_d), minute_only=X.st(Tm[~Tm.d.isin(Td.d)].ret), daily_only=X.st(Td[~Td.d.isin(Tm.d)].ret)))
    if gate:
        T0, i0 = run_daily(D, DIV, set(), X.LO, X.HI); out["daily_form_2016_2025_no_veto_info"] = legs(T0, i0, [(2016, 2020), (2022, 2025)])
        Tp, ip = run_daily(D, DIV, set(), 19930101, READ_HI); assert len(Tp) and Tp.d.max() <= READ_HI
        out["read_1993_2015"] = legs(Tp, ip, [(1993, 1999), (2000, 2007), (2008, 2015)]); out["trade_list_1993_2015"] = Tp.round(1).to_dict("records")
        out["VERDICT"] = dict(ordinary_leg=out["read_1993_2015"]["ordinary_leg"]["reading"], vix28_leg=out["read_1993_2015"]["vix28_leg"]["reading"])
    else:
        out["VERDICT"] = "NOT READ: the daily form is not the same rule (gate failed)"
    s = json.dumps(out, indent=1, default=float)
    with open(os.path.join(HERE, "ecrd93_result_v1.json"), "x") as fh: fh.write(s)                         # review 6: one read
    print(json.dumps({k: v for k, v in out.items() if k != "trade_list_1993_2015"}, indent=1, default=float))
