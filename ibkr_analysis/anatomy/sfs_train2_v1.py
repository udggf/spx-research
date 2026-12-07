#!/usr/bin/env python3
"""PREREG_2026-12-07_up-signal-call-spread_v1.md: FROZEN trades of the two reviewed runs (sfo: SPX May 2022 - 19 Nov 2025; sfc: SPY 2019-2020) as a
same-day debit spread of the card's type. Arm A (verdict, card UP): buy the strike about 0.65% in the money, sell the ATM strike. Arm B: sell about
0.65% out of the money instead. MIRROR: arm A with the opposite type. Entry t0+1..t0+3 (ask of the bought leg, bid of the sold leg, both valid at the
same stamp); exit 955..958 (bid of the bought leg, ask of the sold leg). Seen days: a design step. Writes sfs_result_v1.json and sfs_trades_v1.csv.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfs_train2_v1.py"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfo_train2_v1 as O                                                       # reviewed: valid(), level(), st(), di(), COMM (SPX), LASTDAY
import sfc_train2_v1 as C                                                       # reviewed: COMM (SPY)
import sfi_train2_v1 as I                                                       # reviewed: load() (quotes of one day at given stamps, both periods)
RES = os.path.join(HERE, "sfs_result_v1.json"); COMM = {"SPX": O.COMM, "SPY": C.COMM}; DEPTH = 0.0065; XS = (955, 956, 957, 958)
YEARS = (2019, 2020, 2022, 2023, 2024, 2025)


def okq(r): return bool(r.ask > 0 and 0 <= r.bid <= r.ask)


def spread(Q, cp, KL, KS, t0, comm):
    """Buy cp at KL, sell cp at KS. % of debit after 2 x comm (both legs, both ways); None fields when a fill is missing."""
    L = Q[(Q.cp == cp) & (Q.K == KL)].set_index("qm"); S = Q[(Q.cp == cp) & (Q.K == KS)].set_index("qm"); assert L.index.is_unique and S.index.is_unique
    ent = next((m for m in (t0 + 1, t0 + 2, t0 + 3) if m in L.index and m in S.index and okq(L.loc[m]) and okq(S.loc[m])), None)
    if ent is None: return dict(miss="entry")
    l, s = L.loc[ent], S.loc[ent]; debit = float(l.ask - s.bid); dmid = float((l.bid + l.ask) / 2 - (s.bid + s.ask) / 2)
    if debit <= 0: return dict(miss="bad_debit")
    out = dict(miss=None, debit=debit, width=float(abs(KS - KL)), entry_qm=int(ent))
    ex = next((m for m in XS if m in L.index and m in S.index and np.isfinite(S.loc[m].ask) and S.loc[m].ask > 0), None)
    if ex is None: out.update(miss="exit", at0=(0.0 - debit - 2 * comm) / debit * 100); return out      # no exit: a total loss in the second figure
    lx, sx = L.loc[ex], S.loc[ex]; b = float(lx.bid) if lx.bid > 0 else 0.0; val = b - float(sx.ask)   # not floored at zero
    lmid = (b + float(lx.ask)) / 2 if (np.isfinite(lx.ask) and lx.ask >= b) else b; sb = float(sx.bid) if sx.bid > 0 else 0.0; smid = (min(sb, float(sx.ask)) + float(sx.ask)) / 2
    ret = (val - debit - 2 * comm) / debit * 100
    out.update(ret=ret, at0=ret, usd=(val - debit - 2 * comm) * 100, mid=((lmid - smid) - dmid) / dmid * 100 if dmid > 0 else None, exit_qm=int(ex))
    return out


def one(job):
    period, d, t0, sgn = job; Q = I.load(period, d, [t0, t0 + 1, t0 + 2, t0 + 3] + list(XS)); out = dict(period=period, date=d, t0=t0, sgn=sgn, why=None)
    lv = O.level(Q, t0)
    if lv is None: out["why"] = "no_level"; return out
    cp, u = ("C", 1) if sgn > 0 else ("P", -1); mp = "P" if cp == "C" else "C"

    def near(c, x):
        g = O.valid(Q[(Q.qm == t0) & (Q.cp == c)])
        if not len(g): return None
        ks = np.array(sorted(g.K.unique())); return float(ks[int(np.argmin(np.abs(ks - x)))])
    K = near(cp, lv)
    if K is None: out["why"] = "no_atm"; return out
    if period == "SPY" and abs(K - lv) >= 1.0: out["why"] = "atm_strike_not_next_to_level"; return out   # amendment 1 (review 1): K +- 2 is inside the range-limited file only then
    if period == "SPY": Kin, Kout, Kmin = K - 2.0 * u, K + 2.0 * u, K + 2.0 * u                       # mirror: the opposite type, 2 inside K on ITS in-the-money side
    else: Kin, Kout, Kmin = near(cp, lv * (1 - DEPTH * u)), near(cp, lv * (1 + DEPTH * u)), near(mp, lv * (1 + DEPTH * u))
    out.update(level=lv, K=K, K_in=Kin, K_out=Kout, K_min=Kmin); cm = COMM[period]
    bad = dict(miss="strike")
    out["A"] = spread(Q, cp, Kin, K, t0, cm) if (Kin is not None and (Kin - K) * u < 0) else bad
    out["B"] = spread(Q, cp, Kin, Kout, t0, cm) if (Kin is not None and Kout is not None and (Kin - K) * u < 0 and (Kout - K) * u > 0) else bad
    out["M"] = spread(Q, mp, Kmin, K, t0, cm) if (Kmin is not None and (Kmin - K) * u > 0) else bad
    lx = next((v for v in (O.level(Q, m) for m in XS) if v is not None), None); out["level_x"] = lx
    if lx is not None and Kin is not None: out["zone"] = "beyond K" if (lx - K) * u >= 0 else ("below K_in" if (lx - Kin) * u <= 0 else "between")
    return out


def bucket(t0): return "09:45-10:00" if t0 <= 600 else ("10:05-10:30" if t0 <= 630 else ("10:35-12:00" if t0 <= 720 else "later"))


def label(D, col):
    """Reading of the prereg on card-UP rows: PAYS / SAME SIGN / DOES NOT PAY."""
    m = {p: O.st(D[D.period == p][col]).get("mean") for p in ("SPX", "SPY")}; pooled = O.st(D[col]); yrs = {y: O.st(D[D.yr == y][col]).get("mean") for y in YEARS}
    npos = sum(1 for v in yrs.values() if v is not None and v > 0); both = all(v is not None and v > 0 for v in m.values())
    lab = "PAYS" if (both and pooled.get("t", -9) >= 2.0 and npos >= 4) else ("SAME SIGN" if both else "DOES NOT PAY")
    return dict(label=lab, period_means=m, pooled=pooled, year_means=yrs, years_positive=npos)


if __name__ == "__main__":
    assert not os.path.exists(RES), "one read: the result file exists"
    U = pd.read_csv(os.path.join(HERE, "sfi_trades_v1.csv")); assert int((U.period == "SPX").sum()) == 203 and int((U.period == "SPY").sum()) == 71, "card-UP counts differ from the reviewed run"
    A0 = pd.read_csv(os.path.join(HERE, "sfo_trades_v1.csv")); DA = A0[A0.frozen & (A0.s < 0) & A0.ATM_X1555.notna()]
    B0 = pd.read_csv(os.path.join(HERE, "sfc_trades_v1.csv")); DB = B0[B0.frozen & (B0.s < 0) & B0.OPT.notna()]
    jobs = [(r.period, r.date, int(r.t0), 1) for r in U.itertuples()] + [("SPX", r.date, int(r.t0), -1) for r in DA.itertuples()] + [("SPY", r.date, int(r.t0), -1) for r in DB.itertuples()]
    assert len(set(jobs)) == len(jobs)
    ref = {(r.period, r.date): (r.level, r.K, r.ATM, r.ITM, r.ITM_usd) for r in U.itertuples()}
    refd = {("SPX", r.date): (r.level, r.ATM_X1555) for r in DA.itertuples()} | {("SPY", r.date): (r.level, r.OPT) for r in DB.itertuples()}
    dd = np.array([O.di(j[1]) for j in jobs]); HO.refuse(dd, "sfs trades"); assert HO.keep(dd).all() and max(j[1] for j in jobs) <= O.LASTDAY
    with Pool(4) as p: R = p.map(one, jobs, chunksize=8)
    rows = []; drops = dict(up_SPX=203, up_SPY=71, down_SPX=int(len(DA)), down_SPY=int(len(DB))); cnt = lambda k: drops.__setitem__(k, drops.get(k, 0) + 1)   # noqa: E731
    nn = lambda v: np.nan if v is None else v                                   # noqa: E731
    for r in R:
        per, side = r["period"], ("UP" if r["sgn"] > 0 else "DOWN"); tag = side + "_" + per
        if r["why"] == "atm_strike_not_next_to_level": cnt(tag + "_atm_strike_not_next_to_level"); continue      # amendment 1 (review 1): counted, no trade
        if r["why"]: raise SystemExit("a trade of the reviewed runs could not be rebuilt: %s %s %s" % (tag, r["date"], r["why"]))
        if side == "UP":
            rf = ref[(per, r["date"])]; assert abs(r["level"] - rf[0]) < 1e-6 and abs(r["K"] - rf[1]) < 1e-9, "level / ATM strike of %s %s not reproduced" % (per, r["date"])
        else:
            rf = refd[(per, r["date"])]; assert abs(r["level"] - rf[0]) < 1e-6, "level of %s %s not reproduced" % (per, r["date"])
        row = dict(side=side, period=per, date=r["date"], yr=int(r["date"][:4]), t0=r["t0"], bucket=bucket(r["t0"]), level=r["level"], K=r["K"], K_in=nn(r["K_in"]), K_out=nn(r["K_out"]), K_min=nn(r["K_min"]),
                   level_x=nn(r["level_x"]), zone=r.get("zone"), ATM1=rf[2] if side == "UP" else rf[1], ITM1=rf[3] if side == "UP" else np.nan, ITM1_usd=rf[4] if side == "UP" else np.nan)
        for a in ("A", "B", "M"):
            x = r[a]
            if x["miss"]: cnt("%s_%s_no_%s" % (tag, a, x["miss"]))
            row.update({a: nn(x.get("ret")), a + "_at0": nn(x.get("at0")), a + "_mid": nn(x.get("mid")), a + "_usd": nn(x.get("usd")), a + "_debit": nn(x.get("debit")), a + "_width": nn(x.get("width"))})
        rows.append(row)
    D = pd.DataFrame(rows); D["DIR"] = D.A - D.M; D["PREM"] = (D.A + D.M) / 2; D["in_depth_pct"] = (D.K_in - D.level).abs() / D.level * 100
    D["A_dw"] = D.A_debit / D.A_width

    def cell(X):
        med = lambda s: float(s.median()) if s.notna().any() else None           # noqa: E731
        ha = X[X.A.notna()]; hm = X[X.A.notna() & X.M.notna()]; money = lambda u_, d_: float(u_.sum() / (d_[u_.notna()].sum() * 100) * 100) if u_.notna().any() else None   # noqa: E731
        q = lambda s, p: float(s.quantile(p)) if s.notna().any() else None   # noqa: E731
        return dict(A=O.st(X.A), A_at0=O.st(X.A_at0), A_mid=O.st(X.A_mid), A_usd=O.st(X.A_usd), B=O.st(X.B), B_at0=O.st(X.B_at0), B_mid=O.st(X.B_mid), B_usd=O.st(X.B_usd), MIRROR=O.st(X.M), MIRROR_at0=O.st(X.M_at0),
                    DIR=O.st(X.DIR), PREM=O.st(X.PREM), ATM1=O.st(ha.ATM1), ITM1=O.st(ha.ITM1), ITM1_usd=O.st(ha.ITM1_usd), A_where_mirror=O.st(hm.A), MIRROR_where_A=O.st(hm.M),
                    A_money_pct=money(X.A_usd, X.A_debit), B_money_pct=money(X.B_usd, X.B_debit), MIRROR_money_pct=money(X.M_usd, X.M_debit), A_min=q(X.A, 0.0), A_max=q(X.A, 1.0),
                    A_dw_min=q(X.A_dw, 0.0), A_dw_p05=q(X.A_dw, 0.05), A_dw_p95=q(X.A_dw, 0.95), A_dw_max=q(X.A_dw, 1.0), in_depth_med=q(X.in_depth_pct, 0.5), in_depth_min=q(X.in_depth_pct, 0.0), in_depth_max=q(X.in_depth_pct, 1.0),
                    A_debit_usd=None if med(X.A_debit) is None else med(X.A_debit) * 100,
                    A_width=med(X.A_width), A_debit_over_width=med(X.A_debit / X.A_width), B_debit_usd=None if med(X.B_debit) is None else med(X.B_debit) * 100, B_debit_over_width=med(X.B_debit / X.B_width))
    res = dict(drops=drops, sides={})
    for side in ("UP", "DOWN"):
        res["sides"][side] = {}
        for per in ("SPX", "SPY", "BOTH"):
            X = D[(D.side == side) & ((D.period == per) | (per == "BOTH"))]
            res["sides"][side][per] = dict(all=cell(X), by_year={int(y): cell(g) for y, g in X.groupby("yr")}, by_entry={k: cell(g) for k, g in X.groupby("bucket")},
                                           by_zone={k: cell(g) | {"share_pct": float(len(g) / len(X) * 100)} for k, g in X.groupby("zone")}, no_zone=int(X.zone.isna().sum()))
    UP = D[D.side == "UP"]; la, lb = label(UP, "A"), label(UP, "A_at0"); order = ["PAYS", "SAME SIGN", "DOES NOT PAY"]
    res["reading"] = dict(main=la, missing_exit_as_total_loss=lb, VERDICT=max(la["label"], lb["label"], key=order.index))
    D.to_csv(os.path.join(HERE, "sfs_trades_v1.csv"), index=False); json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(res, default=float))
