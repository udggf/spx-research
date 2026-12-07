#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-busy-lower-bar-heldout_v1.md: U1 / U2 / D3 in busy hours on 2017-18 and 2 Jan 2024 - 19 Nov 2025. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbz_train2_v1 as Zb
RES = os.path.join(HERE, "hbh_result_v1.json"); CUT = Zb.CUT; TRY = dict(U1=(1, 1.0), U2=(1, 2.0), D3=(-1, 3.0)); SPAN = Zb.SPAN; SRC = Zb.SRC


def cell(x):
    return dict(n=int(len(x)), after_cost=round(float(x.net_c.mean()), 1) if len(x) else None, right_pct=round(float((x.net_c > -H.COST).mean() * 100)) if len(x) else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    S8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = S8["weights_up"], S8["weights_down"]
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    rows = []
    for p in ("early", "late"):
        D, F, Vd = H.load(*V.PERIODS[SRC[p]]); D = D.copy(); D["net"] = sum(np.where(Vd[k] == 1, WU[k], np.where(Vd[k] == -1, -WD[k], 0.0)) for k in H.ALL)
        lo, hi = SPAN[p]; D = D[(D.d >= lo) & (D.d <= hi) & (D.net.abs() >= 1 - 1e-9)].reset_index(drop=True); D["rv60"] = Zb.rv60_of(p, D)
        c1 = D.t.map(lambda s: CUT[s][0]); c2 = D.t.map(lambda s: CUT[s][1]); D["third"] = np.where(D.rv60 > c2, "BUSY", np.where(D.rv60 < c1, "QUIET", "MID")); D["p"] = p; rows.append(D)
    A = pd.concat(rows, ignore_index=True); A["y"] = A.d // 10000; out = dict(tries={})
    chk = {p: int(((A.p == p) & (A.third == "BUSY") & (A.net >= 3 - 1e-9)).sum()) for p in ("early", "late")}; print("check 16 / 15:", chk); assert chk == dict(early=16, late=15), chk
    for nm, (sg, bar) in TRY.items():
        m = (A.net >= bar - 1e-9) if sg == 1 else (A.net <= -bar + 1e-9); X = A[m].copy(); X["net_c"] = sg * X.rem - H.COST; B = X[X.third == "BUSY"]; n = len(B)
        per = {p: cell(B[B.p == p]) for p in ("early", "late")}; sc = H.score(B.net_c.to_numpy(), B.d.to_numpy()); both = all(per[p]["after_cost"] is not None and per[p]["after_cost"] > 0 for p in per)
        word = "TOO FEW" if n < 20 else "PASS" if (both and sc >= 2.0 and n >= 40) else "LEAN" if (both and sc >= 1.0) else "FAIL"
        out["tries"][nm] = dict(word=word, score=round(sc, 2), a_year=round(n / 3.87, 1), days=int(B.d.nunique()), pooled=cell(B), period=per, year={int(y): cell(g) for y, g in B.groupby("y")}, slot={int(s): cell(g) for s, g in B.groupby("t")},
                                other_hours={th: {p: cell(X[(X.third == th) & (X.p == p)]) for p in ("early", "late")} for th in ("MID", "QUIET")})
        print(nm, word, json.dumps({k: out["tries"][nm][k] for k in ("score", "a_year", "days", "pooled", "period", "year", "slot", "other_hours")}))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
