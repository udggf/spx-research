#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-busy-sell-by-regime_v1.md: D3 / U2 busy-hour signals by 200-day trend and VIX 20. Description. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "hbr_result_v1.json"); CUT = {int(k): v for k, v in json.load(open(os.path.join(HERE, "hbz_cuts_v1.json"))).items()}; IN = os.path.join(os.path.expanduser("~"), "mm", "in")
PER = dict(early=("early", 20170103, 20181231), check=("check", 20190102, 20201222), build=("build", 20220110, 20231229), late=("build", 20240102, 20251119))


def di_of(s): ts = pd.to_datetime(s); return (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64).to_numpy()


def prior_flag(days, sd, sv):
    """value of series (sd sorted day ints, sv values) on the last day strictly before each day"""
    j = np.searchsorted(sd, days) - 1; out = np.full(len(days), np.nan); ok = j >= 0; out[ok] = sv[j[ok]]; return out


def cell(x):
    return dict(n=int(len(x)), after_cost=round(float(x.net_c.mean()), 1) if len(x) else None, right_pct=round(float((x.net_c > -H.COST).mean() * 100)) if len(x) else None, days=int(x.d.nunique()))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    S8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = S8["weights_up"], S8["weights_down"]
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    sp = pd.read_csv(os.path.join(IN, "spy_daily_to2023.csv")); sp["di"] = di_of(sp["date"]); sp = sp[HO.keep(sp.di.to_numpy()) | True].sort_values("di"); sp["rel"] = sp.close / sp.close.rolling(200, min_periods=200).mean()
    vx = pd.read_csv(os.path.join(IN, "cboe_vix_daily_pre20251103.csv")); vx.columns = [c.lower() for c in vx.columns]; vx["di"] = di_of(vx["date"]); vx = vx.sort_values("di")
    rows = []; cache = {}
    for p, (src, lo, hi) in PER.items():
        if src not in cache: cache[src] = (H.load(*V.PERIODS[src]), E.bars_of(V.PERIODS[src]).reset_index())
        (D, F, Vd), b = cache[src]; D = D.copy(); D["net"] = sum(np.where(Vd[k] == 1, WU[k], np.where(Vd[k] == -1, -WD[k], 0.0)) for k in H.ALL)
        D = D[(D.d >= lo) & (D.d <= hi) & ((D.net >= 2 - 1e-9) | (D.net <= -3 + 1e-9))].reset_index(drop=True); days = np.sort(D.d.unique()); bb = b[b.di.isin(days)]
        Cc = bb.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float); lr = np.diff(np.log(Cc), axis=1, prepend=np.nan); lr[:, 0] = np.nan
        ii = np.searchsorted(days, D.d.to_numpy()); kk = D.t.to_numpy() - 571; D["rv60"] = [np.sqrt(np.nansum(lr[i, j - 59:j + 1] ** 2)) for i, j in zip(ii, kk)]; D = D[D.rv60 > D.t.map(lambda s: CUT[s][1])].reset_index(drop=True)
        if p == "late":
            dc = b.sort_values(["di", "m"]).groupby("di").close.last(); rel = dc / dc.rolling(200, min_periods=200).mean(); D["rel"] = prior_flag(D.d.to_numpy(), dc.index.to_numpy(), rel.to_numpy())
        else: D["rel"] = prior_flag(D.d.to_numpy(), sp.di.to_numpy(), sp.rel.to_numpy())
        D["vix"] = prior_flag(D.d.to_numpy(), vx.di.to_numpy(), vx["close"].to_numpy(float)); D["p"] = p; rows.append(D)
    A = pd.concat(rows, ignore_index=True); HO.refuse(A.d.to_numpy(), "regime description"); A["y"] = A.d // 10000
    A["TREND"] = np.where(~np.isfinite(A.rel), "none", np.where(A.rel > 1, "above 200d", "below 200d")); A["FEAR"] = np.where(~np.isfinite(A.vix), "none", np.where(A.vix > 20, "VIX > 20", "VIX <= 20")); out = {}
    for nm, m, sg in (("D3", A.net <= -3 + 1e-9, -1), ("U2", A.net >= 2 - 1e-9, 1)):
        X = A[m].copy(); X["net_c"] = sg * X.rem - H.COST; out[nm] = {}
        for lab in ("TREND", "FEAR"):
            out[nm][lab] = {v: dict(all=cell(g), **{p: cell(g[g.p == p]) for p in PER}, year={int(y): cell(gy) for y, gy in g.groupby("y")}) for v, g in X.groupby(lab)}
            for v, o in out[nm][lab].items(): print(nm, lab, v, "| all", o["all"], "|", {p: (o[p]["n"], o[p]["after_cost"]) for p in PER}, "| years", {y: (c["n"], c["after_cost"]) for y, c in o["year"].items()})
        out[nm]["both"] = {"%s, %s" % k: dict(all=cell(g), **{p: cell(g[g.p == p]) for p in PER}) for k, g in X.groupby(["TREND", "FEAR"])}
        for v, o in out[nm]["both"].items(): print(nm, "BOTH", v, "| all", o["all"], "|", {p: (o[p]["n"], o[p]["after_cost"]) for p in PER})
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
