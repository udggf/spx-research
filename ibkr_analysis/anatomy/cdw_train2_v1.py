#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-weights-fitted-on-busy-hours_v1.md: weights fitted on busy hours (out of period) vs the frozen form; option-quote size as a vote. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
RES = os.path.join(HERE, "cdw_result_v1.json"); COST = 9.0; SRC = ("early", "check", "build"); SPAN = dict(early=(20170103, 20181231), check=(20190102, 20201222), build=(20220110, 20251119)); PERS = ("2017-18", "2019-20", "2022-23", "2024-25")


def cell(X):
    n = len(X)
    if not n: return dict(n=0)
    y = X.rem.to_numpy() - COST; return dict(n=int(n), after=round(float(y.mean()), 1), up=round(float((X.rem > 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


def by(X): return dict(all=cell(X), **{p: cell(X[X.per == p]) for p in PERS}, **{"fold_" + f: cell(X[X.fold == f]) for f in SRC})
def short(o): return "all %s | folds %s | %s" % ((o["all"].get("n"), o["all"].get("after"), o["all"].get("up"), o["all"].get("score")), [(o["fold_" + f].get("n"), o["fold_" + f].get("after")) for f in SRC], {p: (o[p].get("n"), o[p].get("after")) for p in PERS})


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in SRC}; BUSY = {}
    for p in SRC:
        D = P[p][0]; lo, hi = SPAN[p]; ins = ((D.d >= lo) & (D.d <= hi)).to_numpy(); rv = np.full(len(D), np.nan); rv[ins] = B.rv60_of(p, D[ins].reset_index(drop=True))
        BUSY[p] = ins & (rv > D.t.map(lambda s: B.CUT[s][1]).to_numpy()) & np.isfinite(D.rem.to_numpy()); HO.refuse(D.d.to_numpy()[ins], "busy weights")

    def weights(ps, busy):
        def sc(k, st, sign):
            xs, ds = [], []
            for p in ps:
                m = (np.asarray(P[p][2][k]) == st) & (BUSY[p] if busy else True) & np.isfinite(P[p][0].exc.to_numpy()); xs.append(P[p][0].exc.to_numpy()[m] * sign); ds.append(P[p][0].d.to_numpy()[m])
            x = np.concatenate(xs); d = np.concatenate(ds)
            if busy and len(x) < 20: return 0.0, int(len(x))
            return round(max(round(H.score(x, d), 2), 0.0), 1), int(len(x))
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}

    def net(p, wu, wd): return sum(np.where(np.asarray(P[p][2][k]) == 1, wu[k][0], np.where(np.asarray(P[p][2][k]) == -1, -wd[k][0], 0.0)) for k in H.ALL)
    rows, WF, bars = [], {}, {}
    for p in SRC:
        tr = [q for q in SRC if q != p]; fu, fd = weights(tr, False); bu, bd = weights(tr, True); WF[p] = dict(frozen_up=fu, frozen_down=fd, busy_up=bu, busy_down=bd)
        nf = np.concatenate([net(q, fu, fd)[BUSY[q]] for q in tr]); nb = np.concatenate([net(q, bu, bd)[BUSY[q]] for q in tr]); share = float((nf >= 1 - 1e-9).mean())
        bar = float(np.quantile(nb, 1 - share)); pos = nb[nb > 1e-9]; bar = max(bar, float(pos.min()) if len(pos) else 0.1); med = float(np.median(nb[nb >= bar - 1e-9])); bars[p] = dict(share=round(share, 4), bar=round(bar, 2), train_median_selected=round(med, 2))
        D = P[p][0].copy(); D["net_f"] = net(p, fu, fd); D["net_b"] = net(p, bu, bd); D["bar"] = bar; D["med"] = med; D["fold"] = p; rows.append(D[BUSY[p]].reset_index(drop=True))
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "busy weights"); A["per"] = np.where(A.d < 20190101, "2017-18", np.where(A.d < 20210101, "2019-20", np.where(A.d < 20240101, "2022-23", "2024-25")))
    fz = A[A.net_f >= 1 - 1e-9]; bz = A[A.net_b >= A.bar - 1e-9]; out = dict(weights=WF, bars=bars, busy_rows=by(A), frozen=by(fz), busy=by(bz), busy_low_half=by(bz[bz.net_b < bz.med]), busy_high_half=by(bz[bz.net_b >= bz.med]),
                                                                              both=by(A[(A.net_f >= 1 - 1e-9) & (A.net_b >= A.bar - 1e-9)]), frozen_only=by(fz[fz.net_b < fz.bar - 1e-9]), busy_only=by(bz[bz.net_f < 1 - 1e-9]))
    for k in ("busy_rows", "frozen", "busy", "busy_low_half", "busy_high_half", "both", "frozen_only", "busy_only"): print(k.upper(), "|", short(out[k]))
    print("bars", bars); mis = {}
    for k in H.ALL:
        for side in ("up", "down"):
            f = [WF[p]["frozen_" + side][k][0] for p in SRC]; b = [WF[p]["busy_" + side][k][0] for p in SRC]; nbz = [WF[p]["busy_" + side][k][1] for p in SRC]
            tag = "OVER-SCORED" if sum(v >= 1.0 for v in f) >= 2 and sum(v == 0 for v in b) >= 2 else "UNDER-SCORED" if sum(v >= 1.0 for v in b) >= 2 and sum(v < 0.5 for v in f) >= 2 else ""
            mis[k + "_" + side] = dict(frozen=f, busy=b, busy_hits=nbz, tag=tag); print("VOTE %-10s %-4s frozen %s busy %s (busy hits %s) %s" % (k, side, f, b, nbz, tag))
    out["mismatch"] = mis; d = out["busy"]["all"]["after"] - out["frozen"]["all"]["after"]; hi = sum((out["busy"]["fold_" + f].get("after") or -1e9) > (out["frozen"]["fold_" + f].get("after") or 0) for f in SRC); allpos = all((out["busy"]["fold_" + f].get("after") or -1) > 0 for f in SRC)
    out["verdict_A"] = dict(diff=round(d, 1), folds_higher=int(hi), all_positive=bool(allpos), verdict="BUSY FORM IS BETTER" if d >= 10 and hi >= 2 and allpos else "NOT BETTER"); print("VERDICT A", out["verdict_A"])
    # part B
    Q = pd.read_csv(os.path.join(HERE, "oqs_rows_v1.csv")); Q["d"] = Q.ds.str.replace("-", "").astype(int); Q = Q.sort_values(["t", "d"]); X = A[A.per.isin(("2019-20", "2022-23"))].sort_values(["t", "d"]).copy(); X["t"] = X.t.astype(int); Q["t"] = Q.t.astype(int)
    M = pd.merge_asof(X.sort_values("t"), Q[["d", "t", "level", "change"]].rename(columns={"t": "tq"}).assign(t=lambda z: z.tq).sort_values("t"), on="t", by="d", direction="backward", tolerance=20); out["B"] = dict(rows=int(len(M)), matched=int(M.level.notna().sum()))
    for col in ("level", "change"):
        cut = {p: np.nanquantile(M[col][M.per == p], [1 / 3, 2 / 3]) for p in ("2019-20", "2022-23")}; oth = {"2019-20": "2022-23", "2022-23": "2019-20"}; lo = M.per.map(lambda p: cut[oth[p]][0]); hi_ = M.per.map(lambda p: cut[oth[p]][1])
        for nm, m in ((col + " high", M[col] > hi_), (col + " low", M[col] < lo)):
            S = M[m & M[col].notna()]; o = dict(n=int(len(S)), next_hour_c=round(float(S.rem.mean()), 1), score=round(H.score(S.rem.to_numpy(), S.d.to_numpy()), 2), per={p: (int((S.per == p).sum()), round(float(S.rem[S.per == p].mean()), 1)) for p in ("2019-20", "2022-23")})
            o["goes_on"] = bool(abs(o["score"]) >= 2.5 and np.sign(o["per"]["2019-20"][1]) == np.sign(o["per"]["2022-23"][1])); out["B"][nm] = o; print("B", nm, o)
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
