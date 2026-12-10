#!/usr/bin/env python3
"""PREREG_2026-12-07_ml-meta-labeling-stage1_v1.md: Noise-Area breakouts on SPY (primary), meta-label = exit return > 0, LightGBM expanding walk-forward by year,
out-of-sample AUC with a shuffled-label null. Writes mls/mls_result_v1.json, mls/mls_events_v1.parquet."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import hss_train2_v1 as S
from sklearn.metrics import roc_auc_score
import lightgbm as lgb
H = os.path.expanduser("~"); OUT = os.path.join(HERE, "mls"); os.makedirs(OUT, exist_ok=True)
CHK = list(range(600 - 571, 931 - 571, 30))                                     # end-labelled indices of 10:00, 10:30, ..., 15:30 closes
vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_History_ext.csv")); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(int)
VIX = dict(zip(vx.d, vx.CLOSE.astype(float)))
PARAMS = dict(objective="binary", n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=50, subsample=0.8, subsample_freq=1, colsample_bytree=0.8, verbose=-1)


def rsi(c, n=6):
    d = np.diff(c, prepend=np.nan); g = pd.Series(np.where(d > 0, d, 0.0)).ewm(alpha=1 / n, adjust=False).mean().to_numpy(); l = pd.Series(np.where(d < 0, -d, 0.0)).ewm(alpha=1 / n, adjust=False).mean().to_numpy()
    return np.where(l > 0, 100 - 100 / (1 + g / np.where(l > 0, l, 1)), 100.0)


def build_events(days, O, Hh, L, C, V):
    n = len(days); op = O[:, 0]; dc = C[:, -1]; seg = np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(days).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]
    mv = np.abs(C / op[:, None] - 1); sig = pd.DataFrame(mv).groupby(seg).transform(lambda s: s.shift(1).rolling(14).mean()).to_numpy()   # 14 previous sessions, same minute
    vol_slot = pd.DataFrame(V).groupby(seg).transform(lambda s: s.shift(1).rolling(20).median()).to_numpy()
    r1 = np.diff(np.log(C), axis=1, prepend=np.nan); rv = pd.DataFrame(r1 ** 2)
    sma20 = pd.Series(dc).groupby(seg).transform(lambda s: s.rolling(20).mean()).to_numpy(); sma200 = pd.Series(dc).groupby(seg).transform(lambda s: s.rolling(200).mean()).to_numpy()
    tp = (Hh + L + C) / 3; vwap = np.cumsum(tp * V, 1) / np.maximum(np.cumsum(V, 1), 1)
    rv30_hist = {}; ev = []
    for d in range(1, n):
        if seg[d] != seg[d - 1] or S.NEXT_SES.get(int(days[d - 1])) != int(days[d]) or not np.isfinite(sma200[d - 1]): continue
        pc = dc[d - 1]; ua, la = max(op[d], pc), min(op[d], pc); taken = {1: False, -1: False}
        c5 = C[d, 4::5]; c15 = C[d, 14::15]; rs5, rs15 = rsi(c5), rsi(c15)
        for i in CHK:
            s = sig[d, i]
            if not np.isfinite(s) or s <= 0: continue
            ub, lb = ua * (1 + s), la * (1 - s); px = C[d, i]
            side = 1 if px > ub else (-1 if px < lb else 0)
            if side == 0 or taken[side] or i + 1 >= 389: continue
            taken[side] = True; e = C[d, i + 1]; ret = None
            for j in range(i + 2, 389):
                stop = max(ub, vwap[d, j]) if side > 0 else min(lb, vwap[d, j])
                if (side > 0 and C[d, j] < stop) or (side < 0 and C[d, j] > stop): ret = side * (C[d, j] / e - 1); break
            if ret is None: ret = side * (C[d, 388] / e - 1)
            def rr(k): return px / C[d, i - k] - 1 if i - k >= 0 else np.nan
            v30 = float(np.nansum(r1[d, max(1, i - 29):i + 1] ** 2)) ** 0.5; v60 = float(np.nansum(r1[d, max(1, i - 59):i + 1] ** 2)) ** 0.5
            h30 = [float(np.nansum(r1[q, max(1, i - 29):i + 1] ** 2)) ** 0.5 for q in range(max(0, d - 20), d) if seg[q] == seg[d]]
            h60 = [float(np.nansum(r1[q, max(1, i - 59):i + 1] ** 2)) ** 0.5 for q in range(max(0, d - 20), d) if seg[q] == seg[d]]
            vs = np.nansum(vol_slot[d, max(0, i - 29):i + 1]); vl = V[d, max(0, i - 29):i + 1].sum()
            pv = VIX.get(int(days[d - 1]), np.nan); pv2 = VIX.get(int(days[d - 2]), np.nan) if d >= 2 else np.nan
            hi, lo = Hh[d, :i + 1].max(), L[d, :i + 1].min(); prng = Hh[d - 1].max() - L[d - 1].min()
            ev.append(dict(d=int(days[d]), t=i, side=side, ret_bp=ret * 1e4, y=int(ret > 0),
                           r5=side * rr(5), r15=side * rr(15), r30=side * rr(30), r60=side * rr(60), r_open=side * (px / op[d] - 1), gap=side * (op[d] / pc - 1),
                           d_band=side * (px - (ub if side > 0 else lb)) / (px * s), d_vwap=side * (px / vwap[d, i] - 1) / s, d_hi=(hi - px) / (px * s), d_lo=(px - lo) / (px * s),
                           rv30=v30 / (np.median(h30) if h30 else np.nan), rv60=v60 / (np.median(h60) if h60 else np.nan), vol30=vl / vs if vs > 0 else np.nan,
                           rsi5=rs5[i // 5] if i // 5 < len(rs5) else np.nan, rsi15=rs15[i // 15] if i // 15 < len(rs15) else np.nan, tod=i,
                           sma20=dc[d - 1] / sma20[d - 1] - 1, sma200=dc[d - 1] / sma200[d - 1] - 1, ret5d=dc[d - 1] / dc[max(0, d - 6)] - 1, ret20d=dc[d - 1] / dc[max(0, d - 21)] - 1,
                           ibs_prev=(dc[d - 1] - L[d - 1].min()) / prng if prng > 0 else 0.5, vix=pv, dvix=pv / pv2 - 1 if np.isfinite(pv2) and pv2 > 0 else np.nan,
                           wd=pd.Timestamp(str(int(days[d]))).dayofweek, sigma=s))
    return pd.DataFrame(ev)


FEATS = ["side", "r5", "r15", "r30", "r60", "r_open", "gap", "d_band", "d_vwap", "d_hi", "d_lo", "rv30", "rv60", "vol30", "rsi5", "rsi15", "tod", "sma20", "sma200",
         "ret5d", "ret20d", "ibs_prev", "vix", "dvix", "wd", "sigma"]


def walk(E, shuffle_seed=None):
    E = E.copy(); E["yr"] = E.d // 10000; preds = []
    for ty in (2018, 2019, 2020, 2022, 2023, 2024, 2025):
        te = E[E.yr == ty]
        if not len(te): continue
        cut = sorted(E[E.yr < ty].d.unique()); cut = cut[-5] if len(cut) > 5 else None                 # purge the last 5 sessions before the test year
        tr = E[(E.yr < ty) & (E.d < cut)] if cut else E[E.yr < ty]
        y = tr.y.to_numpy()
        if shuffle_seed is not None: y = np.random.default_rng(shuffle_seed + ty).permutation(y)
        m = lgb.LGBMClassifier(**PARAMS, random_state=7).fit(tr[FEATS], y)
        preds.append(te.assign(p=m.predict_proba(te[FEATS])[:, 1]))
    return pd.concat(preds), m


if __name__ == "__main__":
    days, O, Hh, L, C = S.load_min("SPY")
    import css_train2_v1 as CS                                                                       # volume comes with css's loader (same cleaning)
    d2, _, _, _, _, V = CS.load_min_v("SPY"); assert (d2 == days).all()
    w = (days >= 20160104) & (days <= 20251119); E = build_events(days[w], O[w], Hh[w], L[w], C[w], V[w]); assert HO.keep(E.d.to_numpy()).all()
    out_cov = int(E.vix.isna().sum()); print("events with no VIX (counted):", out_cov, flush=True)                                   # review 1
    E.to_parquet(os.path.join(OUT, "mls_events_v1.parquet"))
    print("events", len(E), "base win", round(E.y.mean(), 3), "by side", E.groupby("side").y.mean().round(3).to_dict(), flush=True)
    P, m = walk(E); out = dict(events=int(len(E)), base_win=float(E.y.mean()), mean_ret_bp=float(E.ret_bp.mean()))
    out["auc_pooled"] = float(roc_auc_score(P.y, P.p)); out["auc_by_year"] = {str(y): float(roc_auc_score(g.y, g.p)) for y, g in P.groupby("yr") if g.y.nunique() == 2}
    q = P.p.rank(pct=True); out["top_decile"] = dict(n=int((q >= 0.9).sum()), win=float(P[q >= 0.9].y.mean()), ret_bp=float(P[q >= 0.9].ret_bp.mean()))
    out["vix_missing_events"] = out_cov; out["note"] = "purge = last 5 event days before each test year (labels resolve the same day); deciles pooled over test years"
    out["bottom_decile"] = dict(n=int((q <= 0.1).sum()), win=float(P[q <= 0.1].y.mean()), ret_bp=float(P[q <= 0.1].ret_bp.mean()))
    out["null_auc"] = [float(roc_auc_score(Pn.y, Pn.p)) for Pn in (walk(E, s)[0] for s in (11, 22, 33, 44, 55))]
    out["feature_gain_last_model"] = dict(sorted(zip(FEATS, m.booster_.feature_importance("gain").round(1).tolist()), key=lambda x: -x[1])[:12])
    yrs = out["auc_by_year"]
    out["PASS"] = bool(out["auc_pooled"] >= 0.60 and sum(1 for v in yrs.values() if v >= 0.55) >= 6 and np.mean(out["null_auc"]) < 0.53)
    json.dump(out, open(os.path.join(OUT, "mls_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
