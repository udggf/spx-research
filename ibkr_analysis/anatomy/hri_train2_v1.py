#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-research-ideas_v1.md: outside research ideas 3, 5, 1, 2, A, C, B as hourly votes (14 tries), 2019-20 and 2022-23 only. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hri_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sft_train2_v1 as S
import svs8_train2_v1 as H
G = S.G; RES = os.path.join(HERE, "hri_result_v1.json"); VF = os.path.join(os.path.expanduser("~"), "mm", "in", "vix_family_yahoo")
SPANS = dict(check=(20190102, 20201222, "2019-01", "2020-12"), build=(20220110, 20231229, "2022-01", "2023-12")); PER = ("check", "build"); SL = np.array(H.SLOTS); K = SL - 571


def daily(name):
    v = pd.read_csv(os.path.join(VF, name + "_daily.csv")); ts = pd.to_datetime(v["date"]); v["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); v["ts"] = ts
    return v[HO.keep(v.di.to_numpy()) & (v.di <= 20231229)].sort_values("di")


def prior(v, days):
    dts = pd.to_datetime(pd.Series(days).astype(str)); j = np.searchsorted(v.di.to_numpy(), days) - 1; ok = j >= 0; out = np.full(len(days), np.nan)
    gap = (dts.to_numpy()[ok] - v.ts.to_numpy()[j[ok]]) / np.timedelta64(1, "D"); val = v.close.to_numpy(float)[j[ok]]; val[gap > 5] = np.nan; out[ok] = val; return out


def period(p, VIX, V3):
    lo, hi, m0, m1 = SPANS[p]; b = G["load_bars"](m0, m1, lo, hi); b = b[(b.di >= lo) & (b.di <= hi)]; HO.refuse(b.di.to_numpy(), "research ideas bars"); assert HO.keep(b.di.to_numpy()).all() and b.di.max() <= 20231229
    days = np.sort(b.di.unique()); piv = lambda c: b.pivot(index="di", columns="m", values=c).reindex(index=days, columns=range(571, 961)).to_numpy(float)   # noqa: E731
    Cr, O, Hi, Lo, Vo = piv("close"), piv("open"), piv("high"), piv("low"), np.nan_to_num(piv("volume")); C = pd.DataFrame(Cr).ffill(axis=1, limit=5).to_numpy(); nd = len(days)
    rem = (Cr[:, K + 61] / Cr[:, K + 1] - 1.0) * 68000.0                                                    # nd x 5
    sh = lambda a, k: np.vstack([np.full((k,) + a.shape[1:], np.nan), a[:-k]])                             # noqa: E731  value k sessions earlier
    lag1 = sh(rem, 1); lag13 = (sh(rem, 1) + sh(rem, 2) + sh(rem, 3)) / 3.0
    r30 = C[:, K] / C[:, K - 30] - 1.0; r60 = C[:, K] / C[:, K - 60] - 1.0; cv = np.cumsum(Vo, axis=1); v30 = cv[:, K] - cv[:, K - 30]
    vm = pd.DataFrame(v30).shift(1).rolling(20, min_periods=10).mean().to_numpy(); vr = v30 / vm
    pc = sh(C[:, [389]], 1)[:, 0]; op = O[:, 0]; daymove = C[:, K] / pc[:, None] - 1.0
    absmv = np.abs(C / op[:, None] - 1.0); sig = pd.DataFrame(absmv).shift(1).rolling(14, min_periods=14).mean().to_numpy()
    typ = (np.where(np.isfinite(Hi), Hi, C) + np.where(np.isfinite(Lo), Lo, C) + C) / 3.0; vw = np.nancumsum(np.nan_to_num(typ) * Vo, axis=1) / np.where(cv > 0, cv, np.nan)
    up = np.maximum(op, pc)[:, None] * (1 + sig); dn = np.minimum(op, pc)[:, None] * (1 - sig); A = np.where((C > up) & (C > vw), 1.0, np.where((C < dn) & (C < vw), -1.0, 0.0)); A[~np.isfinite(sig) | ~np.isfinite(pc)[:, None]] = np.nan
    lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan; rsj = np.full((nd, 5), np.nan); r120 = np.full((nd, 5), np.nan); rv60 = np.full((nd, 5), np.nan)
    for q, k in enumerate(K):
        a = max(k - 120, 0); w = lr[:, a + 1:k + 1]; pos = np.nansum(np.where(w > 0, w ** 2, 0), axis=1); neg = np.nansum(np.where(w < 0, w ** 2, 0), axis=1); rsj[:, q] = (pos - neg) / np.where(pos + neg > 0, pos + neg, np.nan)
        r120[:, q] = C[:, k] / C[:, a] - 1.0; rv60[:, q] = np.sqrt(np.nansum(lr[:, k - 59:k + 1] ** 2, axis=1))
    rvm = pd.DataFrame(rv60).shift(1).rolling(20, min_periods=10).mean().to_numpy(); vix = prior(VIX, days); v3 = prior(V3, days); rep = lambda a: np.repeat(a, 5)   # noqa: E731
    D = pd.DataFrame(dict(d=rep(days), t=np.tile(SL, nd), rem=rem.ravel(), lag1=lag1.ravel(), lag13=lag13.ravel(), r30=r30.ravel(), r60=r60.ravel(), vr=vr.ravel(), daymove=daymove.ravel(), A=A[:, K].ravel(), rsj=rsj.ravel(), r120=r120.ravel(),
                           rv60=rv60.ravel(), rvrel=(rv60 / rvm).ravel(), vix=rep(vix), slope=rep(vix / v3)))
    D = D[np.isfinite(D.rem)].reset_index(drop=True); D["exc"] = D.rem - D.groupby("t").rem.transform("mean"); D["p"] = p; return D


if __name__ == "__main__":
    assert not os.path.exists(RES), "the research-ideas test has been run"
    VIX, V3 = daily("VIX"), daily("VIX3M"); D = pd.concat([period(p, VIX, V3) for p in PER], ignore_index=True); d, t, exc = D.d.to_numpy(), D.t.to_numpy(), D.exc.to_numpy(); pm = {p: (D.p == p).to_numpy() for p in PER}; yr = d // 10000
    D["rsjres"] = np.nan
    for s in SL:
        k = (t == s) & np.isfinite(D.rsj) & np.isfinite(D.r120)
        if k.sum() > 50: sl_, ic = np.polyfit(D.r120[k], D.rsj[k], 1); D.loc[k, "rsjres"] = D.rsj[k] - (sl_ * D.r120[k] + ic)

    def thirds(col, absval=False):
        v = D[col].to_numpy(float); v = np.abs(v) if absval else v; lo = np.full(len(v), np.nan); hi = np.full(len(v), np.nan)
        for s in SL:
            k = (t == s) & np.isfinite(v)
            if k.sum() >= 30: q = np.quantile(v[k], [1 / 3, 2 / 3]); lo[t == s], hi[t == s] = q
        return v < lo, v > hi, hi
    T = []                                                                           # (idea, name, mask, sign array)
    for col, nm in (("lag1", "3a yesterday's same hour"), ("lag13", "3b same hour, last 3 sessions")):
        l, h, _ = thirds(col); T += [("3", nm + " HIGH -> up", h, 1.0), ("3", nm + " LOW -> down", l, -1.0)]
    _, big, cut = thirds("r30", True); _, heavy, _ = thirds("vr"); r30 = D.r30.to_numpy(); vix = D.vix.to_numpy(); hv = vix >= 20
    T += [("5", "5 sharp fall, heavy volume, VIX 20+ -> up", big & heavy & hv & (r30 < 0), 1.0), ("5", "5 sharp rise, heavy volume, VIX 20+ -> down", big & heavy & hv & (r30 > 0), -1.0)]
    l, h, _ = thirds("daymove"); last = t == 875; T += [("1", "1 day up at 14:35 -> up", h & last, 1.0), ("1", "1 day down at 14:35 -> down", l & last, -1.0)]
    A = D.A.to_numpy(); T += [("A", "A above range and VWAP -> up", A == 1, 1.0), ("A", "A below range and VWAP -> down", A == -1, -1.0)]
    l, h, _ = thirds("rsjres"); T += [("C", "C signed jumps HIGH -> up", h, 1.0), ("C", "C signed jumps LOW -> down", l, -1.0)]
    sv = D.slope.to_numpy(); q = np.quantile(sv[np.isfinite(sv)], [1 / 3, 2 / 3]); dirn = np.sign(D.r60.to_numpy())
    T += [("B", "B VIX/VIX3M HIGH -> last hour continues", (sv > q[1]) & (dirn != 0), dirn), ("B", "B VIX/VIX3M LOW -> last hour reverses", (sv < q[0]) & (dirn != 0), -dirn)]
    EX = [("5 (description) sharp fall, heavy volume, VIX under 20 -> up", big & heavy & (vix < 20) & (r30 < 0), 1.0), ("5 (description) sharp rise, heavy volume, VIX under 20 -> down", big & heavy & (vix < 20) & (r30 > 0), -1.0),
          ("1 (description) day up, other slots -> up", h_ := (thirds("daymove")[1] & ~last), 1.0), ("1 (description) day down, other slots -> down", thirds("daymove")[0] & ~last, -1.0)]

    def one(nm, m, sg, idea=None):
        m = m & np.isfinite(exc); y = exc * sg; n = [int((m & pm[p]).sum()) for p in PER]; o = dict(idea=idea, name=nm, n=n)
        if min(n) < 40: o["word"] = "too few rows"; return o
        means = [float(y[m & pm[p]].mean()) for p in PER]; sc = H.score(y[m], d[m]); ok = min(means) > 0
        o.update(score=round(sc, 2), mean=round(float(y[m].mean()), 1), means=[round(x, 1) for x in means], word=("PASS" if sc >= 3.3 else "LEAN") if (ok and sc >= 2.5) else "-",
                 by_slot={str(s): [round(float(y[m & (t == s)].mean()), 1), int((m & (t == s)).sum())] for s in SL if (m & (t == s)).sum()}, by_year={str(v): [round(float(y[m & (yr == v)].mean()), 1), int((m & (yr == v)).sum())] for v in np.unique(yr[m])}); return o
    rows = [one(nm, m, sg, idea) for idea, nm, m, sg in T]; extra = [one(nm, m, sg) for nm, m, sg in EX]
    size = np.abs(D.rem.to_numpy()); sz = {}
    for p in PER:
        k = pm[p]; sz[p] = {c: round(float(spearmanr(D[c][k], size[k], nan_policy="omit")[0]), 3) for c in ("rv60", "rvrel", "vix")}
        l, h, _ = thirds("rv60"); sz[p]["mean_size_cents_by_thirds_of_last_hour_movement"] = {lab: round(float(size[k & mm].mean()), 1) for lab, mm in (("LOW", l), ("MID", ~l & ~h & np.isfinite(D.rv60.to_numpy())), ("HIGH", h))}
    out = dict(rows={p: int(pm[p].sum()) for p in PER}, last_day=int(d.max()), tries=rows, passes=[r for r in rows if r["word"] == "PASS"], leans=[r for r in rows if r["word"] == "LEAN"], description=extra, idea2_size=sz, vix_slope_cuts=[float(x) for x in q])
    out["READING"] = "AN IDEA PASSES" if out["passes"] else "NO NEW VOTE"; json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print("rows", out["rows"], "last day", out["last_day"], "slope cuts", out["vix_slope_cuts"])
    for r in rows + extra: print("  %-58s n %s score %s means %s %s\n      slot %s\n      year %s" % (r["name"][:58], r["n"], r.get("score"), r.get("means"), r["word"], r.get("by_slot"), r.get("by_year")))
    print("idea 2 size:", sz); print("PASS", len(out["passes"]), "LEAN", len(out["leans"])); print("READING:", out["READING"])
