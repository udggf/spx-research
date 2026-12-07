#!/usr/bin/env python3
"""PREREG_2026-12-07_up-signal-hold-to-settlement_v1.md: the 203 card-UP FROZEN trades on SPX (May 2022 - 19 Nov 2025) with the filed entries of the
reviewed runs and the payoff at cash settlement (official S&P 500 close) instead of the 15:55 bid. Arms: ATM call, in-the-money call, spread A, spread B.
Seen days: a design step. Writes sfx_result_v1.json and sfx_trades_v1.csv.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfx_train2_v1.py"""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfo_train2_v1 as O                                                       # reviewed: level(), st(), di(), COMM (SPX), LASTDAY
import sfi_train2_v1 as I                                                       # reviewed: load()
RES = os.path.join(HERE, "sfx_result_v1.json"); CLOSE = os.path.join(os.path.expanduser("~"), "mm", "oos", "SPX_yahoo_daily_to_2025-11-19.csv"); COMM = O.COMM


def lvl960(d): return d, O.level(I.load("SPX", d, [960]), 960)


def bucket(t0): return "09:45-10:00" if t0 <= 600 else ("10:05-10:30" if t0 <= 630 else ("10:35-12:00" if t0 <= 720 else "later"))


if __name__ == "__main__":
    assert not os.path.exists(RES), "one read: the result file exists"
    S = pd.read_csv(os.path.join(HERE, "sfs_trades_v1.csv")); S = S[(S.side == "UP") & (S.period == "SPX")]
    Fi = pd.read_csv(os.path.join(HERE, "sfi_trades_v1.csv")); Fi = Fi[Fi.period == "SPX"][["date", "ITM_ask", "ITM", "ITM_usd", "ATM", "itm_depth_pct"]]
    Fo = pd.read_csv(os.path.join(HERE, "sfo_trades_v1.csv")); Fo = Fo[Fo.frozen & (Fo.s > 0) & Fo.ATM_X1555.notna()][["date", "ATM_ask", "ATM_X1555", "ATM_usd"]]
    D = S.merge(Fi, on="date", validate="one_to_one").merge(Fo, on="date", validate="one_to_one"); assert len(D) == 203 and len(S) == 203, "card-UP SPX count differs from the reviewed runs"
    assert (abs(D.ATM - D.ATM_X1555) < 1e-6).all() and (abs(D.ATM1 - D.ATM_X1555) < 1e-6).all() and (abs(D.ITM1 - D.ITM) < 1e-6).all(), "filed 15:55 figures disagree between the trade files"
    dd = np.array([O.di(x) for x in D.date]); HO.refuse(dd, "sfx trades"); assert HO.keep(dd).all() and D.date.max() <= O.LASTDAY
    cl = pd.read_csv(CLOSE); assert cl.date.is_unique and cl.date.max() <= O.LASTDAY and cl.date.min() > "2022-01-07"; cl = dict(zip(cl.date, cl.close.astype(float)))
    miss = [x for x in D.date if x not in cl]; assert not miss, "no official close for %s" % miss[:5]
    D["C"] = [cl[x] for x in D.date]; assert D.C.notna().all() and (D.C > 0).all(), "empty official close"          # amendment 1 (review 1)
    for c in ("ATM_ask", "ITM_ask", "A_debit", "B_debit", "K", "K_in", "K_out"): assert D[c].notna().all() and (D[c] > 0).all(), c
    assert (D.K_in < D.K).all() and (D.K < D.K_out).all()
    assert (abs((D.level - D.K_in) / D.level * 100 - D.itm_depth_pct) < 1e-9).all(), "in-the-money strike of sfs is not the strike behind ITM_ask of sfi"   # amendment 1 (review 4)
    with Pool(4) as p: L = dict(p.map(lvl960, list(D.date), chunksize=8))
    D["lvl960"] = [np.nan if L[x] is None else L[x] for x in D.date]; gap = (D.C - D.lvl960).abs()
    if D.lvl960.isna().any() or gap.max() > 15 or int((gap > 3).sum()) > 10:                                # amendment 1 (review 2): stop before any figure
        raise SystemExit("close check failed: no level on %d days, largest gap %.2f, gaps over 3: %d" % (int(D.lvl960.isna().sum()), float(gap.max()), int((gap > 3).sum())))
    pay = lambda lo, hi: np.minimum(np.maximum(D.C - lo, 0.0), hi - lo)          # noqa: E731
    val = dict(ATM=np.maximum(D.C - D.K, 0.0), ITM=np.maximum(D.C - D.K_in, 0.0), A=pay(D.K_in, D.K), B=pay(D.K_in, D.K_out))
    cost = dict(ATM=(D.ATM_ask, COMM), ITM=(D.ITM_ask, COMM), A=(D.A_debit, 2 * COMM), B=(D.B_debit, 2 * COMM))
    at1555 = dict(ATM=(D.ATM_X1555, D.ATM_usd), ITM=(D.ITM, D.ITM_usd), A=(D.A, D.A_usd), B=(D.B, D.B_usd))
    for a in ("ATM", "ITM", "A", "B"):
        px, cm = cost[a]; D[a + "_S"] = (val[a] - px - cm) / px * 100; D[a + "_S_usd"] = (val[a] - px - cm) * 100; D[a + "_55"] = at1555[a][0]; D[a + "_55_usd"] = at1555[a][1]; D[a + "_diff"] = D[a + "_S"] - D[a + "_55"]
        assert D[a + "_55"].notna().all()
    D["bucket"] = [bucket(int(t)) for t in D.t0]

    def cell(X): return {a: dict(SETTLE=O.st(X[a + "_S"]), AT_1555=O.st(X[a + "_55"]), DIFF=O.st(X[a + "_diff"]), SETTLE_usd=O.st(X[a + "_S_usd"]), AT_1555_usd=O.st(X[a + "_55_usd"]),
                                 money_pct=float(X[a + "_S_usd"].sum() / (cost[a][0].loc[X.index].sum() * 100) * 100)) for a in ("ATM", "ITM", "A", "B")}
    res = dict(n=int(len(D)), close_check=dict(no_level_960=int(D.lvl960.isna().sum()), gap_max=float(gap.max()), gap_median=float(gap.median()), gaps_over_3=int((gap > 3).sum())),
               all=cell(D), by_year={int(y): cell(g) for y, g in D.groupby("yr")}, by_entry={k: cell(g) for k, g in D.groupby("bucket")}, reading={})
    for a in ("ATM", "ITM", "A", "B"):
        c = res["all"][a]; res["reading"][a] = "SETTLE REPLACES 15:55" if (c["DIFF"]["mean"] > 0 and c["DIFF"]["t"] >= 2.0 and c["SETTLE"]["mean"] > 0) else "KEEPS 15:55"
    D.to_csv(os.path.join(HERE, "sfx_trades_v1.csv"), index=False); json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(res, default=float))
