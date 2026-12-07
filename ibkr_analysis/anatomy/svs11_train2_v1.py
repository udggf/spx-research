#!/usr/bin/env python3
"""PREREG_2026-12-07_stronger-votes-screen_v1.md, addition 10: the priced hourly calls of addition 8 by the prior day's VIX close.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -W ignore svs11_train2_v1.py"""
import json, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); RES = os.path.join(HERE, "svs11_result_v1.json")
if __name__ == "__main__":
    assert not os.path.exists(RES), "the VIX split has been run"
    vx = pd.read_csv(os.path.expanduser("~/mm/oos/VIX_yahoo_daily.csv")); vx["date"] = vx.date.astype(str).str[:10]; vx = vx[(vx.date >= "2016-12-01") & (vx.date <= "2023-12-29")].dropna(subset=["close"]).sort_values("date"); assert vx.date.is_unique
    vd, vc = vx.date.to_numpy(), vx.close.to_numpy(float); out = {}

    def cell(x):
        if len(x) < 5: return dict(n=int(len(x)))
        s = pd.Series(x.ITM.to_numpy() - x.ITM.mean()).groupby(x.ds.to_numpy()).sum(); return dict(n=int(len(x)), ITM=round(float(x.ITM.mean()), 2), score=round(float(x.ITM.mean() / (np.sqrt((s ** 2).sum()) / len(x))), 2), win=round(float((x.ITM > 0).mean() * 100)),
                                                                                                         usd=round(float(x.ITM_usd.mean()), 1), spy_up=round(float((x.rem > 0).mean() * 100)), abs_move_c=round(float(x.rem.abs().median()), 1), shares_after_cost=round(float(x.rem.mean() - 9.0), 1))
    for k in ("build", "check", "early"):
        C = pd.read_csv(os.path.join(HERE, "svs9_trades_%s_v1.csv" % k)); C = C[C.ITM.notna()].copy(); vi = np.searchsorted(vd, C.ds.to_numpy()); assert (vi > 0).all()
        assert all((pd.Timestamp(x) - pd.Timestamp(vd[i - 1])).days <= 5 for x, i in zip(C.ds, vi)), "stale VIX close"; C["vix"] = vc[vi - 1]
        C["band"] = np.where(C.vix < 15, "under 15", np.where(C.vix < 20, "15 to 20", "20 and over")); o = {}
        for bar in (2.5, 3, 4):
            X = C[C.net >= bar - 1e-9]; o[str(bar)] = {b: cell(g) for b, g in X.groupby("band")} | {"15 and over": cell(X[X.vix >= 15])}
        out[k] = o; print("==", k)
        for bar, v in o.items():
            for b in ("under 15", "15 to 20", "20 and over", "15 and over"): print("   bar %-4s %-12s %s" % (bar, b, json.dumps(v.get(b, {}))))
    ok = []
    for k in out:
        lo, hi = out[k]["3"].get("under 15", {}), out[k]["3"].get("15 and over", {})
        if hi.get("n", 0) >= 5 and hi.get("ITM", -1) <= 0: ok.append(False)
        if lo.get("n", 0) >= 20 and hi.get("n", 0) >= 20: ok.append(hi["ITM"] > lo["ITM"])
    out["READING"] = "VIX SPLIT HOLDS" if ok and all(ok) else "DOES NOT HOLD"; json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print("READING:", out["READING"])
