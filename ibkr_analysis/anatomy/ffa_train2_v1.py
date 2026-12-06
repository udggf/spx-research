#!/usr/bin/env python3
"""PREREG_2026-12-06_fed-afternoon-follow_v1.md: FOMC days, SPXW same-day ATM option in the direction of the 13:59 -> 14:10 move, 14:11 ask -> 14:41 bid
(15:30 info); control = all other sessions. Quote handling copied from rdf_train2_v1.py (reviewed). Writes ffa_result_v1.json."""
import os, sys, json
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rdf_train2_v1 as D
EX = dict(X1441=881, X1530=930); STAMPS = [839, 850, 851, 852, 853] + [m + j for m in EX.values() for j in range(4)]
FOMC = {e["date"] for e in D.MAC if e["kind"] == "FOMC"}


def one(d):
    Q = pd.read_parquet(D.FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(D.NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin(STAMPS) & (s.str[:6].str.strip() == "SPXW"); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"])
    e = D.osi(d); out = dict(date=d, l0=D.level(Q, e, 839), l1=D.level(Q, e, 850), trade={})
    if out["l1"] is None: return out
    for cp in ("C", "P"):
        g = D.valid(Q[(Q.exp == e) & (Q.qm == 850) & (Q.cp == cp)])
        if not len(g): continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - out["l1"])))])
        en = D.valid(Q[(Q.exp == e) & (Q.cp == cp) & (Q.K == K) & Q.qm.isin([851, 852, 853])]).sort_values("qm", kind="stable")
        if not len(en): continue
        r = dict(K=K, ask=float(en.ask.iloc[0]))
        for xn, m in EX.items():
            x = Q[(Q.exp == e) & (Q.cp == cp) & (Q.K == K) & (Q.qm >= m) & (Q.qm <= m + 3)].sort_values("qm", kind="stable")
            r[xn] = None if not len(x) else (float(x.bid.iloc[0]) if np.isfinite(x.bid.iloc[0]) and x.bid.iloc[0] > 0 else 0.0)
        out["trade"][cp] = r
    return out


if __name__ == "__main__":
    FW = sorted(x for x in FOMC if "2022-05-02" <= x <= "2025-11-19"); print("FOMC days in window", len(FW), FW, flush=True)
    assert len(FW) == 29, "expected 29 scheduled decisions 4 May 2022 - 29 Oct 2025"                     # review must-fix
    nofile = [x for x in FW if x not in D.FILES]
    days = [d for d in D.DAYS if d not in D.HALF]
    with Pool(4) as p: R = p.map(one, days, chunksize=8)
    rows, drop = [], {}
    for r in R:
        g = "FOMC" if r["date"] in FOMC else "CTL"
        if r["l0"] is None or r["l1"] is None or r["l0"] == r["l1"]: drop["no_level_" + g] = drop.get("no_level_" + g, 0) + 1; continue
        cp = "C" if r["l1"] > r["l0"] else "P"; tr = r["trade"].get(cp)
        if tr is None: drop["no_entry_" + g] = drop.get("no_entry_" + g, 0) + 1; continue
        row = dict(d=r["date"], g=g, side=cp)
        for xn in EX: b = tr[xn]; row[xn] = np.nan if b is None else (b - tr["ask"] - D.COMM) / tr["ask"] * 100
        rows.append(row)
    T = pd.DataFrame(rows); F, C = T[T.g == "FOMC"], T[T.g == "CTL"]; out = dict(drops=drop, fomc_days=int(len(F)), no_file_FOMC=nofile)
    out["X1441_missing_exit_FOMC"] = int(F.X1441.isna().sum()); out["X1441_at0_fomc_mean"] = float(F.X1441.fillna(-100.0).mean()) if len(F) else None   # review
    for xn in EX: out[xn] = dict(fomc=D.st(F[xn]), control=D.st(C[xn]), welch=D.welch(F[xn], C[xn]))
    out["by_year"] = {y: [int(g.X1441.notna().sum()), round(float(g.X1441.mean()), 1)] for y, g in F.groupby(F.d.str[:4])}
    p = out["X1441"]["fomc"]; out["PASS"] = bool(p.get("n", 0) >= 15 and p.get("mean", -1) > 0 and p.get("without_best_3", -1) > 0 and out["X1441"]["welch"] >= 1)
    json.dump(out, open(os.path.join(HERE, "ffa_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
