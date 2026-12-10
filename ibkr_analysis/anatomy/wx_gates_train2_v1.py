#!/usr/bin/env python3
"""PREREG_2026-12-05_wick-momentum-interaction_v1.md amendment 1: scores on SPY's push moments, with the audited cvals / boot_c of lw_gates_train2_v1.py.
Usage: wx_gates_train2_v1.py <label>   label: noise planted planted_x planted_v planted_b0 real_avg real_path  -> lw_out/wxgates_<label>.json"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); OUT = os.path.join(HERE, "lw_out"); LAB = sys.argv[1]
if LAB.startswith("real"): assert os.path.exists(os.path.join(OUT, "WX_RUN_ALLOWED"))
src = open(os.path.join(HERE, "lw_gates_train2_v1.py"), encoding="utf-8").read(); sys.argv = ["g", "noise"]
G = {"__file__": os.path.join(HERE, "lw_gates_train2_v1.py"), "__name__": "g"}; exec(compile(src[: src.index('ct = test("C-tree"')], "g", "exec"), G); cv, boot = G["cvals"], G["boot_c"]
PM, TRAIN = G["PM"], G["TRAIN"]; spy, r7 = PM[PM["sym"] == "SPY"], PM[PM["sym"] != "SPY"]; K = pd.MultiIndex.from_frame(spy[["sym", "di", "m"]])


def arm(a):
    p = os.path.join(OUT, f"oof_wx_{LAB}_{a}.parquet")
    if not os.path.exists(p): return None
    d = pd.read_parquet(p).set_index(["sym", "di", "m"]); assert d["score"].reindex(K).notna().all(), a + ": not all 27,070 push moments scored"; return d


A = {a: arm(a) for a in ("J", "M", "R", "JP", "MP")}; sha = {a: json.load(open(os.path.join(OUT, f"oof_wx_{LAB}_{a}.json")))["sha"] for a, d in A.items() if d is not None}
assert len({json.dumps(s, sort_keys=True) for s in sha.values()}) == 1, "arms from different code or data"
for a, d in A.items():
    if d is not None: assert d["y"].equals(A["J"]["y"]), "labels differ"


def C(a, b):
    if A[a] is None or A[b] is None: return None
    x = cv(spy, A[a], A[b]); p, sd = boot(x); z = cv(r7, A[a], A[b])
    return {"C": float(x["c"].mean()), "p": p, "p_low": float(1 - p), "sd": sd, "E1": float(x.loc[x["era"] == 1, "c"].mean()), "E2": float(x.loc[x["era"] == 2, "c"].mean()), "R7": float(z["c"].mean()), "n": int(len(x)), "n7": int(len(z))}


def r2(d):
    z = d[np.isfinite(d["y"]) & np.isfinite(d["score"]) & d.index.get_level_values("sym").isin(TRAIN)]; return 1 - float(((z["y"] - z["score"]) ** 2).sum() / ((z["y"] - z["y"].mean()) ** 2).sum())


o = {"label": LAB, "sha": sha["J"], "J_vs_M": C("J", "M"), "J_vs_R": C("J", "R"), "M_vs_R": C("M", "R"), "JP_vs_MP": C("JP", "MP"), "r2_J": r2(A["J"]), "r2_M": r2(A["M"])}; q = o["J_vs_M"]; num = lambda v: v is not None and np.isfinite(v)  # noqa: E731
core = q["C"] >= 0.0009 and q["p"] < 0.005 and all(num(q[k]) and q[k] > 0 for k in ("E1", "E2", "R7")) and q["n7"] > 0; o["core"] = bool(core)
o["power_ok"] = bool(core); learned = LAB not in ("planted", "planted_v", "planted_v3") or (o["M_vs_R"] is not None and o["M_vs_R"]["C"] >= 0.0009 and o["M_vs_R"]["p"] < 0.005)   # a silent control counts only if the models learned its plant
o["silent_ok"] = bool(q["p"] > 0.05 and (LAB != "planted_b0" or q["C"] <= 0.00045) and learned); o["noise_sd_ok"] = bool(q["sd"] <= 0.00036)
if LAB == "real_avg":
    jr, mr, pl = o["J_vs_R"], o["M_vs_R"], o["JP_vs_MP"]; assert jr and mr and pl
    need = {"noise": ("silent_ok", "noise_sd_ok"), "planted": ("silent_ok",), "planted_v3": ("silent_ok",), "planted_b0": ("silent_ok",), "planted_x": ("power_ok",)}
    ctl = {l: json.load(open(os.path.join(OUT, f"wxgates_{l}.json"))) for l in need}; assert all(c["sha"] == o["sha"] for c in ctl.values()), "controls and real from different code or data"
    o["controls_ok"] = all(ctl[l][k] for l in need for k in need[l])
    lw = pd.read_parquet(os.path.join(OUT, "oof_real_folds_B1.parquet")).set_index(["sym", "di", "m"])["score"]; assert float((A["R"]["score"] - lw).abs().max()) < 1e-6, "R does not reproduce LW's B1 run"   # end-to-end check
    xd = cv(spy, A["J"], A["M"]); xd["c"] = xd["c"] - cv(spy, A["JP"], A["MP"])["c"].reindex(xd.index); xd = xd[np.isfinite(xd["c"])]; o["J_vs_M_minus_placebo"] = {"C": float(xd["c"].mean()), "p": boot(xd)[0]}
    o["lw_real_C_B2_vs_B1"] = json.load(open(os.path.join(OUT, "gates_real.json")))["tests"]["W-tree"]["C"]
    o["unusable"] = bool(not o["controls_ok"] or (mr["C"] < 0 and mr["p_low"] < 0.05)); held = max(o["r2_J"], o["r2_M"]) > 0.005
    ok = core and jr["C"] > 0 and jr["p"] < 0.05 and pl["p"] > 0.05 and not o["unusable"]; o["pass"] = "HELD" if ok and held else bool(ok)
json.dump(o, open(os.path.join(OUT, f"wxgates_{LAB}.json"), "w"), indent=1); print(json.dumps(o)); print("WX_GATES_END")
