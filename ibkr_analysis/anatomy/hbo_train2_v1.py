#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-card-leave-one-period-out_v1.md. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hen_train2_v1 as E
import hbr_train2_v1 as R
RES = os.path.join(HERE, "hbo_result_v1.json"); CUT = R.CUT; COST = H.COST; SPAN = dict(early=(20170103, 20181231), check=(20190102, 20201222), build=(20220110, 20251119)); SRC = ("early", "check", "build")

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    S8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU0, WD0 = S8["weights_up"], S8["weights_down"]
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in SRC}

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    wall = weights(SRC); assert wall[0] == {k: WU0[k] for k in H.ALL} and wall[1] == {k: WD0[k] for k in H.ALL}, ("the all-period weights do not reproduce the filed ones", wall, WU0, WD0)
    rows, WF = [], {}
    for p in SRC:
        D, F, Vd = P[p]; D = D.copy(); wu, wd = weights([q for q in SRC if q != p]); WF[p] = dict(up=wu, down=wd)
        D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL); D["net0"] = sum(np.where(Vd[k] == 1, WU0[k], np.where(Vd[k] == -1, -WD0[k], 0.0)) for k in H.ALL)
        lo, hi = SPAN[p]; D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True); b = E.bars_of(V.PERIODS[p]).reset_index(); days = np.sort(D.d.unique())
        C = b[b.di.isin(days)].pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float); lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan
        ii = np.searchsorted(days, D.d.to_numpy()); kk = D.t.to_numpy() - 571; D["rv60"] = [float(np.sqrt(np.nansum(lr[i, j - 59:j + 1] ** 2))) for i, j in zip(ii, kk)]; D = D[D.rv60 > D.t.map(lambda s: CUT[s][1])].reset_index(drop=True); D["p"] = p; rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "leave one period out"); rem = A.rem.to_numpy(); d = A.d.to_numpy(); per = A.p.to_numpy()

    def cell(m, sg):
        n = int(m.sum())
        if not n: return dict(n=0)
        y = rem[m] * sg[m]; return dict(n=n, days=int(len(np.unique(d[m]))), before=round(float(y.mean()), 1), after=round(float(y.mean() - COST), 1), right=round(float((y > 0).mean() * 100)), score=round(H.score(y - COST, d[m]), 2) if n >= 20 else None)

    def rule(net, bar_any, bar_buy):
        o = {}
        for nm, m, sg, bar, nmin in (("A CARD ANY", np.abs(net) >= bar_any - 1e-9, np.sign(net), 2.5, 0), ("B CARD 2", net >= bar_buy - 1e-9, np.ones(len(net)), 2.0, 60), ("A buys only", net >= bar_any - 1e-9, np.ones(len(net)), None, 0), ("A sells only", net <= -bar_any + 1e-9, -np.ones(len(net)), None, 0)):
            pp = {p: cell(m & (per == p), sg) for p in SRC}; pooled = cell(m, sg); allpos = all(pp[p].get("after") is not None and pp[p]["after"] > 0 for p in SRC)
            word = None if bar is None else ("FAILS" if not allpos else "HOLDS" if ((pooled.get("score") or 0) >= bar and pooled["n"] >= nmin) else "WEAKER BUT POSITIVE"); o[nm] = dict(WORD=word, pooled=pooled, fold=pp)
        return o
    net = A.net.to_numpy(); out = dict(busy_rows=int(len(A)), weights_filed=dict(up=WU0, down=WD0), weights_fold=WF, MAIN=rule(net, 1.0, 2.0), scaled_bars_082=rule(net, 0.82, 1.64), filed_weights_same_rows=rule(A.net0.to_numpy(), 1.0, 2.0))
    for sec in ("MAIN", "scaled_bars_082", "filed_weights_same_rows"):
        print("==", sec)
        for nm, o in out[sec].items(): print("  %-13s %-20s pooled %s" % (nm, o["WORD"], json.dumps(o["pooled"]))); print("       fold", json.dumps(o["fold"]))
    print("weights filed up", WU0, "down", WD0); [print("weights without", p, WF[p]) for p in SRC]
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
