"""Corrected batch (after the audit): same bagged small models as sweep4, on the CLEAN input file (leaky VIX1D gap removed, smile
inputs added). Buyer targets only, including the two alternative targets. 2018-2023 only; 2024 locked. Usage: python sweep5.py [n_jobs]"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import xgboost as xgb
from joblib import Parallel, delayed
from scipy.stats import spearmanr
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor

import sweep as S  # noqa: E402

HERE = Path(__file__).parent
OUT = HERE / "preds5"; OUT.mkdir(exist_ok=True)
NJ = int(sys.argv[1]) if len(sys.argv) > 1 else 16
assert "vi_1d_open_gap" not in S.EX, "leaky column still present"
GRID = [0.005, 0.01, 0.02, 0.05, 0.10, 0.20, 0.30, 0.70, 0.80, 0.90, 0.95, 0.98, 0.99, 0.995]
MODELS = {"m0": dict(depth=2, lr=0.03, n=400, leaf=300, col=0.4), "m1": S.MODELS["m1"]}
side, fly = S.side, S.fly
side["t_win45"] = np.where(side.ror45.notna(), (side.ror45 > 0) * 100.0, np.nan); side["t_big45"] = side.ror45.clip(-50, 50)
fly["t_win"] = np.where(fly.strad_ror.notna(), (fly.strad_ror > 0) * 100.0, np.nan)
KINDS = {"fly45": (fly, "strad_ror", S.BASE_F), "c_flywin": (fly, "t_win", S.BASE_F), "side45": (side, "ror45", S.BASE_S), "side60": (side, "ror60", S.BASE_S),
         "side30": (side, "ror30", S.BASE_S), "c_win45": (side, "t_win45", S.BASE_S), "c_big45": (side, "t_big45", S.BASE_S)}
FS = ("all", "base_extra"); SEEDS = (7, 11, 23, 41, 59)


def fit_predict(a, b_list, F, target, cfg, seed):
    outs = [np.full(len(b), np.nan) for b in b_list]
    for s in a.right.unique():
        ma = (a.right == s).to_numpy(); nun = a.loc[ma, F].nunique(dropna=True); F2 = [c for c in F if nun[c] >= 2]
        Xa = a.loc[ma, F2]; y = np.clip(a.loc[ma, target].to_numpy(float), -100, 150); med = Xa.median()
        m1 = xgb.XGBRegressor(max_depth=cfg["depth"], learning_rate=cfg["lr"], n_estimators=cfg["n"], min_child_weight=cfg["leaf"], subsample=0.7, colsample_bytree=cfg["col"], reg_lambda=20.0, random_state=seed, n_jobs=1).fit(Xa, y)
        m2 = HistGradientBoostingRegressor(max_depth=cfg["depth"], learning_rate=cfg["lr"], max_iter=cfg["n"], min_samples_leaf=cfg["leaf"], l2_regularization=20.0, max_features=0.5, random_state=seed).fit(Xa, y)
        m3 = ExtraTreesRegressor(n_estimators=200, min_samples_leaf=max(50, cfg["leaf"] // 2), max_features=0.3, random_state=seed, n_jobs=1).fit(Xa.fillna(med).fillna(0), y)
        for b, o in zip(b_list, outs):
            mb = (b.right == s).to_numpy()
            if mb.sum():
                Xb = b.loc[mb, F2]; o[mb] = (m1.predict(Xb) + m2.predict(Xb) + m3.predict(Xb.fillna(med).fillna(0))) / 3
    return outs


def task(kind, fs, mname, fi):
    name = f"{kind}__{fs}__{mname}__clean5__{fi}"
    if (OUT / f"{name}.json").exists():
        return name, "skip"
    try:
        frame, target, base = KINDS[kind]; F = S.fsets(base)[fs]; lo, hi = S.FOLDS[fi]
        d = frame.dropna(subset=[target]); tr = d[d.night < lo]; te = d[(d.night >= lo) & (d.night < hi)]
        nights = sorted(tr.night.unique()); cut = nights[int(len(nights) * 0.8)]; cal = tr[tr.night >= cut]
        cal_s = np.mean([fit_predict(tr[tr.night < cut], [cal], F, target, MODELS[mname], sd)[0] for sd in SEEDS], axis=0)
        score = np.mean([fit_predict(tr, [te], F, target, MODELS[mname], sd)[0] for sd in SEEDS], axis=0)
        pd.DataFrame({"night": te.night.to_numpy(), "T": te["T"].to_numpy(), "right": te.right.to_numpy(), "score": score.astype("float32")}).to_parquet(OUT / f"{name}.parquet", index=False)
        pd.DataFrame({"night": cal.night.to_numpy(), "T": cal["T"].to_numpy(), "right": cal.right.to_numpy(), "score": cal_s.astype("float32")}).to_parquet(OUT / f"{name}.cal.parquet", index=False)
        json.dump({"name": name, "kind": kind, "fs": fs, "model": mname, "window": "clean5", "fold": fi, "train_rows": int(len(tr)), "train_days": len(nights), "test_rows": int(len(te)),
                   "rho": float(spearmanr(score, te[target]).correlation), "cal_q": {str(q): float(np.nanquantile(cal_s, q)) for q in GRID}}, open(OUT / f"{name}.json", "w"))
        return name, "done"
    except Exception as exc:  # noqa: BLE001
        return name, f"ERROR {type(exc).__name__}: {str(exc)[:120]}"


if __name__ == "__main__":
    t0 = time.time()
    tasks = [(k, fs, mn, fi) for fs in FS for mn in MODELS for k in KINDS for fi in range(len(S.FOLDS))]
    print("tasks", len(tasks), "jobs", NJ, flush=True)
    res = Parallel(n_jobs=NJ, verbose=10)(delayed(task)(*t) for t in tasks)
    print("finished", sum(r[1] == "done" for r in res), "errors", [r for r in res if str(r[1]).startswith("ERROR")][:10], "minutes", round((time.time() - t0) / 60), flush=True)
    open(HERE / "SWEEP5_DONE", "w").write("done")
