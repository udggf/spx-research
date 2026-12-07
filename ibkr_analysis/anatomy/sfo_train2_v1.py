#!/usr/bin/env python3
"""PREREG_2026-12-07_follow-through-option-quotes_v1.md: the frozen follow-through trade (sft_train2_v1.trades(), unchanged) costed on real same-day SPXW quotes.
Verdict arm: ATM option on the card's side, bought at the first valid ask in stamps t0+1..t0+3, sold at the 15:55-15:58 bid, $2.60 round trip, % of price paid.
Quote handling follows rdf_train2_v1.py (cycle 33's reviewed code). Days up to 19 Nov 2025 only. Writes sfo_result_v1.json and sfo_trades_v1.csv.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfo_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
H = os.path.expanduser("~"); NY = "America/New_York"; COMM = 0.026; LASTDAY = "2025-11-19"; KG = ["A", "C", "D", "E"]; HOLDS = (60, 120, 180)
RES = os.path.join(HERE, "sfo_result_v1.json")
HALF = {"2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}                  # amendment 1 (review 8): half days left out, as rdf
FILES = {}
for sub in ("friend2_spx", "friend_spx"):                                       # friend_spx wins where both exist (as cycles 29-41)
    for f in glob.glob(os.path.join(H, "mm", "gex", sub, "*.cbbo.parquet")): FILES[os.path.basename(f)[:10]] = f
FILES = {d: f for d, f in FILES.items() if "2022-05-02" <= d <= LASTDAY}
di = lambda d: int(d.replace("-", ""))                                          # noqa: E731
osi = lambda d: d[2:4] + d[5:7] + d[8:10]                                       # noqa: E731


def valid(g): return g[(g.ask > 0) & (g.bid >= 0) & (g.bid <= g.ask)]


def level(Q, m):
    g = valid(Q[Q.qm == m]); c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
    if len(ks) < 3: return None
    cm, pm = (c.bid + c.ask).reindex(ks) / 2, (p.bid + p.ask).reindex(ks) / 2; k5 = (cm - pm).abs().sort_values(kind="stable").index[:5]
    return float(np.median(np.array(k5) + cm[k5].to_numpy() - pm[k5].to_numpy()))


def one(job):
    d, t0 = job; exits = {"X%d" % h: min(t0 + 1 + h, 955) for h in HOLDS}; exits["X1555"] = 955
    stamps = [t0, t0 + 1, t0 + 2, t0 + 3] + [m + j for m in set(exits.values()) for j in range(4)]
    Q = pd.read_parquet(FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin(stamps) & (s.str[:6].str.strip() == "SPXW") & (s.str[6:12] == osi(d)); Q = Q[keep].copy(); s = s[keep]
    Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q["bid"] = np.nan_to_num(Q.bid.to_numpy(float), nan=0.0); Q = Q.drop_duplicates(["cp", "K", "qm"])
    out = dict(date=d, t0=t0, level=level(Q, t0), legs={})
    if out["level"] is None: return out
    lv = out["level"]
    for arm, tgt in (("ATM", {"C": lv, "P": lv}), ("ITM", {"C": lv * 0.995, "P": lv * 1.005})):
        for cp in ("C", "P"):
            g = valid(Q[(Q.qm == t0) & (Q.cp == cp)])
            if not len(g): continue
            ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - tgt[cp])))])
            leg = Q[(Q.cp == cp) & (Q.K == K)]; e = valid(leg[leg.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")
            if not len(e): continue
            r = dict(K=K, ask=float(e.ask.iloc[0]), bid0=float(e.bid.iloc[0]), entry_qm=int(e.qm.iloc[0]))
            for xn, m in exits.items():
                x = leg[(leg.qm >= m) & (leg.qm <= m + 3)].sort_values("qm", kind="stable")
                if not len(x): r[xn] = None; r[xn + "_mid"] = None; continue
                b = float(x.bid.iloc[0]); a = float(x.ask.iloc[0]); b = b if b > 0 else 0.0
                r[xn] = b; r[xn + "_mid"] = (b + a) / 2 if (np.isfinite(a) and a >= b) else b
            out["legs"][arm + "_" + cp] = r
    return out


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 5: return dict(n=int(len(a)))
    return dict(n=int(len(a)), mean=float(a.mean()), t=float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))), win=float((a > 0).mean() * 100), median=float(np.median(a)))


if __name__ == "__main__":
    assert not os.path.exists(RES), "one read: the result file exists"
    import sft_train2_v1 as S
    T, skipped = S.trades(20220110, 20251119, "2022-01", "2025-11", 20220103); T = T.copy(); T["frozen"] = T[KG].sum(axis=1) >= 2
    ref = json.load(open(os.path.join(HERE, "sft_result_v1.json")))["build"]["gated"]; fz = T[T.frozen]
    assert len(fz) == ref["to_1555"]["n"] and abs(fz.rc.mean() - S.COST - ref["to_1555_after_cost"]["mean_raw"]) < 1e-6, "frozen SPY figures not reproduced"
    T["ds"] = T.d.astype(str).str[:4] + "-" + T.d.astype(str).str[4:6] + "-" + T.d.astype(str).str[6:8]
    HO.refuse(T.d.to_numpy(), "sfo trades"); assert HO.keep(T.d.to_numpy()).all() and (T.ds <= LASTDAY).all()
    vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_yahoo_daily.csv")); vx["date"] = vx.date.astype(str).str[:10]; vx = vx[(vx.date >= "2022-01-01") & (vx.date <= LASTDAY)].dropna(subset=["close"]).sort_values("date"); assert vx.date.is_unique  # amendment 1 (review 4, 5)
    vd = vx.date.astype(str).str[:10].to_numpy(); vc = vx.close.to_numpy(float)
    T["vix"] = [float(vc[np.searchsorted(vd, x) - 1]) if np.searchsorted(vd, x) > 0 else np.nan for x in T.ds]             # the last close BEFORE the trade day
    drops = dict(trade_days=int(len(T)), no_quote_file=int((~T.ds.isin(FILES)).sum()), half_day=int((T.ds.isin(FILES) & T.ds.isin(HALF)).sum())); J = T[T.ds.isin(FILES) & ~T.ds.isin(HALF)].reset_index(drop=True)
    drops["frozen_trade_days"] = int(T.frozen.sum()); drops["frozen_with_file"] = int(J.frozen.sum())
    with Pool(4) as p: R = p.map(one, list(zip(J.ds, J.t0.astype(int))), chunksize=8)
    R = {r["date"]: r for r in R}; rows = []

    def cnt(k, fz=False):                                                       # amendment 1 (review 1): frozen drops counted apart
        drops[k] = drops.get(k, 0) + 1
        if fz: drops["frozen_" + k] = drops.get("frozen_" + k, 0) + 1
    for r_ in J.itertuples():
        q = R[r_.ds]
        if q["level"] is None: cnt("no_level", r_.frozen); continue
        me, ot = ("C", "P") if r_.s > 0 else ("P", "C"); row = dict(date=r_.ds, yr=int(r_.ds[:4]), t0=int(r_.t0), s=int(r_.s), frozen=bool(r_.frozen), D=bool(r_.D), vix=r_.vix,
                                                                  spy_c=float(r_.rc - S.COST), level=q["level"])
        for arm in ("ATM", "ITM"):
            a, b = q["legs"].get(arm + "_" + me), q["legs"].get(arm + "_" + ot)
            if a is None: cnt(f"no_entry_{arm}", r_.frozen); continue
            row[arm + "_ask"] = a["ask"]; row[arm + "_spread_pct"] = (a["ask"] - a["bid0"]) / a["ask"] * 100; row[arm + "_entry_qm"] = a["entry_qm"]
            for xn in ["X%d" % h for h in HOLDS] + ["X1555"]:
                row[f"{arm}_{xn}_at0"] = ((a[xn] or 0.0) - a["ask"] - COMM) / a["ask"] * 100       # amendment 1 (review 1): a missing exit row costed at $0
                if a[xn] is None: cnt(f"{arm}_{xn}_no_exit_row", r_.frozen); continue
                row[f"{arm}_{xn}"] = (a[xn] - a["ask"] - COMM) / a["ask"] * 100
                mid0 = (a["ask"] + a["bid0"]) / 2; row[f"{arm}_{xn}_mid"] = (a[xn + "_mid"] - mid0) / mid0 * 100
                if xn == "X1555": row[arm + "_usd"] = (a[xn] - a["ask"] - COMM) * 100
                if arm == "ATM" and b is not None and b[xn] is not None and b["K"] == a["K"]:     # amendment 1 (review 2): same strike only; no ITM other / pair
                    row[f"{arm}_{xn}_other"] = (b[xn] - b["ask"] - COMM) / b["ask"] * 100
                    row[f"{arm}_{xn}_pair"] = (a[xn] + b[xn] - a["ask"] - b["ask"] - 2 * COMM) / (a["ask"] + b["ask"]) * 100
        rows.append(row)
    O = pd.DataFrame(rows); assert HO.keep(np.array([di(v) for v in O.date])).all()
    V = "ATM_X1555"; O["spy_c_same"] = O.spy_c.where(O[V].notna())                 # amendment 1 (review 3): SPY cents on exactly the trades in the verdict figure
    cols = [c for c in O.columns if c[:4] in ("ATM_", "ITM_") and not c.endswith(("_ask", "_entry_qm"))] + ["spy_c", "spy_c_same"]

    def block(X): return {c: st(X[c]) for c in cols if c in X} | {"median_premium_usd": float(X.ATM_ask.median() * 100) if "ATM_ask" in X and len(X) else None}
    F = O[O.frozen]; res = dict(drops=drops, skipped_by_builder=skipped, groups={g: block(X) for g, X in (("FROZEN", F), ("UNGATED", O), ("QUIET_DAY_ONLY", O[O.D]), ("REJECTED", O[~O.frozen]))})
    cut = lambda X: {c: st(X[c]) for c in (V, "ATM_X1555_mid", "ATM_X1555_other", "ATM_X1555_pair", "ATM_X1555_at0", "ITM_X1555", "ATM_X60", "ATM_usd", "spy_c_same") if c in X} | {  # noqa: E731
        "median_premium_usd": float(X.ATM_ask.median() * 100) if len(X) else None}
    res["frozen_by_year"] = {int(y): cut(X) for y, X in F.groupby("yr")}
    res["frozen_by_vix"] = {lab: cut(F[(F.vix >= a) & (F.vix < b)]) for lab, a, b in (("under 15", 0, 15), ("15 to 20", 15, 20), ("20 to 28", 20, 28), ("over 28", 28, 999))}
    res["frozen_by_side"] = {"calls": cut(F[F.s > 0]), "puts": cut(F[F.s < 0])}
    res["frozen_by_entry_time"] = {lab: cut(F[(F.t0 >= a) & (F.t0 < b)]) for lab, a, b in (("09:45-10:00", 0, 601), ("10:05-10:30", 601, 631), ("10:35-12:00", 631, 721), ("later", 721, 2000))}
    res["frozen_2024_by_vix"] = {lab: cut(F[(F.yr == 2024) & (F.vix >= a) & (F.vix < b)]) for lab, a, b in (("under 15", 0, 15), ("15 to 20", 15, 20), ("20 and over", 20, 999))}
    v = res["groups"]["FROZEN"].get(V, {}); yrs = [res["frozen_by_year"].get(y, {}).get(V, {}).get("mean") for y in (2022, 2023, 2024, 2025)]; pos = sum(1 for m in yrs if m is not None and m > 0)
    m_, t_ = v.get("mean", float("nan")), v.get("t", float("nan"))
    lab = lambda m, t, p: "PAYS" if (m > 0 and t >= 2.0 and p >= 3) else ("LEAN" if (m > 0 and t >= 1.0) else "DOES NOT PAY")   # noqa: E731
    v0 = res["groups"]["FROZEN"].get(V + "_at0", {}); pos0 = sum(1 for y in (2022, 2023, 2024, 2025) if (res["frozen_by_year"].get(y, {}).get(V + "_at0", {}).get("mean") or -1) > 0)
    la, lb = lab(m_, t_, pos), lab(v0.get("mean", float("nan")), v0.get("t", float("nan")), pos0); order = ["DOES NOT PAY", "LEAN", "PAYS"]
    res["VERDICT"] = min(la, lb, key=order.index); res["verdict_rows_with_exit"] = la; res["verdict_missing_exit_at_0"] = lb; res["years_positive"] = pos   # amendment 1: the harsher label
    q15 = res["frozen_by_vix"]["under 15"].get(V, {}).get("mean"); res["QUIET_MARKETS"] = None if q15 is None else ("the option form helps in quiet markets" if q15 >= 0 else "does not help")
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); O.to_csv(os.path.join(HERE, "sfo_trades_v1.csv"), index=False)
    print(json.dumps(res, default=float))
