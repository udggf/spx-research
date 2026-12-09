#!/usr/bin/env python3
"""PREREG_2026-12-09_fear-at-the-turn_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore fat_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs5_train2_v1 as S5
RES = os.path.join(HERE, "fat_result_v1.json"); SPANS = {"2017-18": "early", "2019-20": "check", "2022-23": "build"}


def straddle_v(Q, m):
    lv = O.level(Q, m)
    if lv is None: return np.nan
    g = O.valid(Q[Q.qm == m]); c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = np.array(sorted(set(c.index) & set(p.index)))
    if not len(ks): return np.nan
    K = float(ks[int(np.argmin(np.abs(ks - lv)))])
    if abs(K - lv) >= 1.0 or 960 - m <= 0: return np.nan
    s = (c.at[K, "bid"] + c.at[K, "ask"]) / 2 + (p.at[K, "bid"] + p.at[K, "ask"]) / 2
    return float(s / (lv * np.sqrt(960 - m)))


def day(job):
    ds, ts = job; Q = I.load("SPY", ds, sorted({x for t in ts for x in (t - 15, t)})); out = []
    for t in ts:
        a, b = straddle_v(Q, t - 15), straddle_v(Q, t); out.append(dict(ds=ds, t=t, fear=(b / a - 1) if (np.isfinite(a) and np.isfinite(b) and a > 0) else np.nan))
    return out


def side(X):
    if len(X) < 20: return dict(n=int(len(X)))
    y = X.y.to_numpy(float); m = y.mean(); s = pd.Series(y - m).groupby(X.d.to_numpy()).sum()
    return dict(n=int(len(X)), days=int(X.d.nunique()), lower_pct=round(float(m * 100), 1), se=float(np.sqrt((s ** 2).sum()) / len(X)))


def versus(X):
    r, o = side(X[X.fear > 0]), side(X[X.fear <= 0])
    z = (r["lower_pct"] - o["lower_pct"]) / 100 / np.hypot(r["se"], o["se"]) if ("se" in r and "se" in o) else None
    return dict(rising=r, not_rising=o, gap_pts=round(r["lower_pct"] - o["lower_pct"], 1) if z is not None else None, z=None if z is None else round(float(z), 2))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    L = pd.read_csv(os.path.join(HERE, "lbl_labels_v1.csv")); HO.refuse(L.d.to_numpy(), "fat labels"); L = L[L.label.isin(["C", "R", "F"])].reset_index(drop=True)
    L["y"] = (L.label != "F").astype(int); L["ds"] = L.d.astype(str).str[:4] + "-" + L.d.astype(str).str[4:6] + "-" + L.d.astype(str).str[6:8]
    files = {}; span_of = {}
    for k, (lo, hi) in S5.SPAN.items():
        for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")):
            d = os.path.basename(f)[:10]
            if lo <= d <= hi and d not in S5.HALF: files[d] = f; span_of[d] = {"early": "2017-18", "check": "2019-20", "build": "2022-23"}[k]
    di = np.array([int(d.replace("-", "")) for d in files]); HO.refuse(di, "fat quotes"); assert HO.keep(di).all(); C.FILES.clear(); C.FILES.update(files)
    J = L[L.ds.isin(files)]; jobs = [(ds, sorted(set(g.t.astype(int)))) for ds, g in J.groupby("ds")]
    with Pool(4) as p: F = pd.DataFrame([r for rs in p.map(day, jobs, chunksize=4) for r in rs])
    A = J.merge(F, on=["ds", "t"], how="left"); A["span"] = A.ds.map(span_of); A["yr"] = A.d // 10000; out = dict(rows_with_quotes=int(len(A)), no_reading=int(A.fear.isna().sum()), main={}, hours={})
    A = A[np.isfinite(A.fear)]
    for kind, key in (("downturn", "main"), ("hour", "hours")):
        X = A[A.kind == kind]; v = versus(X); per = {s: versus(X[X.span == s]) for s in SPANS}
        ahead = sum((p_["gap_pts"] or -1) >= 5 for p_ in per.values()); ahead2 = sum((p_["gap_pts"] or -1) > 0 for p_ in per.values())
        r = v["rising"].get("lower_pct", 0); g = v["gap_pts"] or 0; z = v["z"] or 0
        word = "PASS" if (r >= 58 and ahead == 3 and z >= 2.5) else "LEAN" if (g >= 5 and z >= 1.5 and ahead2 >= 2) else "WORSE" if z <= -1.5 else "SAME"
        out[key] = dict(WORD=word, rising_share_pct=round(float((X.fear > 0).mean() * 100)), **v, spans=per,
                        by_kind={k2: versus(X[X.fb.astype(str).str.lower() == ("true" if k2 == "C-type" else "false")]) for k2 in ("C-type", "R-type")},
                        years={int(y): versus(g_) for y, g_ in X.groupby("yr")})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
