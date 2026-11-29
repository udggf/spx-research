"""Second batch for the training server, queued behind sweep2: different TARGETS (what the model is asked to predict).
Saves scores to preds/ like sweep2. 2018-2023 only; 2024 locked.  Usage: python sweep3.py [n_jobs]"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import spearmanr

import sweep as S  # noqa: E402

HERE = Path(__file__).parent
OUT = HERE / "preds"; OUT.mkdir(exist_ok=True)
NJ = int(sys.argv[1]) if len(sys.argv) > 1 else 16
GRID = [0.01, 0.02, 0.05, 0.10, 0.20, 0.30, 0.70, 0.80, 0.90, 0.95, 0.98, 0.99]
side, fly = S.side, S.fly
side["t_win45"] = np.where(side.ror45.notna(), (side.ror45 > 0) * 100.0, np.nan)          # chance the buyer profits
side["t_big45"] = side.ror45.clip(-50, 50)                                              # buyer's return, extremes capped
side["t_loss45"] = np.where(side.ror45.notna(), (side.ror45 < -30) * 100.0, np.nan)       # chance of a large loss for the buyer
side["t_mv45"] = side.mv45 * 100                                                         # SPY move in the option's direction (basis points)
KINDS = {"d_sell2_45": (side, "sell2_45", S.BASE_S), "d_sell3_eod": (side, "sell3_eod", S.BASE_S), "d_fly2": (fly, "sell2_45", S.BASE_F), "d_fly3": (fly, "sell3_45", S.BASE_F),
         "c_win45": (side, "t_win45", S.BASE_S), "c_big45": (side, "t_big45", S.BASE_S), "c_loss45": (side, "t_loss45", S.BASE_S), "c_mv45": (side, "t_mv45", S.BASE_S)}
FS = ("all", "base_ta_vix", "base_extra"); MODELS = ("m2", "m1"); WINDOWS = ("exp", "ex2020")


def task(kind, fs, mname, window, fi):
    name = f"{kind}__{fs}__{mname}__{window}__{fi}"
    if (OUT / f"{name}.json").exists():
        return name, "skip"
    try:
        frame, target, base = KINDS[kind]; F = S.fsets(base)[fs]; lo, hi = S.FOLDS[fi]
        d = frame.dropna(subset=[target]); tr = d[d.night < lo]
        if window == "ex2020":
            tr = tr[(tr.night < "2020-02-15") | (tr.night > "2020-06-30")]
        te = d[(d.night >= lo) & (d.night < hi)]
        nights = sorted(tr.night.unique()); cut = nights[int(len(nights) * 0.8)]
        cal_s = S.fit_predict(tr[tr.night < cut], tr[tr.night >= cut], F, target, S.MODELS[mname])
        score = S.fit_predict(tr, te, F, target, S.MODELS[mname])
        pd.DataFrame({"night": te.night.to_numpy(), "T": te["T"].to_numpy(), "right": te.right.to_numpy(), "score": score.astype("float32")}).to_parquet(OUT / f"{name}.parquet", index=False)
        json.dump({"name": name, "kind": kind, "fs": fs, "model": mname, "window": window, "fold": fi, "train_rows": int(len(tr)), "train_days": len(nights), "test_rows": int(len(te)),
                   "rho": float(spearmanr(score, te[target]).correlation), "cal_q": {str(q): float(np.nanquantile(cal_s, q)) for q in GRID}}, open(OUT / f"{name}.json", "w"))
        return name, "done"
    except Exception as exc:  # noqa: BLE001
        return name, f"ERROR {type(exc).__name__}: {str(exc)[:120]}"


if __name__ == "__main__":
    t0 = time.time()
    tasks = [(k, fs, mn, w, fi) for w in WINDOWS for mn in MODELS for fs in FS for k in KINDS for fi in range(len(S.FOLDS))]
    print("tasks", len(tasks), "jobs", NJ, flush=True)
    res = Parallel(n_jobs=NJ, verbose=10)(delayed(task)(*t) for t in tasks)
    print("finished", sum(r[1] == "done" for r in res), "errors", [r for r in res if str(r[1]).startswith("ERROR")][:10], "minutes", round((time.time() - t0) / 60), flush=True)
    open(HERE / "SWEEP3_DONE", "w").write("done")
