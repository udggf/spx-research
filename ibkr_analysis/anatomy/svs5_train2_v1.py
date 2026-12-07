#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md, addition 4: the up trades (gates A, C, D) of card v1 and card v2 as single SPY calls, three periods.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs5_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfy_train2_v1 as Y
import svs_train2_v1 as V
import svs4_train2_v1 as W
RES = os.path.join(HERE, "svs5_result_v1.json")
SPAN = dict(build=("2022-01-10", "2023-12-29"), check=("2019-01-02", "2020-12-22"), early=("2017-01-03", "2018-12-31"))
HALF = {"2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24", "2022-11-25", "2023-07-03", "2023-11-24"}
if __name__ == "__main__":
    assert not os.path.exists(RES), "the calls of card v2 have been costed"
    Fb = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb[:, j][np.isfinite(Fb[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    out = {}
    for k, args in V.PERIODS.items():
        D, tr = W.period(*args); lo, hi = SPAN[k]
        files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}; C.FILES = files; out[k] = dict(quote_days=len(files)); priced = {}
        for ver in ("v1", "v2"):
            T = tr[ver]; T = T[T.s > 0].copy(); T["ds"] = T.d.astype(str).str[:4] + "-" + T.d.astype(str).str[4:6] + "-" + T.d.astype(str).str[6:8]; J = T[T.ds.isin(files) & ~T.ds.isin(HALF)]
            with Pool(4) as p: res = p.map(Y.one, list(zip(J.ds, J.t0.astype(int), J.s.astype(int))), chunksize=8)
            Pm = pd.DataFrame([dict(ds=r["date"], t0=r["t0"], ITM=r["ITM"].get("ret"), ATM=r["ATM"].get("ret"), usd=r["ITM"].get("usd")) for r in res if not r["why"]]).astype({"ITM": float, "ATM": float, "usd": float}); priced[ver] = Pm
            out[k][ver] = dict(up_trades=int(len(T)), on_quote_days=int(len(J)), ITM=O.st(Pm.ITM), ATM=O.st(Pm.ATM), usd=O.st(Pm.usd), shares_after_cost=round(float(J.net.mean()), 1))
        M = priced["v1"].merge(priced["v2"], on=["ds", "t0"]); o1 = priced["v1"][~priced["v1"].ds.isin(M.ds)]; o2 = priced["v2"][~priced["v2"].ds.isin(M.ds)]
        out[k]["same_trade"] = dict(n=int(len(M)), ITM=round(float(M.ITM_x.mean()), 1) if len(M) else None); out[k]["v1_only"] = dict(n=int(len(o1)), ITM=round(float(o1.ITM.mean()), 1) if len(o1) else None); out[k]["v2_only"] = dict(n=int(len(o2)), ITM=round(float(o2.ITM.mean()), 1) if len(o2) else None)
    out["READING"] = "BETTER" if all(out[k]["v2"]["ITM"]["mean"] > out[k]["v1"]["ITM"]["mean"] for k in V.PERIODS) else "NO GAIN ON THE CALL"
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k in V.PERIODS:
        print("==", k, "quote days", out[k]["quote_days"])
        for ver in ("v1", "v2"): c = out[k][ver]; print("  %s trades %d priced %d | ITM %.1f%% (t %.2f, win %.0f%%, median %.0f) | ATM %.1f%% | $ %.0f | shares %.0fc" % (ver, c["up_trades"], c["ITM"]["n"], c["ITM"]["mean"], c["ITM"]["t"], c["ITM"]["win"], c["ITM"]["median"], c["ATM"]["mean"], c["usd"]["mean"], c["shares_after_cost"]))
        print("  same trade", out[k]["same_trade"], "| v1 only", out[k]["v1_only"], "| v2 only", out[k]["v2_only"])
    print("READING:", out["READING"])
