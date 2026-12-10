#!/usr/bin/env python3
"""PREREG_2026-12-08_candidate-votes-pool5-rare-families_v1.md. Mode screen (default) / early. ONE run per mode."""
import json, os, re, sys
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else "screen"
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs8_train2_v1 as H
import hws_train2_v1 as W
import cv1_train2_v1 as C1
SETS = dict(W.SETS); NAMED = ("PDH", "PDL", "PDC", "ORH", "ORL", "PWH", "PWL", "PMH", "PML", "POC", "VAH", "VAL", "wPOC", "wVAH", "wVAL"); SW = ("15m", "1h", "4h", "daily")
KINDS = [("SV", ("SV",)), ("TV", ("TV",)), ("ST or STx", ("ST", "STx")), ("DT or DTx", ("DT", "DTx")), ("SOTmh", ("SOTmh",)), ("SOTml", ("SOTml",)), ("SOTph", ("SOTph",)), ("SOTpl", ("SOTpl",))]


def fams(L2, L3):
    anyv = lambda T, cols, f: np.any(np.column_stack([f(T[c].to_numpy(dtype=np.float64, na_value=np.nan)) for c in cols]), axis=1)   # noqa: E731
    nm = ["L2_%s_touch" % k for k in NAMED]; sw = ["L2_sw%s_touch" % k for k in SW]; fr = ["L2_sw%s_touch_fresh" % k for k in SW]; ee = ["L3c_EE1_dir", "L3c_EE2_dir"]
    F = {"1 named-level touch +1": anyv(L2, nm, lambda v: v == 1), "2 named-level touch -1": anyv(L2, nm, lambda v: v == -1), "3 swing touch +1": anyv(L2, sw, lambda v: v == 1), "4 swing touch -1": anyv(L2, sw, lambda v: v == -1),
         "5 fresh swing touch": anyv(L2, fr, lambda v: v > 0)}
    for j, (lab, codes) in enumerate(KINDS):
        cols = [c for c in L3.columns if re.fullmatch(r"L3c_(%s)_(1m|15m|1h|4h|daily)_pend" % "|".join(codes), c)]; assert cols, lab; F["%d pending %s" % (6 + j, lab)] = anyv(L3, cols, lambda v: v > 0)
    F["14 EE direction +1"] = anyv(L3, ee, lambda v: v == 1); F["15 EE direction -1"] = anyv(L3, ee, lambda v: v == -1); return F


if __name__ == "__main__":
    RES = os.path.join(HERE, "cv5_result_%s_v1.json" % MODE); assert not os.path.exists(RES), "run already"
    if MODE == "screen":
        PER = W.PER; D = pd.concat([W.rows_of(p) for p in PER], ignore_index=True); yrs = [y for p in PER for y in W.SPANS[p][4]]
    else:
        S = json.load(open(os.path.join(HERE, "cv5_result_screen_v1.json"))); assert S["goes_on"], "nothing went on: 2017-18 is not read"; PER = ("early",); D = C1.early_rows(); D["p"] = "early"; yrs = (2017, 2018)
    idx = pd.MultiIndex.from_arrays([D.d.to_numpy(), D.t.to_numpy()]); L2 = W.table(SETS["L2"], yrs)[0].reindex(idx); L3 = W.table(SETS["L3c"], yrs)[0].reindex(idx); F = fams(L2, L3); d = D.d.to_numpy(); y0 = D.exc.to_numpy(); pm = {p: (D.p == p).to_numpy() for p in PER}; rows = []
    if MODE == "screen":
        for nm, m in F.items():
            n = [int((m & pm[p]).sum()) for p in PER]
            if min(n) < 40: rows.append(dict(family=nm, n=n, word="too few")); continue
            means = [float(y0[m & pm[p]].mean()) for p in PER]; sc = H.score(y0[m], d[m]); same = (means[0] > 0) == (means[1] > 0)
            rows.append(dict(family=nm, n=n, means=[round(x, 1) for x in means], score=round(sc, 2), same=bool(same), sign=1 if sc > 0 else -1, goes_on=bool(same and abs(sc) >= 2.5)))
        out = dict(rows=int(len(D)), all=rows, goes_on=[r for r in rows if r.get("goes_on")])
    else:
        for r in S["goes_on"]:
            m = F[r["family"]]; y = y0 * r["sign"]; n = int(m.sum()); sc = H.score(y[m], d[m]) if n >= 20 else 0.0; mean = float(y[m].mean()) if n else None; yr = d[m] // 10000
            rows.append(dict(family=r["family"], sign=r["sign"], n=n, mean=round(mean, 1) if n else None, score=round(sc, 2), word="TOO FEW" if n < 30 else "PASS" if (mean > 0 and sc >= 2.0) else "LEAN" if (mean > 0 and sc >= 1.5) else "FAIL",
                             year={int(a): [int((yr == a).sum()), round(float(y[m][yr == a].mean()), 1)] for a in np.unique(yr)}))
        out = dict(rows=int(len(D)), cells=rows)
    for r in rows: print(json.dumps(r))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
