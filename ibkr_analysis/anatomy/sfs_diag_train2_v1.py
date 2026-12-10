#!/usr/bin/env python3
"""DESCRIPTION on seen days (not reviewed, no verdict): the card-UP frozen trades of sfs_trades_v1.csv split by each gate flag of sft_train2_v1.trades()
and by the count of gates, both open periods. Columns: spread A at the mid, spread B, single ITM call, single ATM call (% of price paid), SPY cents.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfs_diag_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sft_train2_v1 as S
import sfo_train2_v1 as O
D = pd.read_csv(os.path.join(HERE, "sfs_trades_v1.csv")); U = D[D.side == "UP"].copy(); U["d"] = U.date.str.replace("-", "").astype(int)
T = pd.concat([S.trades(20220110, 20251119, "2022-01", "2025-11", 20220103)[0], S.trades(20190102, 20201222, "2018-11", "2020-12", 20181101)[0]]); HO.refuse(T.d.to_numpy(), "sfs diag")
U = U.merge(T[["d", "t0", "rc", "A", "C", "D", "E"]].rename(columns={"A": "gA", "C": "gC", "D": "gD", "E": "gE"}), on=["d", "t0"], how="left", validate="one_to_one"); assert U.rc.notna().all()
U["ng"] = U[["gA", "gC", "gD", "gE"]].sum(axis=1); out = {}
f = lambda X: {k: O.st(X[c]) for k, c in (("A_mid", "A_mid"), ("A", "A"), ("B", "B"), ("ITM", "ITM1"), ("ATM", "ATM1"), ("cents", "rc"))}   # noqa: E731
for per in ("SPX", "SPY"):
    X = U[U.period == per]; o = {"all": f(X)}
    for g in ("gA", "gC", "gD", "gE"): o[g + "_yes"] = f(X[X[g]]); o[g + "_no"] = f(X[~X[g]])
    for n in (2, 3, 4): o["gates_%d" % n] = f(X[X.ng == n])
    out[per] = o
json.dump(out, open(os.path.join(HERE, "sfs_diag_result_v1.json"), "w"), indent=1, default=float)
for per, o in out.items():
    for k, v in o.items(): print(per, k, " | ".join("%s n%d %+.1f t%.1f" % (a, b["n"], b.get("mean", float("nan")), b.get("t", float("nan"))) for a, b in v.items()))
