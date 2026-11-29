"""Score generator for the training server (destroyed 18 Nov 2026 20:00 AEST): fits every setup on forward-chained folds and
SAVES THE SCORES, one small file per task, so any trading rule can be evaluated later on the laptop without the server.
Resumable (skips finished tasks). 2018-2023 data only; 2024 is locked and not on the server.
Usage: python sweep2.py [n_jobs]"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from scipy.stats import spearmanr

sys.argv = sys.argv[:1] + sys.argv[1:]
import sweep as S  # noqa: E402  (data preparation and the model code; its own run is guarded by __main__)

HERE = Path(__file__).parent
OUT = HERE / "preds"; OUT.mkdir(exist_ok=True)
NJ = int(sys.argv[1]) if len(sys.argv) > 1 else 16
GRID = [0.01, 0.02, 0.05, 0.10, 0.20, 0.30, 0.70, 0.80, 0.90, 0.95, 0.98, 0.99]
KINDS = {"fly45": (S.fly, "strad_ror", S.BASE_F), "side45": (S.side, "ror45", S.BASE_S), "sideEOD": (S.side, "ror_eod", S.BASE_S),
         "side60": (S.side, "ror60", S.BASE_S), "side30": (S.side, "ror30", S.BASE_S)}
WINDOWS = ("exp", "ex2020", "roll3")


def task(kind, fs, mname, window, fi):
    name = f"{kind}__{fs}__{mname}__{window}__{fi}"
    if (OUT / f"{name}.json").exists():
        return name, "skip"
    frame, target, base = KINDS[kind]; F = S.fsets(base)[fs]; lo, hi = S.FOLDS[fi]
    d = frame.dropna(subset=[target]); tr = d[d.night < lo]
    if window == "ex2020":
        tr = tr[(tr.night < "2020-02-15") | (tr.night > "2020-06-30")]
    elif window == "roll3":
        tr = tr[tr.night >= f"{int(lo[:4]) - 3}{lo[4:]}"]
    te = d[(d.night >= lo) & (d.night < hi)]
    nights = sorted(tr.night.unique()); cut = nights[int(len(nights) * 0.8)]
    cal_s = S.fit_predict(tr[tr.night < cut], tr[tr.night >= cut], F, target, S.MODELS[mname])
    score = S.fit_predict(tr, te, F, target, S.MODELS[mname])
    pd.DataFrame({"night": te.night.to_numpy(), "T": te["T"].to_numpy(), "right": te.right.to_numpy(), "score": score.astype("float32")}).to_parquet(OUT / f"{name}.parquet", index=False)
    json.dump({"name": name, "kind": kind, "fs": fs, "model": mname, "window": window, "fold": fi, "train_rows": int(len(tr)), "train_days": len(nights), "test_rows": int(len(te)),
               "rho": float(spearmanr(score, te[target]).correlation), "cal_q": {str(q): float(np.nanquantile(cal_s, q)) for q in GRID}}, open(OUT / f"{name}.json", "w"))
    return name, "done"


if __name__ == "__main__":
    t0 = time.time()
    tasks = [(k, fs, mn, w, fi) for w in WINDOWS for k in KINDS for mn in S.MODELS for fs in S.fsets([]) for fi in range(len(S.FOLDS))]
    print("tasks", len(tasks), "jobs", NJ, flush=True)
    def safe(*t):
        try:
            return task(*t)
        except Exception as exc:  # noqa: BLE001  one bad setup must not stop the other 1,349
            return "__".join(map(str, t)), f"ERROR {type(exc).__name__}: {str(exc)[:120]}"

    res = Parallel(n_jobs=NJ, verbose=10)(delayed(safe)(*t) for t in tasks)
    errs = [r for r in res if str(r[1]).startswith("ERROR")]
    print("errors", len(errs), errs[:10], flush=True)
    print("finished", sum(r[1] == "done" for r in res), "skipped", sum(r[1] == "skip" for r in res), "minutes", round((time.time() - t0) / 60), flush=True)
    open(HERE / "SWEEP2_DONE", "w").write("done")
