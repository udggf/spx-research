#!/usr/bin/env python3
"""PREREG_2026-12-07_exhaustion-close-removed-nights_v1.md: the nights the exhaustion close playbook removes: (a) at or below the 200-day average with VIX <= 28;
(b) the eve of a Fed / CPI / jobs day. SPY shares, the frozen entry and exit. Reuses ecrx_train2_v1.py (reviewed) for the frozen rule and helpers.
Writes ecrg_result_v1.json.   train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrg_train2_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ecrx_train2_v1 as X
S, HO, I56, I57 = X.S, X.HO, X.I56, X.I57
KIND = {}
for _e in X.MAC:
    if _e["kind"] in ("CPI", "NFP", "FOMC"): KIND.setdefault(int(_e["date"].replace("-", "")), set()).add(_e["kind"])


def loop(core, blocked, regime, veto):
    """The loop of ecrx_train2_v1.run with two switches. regime: 'frozen' (above the 200-day average, or VIX > 28) or 'calm_down' (at or below it AND VIX <= 28).
    veto: 'frozen' (a next-day Fed / CPI / jobs day is skipped) or 'eve' (ONLY those nights are taken). A night in `blocked` is not taken."""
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
        if regime == "frozen": reg = last > sma[d - 1] or (np.isfinite(pv) and pv > 28)
        else: reg = last <= sma[d - 1] and np.isfinite(pv) and pv <= 28
        sa = last < dl[d - 1] and last / dc[d - 1] - 1 <= -0.0075; sb = last < dc[d - 6:d].min()
        if not (reg and ibs <= 0.15 and (sa or sb)): continue
        if not nxt[d]: continue
        nd = int(days[d + 1]); ev = "+".join(sorted(({"FOMC"} if nd in X.FOMC else set()) | KIND.get(nd, set())))      # review 2: the kind of event
        if (veto == "frozen" and ev) or (veto == "eve" and not ev): continue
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
        trades.append(dict(d=int(days[d]), x=int(days[k]), ret=((ex + dv) / e - 1) * 1e4, how=how, hold=k - d, ev=ev, vix_prev=float(pv) if np.isfinite(pv) else None))
    T = pd.DataFrame(trades, columns=["d", "x", "ret", "how", "hold", "ev", "vix_prev"]); assert HO.keep(T.d.to_numpy(dtype=np.int64)).all()
    return T, dict(dropped_no_exit=dropped, skipped_while_open=skipped_open, blocked_nights=n_blocked)


def passes(T):
    """The prereg's bars on unrounded values. Amendment 1: if no year has 3 trades, the year bar becomes 'mean positive in both 2016-20 and 2022-25'."""
    d, r = T.d.to_numpy(dtype=np.int64), T.ret.to_numpy(dtype=float)
    if len(r) < 10: return False, 0
    t = r.mean() / (r.std(ddof=1) / np.sqrt(len(r))); ym = [r[d // 10000 == y].mean() for y in np.unique(d // 10000) if (d // 10000 == y).sum() >= 3]
    if ym: yok = sum(1 for v in ym if v > 0) >= 0.6 * len(ym)
    else: a, b = r[d < 20210101], r[d > 20210101]; yok = len(a) > 0 and len(b) > 0 and a.mean() > 0 and b.mean() > 0
    return bool((r > 0).mean() >= 0.65 and r.mean() >= 20 and t >= 2 and yok), len(ym)


def block(T, yrs, bench1, info):
    o = dict(trades=X.st(T.ret), per_year=round(len(T) / yrs, 1), by_year=X.by_year(T.d, T.ret) if len(T) else {}, **info)
    if len(T): o.update(mean_hold=round(float(T.hold.mean()), 2), bench_mean_bp=round(bench1 * float(T.hold.mean()), 2), by_exit={k: [int(len(g)), round(float(g.ret.mean()), 1)] for k, g in T.groupby("how")})
    o["PASS"], o["years_with_3plus"] = passes(T)
    return o


if __name__ == "__main__":
    H, HERE = X.H, X.HERE
    days, O, Hh, L, C = S.load_min("SPY"); core = X.run("SPY"); core.update(O=O, Hh=Hh, L=L); assert (core["days"] == days).all(); Ts = core["T"]
    T0, _ = loop(core, set(), "frozen", "frozen")
    assert len(Ts) == 79 and T0.d.tolist() == Ts.d.tolist() and T0.x.tolist() == Ts.x.tolist() and np.allclose(T0.ret, Ts.ret), "loop self-check failed"
    pos = {x: i for i, x in enumerate(S.SES)}; ses = S.SES; nx = lambda x, q: ses[pos[x] + q] if x in pos and pos[x] + q < len(ses) else None      # noqa: E731
    P = json.load(open(os.path.join(H, "dipq", "plan.json"))); F1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
    S1 = {int(x.replace("-", "")) for x in json.load(open(os.path.join(H, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"]}
    # known at the close of D: a frozen-rule trade open over the night of D (entry <= D < exit); the frozen rule's raw signal on D-1; a Model V1 day on D-1 or D
    b_open = {ses[i] for t in Ts.itertuples() for i in range(pos[t.d], pos[t.x])}
    b_raw_prev = {nx(x, 1) for x in core["raw"]} - {None}
    b_v1_prev = {nx(x, 1) for x in F1 | S1} - {None}; b_v1 = ({nx(x, 0) for x in F1 | S1} - {None}) | b_v1_prev
    blocked = b_open | b_raw_prev | b_v1; yrs = X.years_of(core["elig"], pos)
    Ta, ia = loop(core, blocked, "calm_down", "frozen"); Tb, ib = loop(core, blocked, "frozen", "eve")
    assert set(Tb.d) <= core["raw"] and not set(Ta.d) & core["raw"] and not set(Tb.d) & set(Ts.d)          # review 4
    out = dict(self_check="frozen rule reproduced: 79 trades", first_day=core["elig"][0], last_day=core["elig"][-1], years=round(yrs, 2),
               a_calm_downtrend=block(Ta, yrs, core["bench1"], ia), b_event_eve=block(Tb, yrs, core["bench1"], ib))
    out["b_event_eve"]["by_event"] = {k: [int(len(g)), round(float(g.ret.mean()), 1)] for k, g in Tb.groupby("ev")} if len(Tb) else {}
    # review 3: a Model V1 day on D is fixed at 16:00, three minutes after this entry; the trades that leg alone removes (information)
    for key, T, reg, veto in (("a_calm_downtrend", Ta, "calm_down", "frozen"), ("b_event_eve", Tb, "frozen", "eve")):
        Tn, _ = loop(core, b_open | b_raw_prev | b_v1_prev, reg, veto); extra = Tn[~Tn.d.isin(T.d)]
        out[key]["extra_trades_if_v1_day_on_D_not_blocked_info"] = X.st(extra.ret) | dict(n=int(len(extra)))
    Tb2, _ = loop(core, b_open | b_raw_prev, "frozen", "eve"); out["b_event_eve"]["without_the_model_v1_block_info"] = X.st(Tb2.ret)
    out["trade_list_a"] = Ta.round(1).to_dict("records"); out["trade_list_b"] = Tb.round(1).to_dict("records")
    json.dump(out, open(os.path.join(HERE, "ecrg_result_v1.json"), "w"), indent=1, default=float)
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("trade_list")}, indent=1, default=float))
