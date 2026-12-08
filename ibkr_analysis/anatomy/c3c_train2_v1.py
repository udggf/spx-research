#!/usr/bin/env python3
"""PREREG_2026-12-08_card-v3-simple-and-forward-reads_v1.md, addition 1: the priced 1-point calls split by card v3. Description. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import c3_train2_v1 as C3
RES = os.path.join(HERE, "c3c_result_v1.json"); PERS = C3.PERS


def cell(X):
    x = X[np.isfinite(X.ITM)]
    if not len(x): return dict(priced=0)
    return dict(priced=int(len(x)), ITM=round(float(x.ITM.mean()), 2), win=round(float((x.ITM > 0).mean() * 100)), median=round(float(x.ITM.median()), 1), score=round(H.score(x.ITM.to_numpy(), x.d.to_numpy()), 2) if len(x) >= 20 else None, up_hours=round(float((x.rem > 0).mean() * 100)))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    fl = []
    for p in C3.SRC:
        D, F, Vd = H.load(*V.PERIODS[p]); D = D[["d", "t"]].copy(); D["ups"] = sum((np.asarray(Vd[k]) == 1).astype(int) for k in C3.UP); D["downs"] = sum((np.asarray(Vd[k]) == -1).astype(int) for k in C3.DOWN); fl.append(D)
    Fl = pd.concat(fl, ignore_index=True).drop_duplicates(["d", "t"]); Fl["v3"] = (Fl.ups >= 1) & (Fl.downs == 0)
    a = pd.read_csv(os.path.join(HERE, "hbq_trades_v1.csv"))[["d", "t", "ITM", "rem", "net"]]; b = pd.read_csv(os.path.join(HERE, "hbs_trades_v1.csv")); b = b[b.ds >= "2024-01-02"][["d", "t", "ITM", "rem", "net"]]
    A = pd.concat([a, b], ignore_index=True).merge(Fl, on=["d", "t"], how="left", validate="1:1"); assert A.v3.notna().all(); A["per"] = np.where(A.d < 20190101, "2017-18", np.where(A.d < 20210101, "2019-20", np.where(A.d < 20240101, "2022-23", "2024-25"))); out = {}
    for nm, m in (("all priced 1-point calls", np.ones(len(A), bool)), ("also a v3 BUY", A.v3.to_numpy(bool)), ("dropped by v3", ~A.v3.to_numpy(bool)), ("dropped: a kept down vote objects", (A.downs > 0).to_numpy()), ("dropped: no kept up vote", ((A.ups == 0) & (A.downs == 0)).to_numpy())):
        X = A[m]; out[nm] = dict(all=cell(X), **{p: cell(X[X.per == p]) for p in PERS}); print(nm, json.dumps(out[nm]["all"]), {p: (out[nm][p].get("priced"), out[nm][p].get("ITM")) for p in PERS})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
