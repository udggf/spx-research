#!/usr/bin/env python3
"""PREREG_2026-12-09_who-trades-at-the-turn_v1.md (with amendments 1-2: down-turns only, strikes within 2, no reading under 30
contracts). ONE run; refuses if wht_result_v1.json exists; result read-only.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore wht_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import fat_train2_v1 as F                                                  # side(), SPANS
RES = os.path.join(HERE, "wht_result_v1.json"); QD = os.path.expanduser("~/mm/in/wtp_spy"); MINC = 30; NREF = 200
SPAN_OF = lambda d: "2017-18" if d < 20190101 else "2019-20" if d < 20210101 else "2022-23"


def versus(X):
    r, o = F.side(X[X.heavy]), F.side(X[~X.heavy])
    z = (r["lower_pct"] - o["lower_pct"]) / 100 / np.hypot(r["se"], o["se"]) if ("se" in r and "se" in o) else None
    return dict(heavy=r, other=o, gap_pts=round(r["lower_pct"] - o["lower_pct"], 1) if z is not None else None, z=None if z is None else round(float(z), 2))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    plan = json.load(open(os.path.join(QD, "plan.json"))); SF = {(x["ds"], x["t"]) for x in json.load(open(os.path.join(QD, "server_failed.json")))} if os.path.exists(os.path.join(QD, "server_failed.json")) else set()
    gone = [p for p in plan if (p["ds"], p["t"]) not in SF and not os.path.exists(os.path.join(QD, f"{p['ds']}_{p['t']}.parquet"))]
    assert not gone, f"pull not complete: {len(gone)} requests without a file; nothing read"
    rows = []
    for p in plan:
        fp = os.path.join(QD, f"{p['ds']}_{p['t']}.parquet")
        if not os.path.exists(fp): continue
        q = pd.read_parquet(fp); s = q.symbol.astype(str); vol = q.volume.to_numpy(float) if len(q) else np.array([])
        cp = s.str[12].to_numpy() if len(q) else np.array([])
        pv, cv = float(vol[cp == "P"].sum()), float(vol[cp == "C"].sum())
        rows.append(dict(d=int(p["ds"].replace("-", "")), t=int(p["t"]), put=pv, call=cv))
    V = pd.DataFrame(rows); HO.refuse(V.d.to_numpy(), "wht"); V["n"] = V.put + V.call; V["share"] = np.where(V.n >= MINC, V.put / V.n.where(V.n > 0, 1), np.nan)
    L = pd.read_csv(os.path.join(HERE, "lbl_labels_v1.csv")); L = L[(L.kind == "downturn") & L.label.isin(["C", "R", "F"])]
    A = L.merge(V, on=["d", "t"], how="inner").sort_values(["d", "t"]).reset_index(drop=True); A["y"] = (A.label != "F").astype(int)
    U = A[np.isfinite(A.share)][["d", "t", "share"]]; usual = np.full(len(A), np.nan)
    for i, d in enumerate(A.d.to_numpy()):
        ref = U[U.d < d].iloc[-NREF:]                                        # strictly earlier days only
        if len(ref) == NREF: usual[i] = float(ref.share.median())
    A["usual"] = usual; A = A[np.isfinite(A.share) & np.isfinite(A.usual)].copy(); A["heavy"] = A.share > A.usual; A["span"] = A.d.map(SPAN_OF); A["yr"] = A.d // 10000
    v = versus(A); per = {s: versus(A[A.span == s]) for s in F.SPANS}
    ahead = sum((p_["gap_pts"] or -1) >= 5 for p_ in per.values()); ahead2 = sum((p_["gap_pts"] or -1) > 0 for p_ in per.values())
    r = v["heavy"].get("lower_pct", 0); g = v["gap_pts"] or 0; z = v["z"] or 0
    word = "PASS" if (r >= 58 and ahead == 3 and z >= 2.5) else "LEAN" if (g >= 5 and z >= 1.5 and ahead2 >= 2) else "WORSE" if z <= -1.5 else "SAME"
    out = dict(WORD=word, requests=len(plan), server_failed=len(SF), with_volume=int(len(V)), under_min_contracts=int((V.n < MINC).sum()), read=int(len(A)),
               median_put_share=round(float(A.share.median()), 3), heavy_pct=round(float(A.heavy.mean() * 100)), **v, spans=per,
               by_kind={k: versus(A[A.fb.astype(str).str.lower() == ("true" if k == "C-type" else "false")]) for k in ("C-type", "R-type")},
               years={int(y): versus(g_) for y, g_ in A.groupby("yr")})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
