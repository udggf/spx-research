"""One-week options (1-5 trading days left): forward-chained training on the server; saves scores so rules are evaluated on the laptop.
Buyer's return on cost for four holds (to expiry, 2 days, 1 day, overnight); separate call and put models; inputs = contract detail +
previous-days context + technicals/patterns + VIX + order flow / cross-asset / gamma / events / smile (clean file, no leaking column).
Five forward periods 2021H2..2023H2; thresholds from a calibration slice inside training. 2018-2023 only; 2024 LOCKED, not on the server.
Usage: python sweepw.py [n_jobs]"""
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

HERE = Path(__file__).parent
OUT = HERE / "predsw2"; OUT.mkdir(exist_ok=True)
NJ = int(sys.argv[1]) if len(sys.argv) > 1 else 16
FOLDS = [("2021-07-01", "2022-01-01"), ("2022-01-01", "2022-07-01"), ("2022-07-01", "2023-01-01"), ("2023-01-01", "2023-07-01"), ("2023-07-01", "2024-01-01")]
GRID = [0.005, 0.01, 0.02, 0.05, 0.10, 0.20, 0.30, 0.50, 0.70, 0.80, 0.90, 0.95, 0.98, 0.99, 0.995]
MODELS = {"m1": dict(depth=3, lr=0.03, n=300, leaf=300, col=0.4), "m0": dict(depth=2, lr=0.03, n=400, leaf=500, col=0.4)}
W = pd.concat([pd.read_parquet(HERE / f"w_{y}.parquet") for y in range(2018, 2024)], ignore_index=True)
ta = pd.read_parquet(HERE / "ta_2018_2023.parquet"); vx = pd.read_parquet(HERE / "vix_feat_2018_2023.parquet")
ex = pd.read_parquet(HERE / "extra_2018_2023.parquet"); cx = pd.read_parquet(HERE / "context_2018_2023.parquet")
assert max(W.night.max(), ta.night.max(), vx.night.max(), ex.night.max(), cx.night.max()) <= "2023-12-31", "locked year found on disk"
assert "vi_1d_open_gap" not in ex.columns, "leaky column present"
TA = [c for c in ta.columns if c not in ("night", "T")]; VX = [c for c in vx.columns if c != "night"]; EX = [c for c in ex.columns if c not in ("night", "T")]; CX = [c for c in cx.columns if c not in ("night", "T")]
WF = [c for c in W.columns if c.startswith("w_") and c != "w_is_call"]
for h in ("exp", "d2"):
    W[f"ret_{h}"] = (W[f"usd_{h}"] / W.cost * 100).clip(-100, 300)
    W[f"win_{h}"] = np.where(W[f"usd_{h}"].notna(), (W[f"usd_{h}"] > 0) * 100.0, np.nan)
    W[f"big_{h}"] = np.where(W[f"usd_{h}"].notna(), (W[f"usd_{h}"] > 0.5 * W.cost) * 100.0, np.nan)
D = W.merge(cx, on=["night", "T"], how="left").merge(vx, on="night", how="left").merge(ex, on=["night", "T"], how="left").merge(ta, on=["night", "T"], how="left")
FS = {"all": WF + CX + VX + EX + TA, "no_ta": WF + CX + VX + EX, "base": WF + CX + VX}
KEYS = ["night", "T", "expiry", "right", "itm"]


def fit_predict(a, b_list, F, target, cfg, seed=7):
    outs = [np.full(len(b), np.nan) for b in b_list]
    for s in ("C", "P"):
        ma = (a.right == s).to_numpy(); nun = a.loc[ma, F].nunique(dropna=True); F2 = [c for c in F if nun[c] >= 2]
        Xa = a.loc[ma, F2]; y = a.loc[ma, target].to_numpy(float); med = Xa.median()
        m1 = xgb.XGBRegressor(max_depth=cfg["depth"], learning_rate=cfg["lr"], n_estimators=cfg["n"], min_child_weight=cfg["leaf"], subsample=0.7, colsample_bytree=cfg["col"], reg_lambda=20.0, random_state=seed, n_jobs=1).fit(Xa, y)
        m2 = HistGradientBoostingRegressor(max_depth=cfg["depth"], learning_rate=cfg["lr"], max_iter=cfg["n"], min_samples_leaf=cfg["leaf"], l2_regularization=20.0, max_features=0.5, random_state=seed).fit(Xa, y)
        m3 = ExtraTreesRegressor(n_estimators=100, min_samples_leaf=max(100, cfg["leaf"] // 2), max_features=0.2, random_state=seed, n_jobs=1).fit(Xa.fillna(med).fillna(0), y)
        for b, o in zip(b_list, outs):
            mb = (b.right == s).to_numpy()
            if mb.sum():
                Xb = b.loc[mb, F2]; o[mb] = (m1.predict(Xb) + m2.predict(Xb) + m3.predict(Xb.fillna(med).fillna(0))) / 3
    return outs


SEEDS = (7, 11, 23, 41, 59)


def task(hold, fs, mname, fi, tk="ret"):
    name = f"w_{hold}{tk}__{fs}__{mname}bag5__{fi}"
    if (OUT / f"{name}.json").exists():
        return name, "skip"
    try:
        target = f"{tk}_{hold}"; F = FS[fs]; lo, hi = FOLDS[fi]
        d = D.dropna(subset=[target]); tr = d[d.expiry < lo] if hold == "exp" else d[d.night < lo]      # a training outcome must be known before the test period starts
        tr = tr[tr.night < lo]; te = d[(d.night >= lo) & (d.night < hi)]
        nights = sorted(tr.night.unique()); cut = nights[int(len(nights) * 0.8)]; cal = tr[tr.night >= cut]
        cal_s = np.mean([fit_predict(tr[tr.night < cut], [cal], F, target, MODELS[mname], sd)[0] for sd in SEEDS], axis=0); score = np.mean([fit_predict(tr, [te], F, target, MODELS[mname], sd)[0] for sd in SEEDS], axis=0)
        o = te[KEYS].copy(); o["score"] = score.astype("float32"); o.to_parquet(OUT / f"{name}.parquet", index=False)
        c = cal[KEYS].copy(); c["score"] = cal_s.astype("float32"); c.to_parquet(OUT / f"{name}.cal.parquet", index=False)
        q = {}
        for s in ("C", "P", "ALL"):
            v = cal_s if s == "ALL" else cal_s[(cal.right == s).to_numpy()]; q[s] = {str(g): float(np.nanquantile(v, g)) for g in GRID}
        json.dump({"name": name, "hold": hold, "target": tk, "fs": fs, "model": mname, "fold": fi, "train_rows": int(len(tr)), "train_days": len(nights), "test_rows": int(len(te)),
                   "rho": float(spearmanr(score, te[target]).correlation), "rho_call": float(spearmanr(score[(te.right == "C").to_numpy()], te[target][te.right == "C"]).correlation),
                   "rho_put": float(spearmanr(score[(te.right == "P").to_numpy()], te[target][te.right == "P"]).correlation), "cal_q": q}, open(OUT / f"{name}.json", "w"))
        return name, "done"
    except Exception as exc:  # noqa: BLE001
        return name, f"ERROR {type(exc).__name__}: {str(exc)[:160]}"


if __name__ == "__main__":
    t0 = time.time()
    tasks = [(h, fs, mn, fi, tk) for tk in ("ret", "win", "big") for mn in ("m0", "m1") for fs in ("no_ta", "base") for h in ("exp", "d2") for fi in range(len(FOLDS))]
    print("rows", len(D), "inputs", {k: len(v) for k, v in FS.items()}, "tasks", len(tasks), "jobs", NJ, flush=True)
    res = Parallel(n_jobs=NJ, verbose=10)(delayed(task)(*t) for t in tasks)
    print("finished", sum(r[1] == "done" for r in res), "errors", [r for r in res if str(r[1]).startswith("ERROR")][:10], "minutes", round((time.time() - t0) / 60), flush=True)
    open(HERE / "SWEEPW2_DONE", "w").write("done")
