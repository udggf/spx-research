#!/usr/bin/env python3
"""PREREG_2026-12-07_up-signal-spy-single-options-2022-2023_v1.md: the FROZEN follow-through trades of 10 Jan 2022 - 29 Dec 2023 as single SPY same-day
options (ATM and the strike 2 in the money, on the card's side), first valid ask in stamps t0+1..t0+3, 15:55-15:58 bid, $1.30 round trip. Card UP is
the verdict; card DOWN is shown. Compared trade by trade with the SPX figures of sfi_trades_v1.csv. Writes sfy_result_v1.json and sfy_trades_v1.csv.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfy_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfo_train2_v1 as O                                                       # reviewed: valid(), level(), st(), di(), HALF, KG
import sfc_train2_v1 as C                                                       # reviewed: COMM (SPY); its FILES is replaced below
import sfi_train2_v1 as I                                                       # reviewed: load() (reads C.FILES for "SPY"), leg()
FIRST, LAST = "2022-01-10", "2023-12-29"; RES = os.path.join(HERE, "sfy_result_v1.json"); COMM = C.COMM
FILES = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if FIRST <= os.path.basename(f)[:10] <= LAST}
C.FILES = FILES                                                                 # I.load("SPY", d, ...) now reads the 2022-2023 files only (set before the workers fork)


def one(job):
    d, t0, sgn = job; Q = I.load("SPY", d, [t0, t0 + 1, t0 + 2, t0 + 3, 955, 956, 957, 958]); out = dict(date=d, t0=t0, sgn=sgn, why=None)
    lv = O.level(Q, t0)
    if lv is None: out["why"] = "no_level"; return out
    cp, u = ("C", 1) if sgn > 0 else ("P", -1); op = "P" if cp == "C" else "C"; g = O.valid(Q[(Q.qm == t0) & (Q.cp == cp)])
    if not len(g): out["why"] = "no_atm_quote"; return out
    ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
    if abs(K - lv) >= 1.0: out["why"] = "atm_strike_not_next_to_level"; return out        # K - 2 / K + 2 is inside the range-limited file only then
    out.update(level=lv, K=K, K_in=K - 2.0 * u)

    def fill(c, k):
        r = I.leg(Q, c, k, t0, COMM); e = O.valid(Q[(Q.cp == c) & (Q.K == k) & Q.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")
        if len(e): r["spread_pct"] = float((e.ask.iloc[0] - e.bid.iloc[0]) / e.ask.iloc[0] * 100)
        return r
    out["ATM"] = fill(cp, K); out["ITM"] = fill(cp, K - 2.0 * u); out["OTHER"] = fill(op, K)
    return out


def bucket(t0): return "09:45-10:00" if t0 <= 600 else ("10:05-10:30" if t0 <= 630 else ("10:35-12:00" if t0 <= 720 else "later"))


def lab(s):
    m, t = s.get("mean"), s.get("t"); return "DOES NOT HOLD" if (m is None or m <= 0) else ("HOLDS" if t >= 1.5 else "SAME SIGN")


if __name__ == "__main__":
    assert not os.path.exists(RES), "one read: the result file exists"
    assert FILES and min(FILES) >= FIRST and max(FILES) <= LAST and not any(k.startswith("2021") for k in FILES)
    import sft_train2_v1 as S
    T, skipped = S.trades(20220110, 20251119, "2022-01", "2025-11", 20220103); T = T.copy(); T["frozen"] = T[O.KG].sum(axis=1) >= 2
    ref = json.load(open(os.path.join(HERE, "sft_result_v1.json")))["build"]["gated"]; fz = T[T.frozen]            # amendment 1 (review 2): the reviewed SPX run's reproduction check, repeated
    assert len(fz) == ref["to_1555"]["n"] and abs(fz.rc.mean() - S.COST - ref["to_1555_after_cost"]["mean_raw"]) < 1e-6, "frozen SPY figures not reproduced"
    T["ds"] = T.d.astype(str).str[:4] + "-" + T.d.astype(str).str[4:6] + "-" + T.d.astype(str).str[6:8]; T = T[T.frozen & (T.ds >= FIRST) & (T.ds <= LAST)].reset_index(drop=True)
    HO.refuse(T.d.to_numpy(), "sfy trades"); assert HO.keep(T.d.to_numpy()).all() and T.ds.is_unique
    X0 = pd.read_csv(os.path.join(HERE, "sfi_trades_v1.csv")); X0 = X0[(X0.period == "SPX") & (X0.yr <= 2023)]; spx = {r.date: (int(r.t0), r.ATM, r.ITM, r.itm_depth_pct) for r in X0.itertuples()}
    mine = {r.ds: (int(r.t0), int(r.s)) for r in T.itertuples()}
    assert all(d in mine and mine[d] == (v[0], 1) for d, v in spx.items()), "a 2022-2023 card-UP trade of the reviewed SPX run is not in this list"
    drops = dict(frozen_up=int((T.s > 0).sum()), frozen_down=int((T.s < 0).sum()), up_no_spy_file=int(((T.s > 0) & ~T.ds.isin(FILES)).sum()), down_no_spy_file=int(((T.s < 0) & ~T.ds.isin(FILES)).sum()),
                 up_half_day=int(((T.s > 0) & T.ds.isin(FILES) & T.ds.isin(O.HALF)).sum()), down_half_day=int(((T.s < 0) & T.ds.isin(FILES) & T.ds.isin(O.HALF)).sum()))
    J = T[T.ds.isin(FILES) & ~T.ds.isin(O.HALF)].reset_index(drop=True)
    with Pool(4) as p: R = p.map(one, list(zip(J.ds, J.t0.astype(int), J.s.astype(int))), chunksize=8)
    R = {r["date"]: r for r in R}; rows = []; cnt = lambda k: drops.__setitem__(k, drops.get(k, 0) + 1); nn = lambda v: np.nan if v is None else v   # noqa: E731
    for t in J.itertuples():
        r = R[t.ds]; side = "UP" if t.s > 0 else "DOWN"
        if r["why"]: cnt(side.lower() + "_" + r["why"]); continue
        row = dict(side=side, date=t.ds, yr=int(t.ds[:4]), t0=int(t.t0), bucket=bucket(int(t.t0)), level=r["level"], K=r["K"], K_in=r["K_in"], spy_c=float(t.rc) - S.COST,                 # amendment 1 (review 1): after the 9-cent cost, as the earlier runs
                   SPX_ATM=spx[t.ds][1] if (side == "UP" and t.ds in spx) else np.nan, SPX_ITM=spx[t.ds][2] if (side == "UP" and t.ds in spx) else np.nan, SPX_in_depth_pct=spx[t.ds][3] if (side == "UP" and t.ds in spx) else np.nan)
        for a in ("ATM", "ITM", "OTHER"):
            x = r[a]
            if x["miss"]: cnt("%s_%s_no_%s" % (side.lower(), a, x["miss"]))
            row.update({a: nn(x.get("ret")), a + "_at0": nn(x.get("at0")), a + "_usd": nn(x.get("usd")), a + "_ask": nn(x.get("ask")), a + "_spread_pct": nn(x.get("spread_pct"))})
        rows.append(row)
    D = pd.DataFrame(rows); D["ATM_minus_SPX"] = D.ATM - D.SPX_ATM; D["ITM_minus_SPX"] = D.ITM - D.SPX_ITM; D["DIR"] = D.ATM - D.OTHER
    D["ATM_at0_minus_SPX"] = D.ATM_at0 - D.SPX_ATM; D["ITM_at0_minus_SPX"] = D.ITM_at0 - D.SPX_ITM          # amendment 1 (review 3): the gap on the harsher figure too

    def cell(X):
        med = lambda s: float(s.median()) if s.notna().any() else None           # noqa: E731
        c = D.loc[X.index]; cm = c[c.ATM.notna() & c.SPX_ATM.notna()]; ci = c[c.ITM.notna() & c.SPX_ITM.notna()]
        return dict(ATM=O.st(X.ATM), ATM_at0=O.st(X.ATM_at0), ATM_usd=O.st(X.ATM_usd), ITM=O.st(X.ITM), ITM_at0=O.st(X.ITM_at0), ITM_usd=O.st(X.ITM_usd), OTHER=O.st(X.OTHER), DIR=O.st(X.DIR), spy_c=O.st(X.spy_c[X.ATM.notna()]),
                    ATM_price_usd=None if med(X.ATM_ask) is None else med(X.ATM_ask) * 100, ITM_price_usd=None if med(X.ITM_ask) is None else med(X.ITM_ask) * 100, ATM_spread_pct=med(X.ATM_spread_pct),
                    ITM_spread_pct=med(X.ITM_spread_pct), in_depth_pct=med((X.level - X.K_in).abs() / X.level * 100),
                    SPX_in_depth_pct=med(X.SPX_in_depth_pct),
                    common_ATM=dict(SPY=O.st(cm.ATM), SPX=O.st(cm.SPX_ATM), SPY_minus_SPX=O.st(cm.ATM_minus_SPX), SPY_at0_minus_SPX=O.st(c.ATM_at0_minus_SPX)),
                    common_ITM=dict(SPY=O.st(ci.ITM), SPX=O.st(ci.SPX_ITM), SPY_minus_SPX=O.st(ci.ITM_minus_SPX), SPY_at0_minus_SPX=O.st(c.ITM_at0_minus_SPX)))
    res = dict(drops=drops, skipped_by_trades=skipped, files=dict(n=len(FILES), first=min(FILES), last=max(FILES)), sides={})
    for side in ("UP", "DOWN"):
        X = D[D.side == side]; res["sides"][side] = dict(all=cell(X), by_year={int(y): cell(g) for y, g in X.groupby("yr")}, by_entry={k: cell(g) for k, g in X.groupby("bucket")})
    U = res["sides"]["UP"]["all"]; order = ["HOLDS", "SAME SIGN", "DOES NOT HOLD"]; rd = {}
    for a in ("ATM", "ITM"):
        l = max(lab(U[a]), lab(U[a + "_at0"]), key=order.index); gs = [U["common_" + a][k].get("mean") for k in ("SPY_minus_SPX", "SPY_at0_minus_SPX")]
        g = None if any(v is None for v in gs) else min(gs)
        rd[a] = dict(label=l, label_main=lab(U[a]), label_missing_exit_at_zero=lab(U[a + "_at0"]), gap_to_SPX_on_common_trades=g, KEEPS_THE_SPX_RESULT=bool(l == "HOLDS" and g is not None and g >= -5.0))
    res["reading"] = rd
    D.to_csv(os.path.join(HERE, "sfy_trades_v1.csv"), index=False); json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(res, default=float))
