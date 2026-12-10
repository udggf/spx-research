#!/usr/bin/env python3
"""PREREG_2026-12-09_round-strike-first-cross_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore rst_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "rst_result_v1.json"); PER = ("early", "check", "build"); COST = 9.0; EXITS = {"30m": 30, "60m": 60, "close": None}


def events(p, step, off):
    b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[(b.m >= 571) & (b.m <= 960)]; days = np.sort(b.di.unique())
    Cc = b.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float); rows = []
    for di, c in enumerate(Cc):
        seen = set()
        for i in range(1, 390):
            a, z = c[i - 1], c[i]
            if not (np.isfinite(a) and np.isfinite(z)) or a == z: continue
            lo, hi = (a, z) if a < z else (z, a); k0 = int(np.ceil((lo - off) / step)); k1 = int(np.floor((hi - off) / step))
            for k in range(k0, k1 + 1):
                L = k * step + off
                if (a < L <= z) or (a > L >= z):
                    if L in seen: continue
                    seen.add(L); m = 571 + i
                    if not (600 <= m <= 900): continue
                    sd = 1 if z > a else -1; r = {}
                    for nm, hold in EXITS.items():
                        j = i + hold if hold else 955 - 571; x = c[j] if j < 390 else np.nan; r[nm] = sd * (x / z - 1) * 68000.0
                    rows.append(dict(p=p, d=int(days[di]), m=m, sd=sd, L=L, **r))
    return rows


def cell(G, col, flip=False):
    G = G[np.isfinite(G[col])]
    if len(G) < 20: return dict(n=int(len(G)))
    y = (-G[col].to_numpy() if flip else G[col].to_numpy()) - COST; per = {p: round(float(y[(G.p == p).to_numpy()].mean()), 1) for p in PER if (G.p == p).any()}; sc = float(H.score(y, G.d.to_numpy()))
    return dict(n=int(len(G)), after=round(float(y.mean()), 1), pct=round(float(y.mean()) / 680, 3), right=round(float((y + COST > 0).mean() * 100)), score=round(sc, 2), se=round(abs(float(y.mean()) / sc), 2) if sc else None, per=per)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    R = pd.DataFrame([r for p in PER for r in events(p, 5.0, 0.0)]); C = pd.DataFrame([r for p in PER for r in events(p, 5.0, 2.5)]); out = {}
    for nm in EXITS:
        for sn, f in (("up-cross", lambda G: G[G.sd > 0]), ("down-cross", lambda G: G[G.sd < 0]), ("both", lambda G: G)):
            for way, flip in (("with", False), ("fade", True)):
                r, c = cell(f(R), nm, flip), cell(f(C), nm, flip); z = (r["after"] - c["after"]) / np.hypot(r["se"], c["se"]) if r.get("se") and c.get("se") else None
                ok = len(r.get("per", {})) == 3 and all(v > 0 for v in r["per"].values())
                word = "PASS" if ok and r["n"] >= 60 and r["score"] >= 2.5 and z is not None and z >= 2 else "LEAN" if ok and r["score"] >= 1.5 and z is not None and z > 0 else "NO"
                out[f"{nm}|{sn}|{way}"] = dict(WORD=word, round=r, control=c, z_round_minus_control=None if z is None else round(float(z), 2), tens_only=cell(f(R[R.L % 10 == 0]), nm, flip))
    res = dict(counts={w: sum(v["WORD"] == w for v in out.values()) for w in ("PASS", "LEAN", "NO")}, events_round=int(len(R)), events_control=int(len(C)), cells=out)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(res["counts"], len(R), len(C))
    for k, v in out.items(): print(k, v["WORD"], "| round", v["round"], "| control", {a: b for a, b in v["control"].items() if a in ("n", "after", "score")}, "| z", v["z_round_minus_control"], "| tens", {a: b for a, b in v["tens_only"].items() if a in ("n", "after", "score")})
