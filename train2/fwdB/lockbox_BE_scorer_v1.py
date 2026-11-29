"""Lockbox scorer for B_base, E_base and E_highVIX (PREREG_2026-11-24_lockbox-candidates-B-E_v1.md). The rules are the v2.1 code
itself: everything in playbook_B_v1.py / playbook_E_v1.py above their run sections (World, mask / signals, simulate / trades) is
executed unchanged; only the input paths, the data cut and the scored start date are set here.

Modes:
  selftest - 2023 as a pretend holdout. The data is cut at 2023-12-31 and only trades entered from 2023-01-01 are scored. The unit
             trades must equal the v2.1 blotters' 2023 trades (dates, prices, returns). Reads no sealed file.
  lockbox  - ONLY with --token lockbox_2024_25 AND the environment variable OWNER_OPENED_HOLDOUT=lockbox_2024_25 (checked before
             any 2024+ data is read). Inputs:
               - the combined 2016-23 + lockbox 1-minute panel written by minute_matrix_holdout_v1.py (panel_lockbox_2024_25.parquet);
               - the official daily file, VIX and the dividends, each cut at the panel's last date (no Massive-period data).
             Only trades entered on or after the first lockbox session are scored; every indicator continues from 2016-23 history.
python -I lockbox_BE_scorer_v1.py selftest <panel> <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <out dir>
python -I lockbox_BE_scorer_v1.py lockbox  <combined panel> <spy_daily.csv> <VIX_History.csv> <div 2015-23> <div 2024-26> <out dir> --token lockbox_2024_25"""
import hashlib
import json
import os
import sys
import types

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
TOKEN = "lockbox_2024_25"
VIX_HI = 25.0


def load_defs(script, argv, stop_line_prefix):
    """execute the v2.1 script's definitions (everything before its run section) in a fresh module."""
    src = open(os.path.join(HERE, script), encoding="utf-8").read().splitlines()
    cut = next(i for i, ln in enumerate(src) if ln.startswith(stop_line_prefix))
    mod = types.ModuleType(script[:-3]); mod.__file__ = os.path.join(HERE, script)
    old = sys.argv; sys.argv = [script] + argv
    try:
        exec(compile("\n".join(src[:cut]), script, "exec"), mod.__dict__)
    finally:
        sys.argv = old
    return mod


def score(T, label):
    if not T:
        return dict(candidate=label, trades=0, mean_net_per_trade=None, PASS=False)
    df = pd.DataFrame(T); r = df.raw_ret.astype(float)
    ex2 = r.sort_values(ascending=False).iloc[2:]
    out = dict(candidate=label, trades=int(len(df)), win_rate=round(float((r > 0).mean()), 3), mean_net_per_trade=round(float(r.mean()), 6),
               median_net=round(float(r.median()), 6), unit_total_pct=round(float(((1 + r).prod() - 1) * 100), 3),
               mean_without_2_best=round(float(ex2.mean()), 6) if len(ex2) else None,
               by_year={str(k): dict(n=int(len(g)), total_pct=round(float(g.sum() * 100), 3)) for k, g in df.groupby(df.entry_date.str[:4]).raw_ret},
               PASS=bool(r.mean() > 0))
    return out


def run(mode, panel, daily, vix, div15, div24, out):
    os.makedirs(out, exist_ok=True)
    if mode == "selftest":
        cut, start = "2023-12-31", "2023-01-01"
    else:
        cut = str(pd.read_parquet(panel, columns=["d"]).d.astype(str).max())
        start = "2024-01-01"
        assert cut > "2023-12-31", "lockbox mode needs the combined panel with the lockbox sessions"
    dv = pd.concat([pd.read_csv(div15), pd.read_csv(div24)], ignore_index=True)
    dv = dv[dv.ex_date <= cut].drop_duplicates("ex_date").sort_values("ex_date"); dvf = os.path.join(out, "dividends_used.csv"); dv.to_csv(dvf, index=False)
    B = load_defs("playbook_B_v1.py", [daily, vix, dvf, out], "W = World()")
    E = load_defs("playbook_E_v1.py", [panel, daily, vix, dvf, out], "W = World()")
    WB = B.World(cut); WB.st = int(np.argmax(WB.dates >= start))
    WE = E.World(cut); WE.st = int(np.argmax(WE.dates >= start))
    res, trades = {}, {}
    mB = B.mask(WB)
    TB, EQB, skB = B.simulate(WB, mB, "none", "sma5"); TBa, EQBa, _ = B.simulate(WB, mB, "none", "sma5", account=True)
    fire, side = E.signals(WE)
    TE, _, _ = E.trades(WE, fire, side); TEa, _, _ = E.trades(WE, fire, side, account=True)
    hv = fire & (np.nan_to_num(WE.vprev, nan=-1) >= VIX_HI)
    TH, _, _ = E.trades(WE, hv, side); THa, _, _ = E.trades(WE, hv, side, account=True)
    for nm, T, Ta in (("B_base", TB, TBa), ("E_base", TE, TEa), ("E_highVIX", TH, THa)):
        s = score(T, nm)
        if Ta:
            s["account_100k_end"] = Ta[-1]["equity_after"]; s["account_trades"] = len(Ta)
        s["first_10_trades"] = [{k: t[k] for k in ("entry_date", "exit_date", "side", "entry_px", "exit_px", "raw_ret")} for t in T[:10]]
        res[nm] = s; trades[nm] = pd.DataFrame(T); trades[nm].to_csv(os.path.join(out, f"{mode}_{nm}_trades_v1.csv"), index=False)
    res["_meta"] = dict(mode=mode, cut=cut, scored_from=start, scorer_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest())
    if mode == "selftest":                                          # compare with the v2.1 unit blotters' 2023 trades
        ref = {"B_base": pd.read_csv(os.path.join(HERE, "playbook_B_blotter_unit_v1.csv")).query("config.str.startswith('BASE')", engine="python"),
               "E_base": pd.read_csv(os.path.join(HERE, "playbook_E_blotter_unit_v1.csv")).query("config == 'L1=OFF L2=OFF L3=OFF'")}
        ref["E_highVIX"] = ref["E_base"][ref["E_base"].vix_prev >= VIX_HI]
        chk = {}
        for nm in ("B_base", "E_base", "E_highVIX"):
            a = ref[nm][ref[nm].entry_date >= start].reset_index(drop=True); b = trades[nm].reset_index(drop=True)
            same_n = len(a) == len(b)
            diff = dict(n_ref=len(a), n_scorer=len(b))
            if same_n and len(a):
                diff["dates_equal"] = bool((a.entry_date.values == b.entry_date.values).all() and (a.exit_date.values == b.exit_date.values).all())
                diff["max_px_diff"] = float(max(np.abs(a.entry_px.values - b.entry_px.values).max(), np.abs(a.exit_px.values - b.exit_px.values).max()))
                diff["max_ret_diff"] = float(np.abs(a.raw_ret.values - b.raw_ret.values).max())
            diff["PASS"] = bool(same_n and (len(a) == 0 or (diff["dates_equal"] and diff["max_px_diff"] < 0.006 and diff["max_ret_diff"] < 1e-9)))
            chk[nm] = diff
        res["_selftest"] = chk; res["_selftest_PASS"] = all(v["PASS"] for v in chk.values())
    json.dump(res, open(os.path.join(out, f"{mode}_BE_result_v1.json"), "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    mode = sys.argv[1]; args = [a for a in sys.argv[2:] if not a.startswith("--") and a != (sys.argv[sys.argv.index("--token") + 1] if "--token" in sys.argv else None)]
    if mode == "lockbox":
        tok = sys.argv[sys.argv.index("--token") + 1] if "--token" in sys.argv else None
        if tok != TOKEN or os.environ.get("OWNER_OPENED_HOLDOUT") != TOKEN:
            print("REFUSED: lockbox mode needs --token lockbox_2024_25 AND OWNER_OPENED_HOLDOUT=lockbox_2024_25 (the owner opens it, once)"); sys.exit(2)
    elif mode != "selftest":
        sys.exit("mode must be selftest or lockbox")
    r = run(mode, *args[:6])
    if mode == "selftest":
        print(json.dumps(r["_selftest"], indent=1)); print("SELFTEST", "PASS" if r["_selftest_PASS"] else "FAIL", "| sha256", r["_meta"]["scorer_sha256"])
    else:
        print(json.dumps({k: v for k, v in r.items() if not k.startswith("_")}, indent=1, default=str)); print("sha256", r["_meta"]["scorer_sha256"])
