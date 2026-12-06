#!/usr/bin/env python3
"""PREREG_2026-12-06_fomc-presser-fade_v1.md: FOMC days, fade the 13:59 -> 14:28 move with a same-day ATM option, 14:30 ask -> 15:15 bid
(15:30 info); control = all other sessions. Quote handling copied from rdf_train2_v1.py (reviewed). Writes fpf_result_v1.json."""
import os, sys, json
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import rdf_train2_v1 as D
EX = dict(X1515=915, X1530=930); STAMPS = [839, 868, 869, 870, 871, 872] + [m + j for m in EX.values() for j in range(4)]
FOMC = {e["date"] for e in D.MAC if e["kind"] == "FOMC"}


def one(d):
    Q = pd.read_parquet(D.FILES[d], columns=["ts_recv", "symbol", "bid_px_00", "ask_px_00"]).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})
    s = Q.symbol.astype(str); t = Q.ts_recv.dt.tz_convert(D.NY); Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
    keep = Q.qm.isin(STAMPS) & (s.str[:6].str.strip() == "SPXW"); Q = Q[keep].copy(); s = s[keep]
    Q["exp"] = s.str[6:12]; Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000; Q = Q.drop_duplicates(["exp", "cp", "K", "qm"])
    e = D.osi(d); out = dict(date=d, l0=D.level(Q, e, 839), l1=D.level(Q, e, 868), l2=D.level(Q, e, 869), trade={})
    if out["l1"] is None: return out
    for cp in ("C", "P"):
        g = D.valid(Q[(Q.exp == e) & (Q.qm == 869) & (Q.cp == cp)])
        if not len(g): continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - (out["l2"] or out["l1"]))))])
        en = D.valid(Q[(Q.exp == e) & (Q.cp == cp) & (Q.K == K) & Q.qm.isin([870, 871, 872])]).sort_values("qm", kind="stable")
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
        mv = r["l1"] / r["l0"] - 1; cp = "P" if mv > 0 else "C"; tr = r["trade"].get(cp)   # FADE
        if tr is None: drop["no_entry_" + g] = drop.get("no_entry_" + g, 0) + 1; continue
        row = dict(d=r["date"], g=g, side=cp, big=abs(mv) >= 0.005)
        for xn in EX: b = tr[xn]; row[xn] = np.nan if b is None else (b - tr["ask"] - D.COMM) / tr["ask"] * 100
        rows.append(row)
    T = pd.DataFrame(rows); F, C = T[T.g == "FOMC"], T[T.g == "CTL"]; out = dict(drops=drop, fomc_days=int(len(F)), no_file_FOMC=nofile)
    out["X1515_missing_exit_FOMC"] = int(F.X1515.isna().sum()); out["X1515_at0_fomc_mean"] = float(F.X1515.fillna(-100.0).mean()) if len(F) else None   # review
    Fb = F[F.big]; out["primary_days"] = list(Fb.d); out["PRIMARY_big_moves"] = {xn: D.st(Fb[xn].fillna(-100.0)) for xn in EX}
    for xn in EX: out[xn] = dict(fomc_all=D.st(F[xn]), control=D.st(C[xn]), welch=D.welch(F[xn], C[xn]))
    out["by_year"] = {y: [int(g.X1515.notna().sum()), round(float(g.X1515.mean()), 1)] for y, g in F.groupby(F.d.str[:4])}
    p = out["PRIMARY_big_moves"]["X1515"]; out["JUDGEABLE"] = bool(p.get("n", 0) >= 6); out["PASS"] = bool(out["JUDGEABLE"] and p.get("mean", -1) > 0 and p.get("without_best_3", -1) > 0)
    json.dump(out, open(os.path.join(HERE, "fpf_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
