#!/usr/bin/env python3
"""PREREG_2026-12-07_follow-through-options-2019-2020_v1.md: the frozen follow-through trade (sft_train2_v1.trades() on its check span, unchanged) as a real
same-day SPY option, 2019-2020. ATM on the card's side, first valid ask in stamps t0+1..t0+3, 15:55-15:58 bid, $1.30 round trip, % of price paid.
Quote handling = sfo_train2_v1.py (valid(), level()). One read. Writes sfc_result_v1.json and sfc_trades_v1.csv.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfc_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfo_train2_v1 as O                                                       # reviewed: valid(), level(), st(), osi(), di()
H = os.path.expanduser("~"); NY = "America/New_York"; COMM = 0.013; KG = ["A", "C", "D", "E"]; FIRST, LAST = "2019-01-02", "2020-12-22"
RES = os.path.join(HERE, "sfc_result_v1.json"); HALF = {"2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27"}
FILES = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(H, "mm", "in", "opra_0dte", "*.parquet")) if FIRST <= os.path.basename(f)[:10] <= LAST}


def one(job):
    d, t0 = job; stamps = [t0, t0 + 1, t0 + 2, t0 + 3, 955, 956, 957, 958]
    Q = pd.read_parquet(FILES[d], columns=["symbol", "bid_px_00", "ask_px_00"]).reset_index().rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin(stamps) & (s.str[:6].str.strip() == "SPY") & (s.str[6:12] == O.osi(d)); Q = Q[keep].copy(); s = s[keep]
    Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q["bid"] = np.nan_to_num(Q.bid.to_numpy(float), nan=0.0); Q = Q.drop_duplicates(["cp", "K", "qm"])
    out = dict(date=d, t0=t0, level=O.level(Q, t0), legs={})
    if out["level"] is None: return out
    for cp in ("C", "P"):
        g = O.valid(Q[(Q.qm == t0) & (Q.cp == cp)])
        if not len(g): continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - out["level"])))])
        leg = Q[(Q.cp == cp) & (Q.K == K)]; e = O.valid(leg[leg.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")
        if not len(e): continue
        r = dict(K=K, ask=float(e.ask.iloc[0]), bid0=float(e.bid.iloc[0]), entry_qm=int(e.qm.iloc[0]), k_gap=float(abs(K - out["level"])))
        x = leg[(leg.qm >= 955) & (leg.qm <= 958)].sort_values("qm", kind="stable")
        if not len(x): r["X"] = None; r["X_mid"] = None
        else:
            b = float(x.bid.iloc[0]); a = float(x.ask.iloc[0]); b = b if b > 0 else 0.0; r["X"] = b; r["X_mid"] = (b + a) / 2 if (np.isfinite(a) and a >= b) else b
        out["legs"][cp] = r
    return out


if __name__ == "__main__":
    assert not os.path.exists(RES), "one read: the result file exists"
    import sft_train2_v1 as S
    T, skipped = S.trades(20190102, 20201222, "2018-11", "2020-12", 20181101); T = T.copy(); T["frozen"] = T[KG].sum(axis=1) >= 2
    ref = json.load(open(os.path.join(HERE, "sft_result_v1.json")))["check_2019_2020"]["gated"]; fz = T[T.frozen]
    assert len(fz) == ref["to_1555"]["n"] and abs(fz.rc.mean() - S.COST - ref["to_1555_after_cost"]["mean_raw"]) < 1e-6, "frozen SPY figures (check block) not reproduced"
    T["ds"] = T.d.astype(str).str[:4] + "-" + T.d.astype(str).str[4:6] + "-" + T.d.astype(str).str[6:8]
    HO.refuse(T.d.to_numpy(), "sfc trades"); assert HO.keep(T.d.to_numpy()).all() and (T.ds >= FIRST).all() and (T.ds <= LAST).all()
    vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_yahoo_daily.csv")); vx["date"] = vx.date.astype(str).str[:10]; vx = vx[(vx.date >= "2018-12-01") & (vx.date <= LAST)].dropna(subset=["close"]).sort_values("date"); assert vx.date.is_unique
    vd = vx.date.to_numpy(); vc = vx.close.to_numpy(float)
    T["vix"] = [float(vc[np.searchsorted(vd, x) - 1]) if np.searchsorted(vd, x) > 0 else np.nan for x in T.ds]             # the last close BEFORE the trade day
    drops = dict(trade_days=int(len(T)), frozen_trade_days=int(T.frozen.sum()), no_quote_file=int((~T.ds.isin(FILES)).sum()), frozen_no_quote_file=int((T.frozen & ~T.ds.isin(FILES)).sum()),
                 half_day=int((T.ds.isin(FILES) & T.ds.isin(HALF)).sum()))
    J = T[T.ds.isin(FILES) & ~T.ds.isin(HALF)].reset_index(drop=True)
    with Pool(4) as p: R = p.map(one, list(zip(J.ds, J.t0.astype(int))), chunksize=8)
    R = {r["date"]: r for r in R}; rows = []

    def cnt(k, fz_=False):
        drops[k] = drops.get(k, 0) + 1
        if fz_: drops["frozen_" + k] = drops.get("frozen_" + k, 0) + 1
    for r_ in J.itertuples():
        q = R[r_.ds]
        if q["level"] is None: cnt("no_level", r_.frozen); continue
        me, ot = ("C", "P") if r_.s > 0 else ("P", "C"); a, b = q["legs"].get(me), q["legs"].get(ot)
        if a is None: cnt("no_entry", r_.frozen); continue
        row = dict(date=r_.ds, yr=int(r_.ds[:4]), t0=int(r_.t0), s=int(r_.s), frozen=bool(r_.frozen), vix=r_.vix, covid=bool("2020-02-20" <= r_.ds <= "2020-04-30"), spy_c=float(r_.rc - S.COST),
                   level=q["level"], K=a["K"], k_gap=a["k_gap"], ask=a["ask"], spread_pct=(a["ask"] - a["bid0"]) / a["ask"] * 100, entry_qm=a["entry_qm"])
        row["OPT_at0"] = ((a["X"] or 0.0) - a["ask"] - COMM) / a["ask"] * 100
        if a["X"] is None: cnt("no_exit_row", r_.frozen)
        else:
            row["OPT"] = (a["X"] - a["ask"] - COMM) / a["ask"] * 100; mid0 = (a["ask"] + a["bid0"]) / 2; row["OPT_mid"] = (a["X_mid"] - mid0) / mid0 * 100; row["usd"] = (a["X"] - a["ask"] - COMM) * 100
            if b is not None and b["X"] is not None and b["K"] == a["K"]:
                row["OTHER"] = (b["X"] - b["ask"] - COMM) / b["ask"] * 100; row["PAIR"] = (a["X"] + b["X"] - a["ask"] - b["ask"] - 2 * COMM) / (a["ask"] + b["ask"]) * 100
        rows.append(row)
    D = pd.DataFrame(rows); assert HO.keep(np.array([O.di(v) for v in D.date])).all()
    for c in ("OPT", "OPT_mid", "usd", "OTHER", "PAIR"):
        if c not in D: D[c] = np.nan
    D["spy_c_same"] = D.spy_c.where(D.OPT.notna()); cols = ("OPT", "OPT_at0", "OPT_mid", "OTHER", "PAIR", "usd", "spread_pct", "k_gap", "spy_c_same")

    def cut(X): return {c: O.st(X[c]) for c in cols} | {"median_premium_usd": float(X.ask.median() * 100) if len(X) else None}
    F = D[D.frozen]; C = F[F.s > 0]; P = F[F.s < 0]
    res = dict(drops=drops, skipped_by_builder=skipped, ALL=cut(F), CALLS=cut(C), PUTS=cut(P), UNGATED=cut(D), UNGATED_calls=cut(D[D.s > 0]), UNGATED_puts=cut(D[D.s < 0]), REJECTED=cut(D[~D.frozen]))
    for nm, X in (("ALL", F), ("CALLS", C), ("PUTS", P)):
        res[nm + "_by_year"] = {int(y): cut(g) for y, g in X.groupby("yr")}
        res[nm + "_covid_window"] = cut(X[X.covid]); res[nm + "_outside_covid"] = cut(X[~X.covid])
        res[nm + "_by_vix"] = {lab: cut(X[(X.vix >= lo) & (X.vix < hi)]) for lab, lo, hi in (("under 15", 0, 15), ("15 to 20", 15, 20), ("20 to 28", 20, 28), ("over 28", 28, 999))}
        res[nm + "_by_entry_time"] = {lab: cut(X[(X.t0 >= a_) & (X.t0 < b_)]) for lab, a_, b_ in (("09:45-10:00", 0, 601), ("10:05-10:30", 601, 631), ("10:35-12:00", 631, 721), ("later", 721, 2000))}

    def label(x): m, t = x.get("mean", float("nan")), x.get("t", float("nan")); return "HOLDS" if (m > 0 and t >= 1.5) else ("SAME SIGN" if m > 0 else "DOES NOT HOLD")
    order = ["DOES NOT HOLD", "SAME SIGN", "HOLDS"]
    for nm in ("ALL", "CALLS"):
        la, lb = label(res[nm]["OPT"]), label(res[nm]["OPT_at0"]); res["VERDICT_" + nm] = min(la, lb, key=order.index); res["labels_" + nm] = [la, lb]
    pp = P[P.covid].OPT.dropna(); pc = float(pp.mean()) if len(pp) else None; res["puts_in_covid_window_n"] = int(len(pp))   # amendment 1 (review 3): reported under 5 trades too
    res["PUTS_IN_THE_CRASH"] = None if pc is None else ("puts paid in the crash" if pc > 0 else "puts did not pay in the crash")
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); D.to_csv(os.path.join(HERE, "sfc_trades_v1.csv"), index=False); print(json.dumps(res, default=float))
