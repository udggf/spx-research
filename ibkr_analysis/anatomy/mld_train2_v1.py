#!/usr/bin/env python3
"""PREREG_2026-12-07_ml-dip-day-v2_v1.md: weak closes (IBS at 15:56 <= 0.30) on 8 funds, label = +0.5 ATR before -0.5 ATR from the 15:57 close (next 2 sessions),
daily + minute inputs known at 15:56, LightGBM (stage 1 settings) expanding walk-forward by year. Ranking only. Writes mld/mld_result_v1.json, mld/mld_events_v1.parquet."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import hss_train2_v1 as S
import css_train2_v1 as CS
from sklearn.metrics import roc_auc_score
import lightgbm as lgb
H = os.path.expanduser("~"); OUT = os.path.join(HERE, "mld"); os.makedirs(OUT, exist_ok=True)
FUNDS = ["SPY", "QQQ", "DIA", "IWM", "SMH", "XLK", "XLF", "XLE"]
I55, I56, I57, I1500, I1030 = 955 - 571, 956 - 571, 957 - 571, 900 - 571, 630 - 571      # end-labelled bar indices
PARAMS = dict(objective="binary", n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=50, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbose=-1)
TEST_YEARS = (2019, 2020, 2022, 2023, 2024, 2025)
vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_History_ext.csv")); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(int)
VIX = dict(zip(vx.d, vx.CLOSE.astype(float)))
FOMC = {int(x.replace("-", "")) for x in json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json")))["fomc"]}
SES = S.SES; POS = {d: i for i, d in enumerate(SES)}


def prev_ses(day, k=1):
    i = POS.get(int(day)); return SES[i - k] if i is not None and i - k >= 0 else None


def to_month_end(day):
    i = POS[int(day)]; n = 0
    while i + 1 + n < len(SES) and SES[i + 1 + n] // 100 == int(day) // 100: n += 1
    return n


def rsi_last(c, n=6):
    d = np.diff(c); g = pd.Series(np.where(d > 0, d, 0.0)).ewm(alpha=1 / n, adjust=False).mean().iloc[-1]; l = pd.Series(np.where(d < 0, -d, 0.0)).ewm(alpha=1 / n, adjust=False).mean().iloc[-1]
    return 100.0 if l <= 0 else 100 - 100 / (1 + g / l)


def touch(O, Hh, L, C, q, up, dn):
    """first touch inside session q: 1 up, 0 down (or both in one bar), None neither"""
    if O[q, 0] >= up: return 1
    if O[q, 0] <= dn: return 0
    hu = np.flatnonzero(Hh[q] >= up); hd = np.flatnonzero(L[q] <= dn)
    if not len(hu) and not len(hd): return None
    if not len(hd): return 1
    if not len(hu): return 0
    return 1 if hu[0] < hd[0] else 0                                                # the same bar = 0


def build(f, spy_ctx):
    days, O, Hh, L, C, V = CS.load_min_v(f)
    if f == "SPY":
        w = days >= 20160104; days, O, Hh, L, C, V = days[w], O[w], Hh[w], L[w], C[w], V[w]
    assert HO.keep(days).all() and days.max() <= 20251119
    n = len(days); dt = pd.to_datetime(pd.Series(days).astype(str)).to_numpy(); seg = np.r_[0, np.cumsum(np.diff(dt).astype("timedelta64[D]").astype(int) > 10)]
    segpos = pd.Series(np.ones(n)).groupby(seg).cumsum().to_numpy() - 1               # sessions before this one in its segment
    dc, dH, dL = C[:, -1], Hh.max(1), L.min(1); dcp = np.r_[np.nan, dc[:-1]]
    tr = np.nanmax(np.c_[dH - dL, np.abs(dH - dcp), np.abs(dL - dcp)], 1)
    G = lambda a, fn: pd.Series(a).groupby(seg).transform(fn).to_numpy()            # noqa: E731
    atr = G(tr, lambda s: s.shift(1).rolling(20).mean()); ret = np.r_[np.nan, dc[1:] / dc[:-1] - 1]
    ret[np.r_[True, seg[1:] != seg[:-1]]] = np.nan; sd20 = G(ret, lambda s: s.shift(1).rolling(20).std())
    sma = {k: G(dc, lambda s, k=k: s.shift(1).rolling(k).mean()) for k in (20, 50, 200)}
    dd = np.r_[np.nan, np.diff(dc)]; dd[np.r_[True, seg[1:] != seg[:-1]]] = np.nan
    wg = {k: G(np.where(dd > 0, dd, 0.0), lambda s, k=k: s.ewm(alpha=1 / k, adjust=False).mean()) for k in (2, 14)}   # Wilder state at each 16:00 close
    wl = {k: G(np.where(dd < 0, -dd, 0.0), lambda s, k=k: s.ewm(alpha=1 / k, adjust=False).mean()) for k in (2, 14)}
    P = C[:, I56]; hi56, lo56 = Hh[:, :I56 + 1].max(1), L[:, :I56 + 1].min(1)
    tp = (Hh + L + C) / 3; vwap = np.cumsum(tp * V, 1) / np.maximum(np.cumsum(V, 1), 1)
    v30 = V[:, I56 - 29:I56 + 1].sum(1); vday = V[:, :I56 + 1].sum(1); r1 = np.diff(np.log(C[:, :I56 + 1]), axis=1); rv = np.sqrt((r1 ** 2).sum(1))
    med = lambda a: G(a, lambda s: s.shift(1).rolling(20).median())                 # noqa: E731
    mv30, mvday, mrv = med(v30), med(vday), med(rv); ev = []
    if f == "SPY":
        for d in range(n):
            if hi56[d] > lo56[d]: spy_ctx[int(days[d])] = (P[d] / O[d, 0] - 1, (P[d] - lo56[d]) / (hi56[d] - lo56[d]))
    for d in range(1, n - 1):
        day = int(days[d])
        if segpos[d] < 60 or seg[d + 1] != seg[d] or S.NEXT_SES.get(day) != int(days[d + 1]) or not hi56[d] > lo56[d]: continue
        ibs = (P[d] - lo56[d]) / (hi56[d] - lo56[d])
        if ibs > 0.30 or not np.isfinite(atr[d]) or atr[d] <= 0: continue
        P1 = C[d, I57]; a = atr[d]; up, dn = P1 + 0.5 * a, P1 - 0.5 * a
        y = touch(O, Hh, L, C, d + 1, up, dn); last = d + 1
        if y is None and d + 2 < n and seg[d + 2] == seg[d] and S.NEXT_SES.get(int(days[d + 1])) == int(days[d + 2]):
            y = touch(O, Hh, L, C, d + 2, up, dn); last = d + 2
        resolved = y is not None
        if y is None: y = int(C[last, -1] > P1)
        x = np.r_[dc[max(0, d - 12):d], P[d]]; low_run = 0
        while low_run < 10 and low_run + 1 < len(x) and x[-1 - low_run] < x[-2 - low_run]: low_run += 1
        dP = P[d] - dc[d - 1]; rs = {}
        for k in (2, 14):
            g = (wg[k][d - 1] * (k - 1) + max(dP, 0)) / k; l = (wl[k][d - 1] * (k - 1) + max(-dP, 0)) / k; rs[k] = 100.0 if l <= 0 else 100 - 100 / (1 + g / l)
        p1, p2, p6 = prev_ses(day, 1), prev_ses(day, 2), prev_ses(day, 6); v1, v2, v6 = VIX.get(p1, np.nan), VIX.get(p2, np.nan), VIX.get(p6, np.nan)
        rng56 = hi56[d] - lo56[d]; rng15 = Hh[d, :I1500 + 1].max() - L[d, :I1500 + 1].min(); c5 = C[d, 4:I55 + 1:5]; c15 = C[d, 14:I55 + 1:15]; sc = spy_ctx.get(day, (np.nan, np.nan))
        rk = lambda k: P[d] / dc[d - k] - 1 if segpos[d] >= k else np.nan              # noqa: E731
        ev.append(dict(fund=f, d=day, y=int(y), resolved=resolved, y2=int(C[d + 1, I55] > P1), atr_pct=a / P[d],
                       sma20=P[d] / sma[20][d] - 1, sma50=P[d] / sma[50][d] - 1, sma200=P[d] / sma[200][d] - 1, r1d=rk(1), r3d=rk(3), r5d=rk(5), r10d=rk(10), r20d=rk(20),
                       low_run=low_run, gap_sd=(O[d, 0] / dc[d - 1] - 1) / sd20[d] if sd20[d] > 0 else np.nan, rsi2=rs[2], rsi14=rs[14],
                       ibs_prev=(dc[d - 1] - dL[d - 1]) / (dH[d - 1] - dL[d - 1]) if dH[d - 1] > dL[d - 1] else 0.5, low7=int(P[d] < dc[d - 6:d].min()), below_prev_low=int(P[d] < dL[d - 1]),
                       wd=pd.Timestamp(str(day)).dayofweek, to_month_end=to_month_end(day), vix=v1, dvix1=v1 / v2 - 1 if v2 and v2 > 0 else np.nan, dvix5=v1 / v6 - 1 if v6 and v6 > 0 else np.nan,
                       fomc_next=int(int(days[d + 1]) in FOMC),
                       ibs=ibs, r_open=P[d] / O[d, 0] - 1, r30=P[d] / C[d, I56 - 30] - 1, r60=P[d] / C[d, I56 - 60] - 1, r120=P[d] / C[d, I56 - 120] - 1,
                       low_time=float(np.argmin(L[d, :I56 + 1])) / I56, rng_after_1500=(rng56 - rng15) / rng56, d_vwap=(P[d] - vwap[d, I56]) / a,
                       vol30=v30[d] / mv30[d] if mv30[d] > 0 else np.nan, volday=vday[d] / mvday[d] if mvday[d] > 0 else np.nan, rv=rv[d] / mrv[d] if mrv[d] > 0 else np.nan,
                       r_first_hour=C[d, I1030] / O[d, 0] - 1, drop_from_high=(hi56[d] - P[d]) / a, rsi5m=rsi_last(c5), rsi15m=rsi_last(c15), lower_5m_last_hour=int((np.diff(c5[-13:]) < 0).sum()),
                       spy_r_open=sc[0], spy_ibs=sc[1]))
    return pd.DataFrame(ev)


BASE = ["atr_pct", "sma20", "sma50", "sma200", "r1d", "r3d", "r5d", "r10d", "r20d", "low_run", "gap_sd", "rsi2", "rsi14", "ibs_prev", "low7", "below_prev_low", "wd", "to_month_end",
        "vix", "dvix1", "dvix5", "fomc_next", "ibs", "r_open", "r30", "r60", "r120", "low_time", "rng_after_1500", "d_vwap", "vol30", "volday", "rv", "r_first_hour", "drop_from_high",
        "rsi5m", "rsi15m", "lower_5m_last_hour", "spy_r_open", "spy_ibs"]
FEATS = BASE + ["f_" + f for f in FUNDS]


def walk(E, shuffle_seed=None):
    preds = []; m = None
    for ty in TEST_YEARS:
        te = E[E.yr == ty]
        if not len(te): continue
        first = min(s for s in SES if s // 10000 == ty); cut = SES[POS[first] - 5]                       # purge: the last 5 sessions before the test year
        tr = E[E.d < cut]; y = tr.y.to_numpy()
        if shuffle_seed is not None: y = np.random.default_rng(shuffle_seed + ty).permutation(y)
        m = lgb.LGBMClassifier(**PARAMS, random_state=7).fit(tr[FEATS], y); preds.append(te.assign(p=m.predict_proba(te[FEATS])[:, 1], n_train=len(tr)))
    return pd.concat(preds), m


def auc(g, col="p", y="y"):
    return float(roc_auc_score(g[y], g[col])) if g[y].nunique() == 2 and len(g) >= 30 else None


if __name__ == "__main__":
    ctx = {}; E = pd.concat([build(f, ctx) for f in FUNDS], ignore_index=True)
    for f in FUNDS: E["f_" + f] = (E.fund == f).astype(int)
    E["yr"] = E.d // 10000; assert HO.keep(E.d.to_numpy()).all(); E.to_parquet(os.path.join(OUT, "mld_events_v1.parquet"))
    print("events", len(E), "dates", E.d.nunique(), "base bounce", round(E.y.mean(), 3), "by fund", E.groupby("fund").size().to_dict(), "unresolved", int((~E.resolved).sum()), flush=True)
    P, m = walk(E); out = dict(events=int(len(E)), event_dates=int(E.d.nunique()), base_bounce=float(E.y.mean()), by_fund=E.groupby("fund").size().to_dict(),
                               unresolved_within_2_sessions=int((~E.resolved).sum()), oos_events=int(len(P)), train_sizes={str(y): int(g.n_train.iloc[0]) for y, g in P.groupby("yr")})
    out["auc_pooled"] = auc(P); out["auc_by_year"] = {str(y): auc(g) for y, g in P.groupby("yr")}; out["auc_spy_only"] = auc(P[P.fund == "SPY"]); out["auc_by_fund"] = {f: auc(g) for f, g in P.groupby("fund")}
    out["auc_secondary_label_next_close"] = auc(P, y="y2")
    dates = P.d.unique(); grp = {d: g for d, g in P.groupby("d")}; rng = np.random.default_rng(7); bs = []
    for _ in range(1000):
        B = pd.concat([grp[d] for d in rng.choice(dates, len(dates))]); bs.append(roc_auc_score(B.y, B.p))
    out["auc_pooled_date_bootstrap_5_95"] = [float(np.percentile(bs, 5)), float(np.percentile(bs, 95))]
    out["null_auc"] = [auc(walk(E, s)[0]) for s in (11, 22, 33, 44, 55)]
    out["regime"] = dict(above_sma200=auc(P[P.sma200 >= 0]), below_sma200=auc(P[P.sma200 < 0]), vix_lt18=auc(P[P.vix < 18]), vix_18_25=auc(P[(P.vix >= 18) & (P.vix <= 25)]), vix_gt25=auc(P[P.vix > 25]))
    out["single_input_auc"] = {k: auc(P.dropna(subset=[k]), col=k) for k in ("ibs", "r5d", "vix", "rsi2", "r_open", "d_vwap")}
    q = P.p.rank(pct=True); out["top_decile"] = dict(n=int((q >= 0.9).sum()), bounce=float(P[q >= 0.9].y.mean())); out["bottom_decile"] = dict(n=int((q <= 0.1).sum()), bounce=float(P[q <= 0.1].y.mean()))
    out["top_quintile_spy"] = (lambda g: dict(n=int(len(g)), bounce=float(g.y.mean()) if len(g) else None))(P[(P.fund == "SPY") & (q >= 0.8)])
    try:                                                                                              # information: where Model V1's days sit in the SPY ranking
        iso = lambda x: int(x.replace("-", ""))                                                       # noqa: E731
        F1 = {iso(v["date"]) for v in json.load(open(os.path.join(H, "dipq", "plan.json"))).values() if v["fund"] == "SPY"}
        S1 = {iso(x) for x in json.load(open(os.path.join(H, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"]}
        EC = {int(t["d"]) for t in json.load(open(os.path.join(HERE, "ecr_result_v1.json")))["trade_list"]}
        Sp = P[P.fund == "SPY"].copy(); Sp["pct"] = Sp.p.rank(pct=True); v1 = Sp.d.isin(F1 | S1 | EC)
        out["model_v1_days_in_spy_ranking"] = dict(v1_n=int(v1.sum()), v1_mean_pct=float(Sp[v1].pct.mean()) if v1.any() else None, v1_bounce=float(Sp[v1].y.mean()) if v1.any() else None,
                                                   other_n=int((~v1).sum()), other_bounce=float(Sp[~v1].y.mean()))
    except Exception as e:
        out["model_v1_days_in_spy_ranking"] = repr(e)[:120]
    out["feature_gain_last_model"] = dict(sorted(zip(FEATS, m.booster_.feature_importance("gain").round(1).tolist()), key=lambda x: -x[1])[:15])
    yrs = [v for v in out["auc_by_year"].values() if v is not None]
    out["PASS"] = bool((out["auc_pooled"] or 0) >= 0.60 and sum(1 for v in yrs if v >= 0.55) >= 5 and np.mean(out["null_auc"]) < 0.53 and (out["auc_spy_only"] or 0) >= 0.57)
    json.dump(out, open(os.path.join(OUT, "mld_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
