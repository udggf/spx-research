#!/usr/bin/env python3
"""PREREG_2026-12-06_v3.3-candidate-2016-2018_v1.md, parity: v2's builder on the converted panel bars (v33_old/par_SPY.npz) against v2's own moomoo build
(ag_n1_SPY.npz), SPY decision rows 2019-01-01 - 2020-12-22. Needs: same rows; exit minutes identical for call target (col 1) and put target (col 5) on >= 95% of
rows each; dec_vol within 1% on >= 99%. No outcome is judged. Writes v33_old/parity.json."""
import os, json
import numpy as np, pandas as pd
W = os.path.expanduser("~/mm/ag_work"); A = dict(np.load(os.path.join(W, "v33_old", "par_SPY.npz"))); B = dict(np.load(os.path.join(W, "ag_n1_SPY.npz")))
A["dec_vol"] = np.load(os.path.join(W, "v33_old", "par_SPY_vol.npz"))["dec_vol"]                                  # v2 computes dec_vol in its build step
DS = np.load(os.path.join(W, "ag_n1_dataset.npz")); s = DS["dec_sym"] == 0; assert (DS["dec_dt"][s] == B["dec_dt"]).all() and (DS["dec_tm"][s] == B["dec_tm"]).all()
B["dec_vol"] = DS["dec_vol"][s]


def frame(Z):
    f = pd.DataFrame({"dt": Z["dec_dt"].astype(np.int64), "tm": Z["dec_tm"].astype(np.int64), "entm": Z["dec_entm"].astype(np.int64), "vol": Z["dec_vol"].astype(float),
                      "y1": Z["Y_moves"][:, 1].astype(float), "y5": Z["Y_moves"][:, 5].astype(float), "e1": Z["Y_exm"][:, 1].astype(np.int64), "e5": Z["Y_exm"][:, 5].astype(np.int64)})
    return f[(f["dt"] >= 20190101) & (f["dt"] <= 20201222)].set_index(["dt", "tm"])


a, b = frame(A), frame(B); both = a.index.intersection(b.index); a, b = a.loc[both], b.loc[both]
out = {"rows_panel": int(len(frame(A))), "rows_moomoo": int(len(frame(B))), "rows_both": int(len(both)),
       "entm_same_pct": round(100 * float((a["entm"] == b["entm"]).mean()), 2),
       "exit_call_same_pct": round(100 * float((a["e1"] == b["e1"]).mean()), 2), "exit_put_same_pct": round(100 * float((a["e5"] == b["e5"]).mean()), 2),
       "dec_vol_within_1pct": round(100 * float((np.abs(a["vol"] / b["vol"] - 1) <= 0.01).mean()), 2),
       "y_call_corr": round(float(np.corrcoef(a["y1"], b["y1"])[0, 1]), 4), "y_put_corr": round(float(np.corrcoef(a["y5"], b["y5"])[0, 1]), 4),
       "y_call_mean_diff_c": round(float((a["y1"] - b["y1"]).mean()), 3), "y_put_mean_diff_c": round(float((a["y5"] - b["y5"]).mean()), 3)}
out["PASS"] = bool(out["rows_both"] == out["rows_moomoo"] == out["rows_panel"] and out["exit_call_same_pct"] >= 95 and out["exit_put_same_pct"] >= 95 and out["dec_vol_within_1pct"] >= 99)
json.dump(out, open(os.path.join(W, "v33_old", "parity.json"), "w"), indent=1); print(json.dumps(out, indent=1))
