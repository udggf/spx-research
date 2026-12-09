#!/usr/bin/env python3
"""PREREG_2026-12-09_excess-fear-at-the-turn_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore xfa_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs5_train2_v1 as S5
import fat_train2_v1 as F                                                  # straddle_v(), side(), SPANS: the filed fat reading
RES = os.path.join(HERE, "xfa_result_v1.json"); NREF = 200


def day(job):
    ds, ts = job; Q = I.load("SPY", ds, sorted({x for t in ts for x in (t - 15, t)})); out = []
    for t in ts:
        a, b = F.straddle_v(Q, t - 15), F.straddle_v(Q, t); la, lb = O.level(Q, t - 15), O.level(Q, t)
        ok = np.isfinite(a) and np.isfinite(b) and a > 0 and la and lb
        out.append(dict(ds=ds, t=t, fear=(b / a - 1) if ok else np.nan, fall=(lb / la - 1) if ok else np.nan))
    return out


def versus(X, col):
    r, o = F.side(X[X[col] > 0]), F.side(X[X[col] <= 0])
    z = (r["lower_pct"] - o["lower_pct"]) / 100 / np.hypot(r["se"], o["se"]) if ("se" in r and "se" in o) else None
    return dict(excess=r, other=o, gap_pts=round(r["lower_pct"] - o["lower_pct"], 1) if z is not None else None, z=None if z is None else round(float(z), 2))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    L = pd.read_csv(os.path.join(HERE, "lbl_labels_v1.csv")); HO.refuse(L.d.to_numpy(), "xfa labels"); L = L[L.label.isin(["C", "R", "F"])].reset_index(drop=True)
    L["y"] = (L.label != "F").astype(int); L["ds"] = L.d.astype(str).str[:4] + "-" + L.d.astype(str).str[4:6] + "-" + L.d.astype(str).str[6:8]
    files = {}; span_of = {}
    for k, (lo, hi) in S5.SPAN.items():
        for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")):
            d = os.path.basename(f)[:10]
            if lo <= d <= hi and d not in S5.HALF: files[d] = f; span_of[d] = {"early": "2017-18", "check": "2019-20", "build": "2022-23"}[k]
    di = np.array([int(d.replace("-", "")) for d in files]); HO.refuse(di, "xfa quotes"); assert HO.keep(di).all(); C.FILES.clear(); C.FILES.update(files)
    J = L[L.ds.isin(files)]; jobs = [(ds, sorted(set(g.t.astype(int)))) for ds, g in J.groupby("ds")]
    with Pool(4) as p: R = pd.DataFrame([r for rs in p.map(day, jobs, chunksize=4) for r in rs])
    A = J.merge(R, on=["ds", "t"], how="left"); A = A[np.isfinite(A.fear) & np.isfinite(A.fall)].sort_values(["d", "t"]).reset_index(drop=True)
    U = A.drop_duplicates(["d", "t"])[["d", "t", "fear", "fall"]].reset_index(drop=True)      # one reference row per (day, minute)
    ex, bs = np.full(len(A), np.nan), np.full(len(A), np.nan)
    for i, (d, fe, fa) in enumerate(zip(A.d.to_numpy(), A.fear.to_numpy(), A.fall.to_numpy())):
        ref = U[U.d < d].iloc[-NREF:]                                                         # strictly earlier days only
        if len(ref) < NREF: continue
        b, a = np.polyfit(ref.fall.to_numpy(), ref.fear.to_numpy(), 1); ex[i] = fe - (a + b * fa); bs[i] = b
    A["excess"], A["b"] = ex, bs; A["span"] = A.ds.map(span_of); A["yr"] = A.d // 10000
    out = dict(rows=int(len(A)), no_reference=int(np.isnan(ex).sum()), slope_median_by_span={s: round(float(np.nanmedian(g.b)), 2) for s, g in A.groupby("span")}, main={}, hours={})
    A = A[np.isfinite(A.excess)]
    for kind, key in (("downturn", "main"), ("hour", "hours")):
        X = A[A.kind == kind]; v = versus(X, "excess"); per = {s: versus(X[X.span == s], "excess") for s in F.SPANS}
        ahead = sum((p_["gap_pts"] or -1) >= 5 for p_ in per.values()); ahead2 = sum((p_["gap_pts"] or -1) > 0 for p_ in per.values())
        r = v["excess"].get("lower_pct", 0); g = v["gap_pts"] or 0; z = v["z"] or 0
        word = "PASS" if (r >= 58 and ahead == 3 and z >= 2.5) else "LEAN" if (g >= 5 and z >= 1.5 and ahead2 >= 2) else "WORSE" if z <= -1.5 else "SAME"
        out[key] = dict(WORD=word, excess_share_pct=round(float((X.excess > 0).mean() * 100)), **v, spans=per,
                        by_kind={k2: versus(X[X.fb.astype(str).str.lower() == ("true" if k2 == "C-type" else "false")], "excess") for k2 in ("C-type", "R-type")},
                        years={int(y): versus(g_, "excess") for y, g_ in X.groupby("yr")})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
