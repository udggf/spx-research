#!/usr/bin/env python3
"""PREREG_2026-12-09_dix-label-on-v1-overnight-parts_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dxv_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); HOME = os.path.expanduser("~")
import svs_train2_v1 as V
import hen_train2_v1 as E
import holdout_2021 as HO
import dix2_train2_v1 as D2
RES = os.path.join(HERE, "dxv_result_v1.json"); PER = ("early", "check", "build"); num = lambda s: int(str(s).replace("-", "")[:8])


def cell(x):
    if len(x) < 10: return dict(n=int(len(x)))
    se = float(x.std(ddof=1) / np.sqrt(len(x))); return dict(n=int(len(x)), mean=round(float(x.mean()), 1), pct=round(float(x.mean()) / 680, 3), right=round(float((x > 0).mean() * 100)), se=round(se, 1))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    PL = json.load(open(os.path.join(HOME, "dipq", "plan.json"))); F1 = {num(v["date"]) for v in PL.values() if v["fund"] == "SPY"}
    S1 = {num(d) for d in json.load(open(os.path.join(HOME, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"]}
    EC = {num(t["d"]) for t in json.load(open(os.path.join(HERE, "ecr_result_v1.json")))["trade_list"]}
    rows = []
    for p in PER:
        b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"]); c = b.groupby("di").close.last(); days = c.index.to_numpy()
        for i in range(len(days) - 1): rows.append((p, int(days[i]), (c.iloc[i + 1] / c.iloc[i] - 1) * 68000.0))
    T = pd.DataFrame(rows, columns=["p", "d", "mv"]); T = T[HO.keep(T.d.to_numpy())]; rk = D2.ranks(250); sig = pd.Series(rk.to_numpy()[:-1], index=rk.index.to_numpy()[1:])
    T["rank"] = sig.reindex(T.d.to_numpy()).to_numpy(); T = T[np.isfinite(T["rank"])]; T["high"] = T["rank"] >= 2 / 3; out = {}
    for nm, S in (("union parts 1-3", F1 | S1 | EC), ("F1", F1), ("setup 1", S1), ("exhaustion close", EC)):
        G = T[T.d.isin(S)]; h, o = cell(G.mv[G.high].to_numpy()), cell(G.mv[~G.high].to_numpy()); z = (h["mean"] - o["mean"]) / np.hypot(h["se"], o["se"]) if h.get("se") and o.get("se") else None
        out[nm] = dict(days=int(len(G)), high=h, other=o, z=None if z is None else round(float(z), 2))
    u = out["union parts 1-3"]; word = "DIFFERENT" if u["z"] is not None and abs(u["z"]) >= 2 and u["high"]["n"] >= 30 and u["other"]["n"] >= 30 else "SAME"
    res = dict(WORD=word, all_days=dict(high=cell(T.mv[T.high].to_numpy()), other=cell(T.mv[~T.high].to_numpy())), **out); json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k, v in res.items(): print(k, v)
