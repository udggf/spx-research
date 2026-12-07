#!/usr/bin/env python3
"""PREREG_2026-12-07_follow-through-early-out_v1.md: conditional early exits (E30, E60, STOP50, FED) for the frozen follow-through trade, on the real SPXW
quotes of sfo_train2_v1.py (same trades, strike, entry, costs). Each arm is compared with HOLD trade by trade. Seen days: a design step.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfe_train2_v1.py"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfo_train2_v1 as O                                                       # reviewed quote handling: FILES, HALF, valid(), level(), osi(), COMM, LASTDAY
H = os.path.expanduser("~"); NY = "America/New_York"; COMM = O.COMM; KG = O.KG; RES = os.path.join(HERE, "sfe_result_v1.json")


def one(job):
    d, t0, cp = job
    Q = pd.read_parquet(O.FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = (Q.qm >= t0) & (Q.qm <= 958) & (s.str[:6].str.strip() == "SPXW") & (s.str[6:12] == O.osi(d)); Q = Q[keep].copy(); s = s[keep]
    Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q["bid"] = np.nan_to_num(Q.bid.to_numpy(float), nan=0.0); Q = Q.drop_duplicates(["cp", "K", "qm"])
    lv = O.level(Q, t0)
    if lv is None: return dict(date=d, why="no_level")
    g = O.valid(Q[(Q.qm == t0) & (Q.cp == cp)])
    if not len(g): return dict(date=d, why="no_entry")
    ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))]); leg = Q[(Q.cp == cp) & (Q.K == K)].sort_values("qm", kind="stable")
    e = O.valid(leg[leg.qm.isin([t0 + 1, t0 + 2, t0 + 3])])
    if not len(e): return dict(date=d, why="no_entry")
    eq = int(e.qm.iloc[0]); path = leg[leg.qm > eq]
    return dict(date=d, why=None, K=K, ask=float(e.ask.iloc[0]), entry_qm=eq, qm=path.qm.to_numpy(int).tolist(), bid=[b if b > 0 else 0.0 for b in path.bid.to_numpy(float).tolist()])


def first_bid(r, m, w=3):
    """Bid of the first quote row in stamps m..m+w (None if no row)."""
    for q_, b in zip(r["qm"], r["bid"]):
        if m <= q_ <= m + w: return b
        if q_ > m + w: break
    return None


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 5: return dict(n=int(len(a)))
    return dict(n=int(len(a)), mean=float(a.mean()), t=float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))) if a.std(ddof=1) > 0 else float("nan"), win=float((a > 0).mean() * 100), median=float(np.median(a)))


if __name__ == "__main__":
    assert not os.path.exists(RES), "one read: the result file exists"
    import sft_train2_v1 as S
    T, _ = S.trades(20220110, 20251119, "2022-01", "2025-11", 20220103); T = T.copy(); T = T[T[KG].sum(axis=1) >= 2].reset_index(drop=True)
    T["ds"] = T.d.astype(str).str[:4] + "-" + T.d.astype(str).str[4:6] + "-" + T.d.astype(str).str[6:8]
    HO.refuse(T.d.to_numpy(), "sfe trades"); assert HO.keep(T.d.to_numpy()).all() and (T.ds <= O.LASTDAY).all()
    J = T[T.ds.isin(O.FILES) & ~T.ds.isin(O.HALF)].reset_index(drop=True)
    bars = S.G["load_bars"]("2022-01", "2025-11", 20220103, 20251119); px = bars.set_index(["di", "m"])["close"]; assert px.index.is_unique      # amendment 1 (review 2)
    vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_yahoo_daily.csv")); vx["date"] = vx.date.astype(str).str[:10]; vx = vx[(vx.date >= "2022-01-01") & (vx.date <= O.LASTDAY)].dropna(subset=["close"]).sort_values("date")
    vd = vx.date.to_numpy(); vc = vx.close.to_numpy(float)
    FED = {e["date"] for e in json.load(open(os.path.join(H, "mm", "gex", "cal", "macro_2021_2026.json"))) if e["kind"] == "FOMC" and e["date"] <= O.LASTDAY}
    with Pool(4) as p: R = p.map(one, [(r.ds, int(r.t0), "C" if r.s > 0 else "P") for r in J.itertuples()], chunksize=8)
    R = {r["date"]: r for r in R}; rows = []; drops = dict(frozen_with_file=int(len(J)))
    cnt = lambda k: drops.__setitem__(k, drops.get(k, 0) + 1)                   # noqa: E731
    for r_ in J.itertuples():
        q = R[r_.ds]
        if q["why"]: cnt(q["why"]); continue
        ask = q["ask"]; ret = lambda b: (b - ask - COMM) / ask * 100            # noqa: E731
        hb = first_bid(q, 955)
        if hb is None: cnt("no_1555_row"); continue
        t0 = int(r_.t0); s = int(r_.s); k = int(np.searchsorted(vd, r_.ds))
        row = dict(date=r_.ds, yr=int(r_.ds[:4]), t0=t0, s=s, vix=float(vc[k - 1]) if k > 0 else np.nan, fed_day=bool(r_.ds in FED), HOLD=ret(hb))
        e_px = float(px.get((r_.d, t0 + 1), np.nan)); assert np.isfinite(e_px), "SPY entry bar missing"     # amendment 1 (review 1)
        for n in (30, 60):                                                      # E: conditional on SPY; X: every trade (control)
            m = t0 + 1 + n; row[f"E{n}"] = row["HOLD"]; row[f"X{n}"] = row["HOLD"]; row[f"E{n}_sold"] = False
            if m + 3 >= 955: cnt(f"E{n}_too_late_hold"); continue                                           # too late in the day for this arm: HOLD
            b = first_bid(q, m + 1, 2); p_n = float(px.get((r_.d, m), np.nan))
            if b is None: cnt(f"E{n}_no_quote_row_hold"); continue
            row[f"X{n}"] = ret(b)                                               # amendment 1 (review 6): the clock control needs no SPY bar
            if not np.isfinite(p_n): cnt(f"E{n}_no_spy_bar_hold"); continue
            if (p_n - e_px) * s <= 0: row[f"E{n}"] = ret(b); row[f"E{n}_sold"] = True
        row["STOP50"] = row["HOLD"]; row["STOP50_sold"] = False
        for q_, b in zip(q["qm"], q["bid"]):
            if q_ >= 952: break
            if b <= 0.5 * ask:
                if b <= 0: cnt("STOP50_trigger_zero_bid")                   # amendment 1 (review 3)
                b2 = first_bid(q, q_ + 1, 2)
                if b2 is None: cnt("STOP50_fallback_hold")
                else: row["STOP50"] = ret(b2); row["STOP50_sold"] = True
                break
        row["FED"] = row["HOLD"]; row["FED_sold"] = False
        if row["fed_day"] and t0 + 1 < 830:
            b = first_bid(q, 835)
            if b is None: cnt("FED_fallback_hold")
            else: row["FED"] = ret(b); row["FED_sold"] = True
        rows.append(row)
    D = pd.DataFrame(rows); assert HO.keep(np.array([O.di(v) for v in D.date])).all()
    ref = json.load(open(os.path.join(HERE, "sfo_result_v1.json")))["groups"]["FROZEN"]["ATM_X1555"]
    assert len(D) == ref["n"] and abs(D.HOLD.mean() - ref["mean"]) < 1e-6, "HOLD figure of the option-quote test not reproduced"
    ARMS = ["E30", "E60", "STOP50", "FED"]; res = dict(drops=drops, fed_days_traded=int(D.fed_day.sum()), arms={})
    vb = (("under 15", 0, 15), ("15 to 20", 15, 20), ("20 to 28", 20, 28), ("over 28", 28, 999))

    def cut(X, a):
        dif = X[a] - X.HOLD; sold = X[a + "_sold"]
        return dict(arm=st(X[a]), hold=st(X.HOLD), paired_diff=st(dif), sold_pct=float(sold.mean() * 100) if len(X) else None,
                    sold_trades_if_held=st(X.HOLD[sold]), sold_trades_as_sold=st(X[a][sold]), kept_trades=st(X.HOLD[~sold]))
    for a in ARMS:
        r = dict(all=cut(D, a), calls=cut(D[D.s > 0], a), puts=cut(D[D.s < 0], a), by_year={int(y): cut(X, a) for y, X in D.groupby("yr")},
                 by_vix={lab: cut(D[(D.vix >= lo) & (D.vix < hi)], a) for lab, lo, hi in vb})
        if a in ("E30", "E60"): r["clock_control_all"] = st(D["X" + a[1:]]); r["beats_clock_control"] = bool(D[a].mean() > D["X" + a[1:]].mean())
        if a == "FED": r["fed_day_trades"] = cut(D[D.FED_sold], a)
        pdm = r["all"]["paired_diff"]; yp = sum(1 for y in (2022, 2023, 2024, 2025) if (r["by_year"].get(y, {}).get("paired_diff", {}).get("mean") or -1) > 0)
        r["years_positive"] = yp
        r["KEPT"] = bool(a != "FED" and pdm.get("mean", -1) > 0 and pdm.get("t", 0) >= 2.0 and yp >= 3 and (r["calls"]["paired_diff"].get("mean") or -1) > 0 and (r["puts"]["paired_diff"].get("mean") or -1) > 0
                         and r.get("beats_clock_control", True))
        res["arms"][a] = r
    kept = [a for a in ARMS if res["arms"][a]["KEPT"]]; res["KEPT_ARMS"] = kept
    res["FORM_CARRIED_FORWARD"] = max(kept, key=lambda a: res["arms"][a]["all"]["paired_diff"]["t"]) if kept else "HOLD"
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); D.to_csv(os.path.join(HERE, "sfe_trades_v1.csv"), index=False); print(json.dumps(res, default=float))
