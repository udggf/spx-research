#!/usr/bin/env python3
"""PREREG_2026-12-08_part4-persistence-filter_v1.md: part 4 trades split by whether the card reading was already on at the previous 5-minute reads. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore ppf_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
RES = os.path.join(HERE, "ppf_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0; SCREEN = ((20190102, 20201222), (20220110, 20231229)); YRS = 7.86
HOUR = (635, 695, 755, 815, 875); T5 = tuple(range(630, 900, 5)); ALLT = tuple(range(585, 900, 5))


def cell(X):
    n = len(X)
    if not n: return dict(n=0)
    y = X.rem.to_numpy() - COST; return dict(n=int(n), days=int(X.d.nunique()), after=round(float(y.mean()), 1), right=round(float((X.rem > 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None, money_a_year=round(float(y.sum() / YRS)))


def split(S, col="last"):
    a, b = S[S[col]], S[~S[col]]; rng = np.random.default_rng(8); y = S.rem.to_numpy(); lab = S[col].to_numpy(); yr = S.y.to_numpy(); obs = y[lab].mean() - y[~lab].mean() if (lab.any() and (~lab).any()) else np.nan; ge = 0
    idx = [np.flatnonzero(yr == v) for v in np.unique(yr)]
    for _ in range(10000):
        L = lab.copy()
        for ii in idx: L[ii] = lab[rng.permutation(ii)]
        ge += (y[L].mean() - y[~L].mean()) >= obs - 1e-12
    return dict(lasting=cell(a), other=cell(b), gap=round(float(obs), 1), p=round(ge / 10000, 4), period={p: dict(lasting=cell(a[a.p == p]), other=cell(b[b.p == p])) for p in PER},
                year={int(v): dict(lasting=cell(a[a.y == v]), other=cell(b[b.y == v])) for v in np.unique(yr)})


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in PER}; assert tuple(H.SLOTS) == HOUR

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    WT = {p: weights([q for q in PER if q != p]) for p in PER}; H.SLOTS = list(ALLT); rows = []
    try:
        for p in PER:
            D, F, Vd = H.load(*V.PERIODS[p]); D = D.copy(); wu, wd = WT[p]; D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL); D["p"] = p; D["rv60"] = np.nan
            late = (D.t >= 630).to_numpy(); D.loc[late, "rv60"] = B.rv60_of(p, D[late]); rows.append(D)
    finally: H.SLOTS = list(HOUR)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "persistence filter"); A["y"] = A.d // 10000; on = {(int(d), int(t)) for d, t, n in zip(A.d, A.t, A.net) if n >= 1 - 1e-9}; scr = np.zeros(len(A), bool)
    for lo, hi in SCREEN: scr |= ((A.d >= lo) & (A.d <= hi)).to_numpy()
    cut = {s: (B.CUT[s][1] if s in HOUR else float(np.quantile(A.rv60[scr & (A.t == s).to_numpy() & np.isfinite(A.rv60).to_numpy()], 2 / 3))) for s in T5}
    A["busy"] = A.rv60 > A.t.map(cut); S = A[A.t.isin(T5) & A.busy & (A.net >= 1 - 1e-9)].copy()

    def run(d, t):
        k = 0
        while (d, t - 5 * (k + 1)) in on: k += 1
        return k
    S["run"] = [run(int(d), int(t)) for d, t in zip(S.d, S.t)]; S["last"] = S.run >= 2; S["on5"] = S.run >= 1; S["band"] = pd.cut(S.run, [-1, 0, 2, 5, 99], labels=["0", "1-2", "3-5", "6+"]).astype(str)
    T = S[S.t.isin(HOUR)]; m = split(T); allm = cell(T)
    helps = all(m["period"][p]["lasting"].get("n", 0) > 0 and m["period"][p]["other"].get("n", 0) > 0 and m["period"][p]["lasting"]["after"] > m["period"][p]["other"]["after"] for p in PER) and m["p"] <= 0.05 and m["lasting"]["money_a_year"] >= allm["money_a_year"]
    out = dict(READING="FILTER HELPS" if helps else "NO FILTER", part4_all=allm, main_lasting=m, on_at_t_minus_5=split(T, "on5"), run_band={b: cell(T[T.band == b]) for b in ("0", "1-2", "3-5", "6+")},
               all_54_times=dict(lasting=cell(S[S["last"]]), other=cell(S[~S["last"]]), run_band={b: cell(S[S.band == b]) for b in ("0", "1-2", "3-5", "6+")}))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print(out["READING"], "| all", allm); print("lasting", m["lasting"], "| other", m["other"], "| gap", m["gap"], "p", m["p"]); print("period", {p: (v["lasting"].get("n"), v["lasting"].get("after"), v["other"].get("n"), v["other"].get("after")) for p, v in m["period"].items()})
    print("year", {y: (v["lasting"].get("n"), v["lasting"].get("after"), v["other"].get("n"), v["other"].get("after")) for y, v in m["year"].items()}); print("on at t-5", {k: out["on_at_t_minus_5"][k] for k in ("lasting", "other", "gap", "p")})
    print("run band :35", out["run_band"]); print("all 54 times", out["all_54_times"])
