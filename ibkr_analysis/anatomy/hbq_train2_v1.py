#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-buy-calls-out-of-period-weights_v1.md. ONE run."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfc_train2_v1 as C
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import svs9_train2_v1 as S9
import hbc_train2_v1 as B
RES = os.path.join(HERE, "hbq_result_v1.json"); CUT = B.CUT; PER = B.PER; COLS = B.COLS

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU0, WD0 = R8["weights_up"], R8["weights_down"]; P = {p: H.load(*V.PERIODS[p]) for p in PER}

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    wall = weights(PER); assert wall[0] == {k: WU0[k] for k in H.ALL} and wall[1] == {k: WD0[k] for k in H.ALL}
    allP, qd = [], {}
    for k in PER:
        D, F, Vd = P[k]; D = D.copy(); wu, wd = weights([q for q in PER if q != k]); D["net"] = sum(np.where(Vd[v] == 1, wu[v], np.where(Vd[v] == -1, -wd[v], 0.0)) for v in H.ALL); D["net0"] = sum(np.where(Vd[v] == 1, WU0[v], np.where(Vd[v] == -1, -WD0[v], 0.0)) for v in H.ALL)
        D = D[(D.net >= 1 - 1e-9) & (D.d <= 20231229)].reset_index(drop=True); D["rv60"] = B.rv60_of(k, D); D = D[D.rv60 > D.t.map(lambda s: CUT[s][1])].reset_index(drop=True); D["ds"] = D.d.astype(str).str[:4] + "-" + D.d.astype(str).str[4:6] + "-" + D.d.astype(str).str[6:8]
        lo, hi = S5.SPAN[k]; files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}
        assert files and not any(d.startswith("2021") for d in files) and max(files) <= "2023-12-29"; C.FILES = files; qdays = sorted(set(files) - S5.HALF); qd[k] = len(qdays); cand = D[D.ds.isin(qdays)]
        with Pool(4) as p: res = [r for rs in p.map(S9.day, [(ds, sorted(g.t.astype(int))) for ds, g in cand.groupby("ds")], chunksize=4) for r in rs]
        X = cand.merge(pd.DataFrame(res).reindex(columns=["ds", "t"] + COLS), on=["ds", "t"], how="left", validate="1:1")
        for c in COLS:
            if c not in ("ITM_miss", "why"): X[c] = X[c].astype(float)
        X["p"] = k; allP.append(X); print(k, "busy signals", len(D), "on quote days", len(cand), "quote days", len(qdays))
    A = pd.concat(allP, ignore_index=True); A["y"] = A.d // 10000; A.to_csv(os.path.join(HERE, "hbq_trades_v1.csv"), index=False); out = dict(quote_days=qd, forms={})
    for nm, bar in (("C1", 1.0), ("C2", 2.0), ("C2s", 1.64)):
        X = A[A.net >= bar - 1e-9]; x = X[np.isfinite(X.ITM)]; per = {k: B.cell(X[X.p == k]) for k in PER}; sc = H.score(x.ITM.to_numpy(), x.d.to_numpy())
        pos = all(per[k].get("priced", 0) > 0 and per[k]["ITM"] > 0 for k in PER); n15 = all(per[k].get("priced", 0) >= 15 for k in PER); word = "PASS" if (pos and n15 and sc >= 2.0) else "LEAN" if (pos and sc >= 1.0) else "FAIL"
        up = x[x.rem > 0]; dn = x[x.rem <= 0]; kept = X[X.net0 >= bar - 1e-9]; added = X[X.net0 < bar - 1e-9]; cheap = x[x.ITM_ask <= x.ITM_ask.median()]; dear = x[x.ITM_ask > x.ITM_ask.median()]
        out["forms"][nm] = dict(word=word, score=round(sc, 2), pooled=B.cell(X), days=int(x.d.nunique()), period=per, year={int(y): B.cell(g) for y, g in X.groupby("y")}, slot={int(s): B.cell(g) for s, g in X.groupby("t")},
                                by_move=dict(up_hours_pct=round(float((x.rem > 0).mean() * 100)) if len(x) else None, spy_up=dict(n=int(len(up)), ITM=round(float(up.ITM.mean()), 1) if len(up) else None), spy_down=dict(n=int(len(dn)), ITM=round(float(dn.ITM.mean()), 1) if len(dn) else None)),
                                also_in_filed=B.cell(kept), added_by_refit=B.cell(added), cheaper_half=B.cell(cheap), dearer_half=B.cell(dear), why=X.why.fillna("ok").value_counts().to_dict(), miss=X.ITM_miss.fillna("none").value_counts().to_dict())
        print(nm, word, json.dumps(out["forms"][nm]))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
