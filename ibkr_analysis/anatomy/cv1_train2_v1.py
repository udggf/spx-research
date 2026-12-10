#!/usr/bin/env python3
"""PREREG_2026-12-08_candidate-votes-pool1-step2_v1.md: ten wide-screen survivors on 2017-18, states cut on the screening years. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs8_train2_v1 as H
import hen_train2_v1 as E
import hws_train2_v1 as Ws
RES = os.path.join(HERE, "cv1_result_v1.json"); SETS = dict(Ws.SETS)
CAND = [("L3b", "L3b_DJ_N_15m_age", "turns", "LOW", 1), ("L2", "L2_sw4h_up2_d_bp", "turns", "HIGH", -1), ("wave1b_v1", "AFML_vpin_proxy_1m", "is", "HIGH", -1), ("L3b", "L3b_SL_B_1m_age", "turns", "LOW", 1),
        ("L3c", "L3c_NR7_1h_age", "turns", "HIGH", -1), ("L3c", "L3c_WS7_1h_age", "is", "HIGH", 1), ("wave1b_v1", "L3_dalton_tpo_imb_30m", "turns", "HIGH", 1), ("L1", "L1_stage_15m", "turns", "HIGH", 1),
        ("L4s", "L4s_GRIMES_FT2_top_15m_age", "is", "LOW", -1), ("L1", "L1_pivage_15m", "turns", "LOW", -1)]


def early_rows():
    b = E.bars_of(V.PERIODS["early"]).reset_index(); b = b[(b.di >= 20170103) & (b.di <= 20181231)]; HO.refuse(b.di.to_numpy(), "pool 1 step 2")
    px = b.drop_duplicates(["di", "m"]).set_index(["di", "m"])["close"].astype(float); days = np.sort(b.di.unique()); d = np.repeat(days, len(H.SLOTS)); t = np.tile(np.array(H.SLOTS), len(days))
    at = lambda mm: px.reindex(pd.MultiIndex.from_arrays([d, mm])).to_numpy()   # noqa: E731
    D = pd.DataFrame(dict(d=d, t=t, rem=(at(t + 61) / at(t + 1) - 1.0) * 68000.0, c=at(t))); D = D[np.isfinite(D.rem)].reset_index(drop=True); D["exc"] = D.rem - D.groupby("t").rem.transform("mean"); return D


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    S = pd.concat([Ws.rows_of(p) for p in Ws.PER], ignore_index=True); sidx = pd.MultiIndex.from_arrays([S.d.to_numpy(), S.t.to_numpy()]); syrs = [y for p in Ws.PER for y in Ws.SPANS[p][4]]
    D = early_rows(); eidx = pd.MultiIndex.from_arrays([D.d.to_numpy(), D.t.to_numpy()]); d = D.d.to_numpy(); t = D.t.to_numpy(); prev = np.r_[False, (d[1:] == d[:-1]) & (t[1:] - t[:-1] == 60)]
    B, why = Ws.table(SETS["base"], (2017, 2018)); assert B is not None, why; bc = B.reindex(eidx)["B_close"].to_numpy(float); fin = np.isfinite(bc) & np.isfinite(D.c.to_numpy()); par = float((np.abs(bc - D.c.to_numpy())[fin] <= 0.02).mean())
    print("rows 2017-18", len(D), "days", D.d.nunique(), "| parity %.2f%% on %d rows" % (par * 100, int(fin.sum()))); assert par >= 0.95, "parity under 95%: stop"
    out = dict(rows=int(len(D)), days=int(D.d.nunique()), parity_pct=round(par * 100, 2), cands=[]); cache = {}
    for st_, col, form, side, sg in CAND:
        if st_ not in cache: cache[st_] = (Ws.table(SETS[st_], syrs)[0], Ws.table(SETS[st_], (2017, 2018))[0])
        TS, TE = cache[st_]; vs = TS.reindex(sidx)[col].to_numpy(dtype=np.float64, na_value=np.nan); ve = TE.reindex(eidx)[col].to_numpy(dtype=np.float64, na_value=np.nan); cut = np.full(len(ve), np.nan)
        for s in H.SLOTS:
            k = (S.t.to_numpy() == s) & np.isfinite(vs); q = np.quantile(vs[k], [1 / 3, 2 / 3]); cut[t == s] = q[1] if side == "HIGH" else q[0]
        stt = (ve > cut) if side == "HIGH" else (ve < cut); m = stt if form == "is" else (stt & prev & ~np.r_[False, stt[:-1]]); n = int(m.sum()); y = D.exc.to_numpy()[m] * sg
        sc = H.score(y, d[m]) if n >= 20 else 0.0; mean = float(y.mean()) if n else None; word = "PASS" if (n >= 30 and mean > 0 and sc >= 2.0) else "LEAN" if (n >= 30 and mean > 0 and sc >= 1.5) else "FAIL"
        yy = d[m] // 10000; r = dict(col=col, state="%s %s" % (form, side), direction="UP" if sg == 1 else "DOWN", n=n, mean_in_direction_c=round(mean, 1) if n else None, score=round(sc, 2), word=word,
                                     year={int(a): [int((yy == a).sum()), round(float(y[yy == a].mean()), 1) if (yy == a).any() else None] for a in (2017, 2018)}, finite_pct=round(float(np.isfinite(ve).mean() * 100)))
        out["cands"].append(r); print("%-30s %-10s %-4s n %4d mean %s score %+5.2f %s years %s" % (col[:30], r["state"], r["direction"], n, r["mean_in_direction_c"], sc, word, r["year"]))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
