#!/usr/bin/env python3
"""PREREG_2026-12-08_reentry-after-failed-busy-buy-other-funds_v1.md: buy again after a failed busy-hour buy, DIA / QQQ / IWM rows SPY has not shown. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hen_train2_v1 as E
import hbr_train2_v1 as R
import xf_train2_v1 as X
G = V.G; RES = os.path.join(HERE, "re_result_v1.json"); FUNDS = ("DIA", "QQQ", "IWM"); PER = ("check", "build"); COST = 9.0; SCREEN = X.SCREEN; YRS = 5.86


def frame(f, p, wu, wd):
    old = (G["OLD"], G["MM"])
    if f != "SPY": G["OLD"], G["MM"] = os.path.join(HERE, "ag_a16_%s.npz" % f), X.root_of(f)
    try: D, F, Vd = H.load(*V.PERIODS[p]); b = E.bars_of(V.PERIODS[p]).reset_index()
    finally: G["OLD"], G["MM"] = old
    D = D.copy(); D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL); days = np.sort(D.d.unique())
    C = b[b.di.isin(days)].pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float); lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan
    ii = np.searchsorted(days, D.d.to_numpy()); kk = D.t.to_numpy().astype(int) - 571; D["rv60"] = [float(np.sqrt(np.nansum(lr[i, j - 59:j + 1] ** 2))) for i, j in zip(ii, kk)]
    D["hour_c"] = [(C[i, j] / C[i, j - 59] - 1) * 68000 if j >= 59 else np.nan for i, j in zip(ii, kk)]; D["p"] = p; HO.refuse(D.d.to_numpy(), "re-entry"); return D


def cell(M):
    n = len(M)
    if not n: return dict(n=0)
    y = M.rem.to_numpy() - COST; return dict(n=int(n), days=int(M.d.nunique()), after=round(float(y.mean()), 1), right=round(float((M.rem > 0).mean() * 100)), score=round(H.score(y, M.d.to_numpy()), 2) if n >= 20 else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in ("early", "check", "build")}

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    WT = {p: weights([q for q in ("early", "check", "build") if q != p]) for p in PER}
    sp = pd.read_csv(os.path.join(R.IN, "spy_daily_to2023.csv")); sp["di"] = R.di_of(sp["date"]); sp = sp.sort_values("di"); sp["rel"] = sp.close / sp.close.rolling(200, min_periods=200).mean()
    vx = pd.read_csv(os.path.join(R.IN, "cboe_vix_daily_pre20251103.csv")); vx.columns = [c.lower() for c in vx.columns]; vx["di"] = R.di_of(vx["date"]); vx = vx.sort_values("di"); S = {}
    for f in ("SPY",) + FUNDS:
        A = pd.concat([frame(f, p, *WT[p]) for p in PER], ignore_index=True); scr = np.zeros(len(A), bool)
        for lo, hi in SCREEN: scr |= ((A.d >= lo) & (A.d <= hi)).to_numpy()
        cut = {int(s): (R.CUT[int(s)][1] if f == "SPY" else float(np.quantile(A.rv60[scr & (A.t == s).to_numpy() & np.isfinite(A.rv60).to_numpy()], 2 / 3))) for s in H.SLOTS}; A["busy"] = A.rv60 > A.t.map(lambda s: cut[int(s)])
        prev = A[["d", "t", "net", "busy"]].copy(); prev["t"] = prev.t + 60; A = A.merge(prev.rename(columns=dict(net="net_prev", busy="busy_prev")), on=["d", "t"], how="left"); A["busy_prev"] = A.busy_prev.fillna(False).astype(bool)
        A["sig"] = A.busy_prev & (A.net_prev >= 1 - 1e-9) & (A.hour_c < 0) & np.isfinite(A.rem); A["own_buy_now"] = A.busy & (A.net >= 1 - 1e-9); A["y"] = A.d // 10000
        A["rel"] = R.prior_flag(A.d.to_numpy(), sp.di.to_numpy(), sp.rel.to_numpy()); A["vix"] = R.prior_flag(A.d.to_numpy(), vx.di.to_numpy(), vx["close"].to_numpy(float)); A.loc[A.d > int(vx.di.max()) + 5, "vix"] = np.nan
        A["REG"] = np.where(A.d > 20231229, "2024-25 (trend not labelled)", np.where(~np.isfinite(A.rel), "none", np.where(A.rel > 1, "above 200d", "below 200d"))) + np.where(~np.isfinite(A.vix), "", np.where(A.vix > 20, ", VIX > 20", ", VIX <= 20")); S[f] = A
        print(f, "rows", len(A), "cut", {s: round(v, 5) for s, v in cut.items()}, "signals", int(A.sig.sum()))
    spy_keys = set(zip(S["SPY"].d[S["SPY"].sig], S["SPY"].t[S["SPY"].sig])); assert len(spy_keys) == 78, ("SPY failed-buy rows differ from the down-side run (37 + 41)", len(spy_keys)); out = dict(spy_reference=cell(S["SPY"][S["SPY"].sig]), funds={})
    for f in FUNDS:
        A = S[f]; M = A[A.sig].copy(); M["new"] = [(d, t) not in spy_keys for d, t in zip(M.d, M.t)]; N = M[M.new]; c = cell(N); per = {p: cell(N[N.p == p]) for p in PER}; sc = c.get("score") or 0.0
        pos = all(per[p].get("n", 0) > 0 and per[p]["after"] > 0 for p in PER); word = "TOO FEW" if c.get("n", 0) < 40 else "CARRIES" if (c["n"] >= 60 and pos and sc >= 2.0) else "LEANS" if (pos and sc >= 1.0) else "NO"
        alone = N[~N.own_buy_now]; ownbuy_days = set(A.d[A.own_buy_now])
        o = dict(WORD=word, new_rows=c, period=per, all_rows=cell(M), shared_rows=cell(M[~M.new]), morning=cell(N[N.t <= 755]), afternoon=cell(N[N.t >= 815]), slot={int(s): cell(g) for s, g in N.groupby("t")}, year={int(y): cell(g) for y, g in N.groupby("y")},
                 fall={k: cell(g) for k, g in N.groupby(pd.cut(N.hour_c, [-1e9, -200, -100, -50, 0], labels=["over 200c", "100-200c", "50-100c", "under 50c"]), observed=True)}, regime={r: cell(g) for r, g in N.groupby("REG")},
                 not_already_a_1_point_buy=cell(alone), those_a_year=round(len(alone) / YRS, 1), days_new_to_the_funds_1_point_record_a_year=round(len(set(alone.d) - ownbuy_days) / YRS, 1),
                 beside_prev_buy_in_profit_bought_next_hour=cell(A[A.busy_prev & (A.net_prev >= 1 - 1e-9) & (A.hour_c >= 0) & np.isfinite(A.rem)]), beside_every_row_bought=cell(A[np.isfinite(A.rem)]))
        out["funds"][f] = o; print(f, word, "new", json.dumps(c), "| period", {p: (per[p].get("n"), per[p].get("after")) for p in PER}, "| all", json.dumps(o["all_rows"]), "| shared", json.dumps(o["shared_rows"]))
        for k in ("morning", "afternoon", "not_already_a_1_point_buy", "beside_prev_buy_in_profit_bought_next_hour", "beside_every_row_bought"): print("   ", k, json.dumps(o[k]))
        for k in ("slot", "year", "fall", "regime"): print("   ", k, {a: (v["n"], v.get("after")) for a, v in o[k].items()})
        print("    a year, stand-alone:", o["those_a_year"], "| days new to the 1-point record a year:", o["days_new_to_the_funds_1_point_record_a_year"])
    print("SPY reference (seen)", json.dumps(out["spy_reference"])); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
