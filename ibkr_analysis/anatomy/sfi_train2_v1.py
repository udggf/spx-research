#!/usr/bin/env python3
"""PREREG_2026-12-07_up-signal-cheap-dear-and-itm_v1.md: card-UP frozen trades of the two reviewed runs (sfo: SPX May 2022 - 19 Nov 2025; sfc: SPY 2019-2020).
Adds (a) Q = implied move (ATM call mid + put mid at stamp t0, % of level) / usual move (mean |SPY move| from minute t0 to 15:55 over the previous 20
sessions), known at t0; (b) a call about 0.65% in the money. Seen days: a design step. Writes sfi_result_v1.json and sfi_trades_v1.csv.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfi_train2_v1.py"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
from scipy import stats
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfo_train2_v1 as O                                                       # reviewed: FILES (SPX), valid(), level(), st(), osi(), di()
import sfc_train2_v1 as C                                                       # reviewed: FILES (SPY 2019-2020)
NY = "America/New_York"; RES = os.path.join(HERE, "sfi_result_v1.json"); COMM = {"SPX": O.COMM, "SPY": C.COMM}


def load(period, d, stamps):
    if period == "SPX": Q = pd.read_parquet(O.FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]); root = "SPXW"
    else: Q = pd.read_parquet(C.FILES[d], columns=["symbol", "bid_px_00", "ask_px_00"]).reset_index(); root = "SPY"
    Q = Q.rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"}); s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin(stamps) & (s.str[:6].str.strip() == root) & (s.str[6:12] == O.osi(d)); Q = Q[keep].copy(); s = s[keep]
    Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q["bid"] = np.nan_to_num(Q.bid.to_numpy(float), nan=0.0)
    return Q.drop_duplicates(["cp", "K", "qm"])


def leg(Q, cp, K, t0, comm):
    """Same fill rule as the reviewed runs: first valid ask in t0+1..t0+3; bid of the first row in 955..958 (<= 0 = 0). % of price paid, or None."""
    g = Q[(Q.cp == cp) & (Q.K == K)]; e = O.valid(g[g.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")
    x = g[(g.qm >= 955) & (g.qm <= 958)].sort_values("qm", kind="stable")
    if not len(e): return dict(miss="entry")
    a = float(e.ask.iloc[0])
    if not len(x): return dict(miss="exit", ask=a, at0=(0.0 - a - comm) / a * 100)          # amendment 1 (review 1): a missing exit row is costed at $0 beside the main figure
    b = float(x.bid.iloc[0]); b = b if b > 0 else 0.0
    return dict(miss=None, ask=a, ret=(b - a - comm) / a * 100, at0=(b - a - comm) / a * 100, usd=(b - a - comm) * 100)


def atm_pair(price, off):
    """Price of the at-the-level pair implied by a pair quoted at a strike `off` away from the level (normal model): price = sig * g(off / sig),
    g(d) = 2 phi(d) + d (2 Phi(d) - 1); returns sig * g(0). Solved by bisection; price must exceed off."""
    g = lambda d: 2 * stats.norm.pdf(d) + d * (2 * stats.norm.cdf(d) - 1)        # noqa: E731
    lo, hi = 1e-9, price * 5.0
    for _ in range(80):
        mid = (lo + hi) / 2
        if mid * g(off / mid) < price: lo = mid
        else: hi = mid
    return float((lo + hi) / 2 * g(0.0))


def one(job):
    period, d, t0 = job; Q = load(period, d, [t0, t0 + 1, t0 + 2, t0 + 3, 955, 956, 957, 958]); out = dict(period=period, date=d, t0=t0, why=None)
    lv = O.level(Q, t0)
    if lv is None: out["why"] = "no_level"; return out
    gc = O.valid(Q[(Q.qm == t0) & (Q.cp == "C")])
    if not len(gc): out["why"] = "no_entry"; return out
    ks = np.array(sorted(gc.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))]); out.update(level=lv, K=K)
    c0 = gc[gc.K == K]; p0 = O.valid(Q[(Q.qm == t0) & (Q.cp == "P") & (Q.K == K)])
    if len(p0) and float(c0.bid.iloc[0]) > 0 and float(p0.bid.iloc[0]) > 0:        # the measure needs a two-sided quote on both legs at t0
        pair = float((c0.bid.iloc[0] + c0.ask.iloc[0]) / 2 + (p0.bid.iloc[0] + p0.ask.iloc[0]) / 2); out["implied_raw_pct"] = pair / lv * 100
        out["implied_pct"] = atm_pair(pair, abs(lv - K)) / lv * 100 if pair > abs(lv - K) else None      # amendment 1 (review 3): read at the level, not at the strike
    Ki = K - 2.0 if period == "SPY" else float(ks[int(np.argmin(np.abs(ks - lv * 0.9935)))]); out["K_itm"] = Ki
    cm = COMM[period]; out["atm"] = leg(Q, "C", K, t0, cm); out["itm"] = leg(Q, "C", Ki, t0, cm); out["put"] = leg(Q, "P", K, t0, cm)
    return out


def usual_moves(bars, jobs):
    """Mean |close(955) / close(t0) - 1| in % over the 20 sessions before each trade day (at least 15 with both bars)."""
    px = {int(d): dict(zip(g["m"].to_numpy(), g["close"].to_numpy(float))) for d, g in bars.groupby("di", sort=True)}; days = sorted(px); ix = {d: i for i, d in enumerate(days)}; out = {}
    for d, t0 in jobs:
        i = ix.get(O.di(d))
        if i is None or i < 20: continue
        v = [abs(px[p][955] / px[p][t0] - 1.0) * 100 for p in days[i - 20:i] if 955 in px[p] and t0 in px[p]]
        if len(v) >= 15: out[(d, t0)] = float(np.mean(v))
    return out


if __name__ == "__main__":
    assert not os.path.exists(RES), "one read: the result file exists"
    import sft_train2_v1 as S
    A0 = pd.read_csv(os.path.join(HERE, "sfo_trades_v1.csv")); A = A0[A0.frozen & (A0.s > 0) & A0.ATM_X1555.notna()]
    B0 = pd.read_csv(os.path.join(HERE, "sfc_trades_v1.csv")); B = B0[B0.frozen & (B0.s > 0) & B0.OPT.notna()]
    known = {("SPX", r.date): (r.ATM_X1555, r.ATM_X1555_pair, r.spy_c) for r in A.itertuples()} | {("SPY", r.date): (r.OPT, r.PAIR, r.spy_c) for r in B.itertuples()}
    drops0 = dict(SPX_up_frozen_no_atm=int((A0.frozen & (A0.s > 0) & A0.ATM_X1555.isna()).sum()), SPY_up_frozen_no_atm=int((B0.frozen & (B0.s > 0) & B0.OPT.isna()).sum()))   # amendment 1 (review 2)
    assert len(A) == 203 and len(B) == 71, "trade counts differ from the reviewed runs"                # amendment 1 (review 7)
    jobs = [("SPX", r.date, int(r.t0)) for r in A.itertuples()] + [("SPY", r.date, int(r.t0)) for r in B.itertuples()]
    dd = np.array([O.di(j[1]) for j in jobs]); HO.refuse(dd, "sfi trades"); assert HO.keep(dd).all() and max(j[1] for j in jobs) <= O.LASTDAY
    um = usual_moves(S.G["load_bars"]("2022-01", "2025-11", 20220103, 20251119), [(j[1], j[2]) for j in jobs if j[0] == "SPX"])
    um |= usual_moves(S.G["load_bars"]("2018-11", "2020-12", 20181101, 20201222), [(j[1], j[2]) for j in jobs if j[0] == "SPY"])
    with Pool(4) as p: R = p.map(one, jobs, chunksize=8)
    rows = []; drops = dict(drops0); cnt = lambda k: drops.__setitem__(k, drops.get(k, 0) + 1)   # noqa: E731
    for r in R:
        per = r["period"]
        if r["why"] or r["atm"].get("ret") is None: raise SystemExit("a trade of the reviewed runs could not be rebuilt: %s %s" % (per, r["date"]))
        ref = known[(per, r["date"])]; assert abs(r["atm"]["ret"] - ref[0]) < 1e-6, "ATM call of %s %s not reproduced" % (per, r["date"])
        nn = lambda v: np.nan if v is None else v                               # noqa: E731
        row = dict(period=per, date=r["date"], yr=int(r["date"][:4]), t0=r["t0"], level=r["level"], K=r["K"], ATM=r["atm"]["ret"], PAIR=ref[1], spy_c=ref[2], implied_pct=nn(r.get("implied_pct")),
                   implied_raw_pct=nn(r.get("implied_raw_pct")), usual_pct=um.get((r["date"], r["t0"]), np.nan), PUT=nn(r["put"].get("ret")), ITM=nn(r["itm"].get("ret")), ITM_at0=nn(r["itm"].get("at0")),
                   ITM_ask=nn(r["itm"].get("ask")), ITM_usd=nn(r["itm"].get("usd")), itm_depth_pct=(r["level"] - r["K_itm"]) / r["level"] * 100)
        row["Q"] = row["implied_pct"] / row["usual_pct"] if (np.isfinite(row["implied_pct"]) and np.isfinite(row["usual_pct"]) and row["usual_pct"] > 0) else np.nan
        row["Q_raw"] = row["implied_raw_pct"] / row["usual_pct"] if (np.isfinite(row["implied_raw_pct"]) and np.isfinite(row["usual_pct"]) and row["usual_pct"] > 0) else np.nan
        if not np.isfinite(row["implied_pct"]): cnt(per + "_no_implied")           # amendment 1 (review 5): the two causes apart
        if not np.isfinite(row["usual_pct"]): cnt(per + "_no_usual")
        if r["itm"]["miss"]: cnt(per + "_itm_no_" + r["itm"]["miss"])
        rows.append(row)
    D = pd.DataFrame(rows); res = dict(drops=drops, n={p: int((D.period == p).sum()) for p in ("SPX", "SPY")}, periods={})

    def cut(X): return dict(ATM=O.st(X.ATM), ITM=O.st(X.ITM), ITM_at0=O.st(X.ITM_at0), Q_raw_median=float(X.Q_raw.median()) if X.Q_raw.notna().any() else None, PAIR=O.st(X.PAIR), PUT=O.st(X.PUT), spy_c=O.st(X.spy_c), Q_median=float(X.Q.median()) if X.Q.notna().any() else None)
    for per in ("SPX", "SPY"):
        X = D[D.period == per]; M = X[X.Q.notna()].copy(); M["third"] = pd.qcut(M.Q, 3, labels=["low", "mid", "high"]) if len(M) >= 9 else "low"
        rho = stats.spearmanr(M.Q, M.ATM) if len(M) >= 10 else None
        r_ = dict(all=cut(X), Q=dict(n=int(len(M)), quartiles=[float(v) for v in M.Q.quantile([0.25, 0.5, 0.75])] if len(M) else None, share_under_1=float((M.Q < 1).mean() * 100) if len(M) else None,
                                     share_under_1_25=float((M.Q < 1.25).mean() * 100) if len(M) else None, implied_median=float(M.implied_pct.median()) if len(M) else None,
                                     usual_median=float(M.usual_pct.median()) if len(M) else None),
                  fixed={"CHEAP under 1.00": cut(M[M.Q < 1.0]), "MIDDLE 1.00-1.25": cut(M[(M.Q >= 1.0) & (M.Q < 1.25)]), "DEAR over 1.25": cut(M[M.Q >= 1.25]), "CHEAP + MIDDLE": cut(M[M.Q < 1.25])},
                  thirds={k: cut(M[M.third == k]) for k in ("low", "mid", "high")}, spearman_Q_vs_ATM=None if rho is None else [float(rho[0]), float(rho[1])],
                  spearman_Q_vs_ITM=None if rho is None else [float(v) for v in stats.spearmanr(M.Q[M.ITM.notna()], M.ITM[M.ITM.notna()])],
                  by_year={int(y): cut(g) | {"Q_share_under_1_25": float((g.Q.dropna() < 1.25).mean() * 100) if g.Q.notna().any() else None} for y, g in X.groupby("yr")}, itm_depth_median_pct=float(X.itm_depth_pct.median()),
                  itm_median_premium_usd=float(X.ITM_ask.median() * 100), itm_usd=O.st(X.ITM_usd))
        lo, hi = r_["thirds"]["low"]["ATM"].get("mean"), r_["thirds"]["high"]["ATM"].get("mean"); cm = r_["fixed"]["CHEAP + MIDDLE"]["ATM"]
        r_["low_third_beats_high"] = bool(lo is not None and hi is not None and lo > hi); r_["rank_corr_negative"] = bool(rho is not None and rho[0] < 0)
        r_["cheap_middle_positive_20"] = bool(cm.get("n", 0) >= 20 and (cm.get("mean") or -1) > 0)
        it = r_["all"]["ITM"]; m, t = it.get("mean", float("nan")), it.get("t", float("nan")); r_["ITM_label"] = "HOLDS" if (m > 0 and t >= 1.5) else ("SAME SIGN" if m > 0 else "DOES NOT HOLD")
        res["periods"][per] = r_
    P = res["periods"]; sup = all(P[p]["low_third_beats_high"] and P[p]["rank_corr_negative"] for p in P)
    res["MEASURE"] = "USABLE" if (sup and all(P[p]["cheap_middle_positive_20"] for p in P)) else ("SUPPORTED" if sup else "NOT SUPPORTED")
    res["ITM_CARRIES_IT"] = bool(all((P[p]["all"]["ITM"].get("mean") or -1) > 0 for p in P))
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); D.to_csv(os.path.join(HERE, "sfi_trades_v1.csv"), index=False); print(json.dumps(res, default=float))
