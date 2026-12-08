#!/usr/bin/env python3
"""PREREG_2026-12-08_nebula-as-its-own-system_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore nes_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
import neb_train2_v1 as N
RES = os.path.join(HERE, "nes_result_v1.json"); PER = N.PER; COST = 9.0
SYS = {"S1 wave": ("wave", None), "S2 strong": ("strong", None), "S3 strong + take-profit": ("strong", "conf7"), "S4 add": ("vodka", None)}


def period(p):
    b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)].sort_values(["di", "m"]).reset_index(drop=True); days = np.sort(b.di.unique())
    Cc = b.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float); rows = []
    for tf in (1, 5):
        if tf == 1: X = b.rename(columns={"di": "di"})
        else: g = b.assign(k=(b.m - 571) // 5).groupby(["di", "k"], sort=True); X = g.agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"), volume=("volume", "sum"), m=("m", "max")).reset_index(); X = X[X.m % 5 == 0].reset_index(drop=True)
        D = N.detect(*(X[k].to_numpy(float) for k in ("open", "high", "low", "close", "volume"))); d, m = X.di.to_numpy(), X.m.to_numpy(); n = len(X); dx = np.searchsorted(days, d)
        for nm, (ent, tp) in SYS.items():
            for si, side in ((0, 1.0), (1, -1.0)):
                en = D[ent][si]; ex = D["wave"][1 - si].copy()
                if tp: ex = ex | D[tp][1 - si]   # take-profit mark against the position: conf7 "sell" marks the end of an up-wave
                nxt = np.full(n + 1, n); 
                for i in range(n - 1, -1, -1): nxt[i] = i if ex[i] else nxt[i + 1]
                busy_until = (-1, -1)
                for i in np.flatnonzero(en):
                    if i < 300 or not (575 <= m[i] <= 930): continue
                    if (d[i], m[i]) <= busy_until: continue
                    j = nxt[i + 1] if i + 1 <= n else n; mx = m[j] + 1 if (j < n and d[j] == d[i] and m[j] + 1 <= 955) else 955
                    e, x = Cc[dx[i], m[i] + 1 - 571], Cc[dx[i], mx - 571]
                    if not (np.isfinite(e) and np.isfinite(x)) or mx <= m[i] + 1: continue
                    busy_until = (d[i], mx); rows.append((p, tf, nm, "long" if si == 0 else "short", int(d[i]), side * (x / e - 1) * 68000.0, mx - m[i] - 1))
    return rows


def cell(T):
    if not len(T): return dict(n=0, WORD="NO")
    y = T.rem.to_numpy() - COST; per = {p: round(float(y[(T.p == p).to_numpy()].mean()), 1) for p in PER if (T.p == p).any()}; sc = float(H.score(y, T.d.to_numpy())) if len(T) >= 20 else 0.0; pos = len(per) == 3 and all(v > 0 for v in per.values())
    return dict(n=int(len(T)), before=round(float(T.rem.mean()), 1), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((T.rem > 0).mean() * 100)), held=int(T.held.median()), score=round(sc, 2), per=per, WORD="PASS" if (len(T) >= 60 and pos and sc >= 2.5) else "LEAN" if (len(T) >= 60 and pos and sc >= 1.5) else "NO")


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    T = pd.DataFrame([r for p in PER for r in period(p)], columns=["p", "tf", "sys", "side", "d", "rem", "held"]); out = {f"{s}|{sd}|{tf}m": cell(g) for (tf, s, sd), g in T.groupby(["tf", "sys", "side"])}; both = {f"{s}|both|{tf}m": cell(g) for (tf, s), g in T.groupby(["tf", "sys"])}
    res = dict(tries=len(out), PASS=[k for k, v in out.items() if v["WORD"] == "PASS"], LEAN=[k for k, v in out.items() if v["WORD"] == "LEAN"], cells=out, both_sides=both)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print("tries", len(out), "PASS", res["PASS"], "LEAN", res["LEAN"])
    for k, v in sorted({**out, **both}.items(), key=lambda kv: -(kv[1].get("score") or -9)): print(k, v)
