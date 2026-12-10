#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-buy-2021-q1-read_v1.md: the frozen busy-hour buy on 4 Jan - 31 Mar 2021 (owner's word, 8 Dec 2026). ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
RES = os.path.join(HERE, "hb21_result_v1.json"); LO, HI, BLO, MLO = 20210104, 20210331, 20201102, 20201223
FZ = json.load(open(os.path.join(HERE, "hb_frozen_v1.json"))); CUT = {int(k): float(v) for k, v in FZ["busy_cut"].items()}; COST = float(FZ["cost_cents"])

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    S8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = S8["weights_up"], S8["weights_down"]
    Fb0 = V.load(*V.PERIODS["build"])[1]                                         # vote cuts as in every card script (2022 - Nov 2025), loaded with the guard intact
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    # the one authorised window: decisions 4 Jan - 31 Mar 2021; bars from 2 Nov 2020 (23-31 Dec 2020 as look-back only)
    k0, r0 = HO.keep, HO.refuse; win = lambda d: (np.asarray(d).astype(np.int64) >= MLO) & (np.asarray(d).astype(np.int64) <= HI)   # noqa: E731
    HO.keep = lambda d: k0(d) | win(d)
    def refuse(d, what=""):
        d = np.asarray(d).astype(np.int64); r0(d[~win(d)], what)
    HO.refuse = refuse
    try:
        D, F, Vd = H.load(None, LO, HI, "2020-11", "2021-03", BLO); bars = H.G["load_bars"]("2020-11", "2021-03", LO, HI) if hasattr(H, "G") else None
    finally: HO.keep, HO.refuse = k0, r0
    assert D.d.min() >= LO and D.d.max() <= HI and bars.di.min() >= LO and bars.di.max() <= HI
    D = D.copy(); D["net"] = sum(np.where(Vd[k] == 1, WU[k], np.where(Vd[k] == -1, -WD[k], 0.0)) for k in H.ALL)
    days = np.sort(D.d.unique()); C = bars.drop_duplicates(["di", "m"]).pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float)
    lr = np.diff(np.log(C), axis=1, prepend=np.nan); lr[:, 0] = np.nan; di = np.searchsorted(days, D.d.to_numpy()); k = D.t.to_numpy() - 571
    D["rv60"] = [float(np.sqrt(np.nansum(lr[i, j - 59:j + 1] ** 2))) for i, j in zip(di, k)]; D["busy"] = D.rv60 > D.t.map(CUT); D["last"] = np.sign(C[di, k] / C[di, k - 60] - 1.0); D["mo"] = D.d // 100

    def cell(x, sg=1.0):
        y = (x.rem * sg).to_numpy() if not np.isscalar(sg) else x.rem.to_numpy() * sg; n = len(y)
        return dict(n=n, days=int(x.d.nunique()), before_cost=round(float(y.mean()), 1) if n else None, after_cost=round(float(y.mean() - COST), 1) if n else None, right_pct=round(float((y > 0).mean() * 100)) if n else None,
                    score_after_cost=round(H.score(y - COST, x.d.to_numpy()), 2) if n >= 20 else None)
    B = D[D.busy]; U2 = B[B.net >= 2 - 1e-9]; U1 = B[B.net >= 1 - 1e-9]; LH = B[B["last"] != 0]
    main = cell(U2); base = cell(B); n = main["n"]
    word = "TOO FEW" if n < 10 else "FAILS" if main["after_cost"] <= 0 else "HOLDS" if main["before_cost"] > base["before_cost"] else "NOT SEPARATED"
    out = dict(span=[LO, HI], rows=int(len(D)), days=int(len(days)), busy_rows=int(len(B)), WORD=word, U2=main, U1=cell(U1), every_busy_hour=base, busy_net_under_2=cell(B[B.net < 2 - 1e-9]),
               busy_follow_last_hour=cell(LH, LH["last"]), net2_not_busy=cell(D[(~D.busy) & (D.net >= 2 - 1e-9)]), all_hours=cell(D),
               U2_by_month={int(a): cell(g) for a, g in U2.groupby("mo")}, U2_by_slot={int(a): cell(g) for a, g in U2.groupby("t")}, busy_by_month={int(a): cell(g) for a, g in B.groupby("mo")},
               U2_trades=[dict(d=int(r.d), t=int(r.t), net=round(float(r.net), 1), rem=round(float(r.rem), 1)) for r in U2.itertuples()])
    print("WORD:", word); [print(kk, json.dumps(out[kk])) for kk in ("rows", "days", "busy_rows", "U2", "U1", "every_busy_hour", "busy_net_under_2", "busy_follow_last_hour", "net2_not_busy", "all_hours", "U2_by_month", "U2_by_slot", "busy_by_month", "U2_trades")]
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
