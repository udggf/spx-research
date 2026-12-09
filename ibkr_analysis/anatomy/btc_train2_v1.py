#!/usr/bin/env python3
"""PREREG_2026-12-09_better-trend-read-to-close_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore btc_train2_v1.py"""
import json, os, sys
from collections import deque
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/mm"))
import holdout_2021 as HO
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES
RES = os.path.join(HERE, "btc_result_v1.json"); BD = os.path.expanduser("~/mm/in/lockbox_build"); END = 954; N = 20  # build minute 954 = the bar ending 15:55
YEARS = ["2016", "2017", "2018", "2019", "2020", "2022", "2023"]
TRAIN = {"2016", "2018", "2020", "2023"}; JUDGED = {"2017", "2019", "2022"}
STATES = ["L1_state_1m", "L1_state_15m", "L1_state_1h", "L1_state_4h", "L1_state_daily"]
RN = ["st1m", "st15m", "st1h", "st4h", "stdaily", "vwap", "day", "last60", "last15"]


def rate(on, R):
    x = R[on]; n = int(len(x))
    if n == 0: return dict(n=0)
    return dict(n=n, right=round(float(x.hit.mean()), 4), signed_bp=round(float((x.call * x.r).mean() * 1e4), 3),
                always_up=round(float((x.r > 0).mean()), 4))


def bound(on, R, rng):
    x = R[on]; g = x.groupby("date").hit.agg(["sum", "size"]); A = g.values
    idx = rng.integers(0, len(A), (2000, len(A))); h = A[idx, 0].sum(1) / A[idx, 1].sum(1)
    return [round(float(v), 4) for v in np.percentile(h, [2.5, 97.5])]


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    parts = []
    for y in YEARS:
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_ffill", "B_vwap_hlc3"])
        L1 = pd.read_parquet(os.path.join(BD, "L1", f"{y}.parquet"), columns=STATES)
        for c in STATES: b[c] = L1[c].values
        b["vixr"] = pd.read_parquet(os.path.join(BD, "L4", f"{y}.parquet"), columns=["L4_vix_pct252_prev"]).L4_vix_pct252_prev.values
        b["date"] = b.date.astype(str).str[:10]; b["di"] = b.date.str.replace("-", "").astype(np.int64); b = b[HO.keep(b.di.to_numpy())]; parts.append(b)
    base = pd.concat(parts, ignore_index=True); HO.refuse(base.di.to_numpy(), "btc build"); base["minute"] = base.minute.astype(int)
    early = set(NYSE_EARLY_CLOSES); days = sorted(base.date.unique()); dord = {d: i for i, d in enumerate(days)}
    CA = {}
    for d, g in base.groupby("date"):
        a = np.full(1000, np.nan); a[g.minute.values] = g.B_close.values; CA[d] = a
    ok = (~base.date.isin(early)) & (base.minute >= 600) & (base.minute <= 900) & (base.B_ffill != 1) & ((base.minute - 599 - base.date.map(dord) % 5) % 5 == 0)
    R = base[ok].sort_values(["date", "minute"]).reset_index(drop=True)
    c0, cm, c60, c15, cH, ef = [], [], [], [], [], []
    for d_, m_ in zip(R.date.values, R.minute.values):
        a = CA[d_]; seg = a[571:m_ + 1]; seg = seg[np.isfinite(seg)]; tot = np.sum(np.abs(np.diff(seg))) if len(seg) > 2 else 0.0
        ef.append(abs(seg[-1] - seg[0]) / tot if tot > 0 else np.nan)
        c0.append(a[571]); cm.append(a[m_]); c60.append(a[m_ - 60]); c15.append(a[m_ - 15]); cH.append(a[END])
    c0, cm, c60, c15, cH = map(np.array, (c0, cm, c60, c15, cH)); R["e"] = ef; R["r"] = cH / cm - 1
    R["day_bp"] = (cm / c0 - 1) * 1e4; R["l60_bp"] = (cm / c60 - 1) * 1e4; R["l15_bp"] = (cm / c15 - 1) * 1e4; R["vw_bp"] = (cm / R.B_vwap_hlc3.values - 1) * 1e4
    S = np.column_stack([np.sign(np.nan_to_num(R[c].values)) for c in STATES] +
                        [np.sign(np.nan_to_num(R[c].values)) for c in ("vw_bp", "day_bp", "l60_bp", "l15_bp")])
    rr = R.r.values; HIT = np.where((S != 0) & np.isfinite(rr)[:, None], (S * rr[:, None] > 0).astype(float), np.nan)
    REC = np.full(S.shape, np.nan)
    for k in range(S.shape[1]):
        past = deque(maxlen=N); pend = deque()
        for i, (d_, m_, h) in enumerate(zip(R.date.values, R.minute.values, HIT[:, k])):
            while pend and (pend[0][0] < d_ or (pend[0][0] == d_ and END + 1 <= m_)): past.append(pend.popleft()[2])
            if len(past) == N: REC[i, k] = np.mean(past)
            if np.isfinite(h): pend.append((d_, m_, h))
    yrs = R.date.str[:4].values; tr = np.isin(yrs, list(TRAIN)); ju = np.isin(yrs, list(JUDGED)); has = np.isfinite(rr)
    ecut = float(np.nanquantile(R.e.values[tr], 2 / 3)); rcut = [float(np.nanquantile(REC[tr, k], 2 / 3)) for k in range(S.shape[1])]
    # A: G4
    A_on = (REC[:, 1] >= rcut[1]) & (R.e.values >= ecut) & (S[:, 1] != 0) & has; A_call = S[:, 1]
    # B: hot reader
    Rm = np.where((S != 0) & np.isfinite(REC), REC, -np.inf); kb = np.argmax(Rm, axis=1); rb = Rm[np.arange(len(R)), kb]
    B_on = np.isfinite(rb) & (rb >= np.array(rcut)[kb]) & (R.e.values >= ecut) & has; B_call = S[np.arange(len(R)), kb]
    # C: model
    import lightgbm as lgb
    X = np.column_stack([S, REC, R.e.values, R.minute.values, R.vixr.values, R.day_bp.values, R.l60_bp.values, R.l15_bp.values, R.vw_bp.values])
    FN = [f"sign_{n}" for n in RN] + [f"rec_{n}" for n in RN] + ["e", "minute", "vixr", "day_bp", "l60_bp", "l15_bp", "vw_bp"]
    m = lgb.LGBMClassifier(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=200, subsample=0.8, subsample_freq=1,
                           random_state=7, verbose=-1)
    m.fit(X[tr & has], (rr[tr & has] > 0).astype(int)); p = m.predict_proba(X)[:, 1]; conf = np.abs(p - 0.5)
    C_on = np.zeros(len(R), bool)
    for half in (tr, ju):
        cut = float(np.quantile(conf[half & has], 0.78)); C_on |= half & has & (conf >= cut)
    C_call = np.sign(p - 0.5)
    rng = np.random.default_rng(9); out = dict(grid_rows=int(len(R)), cuts=dict(e=round(ecut, 4), record={n: round(c, 4) for n, c in zip(RN, rcut)}), reads={})
    for name, on, call in (("A_G4", A_on, A_call), ("B_HOT", B_on, B_call), ("C_MODEL", C_on, C_call)):
        R["call"] = call; R["hit"] = np.where(on, (call * rr > 0).astype(float), np.nan)
        J = rate(on & ju, R); T_ = rate(on & tr, R)
        J["share_on"] = round(float((on & ju).sum() / (ju & has).sum()), 4); J["bound95"] = bound(on & ju, R, rng)
        J["years"] = {y: rate(on & (yrs == y), R) for y in sorted(JUDGED)}; T_["share_on"] = round(float((on & tr).sum() / (tr & has).sum()), 4)
        out["reads"][name] = dict(judged=J, train=T_)
    if True:
        a = out["reads"]["A_G4"]["judged"]["right"]
        for name in ("B_HOT", "C_MODEL"):
            J = out["reads"][name]["judged"]; yr = [v.get("right", 0) for v in J["years"].values()]
            ps = (J["right"] >= 0.55 and J["share_on"] >= 0.15 and J["bound95"][0] >= 0.52 and J["right"] - a >= 0.015 and all(v >= 0.53 for v in yr))
            ln = (J["right"] >= 0.54 and J["right"] - a >= 0.01 and sum(v >= 0.53 for v in yr) >= 2)
            out["reads"][name]["WORD"] = "PASS" if ps else "LEAN" if ln else "FAIL"; out["reads"][name]["minus_G4_pts"] = round((J["right"] - a) * 100, 2)
    out["hot_reader_picked_share_judged"] = {RN[k]: round(float(((kb == k) & B_on & ju).sum() / max((B_on & ju).sum(), 1)), 4) for k in range(len(RN))}
    out["reader_alone_judged"] = {RN[k]: round(float(np.nanmean(HIT[ju, k])), 4) for k in range(len(RN))}
    gi = m.booster_.feature_importance("gain"); out["model_top_inputs"] = [[FN[i], round(float(gi[i] / gi.sum()), 4)] for i in np.argsort(-gi)[:10]]
    from sklearn.metrics import roc_auc_score
    out["model_auc"] = dict(train=round(float(roc_auc_score(rr[tr & has] > 0, p[tr & has])), 4), judged=round(float(roc_auc_score(rr[ju & has] > 0, p[ju & has])), 4))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
