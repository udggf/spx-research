#!/usr/bin/env python3
"""PREREG_2026-12-08_card-diagnosis-count-vs-weights_v1.md: plain vote count against weighted points in busy hours; which votes carry. Description. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
RES = os.path.join(HERE, "cdx_result_v1.json"); COST = 9.0; SRC = ("early", "check", "build"); SPAN = dict(early=(20170103, 20181231), check=(20190102, 20201222), build=(20220110, 20251119)); PERS = ("2017-18", "2019-20", "2022-23", "2024-25")


def cell(X):
    n = len(X)
    if not n: return dict(n=0)
    y = X.rem.to_numpy() - COST; return dict(n=int(n), after=round(float(y.mean()), 1), up=round(float((X.rem > 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


def by(X): return dict(all=cell(X), **{p: cell(X[X.per == p]) for p in PERS})
def short(o): return "all %s | %s" % ((o["all"].get("n"), o["all"].get("after"), o["all"].get("up"), o["all"].get("score")), {p: (o[p].get("n"), o[p].get("after")) for p in PERS})


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in SRC}

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    rows, WF = [], {}
    for p in SRC:
        D, F, Vd = P[p]; D = D.copy(); wu, wd = weights([q for q in SRC if q != p]); WF[p] = dict(up=wu, down=wd)
        for k in H.ALL: D["v_" + k] = np.asarray(Vd[k]).astype(int); D["w_" + k] = np.where(D["v_" + k] == 1, wu[k], np.where(D["v_" + k] == -1, -wd[k], 0.0))
        D["net"] = sum(D["w_" + k] for k in H.ALL); D["count"] = sum(D["v_" + k] for k in H.ALL); D["ups"] = sum((D["v_" + k] == 1).astype(int) for k in H.ALL); D["downs"] = sum((D["v_" + k] == -1).astype(int) for k in H.ALL)
        D["count_w"] = sum(np.where((D["v_" + k] == 1) & (wu[k] > 0), 1, np.where((D["v_" + k] == -1) & (wd[k] > 0), -1, 0)) for k in H.ALL)   # count of the votes that carry any weight
        lo, hi = SPAN[p]; D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True); D["rv60"] = B.rv60_of(p, D); D = D[(D.rv60 > D.t.map(lambda s: B.CUT[s][1])) & np.isfinite(D.rem)].reset_index(drop=True); rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "card diagnosis"); A["per"] = np.where(A.d < 20190101, "2017-18", np.where(A.d < 20210101, "2019-20", np.where(A.d < 20240101, "2022-23", "2024-25")))
    out = dict(weights=WF, busy_rows=by(A), bars={}, bands={}, votes={}); print("busy rows", short(out["busy_rows"])); print("weights (fold build):", {k: (WF["build"]["up"][k], WF["build"]["down"][k]) for k in H.ALL})
    for nm, m in [("net >= %s" % b, A.net >= b - 1e-9) for b in (1, 1.5, 2, 3)] + [("count >= %d" % b, A["count"] >= b) for b in (1, 2, 3)] + [("weighted-votes count >= %d" % b, A.count_w >= b) for b in (1, 2, 3)] + [("ups >= %d and no down vote" % b, (A.ups >= b) & (A.downs == 0)) for b in (1, 2)]:
        out["bars"][nm] = by(A[m]); print("BAR", nm, "|", short(out["bars"][nm]))
    from scipy.stats import spearmanr
    out["rank_corr"] = {ms: {p: round(float(spearmanr(A[ms][A.per == p], A.rem[A.per == p])[0]), 3) for p in PERS} for ms in ("net", "count", "count_w")}; print("rank correlation with the next hour:", out["rank_corr"])
    for ms, bins, lab in (("net", [-99, -1e-9, 1 - 1e-9, 1.5 - 1e-9, 2 - 1e-9, 3 - 1e-9, 99], ["below 0", "0 to 1", "1-1.5", "1.5-2", "2-3", "3+"]), ("count", [-99, -0.5, 0.5, 1.5, 2.5, 99], ["<= -1", "0", "1", "2", "3+"]), ("count_w", [-99, -0.5, 0.5, 1.5, 2.5, 99], ["<= -1", "0", "1", "2", "3+"])):
        out["bands"][ms] = {str(k): by(g) for k, g in A.groupby(pd.cut(A[ms], bins, labels=lab, right=False), observed=True)}
        for k, o in out["bands"][ms].items(): print("BAND", ms, k, "|", short(o))
    base = A[A.net >= 1 - 1e-9]; b0 = by(base)
    for k in H.ALL:
        up = A[A["v_" + k] == 1]; dn = A[A["v_" + k] == -1]; wo = A[(A.net - A["w_" + k]) >= 1 - 1e-9]; o = dict(up=by(up), down_next_hour_sold=None, rule_without=by(wo), in_rule_trades=int((base["v_" + k] == 1).sum()))
        diff = {p: (o["rule_without"][p].get("after") or 0) - (b0[p].get("after") or 0) for p in PERS}; o["carries"] = bool(sum(v < 0 for v in diff.values()) >= 3); o["hurts"] = bool(sum(v > 0 for v in diff.values()) >= 3); o["diff_without"] = {p: round(v, 1) for p, v in diff.items()}
        o["down"] = dict(n=int(len(dn)), next_hour_c=round(float(dn.rem.mean()), 1) if len(dn) else None, per={p: (int((dn.per == p).sum()), round(float(dn.rem[dn.per == p].mean()), 1) if (dn.per == p).any() else None) for p in PERS}); out["votes"][k] = o
        print("VOTE", k, "| up:", short(o["up"]), "| in rule", o["in_rule_trades"], "| rule without:", (o["rule_without"]["all"].get("n"), o["rule_without"]["all"].get("after")), "diff", o["diff_without"], "CARRIES" if o["carries"] else "HURTS" if o["hurts"] else "", "| down votes:", o["down"]["n"], o["down"]["next_hour_c"], o["down"]["per"])
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
