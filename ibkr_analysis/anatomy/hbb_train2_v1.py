#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-baselines-side-by-side_v1.md: six busy-hour rules on four read periods. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hen_train2_v1 as E
import hbr_train2_v1 as R
RES = os.path.join(HERE, "hbb_result_v1.json"); CUT = R.CUT; PER = R.PER; COST = H.COST

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    S8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = S8["weights_up"], S8["weights_down"]
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    sp = pd.read_csv(os.path.join(R.IN, "spy_daily_to2023.csv")); sp["di"] = R.di_of(sp["date"]); sp = sp.sort_values("di"); sp["rel"] = sp.close / sp.close.rolling(200, min_periods=200).mean()
    vx = pd.read_csv(os.path.join(R.IN, "cboe_vix_daily_pre20251103.csv")); vx.columns = [c.lower() for c in vx.columns]; vx["di"] = R.di_of(vx["date"]); vx = vx.sort_values("di")
    rows, cache = [], {}
    for p, (src, lo, hi) in PER.items():
        if src not in cache: cache[src] = (H.load(*V.PERIODS[src]), E.bars_of(V.PERIODS[src]).reset_index())
        (D, F, Vd), b = cache[src]; D = D.copy(); D["net"] = sum(np.where(Vd[k] == 1, WU[k], np.where(Vd[k] == -1, -WD[k], 0.0)) for k in H.ALL); D = D[(D.d >= lo) & (D.d <= hi)].reset_index(drop=True)
        days = np.sort(D.d.unique()); C = b[b.di.isin(days)].pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float)
        lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan; ii = np.searchsorted(days, D.d.to_numpy()); kk = D.t.to_numpy() - 571
        D["rv60"] = [float(np.sqrt(np.nansum(lr[i, j - 59:j + 1] ** 2))) for i, j in zip(ii, kk)]; D["busy"] = D.rv60 > D.t.map(lambda s: CUT[s][1]); D["last"] = np.sign(C[ii, kk] / C[ii, kk - 60] - 1.0)
        if p == "late":
            dc = b.sort_values(["di", "m"]).groupby("di").close.last(); rel = dc / dc.rolling(200, min_periods=200).mean(); D["rel"] = R.prior_flag(D.d.to_numpy(), dc.index.to_numpy(), rel.to_numpy())
        else: D["rel"] = R.prior_flag(D.d.to_numpy(), sp.di.to_numpy(), sp.rel.to_numpy())
        D["vix"] = R.prior_flag(D.d.to_numpy(), vx.di.to_numpy(), vx["close"].to_numpy(float)); D["base"] = D.rem.mean(); D["p"] = p; rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "busy baselines"); A = A[np.isfinite(A["last"]) & np.isfinite(A.rv60) & (A.rv60 > 0)].reset_index(drop=True)
    A["REG"] = np.where(~(np.isfinite(A.rel) & np.isfinite(A.vix)), "none", np.where(A.rel > 1, np.where(A.vix <= 20, "above 200d, VIX<=20", "above 200d, VIX>20"), np.where(A.vix <= 20, "below 200d, VIX<=20", "below 200d, VIX>20")))
    RULES = {"1 EVERY": (np.ones(len(A), bool), np.ones(len(A))), "2 FADE": (A["last"].to_numpy() != 0, -A["last"].to_numpy()), "3 DIP": (A["last"].to_numpy() < 0, np.ones(len(A))), "4 RIP": (A["last"].to_numpy() > 0, np.ones(len(A))),
             "5 CARD 2": (A.net.to_numpy() >= 2 - 1e-9, np.ones(len(A))), "6 CARD ANY": (np.abs(A.net.to_numpy()) >= 1 - 1e-9, np.sign(A.net.to_numpy()))}
    rem = A.rem.to_numpy(); d = A.d.to_numpy(); per = A.p.to_numpy(); busy = A.busy.to_numpy(); base = A.base.to_numpy(); vol = A.rv60.to_numpy() * 68000.0; reg = A.REG.to_numpy()

    def cell(m, sg, long_only):
        n = int(m.sum())
        if not n: return dict(n=0)
        y = rem[m] * sg[m]; o = dict(n=n, days=int(len(np.unique(d[m]))), before=round(float(y.mean()), 1), after=round(float(y.mean() - COST), 1), right=round(float((y > 0).mean() * 100)), per_vol=round(float((y / vol[m]).mean()), 3), score=round(H.score(y - COST, d[m]), 2) if n >= 20 else None)
        if long_only: o["over_all_hours"] = round(float((rem[m] - base[m]).mean()), 1)
        return o
    out = dict(rows=int(len(A)), busy_rows=int(busy.sum()), all_hours_mean={p: round(float(rem[per == p].mean()), 1) for p in PER}, rules={})
    for nm, (m0, sg) in RULES.items():
        lo_ = nm[0] in "1345"; mb = m0 & busy; pp = {p: cell(mb & (per == p), sg, lo_) for p in PER}; pooled = cell(mb, sg, lo_)
        steady = all(pp[p].get("after") is not None and pp[p]["after"] > 0 for p in PER) and (pooled.get("score") or 0) >= 2.5
        out["rules"][nm] = dict(WORD="STEADY" if steady else "NOT STEADY", pooled=pooled, period=pp, other_hours=cell(m0 & ~busy, sg, lo_), other_hours_period={p: cell(m0 & ~busy & (per == p), sg, lo_) for p in PER},
                                regime={g: cell(mb & (reg == g), sg, lo_) for g in sorted(set(reg))})
        print(nm, out["rules"][nm]["WORD"], "| pooled", json.dumps(pooled)); print("   period", json.dumps(pp)); print("   other hours", json.dumps(out["rules"][nm]["other_hours"])); print("   regime", json.dumps(out["rules"][nm]["regime"]))
    print("all hours mean", out["all_hours_mean"], "rows", out["rows"], "busy", out["busy_rows"])
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
