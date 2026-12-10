#!/usr/bin/env python3
"""Pre-flight of the one real LW / PX run (Fable re-check N3). Reads no real outcome. Exits non-zero on the first problem.
Usage: lw_preflight_train2_v1.py real | noise   (noise: input checks only)"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(HERE, "lw_out"); C = os.path.join(HERE, "lw_out_co"); MODE = sys.argv[1]
SYMS = ["SPY", "AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "QQQ", "IWM", "DIA", "SMH", "XLF", "XLE", "XLK", "GLD", "TLT"]
J = lambda f: json.load(open(os.path.join(O, f)))  # noqa: E731
for s in SYMS:
    a, b = [pd.read_parquet(os.path.join(d, f"feat_{s}.parquet"), columns=["di", "m"]) for d in (O, C)]
    assert len(a) and a.equals(b), s + ": feature rows differ between lw_out and lw_out_co"
    for d in (O, C): assert np.load(os.path.join(d, f"seq_{s}.npy"), mmap_mode="r").shape == (len(a), 97, 7), (s, d)
for f in ("lw_columns.json", "lw_mirror_map.json"): assert json.load(open(os.path.join(O, f))) == json.load(open(os.path.join(C, f))), f
srcs = [os.path.join(HERE, f) for f in ("lw_features_train2_v1.py", "lw_daily_closes_train2_v1.py", "lw_common.py", "wm_lib.py")]
allb = [os.path.getmtime(os.path.join(d, f"{k}_{s}.{e}")) for d in (O, C) for s in SYMS for k, e in (("feat", "parquet"), ("seq", "npy"))]; built, newest = min(allb), max(allb)
assert max(map(os.path.getmtime, srcs)) < built, "features older than the code that builds them"
assert "terciles" in J("px_dry_v1.json")["PX1"] and "used_strata" in J("px_dry_v1.json")["PX5"]
for f in ("n6_out/n6_gate_trades_v1.csv", "blind_v1/sealed/key.csv"): assert os.path.exists(os.path.join(HERE, f)), f
if MODE == "real":
    t = J("lw_trunc_v1.json"); assert t["checked"] == 500 and t["mismatched_rows"] == 0 and t.get("fomc_cut") is True, t
    assert os.path.getmtime(os.path.join(O, "lw_trunc_v1.json")) > newest, "truncation test older than the newest feature file"
    for f, w in (("chain4.log", "CHAIN4_END"), ("chain3_noise.log", "CHAIN3_END noise")): assert w in open(os.path.join(O, f)).read(), f + " did not finish"
    code = [f for k in ("lw_*.py", "px_*.py", "wm_lib.py", "holdout_2021.py", "lw_chain3_real.sh") for f in glob.glob(os.path.join(HERE, k))]
    assert "planted_b0: graded effect on B0 inputs only" in open(os.path.join(O, "chain4.log")).read(), "weak B0 control not trained with the current recipe"
    assert os.path.getmtime(os.path.join(O, "chain3_noise.log")) > max(map(os.path.getmtime, code)), "run script rehearsed before the last code change"
    import hashlib; sha = hashlib.sha256(open(os.path.join(HERE, "lw_gates_train2_v1.py"), "rb").read()).hexdigest(); T = {}
    for k in ("noise", "planted", "planted_shuf", "planted_shuf_b12", "planted_b0"):
        g = J(f"gates_{k}.json"); assert g["code_sha"] == sha, f"gates_{k}.json was made by other code: rerun the gates"; T[k] = g["tests"]
    for n in ("C-tree", "W-tree"):
        t = T["planted"][n]; assert t["cond1"] and t["cond2"] and min(t["C_E1"], t["C_E2"], t["C_R7"]) > 0 and t["p_placebo"] < 0.05, "planted effect missed: " + n
        for k in ("noise", "planted_b0"): assert T[k][n]["p"] > 0.05, f"silent control {k} {n}: p {T[k][n]['p']}"
    assert T["planted_shuf"]["W-tree"]["p"] > 0.05 and T["planted_shuf_b12"]["C-tree"]["p"] > 0.05, "shuffled wicks still show"
    assert "C_co" in T["noise"]["S-tree (gated)"] and "C_co" in T["noise"]["C-tree"], "closes-only branch not rehearsed"
    for n in ("C-tree", "W-tree"): assert "p_placebo" in T["noise"][n], "placebo branch not rehearsed"
    assert not [f for k in ("oof_real*", "gates_real*") for f in glob.glob(os.path.join(O, k))], "real outputs already exist"
    ok = os.path.getmtime(os.path.join(O, "REAL_RUN_ALLOWED"))
    assert not [f for f in code if os.path.getmtime(f) > ok] and newest < ok, "code or inputs changed after REAL_RUN_ALLOWED"
print("PREFLIGHT_OK", MODE)
