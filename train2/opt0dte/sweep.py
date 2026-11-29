"""Batch experiment runner for the training server (CPU does the search; one launch, one summary to read).
Data: 2018-01 .. 2023-12 only. 2024 is LOCKED and is not on the server.
Forward-chained folds: each half-year from 2021H2 to 2023H2 is predicted by models fitted only on earlier days.
Thresholds come from a calibration slice (the last 20% of the training days, scored by a model fitted on the first 80%).
Costs: harsh model (every leg 1 cent against us in and out, $0.65 per leg each way). 'meas' adds back half the penny penalties.
Usage: python sweep.py [n_jobs]"""
import itertools
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from joblib import Parallel, delayed
from scipy.stats import spearmanr
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor

HERE = Path(__file__).parent
NJ = int(sys.argv[1]) if len(sys.argv) > 1 else 14
FEE = 0.65
FOLDS = [("2021-07-01", "2022-01-01"), ("2022-01-01", "2022-07-01"), ("2022-07-01", "2023-01-01"), ("2023-01-01", "2023-07-01"), ("2023-07-01", "2024-01-01")]
CUTS = (0.20, 0.10, 0.05, 0.02)
MODELS = {"m1": dict(depth=3, lr=0.03, n=300, leaf=200, col=0.4), "m2": dict(depth=4, lr=0.03, n=300, leaf=150, col=0.4), "m3": dict(depth=6, lr=0.02, n=500, leaf=300, col=0.3)}

df = pd.read_parquet(HERE / "ml_2018_2023.parquet")
ta = pd.read_parquet(HERE / "ta_2018_2023.parquet"); vx = pd.read_parquet(HERE / "vix_feat_2018_2023.parquet"); ex = pd.read_parquet(HERE / "extra_2018_2023.parquet")
assert max(df.night.max(), ta.night.max(), vx.night.max(), ex.night.max()) <= "2023-12-31", "locked year found on disk"
TA = [c for c in ta.columns if c not in ("night", "T")]; VX = [c for c in vx.columns if c != "night"]; EX = [c for c in ex.columns if c not in ("night", "T")]; FL = [c for c in EX if c.startswith("fl_")]
sg = np.where(df.right == "C", 1.0, -1.0)
for h in (45, 60):
    df[f"buy{h}"] = df[f"ror{h}"] / 100 * df.cost
    for w in (2, 3):
        cr = (df.c_in - 0.01) - (df[f"in_w{w}"] + 0.01); deb = (df[f"x{h}"] + 0.01) - (df[f"x{h}_w{w}"] - 0.01).clip(lower=0)
        df[f"sell{w}_{h}"] = np.where(cr >= 0.05, (cr - deb) * 100 - 4 * FEE, np.nan); df[f"cr{w}"] = cr
ok_e = (df["T"] <= 870) & df.xe.notna()
df["ror_eod"] = np.where(ok_e, np.where(df.xe <= 0.02, -100.0, ((df.xe - 0.01) * 100 - FEE - df.cost) / df.cost * 100), np.nan)
df["buy_eod"] = df.ror_eod / 100 * df.cost
for w in (2, 3):
    cr = df[f"cr{w}"]; intr_s = np.maximum(0, (df.spot_close - df.strike) * sg); intr_l = np.maximum(0, (df.spot_close - (df.strike + sg * w)) * sg)
    pe = (cr - (intr_s - intr_l)) * 100 - 2 * FEE; pc = (cr - ((df.xe + 0.01) - (df[f"xe_w{w}"] - 0.01).clip(lower=0)).clip(upper=w + 0.02)) * 100 - 4 * FEE
    df[f"sell{w}_eod"] = np.where(ok_e & (cr >= 0.05), np.where(df.xe <= 0.02, pe, pc), np.nan)
BASE_S = [c for c in df.columns if c.startswith("f_") and c != "f_is_call"]
side = df.merge(ta, on=["night", "T"], how="left").merge(vx, on="night", how="left").merge(ex, on=["night", "T"], how="left")
UNS = ["f_T", "f_dow", "f_strad_pct", "f_rv30", "f_rvday", "f_strad_vs_rv", "f_strad_vs_hist", "f_range_pct", "f_stockvol_rel", "f_optvol_rel", "f_strad_chg15", "f_abs_ret_open", "f_prev_range"]
c_, p_ = df[df.right == "C"], df[df.right == "P"]
m = c_.merge(p_, on=["night", "T"], suffixes=("_c", "_p"))
m["strad_ror"] = (m.buy45_c + m.buy45_p) / (m.cost_c + m.cost_p) * 100; m["buy45"] = m.buy45_c + m.buy45_p
for w in (2, 3):
    m[f"sell{w}_45"] = np.where((m[f"cr{w}_c"] >= 0.05) & (m[f"cr{w}_p"] >= 0.05), m[f"sell{w}_45_c"] + m[f"sell{w}_45_p"], np.nan)
for f in UNS:
    m[f] = m[f + "_c"]
m["f_cp_skew"] = (m.c_in_c - m.c_in_p) / (m.c_in_c + m.c_in_p); m["f_ret_open_s"] = m.f_ret_open_c; m["f_ret30_s"] = m.f_ret30_c; m["f_ret5_s"] = m.f_ret5_c; m["f_cpvol"] = m.f_cp_vol_imb_c
BASE_F = UNS + ["f_cp_skew", "f_ret_open_s", "f_ret30_s", "f_ret5_s", "f_cpvol"]
fly = m[["night", "T", "strad_ror", "buy45", "sell2_45", "sell3_45"] + BASE_F].merge(ta, on=["night", "T"], how="left").merge(vx, on="night", how="left").merge(ex, on=["night", "T"], how="left")
fly["right"] = "S"


def fsets(base):
    return {"base": base, "base_ta": base + TA, "base_ta_vix": base + TA + VX, "base_flow": base + FL, "base_extra": base + VX + EX, "all": base + TA + VX + EX}


# kind, frame, target, {rule name: (payoff column, which tail, legs for the cost add-back)}
KINDS = {
    "side45": (side, "ror45", {"BUY": ("buy45", "hi", 1), "SELL2": ("sell2_45", "lo", 2), "SELL3": ("sell3_45", "lo", 2)}, BASE_S),
    "side60": (side, "ror60", {"BUY": ("buy60", "hi", 1), "SELL2": ("sell2_60", "lo", 2), "SELL3": ("sell3_60", "lo", 2)}, BASE_S),
    "sideEOD": (side, "ror_eod", {"BUY": ("buy_eod", "hi", 1), "SELL2": ("sell2_eod", "lo", 2), "SELL3": ("sell3_eod", "lo", 2)}, BASE_S),
    "fly45": (fly, "strad_ror", {"BUYSTRAD": ("buy45", "hi", 2), "FLY2": ("sell2_45", "lo", 4), "FLY3": ("sell3_45", "lo", 4)}, BASE_F),
}


def fit_predict(a, b, F, target, cfg):
    out = np.full(len(b), np.nan)
    for s in a.right.unique():
        ma, mb = (a.right == s).to_numpy(), (b.right == s).to_numpy()
        if mb.sum() == 0:
            continue
        nun = a.loc[ma, F].nunique(dropna=True); F2 = [c for c in F if nun[c] >= 2]      # e.g. VIX1D does not exist before 2022: drop inputs with no information in this training window
        Xa, Xb = a.loc[ma, F2], b.loc[mb, F2]; y = np.clip(a.loc[ma, target].to_numpy(float), -100, 150); med = Xa.median()
        m1 = xgb.XGBRegressor(max_depth=cfg["depth"], learning_rate=cfg["lr"], n_estimators=cfg["n"], min_child_weight=cfg["leaf"], subsample=0.7, colsample_bytree=cfg["col"], reg_lambda=20.0, random_state=7, n_jobs=1).fit(Xa, y)
        m2 = HistGradientBoostingRegressor(max_depth=cfg["depth"], learning_rate=cfg["lr"], max_iter=cfg["n"], min_samples_leaf=cfg["leaf"], l2_regularization=20.0, max_features=0.5, random_state=7).fit(Xa, y)
        m3 = ExtraTreesRegressor(n_estimators=300, min_samples_leaf=max(50, cfg["leaf"] // 2), max_features=0.3, random_state=7, n_jobs=1).fit(Xa.fillna(med).fillna(0), y)
        out[mb] = (m1.predict(Xb) + m2.predict(Xb) + m3.predict(Xb.fillna(med).fillna(0))) / 3
    return out


def task(kind, fs, mname, fi):
    frame, target, rules, base = KINDS[kind]; F = fsets(base)[fs]; lo, hi = FOLDS[fi]
    d = frame.dropna(subset=[target]); tr = d[d.night < lo]; te = d[(d.night >= lo) & (d.night < hi)].copy()
    nights = sorted(tr.night.unique()); cut = nights[int(len(nights) * 0.8)]
    cal = tr[tr.night >= cut]; cal_s = fit_predict(tr[tr.night < cut], cal, F, target, MODELS[mname])
    te["score"] = fit_predict(tr, te, F, target, MODELS[mname])
    rho = spearmanr(te.score, te[target]).correlation
    rows = []
    for q in CUTS:
        for rname, (col, tail, legs) in rules.items():
            thr = np.nanquantile(cal_s, 1 - q) if tail == "hi" else np.nanquantile(cal_s, q)
            sel = te[(te.score >= thr) if tail == "hi" else (te.score <= thr)].dropna(subset=[col])
            if sel.empty:
                continue
            one = sel.sort_values(["night", "T", "score"], ascending=[True, True, tail != "hi"]).groupby("night").first()
            for night, v in one[col].items():
                rows.append((kind, fs, mname, fi, rname, q, night, float(v), legs))
    return rows, (kind, fs, mname, fi, rho, len(te))


if __name__ == "__main__":
    t0 = time.time()
    tasks = [(k, fs, mn, fi) for k in KINDS for fs in fsets([]) for mn in MODELS for fi in range(len(FOLDS))]
    print("tasks", len(tasks), "jobs", NJ, flush=True)
    res = Parallel(n_jobs=NJ, verbose=5)(delayed(task)(*t) for t in tasks)
    trades = pd.DataFrame([r for rows, _ in res for r in rows], columns=["kind", "fs", "model", "fold", "rule", "q", "night", "usd", "legs"])
    rhos = pd.DataFrame([x for _, x in res], columns=["kind", "fs", "model", "fold", "rho", "n"])
    trades.to_parquet(HERE / "sweep_trades.parquet", index=False); rhos.to_csv(HERE / "sweep_rho.csv", index=False)
    out = []
    for key, g in trades.groupby(["kind", "fs", "model", "rule", "q"]):
        g = g.sort_values("night"); x = g.usd.to_numpy(); n = len(x)
        if n < 30:
            continue
        eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()); fm = g.groupby("fold").usd.mean()
        t = x.mean() / (x.std(ddof=1) / math.sqrt(n)); meas = x.mean() + 1.0 * g.legs.iloc[0]
        out.append(dict(zip(["kind", "fs", "model", "rule", "q"], key)) | dict(n=n, mean=round(x.mean(), 2), t=round(t, 2), total=round(x.sum()), win=round((x > 0).mean(), 2), worst=round(x.min()), max_dd=round(dd),
                                                                                folds_pos=int((fm > 0).sum()), folds=len(fm), worst_fold=round(fm.min(), 2), mean_meas=round(meas, 2), last_fold=round(float(fm.get(4, np.nan)), 2)))
    S = pd.DataFrame(out).sort_values("t", ascending=False); S.to_csv(HERE / "sweep_summary.csv", index=False)
    S["CAND"] = (S.n >= 100) & (S.t >= 2.5) & (S.folds_pos >= 4) & (S.max_dd < 500)
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200)
    with open(HERE / "sweep_report.txt", "w") as fh:
        def P(*a):
            print(*a); print(*a, file=fh)
        P(f"rule-variants scored: {len(S)}; minutes {round((time.time() - t0) / 60)}")
        P(f"share with mean > 0 (harsh costs): {float((S['mean'] > 0).mean()) * 100:.1f}%; with t >= 2: {int((S.t >= 2).sum())} (chance alone would give about {len(S) * 0.023:.0f}); with t >= 2.5: {int((S.t >= 2.5).sum())} (chance about {len(S) * 0.006:.0f})")
        P(f"CANDIDATES (n>=100, t>=2.5, at least 4 of 5 folds positive, drawdown under $500): {int(S.CAND.sum())}")
        P("\nTOP 40 by t:\n" + S.head(40).to_string(index=False))
        P("\nmean result by rule family (all variants):\n" + S.groupby(["kind", "rule"])[["mean", "mean_meas", "t"]].mean().round(2).to_string())
        P("\nmean result by input set:\n" + S.groupby("fs")[["mean", "t"]].mean().round(2).to_string())
        R = rhos.groupby(["kind", "fs", "model"]).rho.agg(["mean", "min"]).round(4).reset_index().sort_values("mean", ascending=False)
        P("\nranking skill (rank correlation of score with outcome), mean and worst over the 5 folds, top 25:\n" + R.head(25).to_string(index=False))
        P("\nranking skill by input set:\n" + rhos.groupby(["kind", "fs"]).rho.mean().round(4).unstack().to_string())
