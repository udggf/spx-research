#!/usr/bin/env python3
"""Description only, seen years (2 Jan 2019 - 22 Dec 2020): do the trades from the rebuilt inputs give the same SPY call result as the reviewed
trades? Up trades, frozen without gate E, single SPY options, same fills (sfy one()). No 2017-2018 row is read.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfz_diag2_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfc_train2_v1 as C
HALF19 = set(getattr(C, "HALF", set())) | {"2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24"}
import sfz_train2_v1 as Z
import sfo_train2_v1 as O
import sfy_train2_v1 as Y
import sft_train2_v1 as S
FILES = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if "2019-01-02" <= os.path.basename(f)[:10] <= "2020-12-22"}
C.FILES = FILES
ARGS = (20190102, 20201222, "2018-11", "2020-12", 20181101)
if __name__ == "__main__":
    R, _ = S.trades(*ARGS); N, _ = Z.chain("overlap", *ARGS); out = {}
    def price(T):
        T = T[Z.f3(T) & (T.s > 0)].copy(); T["ds"] = T.d.astype(str).str[:4] + "-" + T.d.astype(str).str[4:6] + "-" + T.d.astype(str).str[6:8]; J = T[T.ds.isin(FILES) & ~T.ds.isin(HALF19)]
        with Pool(4) as p: res = p.map(Y.one, list(zip(J.ds, J.t0.astype(int), J.s.astype(int))), chunksize=8)
        rows = [dict(ds=r["date"], t0=r["t0"], ITM=r["ITM"].get("ret"), ATM=r["ATM"].get("ret"), OTHER=r["OTHER"].get("ret")) for r in res if not r["why"]]
        return T, pd.DataFrame(rows).astype({"ITM": float, "ATM": float, "OTHER": float})
    TR, PR = price(R); TN, PN = price(N)
    for nm, T, P in (("reviewed", TR, PR), ("rebuilt", TN, PN)): out[nm] = dict(up_trades=len(T), priced=len(P), ITM=O.st(P.ITM), ATM=O.st(P.ATM), put_same_days=O.st(P.OTHER), shares_cents_after_cost=float(T.rc.mean() - S.COST))
    M = PR.merge(PN, on=["ds", "t0"], suffixes=("_r", "_n")); out["same_trade_in_both"] = dict(n=len(M), ITM=O.st(M.ITM_r))
    only_r = PR[~PR.ds.isin(M.ds)]; only_n = PN[~PN.ds.isin(M.ds)]; out["only_reviewed"] = dict(n=len(only_r), ITM_mean=float(only_r.ITM.mean()) if len(only_r) else None); out["only_rebuilt"] = dict(n=len(only_n), ITM_mean=float(only_n.ITM.mean()) if len(only_n) else None)
    json.dump(out, open(os.path.join(HERE, "sfz_diag2_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, default=float))
