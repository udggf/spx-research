#!/usr/bin/env python3
"""PREREG_2026-12-08_rsi-down-vote-other-funds_v1.md: the N2 down vote in busy hours on DIA / QQQ / IWM, sold for the next hour. ONE run."""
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
G = V.G; RES = os.path.join(HERE, "n2x_result_v1.json"); FUNDS = ("DIA", "QQQ", "IWM"); PER = ("check", "build"); COST = 9.0; SCREEN = X.SCREEN; KEPT_UP = ("G2 contraction-day breakout", "F4 short stretch, daily far side", "N1 NEW0 1-hour turns high", "F3 solid candle through mid"); N2 = "N2 RSI 1-hour turns low"


def frame(f, p):
    old = (G["OLD"], G["MM"])
    if f != "SPY": G["OLD"], G["MM"] = os.path.join(HERE, "ag_a16_%s.npz" % f), X.root_of(f)
    try: D, F, Vd = H.load(*V.PERIODS[p]); b = E.bars_of(V.PERIODS[p]).reset_index()
    finally: G["OLD"], G["MM"] = old
    D = D.copy(); days = np.sort(D.d.unique())
    for k in H.ALL: D["v_" + k] = np.asarray(Vd[k]).astype(int)
    C = b[b.di.isin(days)].pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float); lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan
    ii = np.searchsorted(days, D.d.to_numpy()); kk = D.t.to_numpy().astype(int) - 571; D["rv60"] = [float(np.sqrt(np.nansum(lr[i, j - 59:j + 1] ** 2))) for i, j in zip(ii, kk)]
    D["p"] = p; HO.refuse(D.d.to_numpy(), "rsi-down other funds"); return D


def cell(M):
    n = len(M)
    if not n: return dict(n=0)
    y = -M.rem.to_numpy() - COST; return dict(n=int(n), days=int(M.d.nunique()), after=round(float(y.mean()), 1), fell=round(float((M.rem < 0).mean() * 100)), score=round(H.score(y, M.d.to_numpy()), 2) if n >= 20 else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    sp = pd.read_csv(os.path.join(R.IN, "spy_daily_to2023.csv")); sp["di"] = R.di_of(sp["date"]); sp = sp.sort_values("di"); sp["rel"] = sp.close / sp.close.rolling(200, min_periods=200).mean()
    vx = pd.read_csv(os.path.join(R.IN, "cboe_vix_daily_pre20251103.csv")); vx.columns = [c.lower() for c in vx.columns]; vx["di"] = R.di_of(vx["date"]); vx = vx.sort_values("di"); S = {}
    for f in ("SPY",) + FUNDS:
        A = pd.concat([frame(f, p) for p in ((("early",) + PER) if f == "SPY" else PER)], ignore_index=True); scr = np.zeros(len(A), bool)
        for lo, hi in SCREEN: scr |= ((A.d >= lo) & (A.d <= hi)).to_numpy()
        cut = {int(s): (R.CUT[int(s)][1] if f == "SPY" else float(np.quantile(A.rv60[scr & (A.t == s).to_numpy() & np.isfinite(A.rv60).to_numpy()], 2 / 3))) for s in H.SLOTS}; A["busy"] = (A.rv60 > A.t.map(lambda s: cut[int(s)])) & np.isfinite(A.rem)
        A["sigA"] = A.busy & (A["v_" + N2] == -1); A["sigB"] = A.sigA & (sum((A["v_" + k] == 1).astype(int) for k in KEPT_UP) == 0); A["y"] = A.d // 10000
        A["rel"] = R.prior_flag(A.d.to_numpy(), sp.di.to_numpy(), sp.rel.to_numpy()); A["vix"] = R.prior_flag(A.d.to_numpy(), vx.di.to_numpy(), vx["close"].to_numpy(float)); A.loc[A.d > int(vx.di.max()) + 5, "vix"] = np.nan
        A["REG"] = np.where(A.d > 20231229, "2024-25 (trend not labelled)", np.where(~np.isfinite(A.rel), "none", np.where(A.rel > 1, "above 200d", "below 200d"))) + np.where(~np.isfinite(A.vix), "", np.where(A.vix > 20, ", VIX > 20", ", VIX <= 20")); S[f] = A
        print(f, "rows", len(A), "busy", int(A.busy.sum()), "signal A", int(A.sigA.sum()), "signal B", int(A.sigB.sum()))
    Sp = S["SPY"]; spy_keys = set(zip(Sp.d[Sp.sigA], Sp.t[Sp.sigA])); nref = int(Sp.sigA.sum()); out = dict(spy_reference=dict(all=cell(Sp[Sp.sigA]), per={p: cell(Sp[Sp.sigA & (Sp.p == p)]) for p in ("early",) + PER}, count=nref, diagnosis_count=441, gap_pct=round((nref / 441 - 1) * 100, 1)), funds={})
    print("SPY reference (seen)", json.dumps(out["spy_reference"])); words = []
    for f in FUNDS:
        A = S[f]; M = A[A.sigA].copy(); M["new"] = [(d, t) not in spy_keys for d, t in zip(M.d, M.t)]; c = cell(M); per = {p: cell(M[M.p == p]) for p in PER}; sc = c.get("score") or 0.0
        pos = all(per[p].get("n", 0) > 0 and per[p]["after"] > 0 for p in PER); word = "TOO FEW" if c.get("n", 0) < 40 else "CARRIES" if (c["n"] >= 60 and pos and sc >= 2.0) else "LEANS" if (pos and sc >= 1.0) else "NO"; words.append(word); N = M[M.new]
        o = dict(WORD=word, all_rows=c, period=per, new_rows=cell(N), new_period={p: cell(N[N.p == p]) for p in PER}, shared_rows=cell(M[~M.new]), signal_B=cell(A[A.sigB]), signal_B_period={p: cell(A[A.sigB & (A.p == p)]) for p in PER},
                 slot={int(s): cell(g) for s, g in M.groupby("t")}, year={int(y): cell(g) for y, g in M.groupby("y")}, regime={r: cell(g) for r, g in M.groupby("REG")}, every_busy_row_sold=cell(A[A.busy]), busy_no_signal_sold=cell(A[A.busy & ~A.sigA]))
        out["funds"][f] = o; print(f, word, "all", json.dumps(c), "| period", {p: (per[p].get("n"), per[p].get("after")) for p in PER})
        for k in ("new_rows", "shared_rows", "signal_B", "every_busy_row_sold", "busy_no_signal_sold"): print("   ", k, json.dumps(o[k]))
        for k in ("new_period", "signal_B_period", "slot", "year", "regime"): print("   ", k, {a: (v["n"], v.get("after")) for a, v in o[k].items()})
    out["TRAVELS"] = bool(sum(w in ("LEANS", "CARRIES") for w in words) >= 2); print("TRAVELS:", out["TRAVELS"], words); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
