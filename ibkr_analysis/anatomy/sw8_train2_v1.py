#!/usr/bin/env python3
"""PREREG_2026-12-08_small-weight-votes-pool8_v1.md: seven near-miss candidates, validity by year in busy hours, small weights, effect on card v3. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hen_train2_v1 as E
import hov_train2_v1 as O
import cv3_reads_v1 as C3
RES = os.path.join(HERE, "sw8_result_v1.json"); COST = 9.0; SRC = ("early", "check", "build"); SPAN = dict(early=(20170103, 20181231), check=(20190102, 20201222), build=(20220110, 20251119)); YRS = (2017, 2018, 2019, 2020, 2022, 2023, 2024, 2025)
CAND = [("gap up holds", 1), ("long upper tail", -1), ("dip in a rising hour", 1), ("biggest 7 lagging SPY", -1), ("HYG down, last hour", -1), ("QQQ lagging SPY", -1), ("biggest 7 leading SPY", 1)]


def cell(X, sign=1.0):
    n = len(X)
    if not n: return dict(n=0)
    y = X.rem.to_numpy() * sign - COST; return dict(n=int(n), after=round(float(y.mean()), 1), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None, early=(int((X.y <= 2020).sum()), round(float(y[(X.y <= 2020).to_numpy()].mean()), 1) if (X.y <= 2020).any() else None), late=(int((X.y >= 2022).sum()), round(float(y[(X.y >= 2022).to_numpy()].mean()), 1) if (X.y >= 2022).any() else None))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    CUTS = json.load(open(os.path.join(HERE, "hov_result_v1.json")))["cuts_build"]; rows = []
    for p in SRC:
        D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy()
        for k in H.ALL: D["v_" + k] = np.asarray(Vd[k]).astype(int)
        lo, hi = SPAN[p]; b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di <= hi]; X = C3.reads(b)[["d", "t", "gap_up_holds", "long_upper_tail", "dip_in_rising_hour"]]
        if p == "early": D["big7"] = np.nan; D["hyg"] = np.nan; D["qqq"] = np.nan
        else:
            h1, op = O.measures(D, V.PERIODS[p]); D["big7"] = np.mean([h1[s] for s in O.BIG], axis=0) - h1["SPY"]; D["hyg"] = h1["HYG"]; D["qqq"] = h1["QQQ"] - h1["SPY"]
        D = D.merge(X, on=["d", "t"], how="left"); D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True); rv = B.rv60_of(p, D); D = D[(rv > D.t.map(lambda s: B.CUT[s][1]).to_numpy()) & np.isfinite(D.rem.to_numpy()) & np.isfinite(D.exc.to_numpy())].reset_index(drop=True); rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "small votes"); A["y"] = A.d // 10000
    cb, ch, cq = CUTS["biggest 7 stocks minus SPY, last hour"], CUTS["HYG, last hour"], CUTS["QQQ minus SPY, last hour"]
    ST = {"gap up holds": A.gap_up_holds == 1, "long upper tail": A.long_upper_tail == 1, "dip in a rising hour": A.dip_in_rising_hour == 1, "biggest 7 lagging SPY": A.big7 < cb[0], "HYG down, last hour": A.hyg < ch[0], "QQQ lagging SPY": A.qqq < cq[0], "biggest 7 leading SPY": A.big7 > cb[1]}
    out = dict(busy_rows=int(len(A)), reads_missing=int(A.gap_up_holds.isna().sum()), cand={}); A["small"] = 0.0
    for nm, sg in CAND:
        S = A[ST[nm].fillna(False).to_numpy()]; x = S.exc.to_numpy() * sg; yr = {y: (int((S.y == y).sum()), round(float(x[(S.y == y).to_numpy()].mean()), 1) if (S.y == y).any() else None) for y in YRS}; cnt = [y for y in YRS if yr[y][0] >= 10]; right = sum(yr[y][1] > 0 for y in cnt)
        sc = H.score(x, S.d.to_numpy()) if len(S) >= 20 else float("nan"); valid = len(cnt) >= 5 and right >= len(cnt) - 1 and sc >= 1.0; w = 0.0 if not valid else 0.25 if sc < 1.5 else 0.5 if sc < 2.0 else 0.75 if sc < 2.5 else 1.0
        out["cand"][nm] = dict(side="up" if sg > 0 else "down", n=int(len(S)), mean=round(float(x.mean()), 1), score=round(float(sc), 2), years=yr, counted=len(cnt), right=int(right), valid=bool(valid), weight=w); A.loc[ST[nm].fillna(False).to_numpy(), "small"] += sg * w
        print("%-24s %-4s n %4d mean %+6.1f score %+5.2f right %d/%d %s weight %s %s" % (nm, "up" if sg > 0 else "down", len(S), x.mean(), sc, right, len(cnt), "VALID" if valid else "-", w, [yr[y] for y in YRS]))
    U = [k for k in H.ALL if k.startswith(("G2", "F4", "N1", "F3"))]; Dn = [k for k in H.ALL if k.startswith(("N2", "N3", "N4"))]; up = np.any([(A["v_" + k] == 1).to_numpy() for k in U], axis=0); dn = np.any([(A["v_" + k] == -1).to_numpy() for k in Dn], axis=0); n2 = np.any([(A["v_" + k] == -1).to_numpy() for k in Dn[:1]], axis=0)
    buy = up & ~dn; sell = n2 & ~up; none = ~up & ~dn; s = A.small.to_numpy(); E_ = 1e-9
    G = {"v3 BUY, all": (A[buy], 1), "v3 BUY, small > 0": (A[buy & (s > E_)], 1), "v3 BUY, small = 0": (A[buy & (abs(s) <= E_)], 1), "v3 BUY, small < 0": (A[buy & (s < -E_)], 1), "v3 BUY, small >= 0": (A[buy & (s >= -E_)], 1),
         "v3 SELL, all": (A[sell], -1), "v3 SELL, small < 0": (A[sell & (s < -E_)], -1), "v3 SELL, small = 0": (A[sell & (abs(s) <= E_)], -1), "v3 SELL, small > 0": (A[sell & (s > E_)], -1), "v3 SELL, small <= 0": (A[sell & (s <= E_)], -1),
         "no v3 vote, small >= 0.5 (buy)": (A[none & (s >= 0.5 - E_)], 1), "no v3 vote, small <= -0.5 (sell)": (A[none & (s <= -0.5 + E_)], -1), "no v3 vote, small between": (A[none & (abs(s) < 0.5 - E_)], 1)}
    out["groups"] = {}
    for nm, (X, sg) in G.items(): out["groups"][nm] = cell(X, sg); print("%-34s %s" % (nm, out["groups"][nm]))
    g = out["groups"]; a = lambda k: g[k].get("after")   # noqa: E731
    sort_ok = a("v3 BUY, small < 0") is not None and a("v3 SELL, small > 0") is not None and a("v3 BUY, small >= 0") - a("v3 BUY, small < 0") >= 20 and a("v3 SELL, small <= 0") - a("v3 SELL, small > 0") >= 20
    def add_ok(k): c = g[k]; return c.get("n", 0) >= 60 and c["after"] >= 20 and (c["early"][1] or -1) > 0 and (c["late"][1] or -1) > 0
    out["reading"] = "EARN A PLACE" if (sort_ok or add_ok("no v3 vote, small >= 0.5 (buy)") or add_ok("no v3 vote, small <= -0.5 (sell)")) else ("VALID BUT IDLE" if any(c["valid"] for c in out["cand"].values()) else "NONE VALID"); print("READING", out["reading"], "| sort", sort_ok)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
