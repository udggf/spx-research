#!/usr/bin/env python3
"""PREREG_2026-12-09_dark-pool-index-next-day_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dix_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
import holdout_2021 as HO
RES = os.path.join(HERE, "dix_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0


def dix():
    D = pd.read_csv(os.path.expanduser("~/mm/in/squeezemetrics_dix_gex.csv"), usecols=["date", "dix"]); D["d"] = D.date.str.replace("-", "").astype(np.int64)
    D = D[HO.keep(D.d.to_numpy())].sort_values("d").reset_index(drop=True); x = D.dix.to_numpy(float)
    D["rank"] = [np.nan if i < 250 else float((x[i - 250:i] < x[i]).mean()) for i in range(len(x))]; return D.set_index("d")["rank"]


def cell(y, d):
    if len(y) < 20: return dict(n=int(len(y)))
    sc = float(H.score(y, d)); return dict(n=int(len(y)), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((y + COST > 0).mean() * 100)), score=round(sc, 2), se=round(abs(float(y.mean()) / sc), 2) if sc else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    rk = dix(); rows = []
    for p in PER:
        b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"]); g = b.groupby("di"); o, c = g.open.first(), g.close.last(); days = o.index.to_numpy()
        for i in range(1, len(days) - 1):
            r = rk.get(int(days[i - 1]), np.nan)
            if np.isfinite(r): rows.append((p, int(days[i]), r, (c.iloc[i] / o.iloc[i] - 1) * 68000.0, (c.iloc[i + 1] / o.iloc[i] - 1) * 68000.0))
    T = pd.DataFrame(rows, columns=["p", "d", "rank", "a", "b"]); T["grp"] = np.where(T["rank"] >= 2 / 3, "HIGH", np.where(T["rank"] <= 1 / 3, "LOW", "MID")); out = {}
    for hold, hn in (("a", "open to close"), ("b", "open to next close")):
        for grp, side in (("HIGH", 1), ("LOW", -1)):
            S, O = T[T.grp == grp], T[T.grp != grp]; y = side * S[hold].to_numpy() - COST; r = cell(y, S.d.to_numpy()); oth = cell(side * O[hold].to_numpy() - COST, O.d.to_numpy())
            per = {p: round(float(y[(S.p == p).to_numpy()].mean()), 1) for p in PER}; z = (r["after"] - oth["after"]) / np.hypot(r["se"], oth["se"]); ok = all(v > 0 for v in per.values())
            word = "PASS" if ok and r["n"] >= 60 and r["score"] >= 2.5 and z >= 2 else "LEAN" if ok and r["score"] >= 1.5 and z > 0 else "NO"
            out[f"{grp} {'long' if side > 0 else 'short'}|{hn}"] = dict(WORD=word, signal=r, per=per, other_days=oth, z_vs_other_days=round(float(z), 2), years={int(yv): round(float(side * gg[hold].mean() - COST), 1) for yv, gg in S.groupby(S.d // 10000)})
        out[f"MID long|{hn}"] = dict(WORD="shown", signal=cell(T[T.grp == "MID"][hold].to_numpy() - COST, T[T.grp == "MID"].d.to_numpy()))
    res = dict(days=int(len(T)), groups=T.grp.value_counts().to_dict(), cells=out); json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    print(res["days"], res["groups"])
    for k, v in out.items(): print(k, v)
