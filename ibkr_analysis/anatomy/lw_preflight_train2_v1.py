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
built = min(os.path.getmtime(os.path.join(d, f"{k}_{s}.{e}")) for d in (O, C) for s in SYMS for k, e in (("feat", "parquet"), ("seq", "npy")))
assert max(map(os.path.getmtime, srcs)) < built, "features older than the code that builds them"
assert "terciles" in J("px_dry_v1.json")["PX1"] and "used_strata" in J("px_dry_v1.json")["PX5"]
for f in ("n6_out/n6_gate_trades_v1.csv", "blind_v1/sealed/key.csv"): assert os.path.exists(os.path.join(HERE, f)), f
if MODE == "real":
    t = J("lw_trunc_v1.json"); assert t["checked"] == 500 and t["mismatched_rows"] == 0, t
    assert os.path.getmtime(os.path.join(O, "lw_trunc_v1.json")) > built, "truncation test older than the features"
    T = {k: J(f"gates_{k}.json")["tests"] for k in ("planted", "planted_shuf", "planted_shuf_b12", "planted_b0", "noise")}
    for n in ("C-tree", "W-tree"):
        t = T["planted"][n]; assert t["cond1"] and t["cond2"] and min(t["C_E1"], t["C_E2"], t["C_R7"]) > 0, "planted effect missed: " + n
        assert not T["noise"][n]["cond2"] and not T["planted_b0"][n]["cond2"], "silent controls fired: " + n
    assert not T["planted_shuf"]["W-tree"]["cond2"] and not T["planted_shuf_b12"]["C-tree"]["cond2"], "shuffled wicks still pass"
    assert not [f for k in ("oof_real*", "gates_real*") for f in glob.glob(os.path.join(O, k))], "real outputs already exist"
    ok = os.path.getmtime(os.path.join(O, "REAL_RUN_ALLOWED"))
    code = [f for k in ("lw_*.py", "px_*.py", "wm_lib.py", "holdout_2021.py", "lw_chain3_real.sh") for f in glob.glob(os.path.join(HERE, k))]
    assert not [f for f in code if os.path.getmtime(f) > ok] and built < ok, "code or inputs changed after REAL_RUN_ALLOWED"
print("PREFLIGHT_OK", MODE)
