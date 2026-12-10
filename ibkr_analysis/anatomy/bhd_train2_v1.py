#!/usr/bin/env python3
"""PREREG_2026-12-08_card-signals-by-what-the-busy-hour-did_v1.md: v3 BUY / SELL by the busy hour's own shape (rose / fell / both ways). ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hen_train2_v1 as E
RES = os.path.join(HERE, "bhd_result_v1.json"); COST = 9.0; SRC = ("early", "check", "build"); SPAN = dict(early=(20170103, 20181231), check=(20190102, 20201222), build=(20220110, 20251119))


def net_of(p, T):
    b = E.bars_of(V.PERIODS[p]).reset_index(); days = np.sort(T.d.unique()); b = b[b.di.isin(days)]
    Cc = b.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float); di = np.searchsorted(days, T.d.to_numpy()); k = T.t.to_numpy() - 571
    return np.array([np.log(Cc[i, j] / Cc[i, j - 60]) for i, j in zip(di, k)])


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    rows = []
    for p in SRC:
        D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy()
        for k in H.ALL: D["v_" + k] = np.asarray(Vd[k]).astype(int)
        lo, hi = SPAN[p]; D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True); D["rv"] = B.rv60_of(p, D); D["net"] = net_of(p, D); D = D[(D.rv > D.t.map(lambda s: B.CUT[s][1]).to_numpy()) & np.isfinite(D.rem.to_numpy()) & np.isfinite(D.net.to_numpy())].reset_index(drop=True); rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "busy hour shape"); A["z"] = A.net / A.rv; A["shape"] = np.where(A.z > 0.5, "ROSE", np.where(A.z < -0.5, "FELL", "BOTH WAYS")); A["y"] = A.d // 10000
    U = [k for k in H.ALL if k.startswith(("G2", "F4", "N1", "F3"))]; Dn = [k for k in H.ALL if k.startswith(("N2", "N3", "N4"))]; up = np.any([(A["v_" + k] == 1).to_numpy() for k in U], axis=0); dn = np.any([(A["v_" + k] == -1).to_numpy() for k in Dn], axis=0); n2 = (A["v_" + Dn[0]] == -1).to_numpy()
    out = dict(busy_rows=int(len(A)), shape_share={k: round(float(v), 3) for k, v in A["shape"].value_counts(normalize=True).items()}); rng = np.random.default_rng(20261208)
    for side, mask, sg in (("BUY", up & ~dn, 1.0), ("SELL", n2 & ~up, -1.0)):
        T = A[mask].reset_index(drop=True); r = sg * T.rem.to_numpy() - COST; sh = T["shape"].to_numpy(); y = T.y.to_numpy(); idx = [np.where(y == Y)[0] for Y in np.unique(y)]; o = dict(n=int(len(T)), mean=round(float(r.mean()), 1), shapes={})
        for S in ("ROSE", "FELL", "BOTH WAYS"):
            def gap(s, m=None):
                m = np.ones(len(r), bool) if m is None else m; a, b = r[m & (s == S)], r[m & (s != S)]; return float(a.mean() - b.mean()) if len(a) and len(b) else float("nan")
            G = gap(sh); cnt = 0
            for _ in range(10000):
                s = sh.copy()
                for ix in idx: s[ix] = sh[rng.permutation(ix)]
                cnt += abs(gap(s)) >= abs(G)
            pv = (cnt + 1) / 10001; yr = {}
            for Y in np.unique(y):
                m = y == Y; a, b = int((m & (sh == S)).sum()), int((m & (sh != S)).sum())
                if a >= 8 and b >= 8: yr[int(Y)] = (a, b, round(gap(sh, m), 1))
            same = sum(np.sign(v[2]) == np.sign(G) for v in yr.values()); x = r[sh == S]; matters = abs(G) >= 30 and pv <= 0.017 and len(yr) >= 4 and same >= len(yr) - 1
            o["shapes"][S] = dict(n=int(len(x)), after=round(float(x.mean()), 1), right=round(float((x > -COST).mean() * 100)), gap=round(G, 1), p=round(pv, 4), years=yr, same_sign=int(same), word="MATTERS" if matters else "-"); print(side, S, o["shapes"][S])
        o["reading"] = ", ".join("%s MATTERS" % S for S in o["shapes"] if o["shapes"][S]["word"] == "MATTERS") or "NO SHAPE MATTERS"; out[side] = o; print(side, "all", o["n"], o["mean"], "|", o["reading"])
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
