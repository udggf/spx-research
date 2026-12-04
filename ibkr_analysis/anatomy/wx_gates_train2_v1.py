#!/usr/bin/env python3
"""PREREG_2026-12-05_wick-momentum-interaction_v1.md: C(J, A) on SPY's push moments, with the audited cvals / boot_c of lw_gates_train2_v1.py.
Usage: wx_gates_train2_v1.py <mode> <avg|path>   -> lw_out/wxgates_<mode>_<label>.json"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.join(HERE, "lw_out"); MODE, LABEL = sys.argv[1], sys.argv[2]
if MODE == "real": assert os.path.exists(os.path.join(OUT, "WX_RUN_ALLOWED"))
src = open(os.path.join(HERE, "lw_gates_train2_v1.py"), encoding="utf-8").read(); sys.argv = ["g", "noise"]
G = {"__file__": os.path.join(HERE, "lw_gates_train2_v1.py"), "__name__": "g"}; exec(compile(src[: src.index('ct = test("C-tree"')], "g", "exec"), G)
J, A = [pd.read_parquet(os.path.join(OUT, f"oof_wx_{MODE}_{LABEL}_{k}.parquet")).set_index(["sym", "di", "m"]) for k in ("J", "A")]
PM = G["PM"]; spy, r7 = PM[PM["sym"] == "SPY"], PM[PM["sym"] != "SPY"]; k = pd.MultiIndex.from_frame(spy[["sym", "di", "m"]])
assert J["score"].reindex(k).notna().all() and A["score"].reindex(k).notna().all(), "not all 27,070 push moments scored"
x = G["cvals"](spy, J, A); C = float(x["c"].mean()); p, sd = G["boot_c"](x)
o = {"mode": MODE, "label": LABEL, "n": int(len(x)), "C": C, "delta_rms": float(np.sign(C) * np.sqrt(abs(C))), "p": p, "boot_sd": sd, "C_E1": float(x.loc[x["era"] == 1, "c"].mean()),
     "C_E2": float(x.loc[x["era"] == 2, "c"].mean()), "C_R7": float(G["cvals"](r7, J, A)["c"].mean())}
o["pass"] = bool(C >= 0.0009 and p < 0.005 and min(o["C_E1"], o["C_E2"], o["C_R7"]) > 0)
json.dump(o, open(os.path.join(OUT, f"wxgates_{MODE}_{LABEL}.json"), "w"), indent=1); print(json.dumps(o)); print("WX_GATES_END")
