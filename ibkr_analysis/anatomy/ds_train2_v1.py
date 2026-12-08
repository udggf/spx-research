#!/usr/bin/env python3
"""PREREG_2026-12-08_down-side-failed-buy-and-calm-sell_v1.md: failed busy-hour buy -> sell (FB1, FB2); calm-market card sell with out-of-period points (CS3, CS2). ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hen_train2_v1 as E
import hbr_train2_v1 as R
RES = os.path.join(HERE, "ds_result_v1.json"); CUT = R.CUT; COST = 9.0; SPAN = dict(early=(20170103, 20181231), check=(20190102, 20201222), build=(20220110, 20251119)); SRC = ("early", "check", "build"); IN = R.IN


def cell(X):
    n = len(X)
    if not n: return dict(n=0)
    y = -X.rem.to_numpy() - COST; return dict(n=int(n), days=int(X.d.nunique()), after=round(float(y.mean()), 1), right=round(float((X.rem < 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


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
    sp = pd.read_csv(os.path.join(IN, "spy_daily_to2023.csv")); sp["di"] = R.di_of(sp["date"]); sp = sp.sort_values("di"); sp["rel"] = sp.close / sp.close.rolling(200, min_periods=200).mean()
    vx = pd.read_csv(os.path.join(IN, "cboe_vix_daily_pre20251103.csv")); vx.columns = [c.lower() for c in vx.columns]; vx["di"] = R.di_of(vx["date"]); vx = vx.sort_values("di"); rows = []
    for p in SRC:
        D, F, Vd = P[p]; D = D.copy(); wu, wd = weights([q for q in SRC if q != p]); D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL)
        lo, hi = SPAN[p]; D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True); b = E.bars_of(V.PERIODS[p]).reset_index(); days = np.sort(D.d.unique())
        C = b[b.di.isin(days)].pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float); lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan
        ii = np.searchsorted(days, D.d.to_numpy()); kk = D.t.to_numpy().astype(int) - 571; D["rv60"] = [float(np.sqrt(np.nansum(lr[i, j - 59:j + 1] ** 2))) for i, j in zip(ii, kk)]; D["busy"] = D.rv60 > D.t.map(lambda s: CUT[int(s)][1])
        D["hour_c"] = [(C[i, j] / C[i, j - 59] - 1) * 68000 if j >= 59 else np.nan for i, j in zip(ii, kk)]                       # close t against close t-59, known at t
        prev = D[["d", "t", "net", "busy"]].copy(); prev["t"] = prev.t + 60; D = D.merge(prev.rename(columns=dict(net="net_prev", busy="busy_prev")), on=["d", "t"], how="left"); D["busy_prev"] = D.busy_prev.fillna(False).astype(bool)
        dc = b.sort_values(["di", "m"]).groupby("di").close.last(); relb = dc / dc.rolling(200, min_periods=200).mean()
        D["rel"] = np.where(D.d <= 20231229, R.prior_flag(D.d.to_numpy(), sp.di.to_numpy(), sp.rel.to_numpy()), R.prior_flag(D.d.to_numpy(), dc.index.to_numpy(), relb.to_numpy()))
        D["vix"] = R.prior_flag(D.d.to_numpy(), vx.di.to_numpy(), vx["close"].to_numpy(float)); last_v = int(vx.di.max()); D.loc[D.d > last_v + 5, "vix"] = np.nan; D["p"] = p; rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "down side"); A = A[np.isfinite(A.rem)].reset_index(drop=True); A["y"] = A.d // 10000
    A["REG"] = np.where(~(np.isfinite(A.rel) & np.isfinite(A.vix)), "none", np.where(A.rel > 1, "above 200d", "below 200d") + np.where(A.vix > 20, ", VIX > 20", ", VIX <= 20"))
    pb = A.busy_prev & (A.net_prev >= 1 - 1e-9); down = A.hour_c < 0; calm = (A.rel > 1) & (A.vix <= 20)
    RULES = {"FB1": pb & down, "FB2": pb & down & A.busy, "CS3": A.busy & (A.net <= -3 + 1e-9) & calm, "CS2": A.busy & (A.net <= -2 + 1e-9) & calm}
    BESIDE = {"prev buy in profit, sold next hour": pb & ~down & np.isfinite(A.hour_c), "busy hour fell, no buy signal, sold next hour": A.busy_prev & ~(A.net_prev >= 1 - 1e-9) & down,
              "CS3 without the calm gate": A.busy & (A.net <= -3 + 1e-9), "every row sold (base)": np.ones(len(A), bool)}
    out = dict(rules={}, beside={})
    for nm, m in RULES.items():
        X = A[m]; c = cell(X); per = {p: cell(X[X.p == p]) for p in SRC}; big = [p for p in SRC if per[p].get("n", 0) >= 10]; npos = sum(per[p].get("n", 0) > 0 and per[p]["after"] > 0 for p in SRC); sc = c.get("score") or 0.0
        word = "TOO FEW" if c.get("n", 0) < 40 else "PASS" if (c["n"] >= 60 and all(per[p]["after"] > 0 for p in big) and sc >= 2.0) else "LEAN" if (c["after"] > 0 and npos >= 2 and sc >= 1.0) else "NO"
        out["rules"][nm] = dict(WORD=word, pooled=c, fold=per, a_year=round(c.get("n", 0) / 7.84, 1), year={int(y): cell(g) for y, g in X.groupby("y")}, slot={int(s): cell(g) for s, g in X.groupby("t")}, regime={r: cell(g) for r, g in X.groupby("REG")},
                                size_of_fall={k: cell(g) for k, g in X.groupby(pd.cut(X.hour_c, [-1e9, -200, -100, -50, 0], labels=["over 200c", "100-200c", "50-100c", "under 50c"]), observed=True)} if nm.startswith("FB") else None)
        print(nm, word, json.dumps(c), "| fold", {p: (per[p].get("n"), per[p].get("after")) for p in SRC}); print("   year", {y: (v["n"], v["after"]) for y, v in out["rules"][nm]["year"].items()}); print("   slot", {s: (v["n"], v["after"]) for s, v in out["rules"][nm]["slot"].items()})
        print("   regime", {r: (v["n"], v["after"]) for r, v in out["rules"][nm]["regime"].items()})
        if out["rules"][nm]["size_of_fall"]: print("   fall", {k: (v["n"], v["after"]) for k, v in out["rules"][nm]["size_of_fall"].items()})
    for nm, m in BESIDE.items():
        X = A[m]; out["beside"][nm] = dict(pooled=cell(X), fold={p: cell(X[X.p == p]) for p in SRC}); print("beside |", nm, json.dumps(out["beside"][nm]["pooled"]), {p: (v.get("n"), v.get("after")) for p, v in out["beside"][nm]["fold"].items()})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
