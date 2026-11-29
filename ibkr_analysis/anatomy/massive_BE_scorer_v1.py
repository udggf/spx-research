"""Massive-holdout scorer for B_base / E_base / E_highVIX: a thin wrapper around lockbox_BE_scorer_v1.py (sha256 aae842a6...,
self-test PASS). It reuses that file's load_defs() and score() unchanged; only the scored start date and the token differ.

Modes:
  parity  - re-scores the LOCKBOX (start 2024-01-01) from the lockbox panel and requires every number to equal the recorded
            lockbox result (lockbox_BE_out_v1\\lockbox_BE_result_v1.json). This proves the wrapper is the same scorer. It reads
            only already-opened data.
  massive - ONLY with --token massive_2025_26 AND OWNER_OPENED_HOLDOUT=massive_2025_26. Scores trades entered 2025-11-03 ..
            2026-07-09 from the combined panel (2016-23 + lockbox + Massive RTH). The daily file / VIX / dividends are cut at the
            panel's last date.
python -I massive_BE_scorer_v1.py parity  <lockbox panel> <daily> <vix> <div15> <div24> <out> <lockbox result json>
python -I massive_BE_scorer_v1.py massive <combined panel> <daily> <vix> <div15> <div24> <out> --token massive_2025_26"""
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lockbox_BE_scorer_v1 as L  # noqa: E402

TOKEN = "massive_2025_26"


def score_period(panel, daily, vix, div15, div24, out, start):
    os.makedirs(out, exist_ok=True)
    cut = str(pd.read_parquet(panel, columns=["d"]).d.astype(str).max())
    dv = pd.concat([pd.read_csv(div15), pd.read_csv(div24)], ignore_index=True)
    dv = dv[dv.ex_date <= cut].drop_duplicates("ex_date").sort_values("ex_date"); dvf = os.path.join(out, "dividends_used.csv"); dv.to_csv(dvf, index=False)
    B = L.load_defs("playbook_B_v1.py", [daily, vix, dvf, out], "W = World()")
    E = L.load_defs("playbook_E_v1.py", [panel, daily, vix, dvf, out], "W = World()")
    WB = B.World(cut); WB.st = int(np.argmax(WB.dates >= start))
    WE = E.World(cut); WE.st = int(np.argmax(WE.dates >= start))
    mB = B.mask(WB)
    TB, _, _ = B.simulate(WB, mB, "none", "sma5"); TBa, _, _ = B.simulate(WB, mB, "none", "sma5", account=True)
    fire, side = E.signals(WE)
    TE, _, _ = E.trades(WE, fire, side); TEa, _, _ = E.trades(WE, fire, side, account=True)
    hv = fire & (np.nan_to_num(WE.vprev, nan=-1) >= L.VIX_HI)
    TH, _, _ = E.trades(WE, hv, side); THa, _, _ = E.trades(WE, hv, side, account=True)
    res = {}
    for nm, T, Ta in (("B_base", TB, TBa), ("E_base", TE, TEa), ("E_highVIX", TH, THa)):
        s = L.score(T, nm)
        if Ta:
            s["account_100k_end"] = Ta[-1]["equity_after"]; s["account_trades"] = len(Ta)
        s["first_10_trades"] = [{k: t[k] for k in ("entry_date", "exit_date", "side", "entry_px", "exit_px", "raw_ret")} for t in T[:10]]
        res[nm] = s; pd.DataFrame(T).to_csv(os.path.join(out, f"{nm}_trades_v1.csv"), index=False)
    res["_meta"] = dict(cut=cut, scored_from=start, wrapper_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest(),
                        scorer_sha256=hashlib.sha256(open(L.__file__, "rb").read()).hexdigest())
    json.dump(res, open(os.path.join(out, "BE_result_v1.json"), "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    mode = sys.argv[1]
    tok = sys.argv[sys.argv.index("--token") + 1] if "--token" in sys.argv else None
    pos = [a for a in sys.argv[2:] if not a.startswith("--") and a != tok]
    if mode == "parity":
        r = score_period(*pos[:6], start="2024-01-01")
        ref = json.load(open(pos[6]))
        keys = ("trades", "win_rate", "mean_net_per_trade", "median_net", "unit_total_pct", "mean_without_2_best", "by_year",
                "account_100k_end", "first_10_trades")
        bad = [(nm, k) for nm in ("B_base", "E_base", "E_highVIX") for k in keys if json.dumps(r[nm].get(k), default=str) != json.dumps(ref[nm].get(k), default=str)]
        print("PARITY", "PASS" if not bad else f"FAIL {bad}", "| wrapper sha256", r["_meta"]["wrapper_sha256"])
    elif mode == "massive":
        if tok != TOKEN or os.environ.get("OWNER_OPENED_HOLDOUT") != TOKEN:
            print("REFUSED: needs --token massive_2025_26 AND OWNER_OPENED_HOLDOUT=massive_2025_26 (the owner opens it, once)"); sys.exit(2)
        r = score_period(*pos[:6], start="2025-11-03")
        print(json.dumps({k: v for k, v in r.items() if not k.startswith("_")}, indent=1, default=str)); print(json.dumps(r["_meta"]))
    else:
        sys.exit("mode must be parity or massive")
