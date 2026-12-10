#!/usr/bin/env python3
"""PREREG_2026-12-08_card-v3-simple-and-forward-reads_v1.md: card v3 (seven steady votes, weight 1) described on the past, busy hours, shares. Description. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
RES = os.path.join(HERE, "c3_result_v1.json"); COST = 9.0; SRC = ("early", "check", "build"); SPAN = dict(early=(20170103, 20181231), check=(20190102, 20201222), build=(20220110, 20251119)); PERS = ("2017-18", "2019-20", "2022-23", "2024-25")
UP = ("G2 contraction-day breakout", "F4 short stretch, daily far side", "N1 NEW0 1-hour turns high", "F3 solid candle through mid"); DOWN = ("N2 RSI 1-hour turns low", "N3 bigger chart turns stretched low", "N4 daily Bollinger turns low")


def cell(X, sg=1.0):
    n = len(X)
    if not n: return dict(n=0)
    y = sg * X.rem.to_numpy() - COST; return dict(n=int(n), days=int(X.d.nunique()), after=round(float(y.mean()), 1), right=round(float((sg * X.rem > 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


def by(X, sg=1.0): return dict(all=cell(X, sg), a_year=round(len(X) / 7.84, 1), days_a_year=round(X.d.nunique() / 7.84, 1), **{p: cell(X[X.per == p], sg) for p in PERS})
def short(o): return "all %s a year %s days %s | %s" % ((o["all"].get("n"), o["all"].get("after"), o["all"].get("right"), o["all"].get("score")), o["a_year"], o["days_a_year"], {p: (o[p].get("n"), o[p].get("after")) for p in PERS})


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"; assert all(k in H.ALL for k in UP + DOWN)
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in SRC}

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    rows = []
    for p in SRC:
        D, F, Vd = P[p]; D = D.copy(); wu, wd = weights([q for q in SRC if q != p]); D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL)
        D["ups"] = sum((np.asarray(Vd[k]) == 1).astype(int) for k in UP); D["downs"] = sum((np.asarray(Vd[k]) == -1).astype(int) for k in DOWN); D["n2"] = (np.asarray(Vd[DOWN[0]]) == -1)
        lo, hi = SPAN[p]; D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True); D["rv60"] = B.rv60_of(p, D); D = D[(D.rv60 > D.t.map(lambda s: B.CUT[s][1])) & np.isfinite(D.rem)].reset_index(drop=True); rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "card v3"); A["per"] = np.where(A.d < 20190101, "2017-18", np.where(A.d < 20210101, "2019-20", np.where(A.d < 20240101, "2022-23", "2024-25")))
    buy3 = (A.ups >= 1) & (A.downs == 0); buy1 = A.net >= 1 - 1e-9; sell3 = A.n2 & (A.ups == 0); out = {}
    for nm, m, sg in (("v3 BUY", buy3, 1.0), ("frozen-form 1-point buy", buy1, 1.0), ("in both", buy3 & buy1, 1.0), ("v3 adds (not a 1-point buy)", buy3 & ~buy1, 1.0), ("v3 drops (1-point buy, not v3)", buy1 & ~buy3, 1.0), ("v3 BUY with 2+ up votes", (A.ups >= 2) & (A.downs == 0), 1.0),
                       ("v3 SELL", sell3, -1.0), ("N2 down alone (R1)", A.n2, -1.0), ("N2 down with an up vote (dropped by v3 SELL)", A.n2 & (A.ups > 0), -1.0), ("any kept down vote, no up vote", (A.downs >= 1) & (A.ups == 0), -1.0), ("2+ kept down votes, no up vote", (A.downs >= 2) & (A.ups == 0), -1.0)):
        out[nm] = by(A[m], sg); print(nm, "|", short(out[nm]))
    for nm, m, sg in (("v3 BUY", buy3, 1.0), ("v3 SELL", sell3, -1.0)):
        X = A[m]; out[nm]["slot"] = {int(s): cell(g, sg) for s, g in X.groupby("t")}; out[nm]["year"] = {int(y): cell(g, sg) for y, g in X.groupby(X.d // 10000)}
        print("  ", nm, "slot", {s: (v["n"], v["after"]) for s, v in out[nm]["slot"].items()}, "| year", {y: (v["n"], v["after"]) for y, v in out[nm]["year"].items()})
    both = set(A.d[buy3]) & set(A.d[sell3]); out["days"] = dict(buy_days=int(A.d[buy3].nunique()), sell_days=int(A.d[sell3].nunique()), days_with_both=len(both), any_day_a_year=round(len(set(A.d[buy3]) | set(A.d[sell3])) / 7.84, 1)); print("days", out["days"])
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
