#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-buy-event-days_v1.md: the filed busy-hour buys split by jobs / CPI / Fed day. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ecrk_train2_v1 as K
import svs8_train2_v1 as H
RES = os.path.join(HERE, "ev_result_v1.json"); COST = 9.0; ymd = lambda s: int(s[4:8] + s[0:2] + s[2:4])


def cell(X):
    n = len(X)
    if not n: return dict(n=0)
    y = X.rem.to_numpy() - COST; return dict(n=int(n), days=int(X.d.nunique()), after=round(float(y.mean()), 1), median=round(float(np.median(y)), 1), right=round(float((X.rem > 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    kind = {}
    for s in K.NFP.split(","): kind.setdefault(ymd(s), set()).add("JOBS")
    for s in K.CPI.split(","): kind.setdefault(ymd(s), set()).add("CPI")
    for d in K.FED: kind.setdefault(int(d), set()).add("FED")
    names = dict(FOMC="FED", CPI="CPI", NFP="JOBS", JOBS="JOBS", EMPSIT="JOBS")
    seen = {}
    for e in K.X.MAC:
        d = int(e["date"].replace("-", "")); seen[e["kind"]] = seen.get(e["kind"], 0) + 1
        if d > 20210101 and e["kind"] in names: kind.setdefault(d, set()).add(names[e["kind"]])
    print("macro file kinds:", seen); per_year = {k: {y: sum(1 for d, s in kind.items() if k in s and d // 10000 == y) for y in (2019, 2020, 2022, 2023, 2024, 2025)} for k in ("JOBS", "CPI", "FED")}; print("event days a year:", per_year)
    T = pd.read_csv(os.path.join(HERE, "xf_trades_v1.csv")); T = T[T.f.isin(["SPY", "DIA"]) & T.busy & (T.net >= 1 - 1e-9)].copy(); days = np.sort(T.d.unique())
    T["kind"] = [("JOBS" if "JOBS" in kind.get(int(d), ()) else "CPI" if "CPI" in kind.get(int(d), ()) else "FED" if "FED" in kind.get(int(d), ()) else "OTHER") for d in T.d]
    out = dict(event_days_a_year=per_year, forms={})
    for nm, bar in (("1 point", 1.0), ("2 points", 2.0)):
        X = T[T.net >= bar - 1e-9]; f = {}
        for k in ("JOBS", "CPI", "FED", "OTHER"):
            c = {fd: dict(all=cell(X[(X.f == fd) & (X.kind == k)]), check=cell(X[(X.f == fd) & (X.kind == k) & (X.p == "check")]), build=cell(X[(X.f == fd) & (X.kind == k) & (X.p == "build")]), slot_1035=cell(X[(X.f == fd) & (X.kind == k) & (X.t == 635)]), later_slots=cell(X[(X.f == fd) & (X.kind == k) & (X.t > 635)])) for fd in ("SPY", "DIA")}
            f[k] = c
        for k in ("JOBS", "CPI", "FED"):
            a = [f[k][fd]["all"] for fd in ("SPY", "DIA")]; o = [f["OTHER"][fd]["all"] for fd in ("SPY", "DIA")]
            f[k]["WORD"] = "TOO FEW" if any(x.get("n", 0) < 20 for x in a) else "AVOID" if all(x["after"] < 0 for x in a) else "WORSE BUT PAYS" if all(x["after"] < y["after"] for x, y in zip(a, o)) else "NO DIFFERENCE"
            print(nm, k, f[k]["WORD"], json.dumps({fd: f[k][fd] for fd in ("SPY", "DIA")}))
        print(nm, "OTHER", json.dumps({fd: f["OTHER"][fd]["all"] for fd in ("SPY", "DIA")})); out["forms"][nm] = f
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
