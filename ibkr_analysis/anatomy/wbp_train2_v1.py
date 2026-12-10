#!/usr/bin/env python3
"""PREREG_2026-12-09_who-buys-puts-at-the-turn_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore wbp_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import fat_train2_v1 as F                                                  # side(), SPANS
RES = os.path.join(HERE, "wbp_result_v1.json"); FLOW = os.path.expanduser("~/mm/in/lockbox_build/flow_spy_qqq_iwm_2016_2025.parquet"); MINC = 30; NREF = 200
SPAN_OF = lambda d: "2017-18" if d < 20190101 else "2019-20" if d < 20210101 else "2022-23"


def versus(X):
    r, o = F.side(X[X.heavy]), F.side(X[~X.heavy])
    z = (r["lower_pct"] - o["lower_pct"]) / 100 / np.hypot(r["se"], o["se"]) if ("se" in r and "se" in o) else None
    return dict(heavy=r, other=o, gap_pts=round(r["lower_pct"] - o["lower_pct"], 1) if z is not None else None, z=None if z is None else round(float(z), 2))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    L = pd.read_csv(os.path.join(HERE, "lbl_labels_v1.csv")); L = L[(L.kind == "downturn") & L.label.isin(["C", "R", "F"])].copy()
    assert HO.keep(L.d.to_numpy()).all(); HO.refuse(L.d.to_numpy(), "wbp labels")
    Fl = pd.read_parquet(FLOW, columns=["symbol", "date", "mod", "put_ask_volume", "put_bid_volume", "call_ask_volume", "call_bid_volume"])
    Fl = Fl[Fl.symbol == "SPY"].copy(); Fl["d"] = Fl.date.astype(str).str[:10].str.replace("-", "").astype(np.int64); Fl = Fl[HO.keep(Fl.d.to_numpy())]
    HO.refuse(Fl.d.to_numpy(), "wbp flow"); G = {d: g.set_index("mod").sort_index() for d, g in Fl.groupby("d")}
    bp, nt = [], []
    for d, t in zip(L.d.to_numpy(), L.t.to_numpy()):
        g = G.get(int(d))
        if g is None: bp.append(np.nan); nt.append(np.nan); continue
        w = g[(g.index >= t - 15) & (g.index + 5 <= t)]
        pa, pb, ca_, cb = w.put_ask_volume.sum(), w.put_bid_volume.sum(), w.call_ask_volume.sum(), w.call_bid_volume.sum()
        if pa + pb < MINC: bp.append(np.nan); nt.append(np.nan); continue
        bp.append(pa / (pa + pb)); nt.append(pa / (pa + pb) - (ca_ / (ca_ + cb) if ca_ + cb > 0 else np.nan))
    L["bp"], L["net"] = bp, nt; L = L.sort_values(["d", "t"]).reset_index(drop=True); L["y"] = (L.label != "F").astype(int)
    out = dict(turns=int(len(L)), with_reading=int(L.bp.notna().sum()))
    for meas in ("bp", "net"):
        U = L[np.isfinite(L[meas])][["d", meas]]; usual = np.full(len(L), np.nan)
        for i, d in enumerate(L.d.to_numpy()):
            ref = U[U.d < d].iloc[-NREF:]
            if len(ref) == NREF: usual[i] = float(ref[meas].median())
        A = L[np.isfinite(L[meas]) & np.isfinite(usual)].copy(); A["heavy"] = A[meas].to_numpy() > usual[np.isfinite(L[meas]) & np.isfinite(usual)]
        A["span"] = A.d.map(SPAN_OF); A["yr"] = A.d // 10000
        v = versus(A); per = {s: versus(A[A.span == s]) for s in F.SPANS}
        ahead = sum((p_["gap_pts"] or -1) >= 5 for p_ in per.values()); ahead2 = sum((p_["gap_pts"] or -1) > 0 for p_ in per.values())
        r = v["heavy"].get("lower_pct", 0); g = v["gap_pts"] or 0; z = v["z"] or 0
        word = "PASS" if (r >= 58 and ahead == 3 and z >= 2.5) else "LEAN" if (g >= 5 and z >= 1.5 and ahead2 >= 2) else "WORSE" if z <= -1.5 else "SAME"
        out[meas] = dict(WORD=word if meas == "bp" else f"(shown) {word}", read=int(len(A)), median=round(float(A[meas].median()), 3), **v, spans=per,
                         by_kind={k: versus(A[A.fb.astype(str).str.lower() == ("true" if k == "C-type" else "false")]) for k in ("C-type", "R-type")},
                         years={int(y): versus(g_) for y, g_ in A.groupby("yr")})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(out, indent=1, default=float))
