#!/usr/bin/env python3
"""INFO (counts only, no returns): Model V1 trade days a year with part 4, and shared days, 2 May 2022 - 18 Nov 2025. Owner 8 Dec 2026: "all of v1 days covered in a year and overlap"."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); HOME = os.path.expanduser("~")
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
LO, HI = 20220502, 20251118; iso = lambda d: "%s-%s-%s" % (str(d)[:4], str(d)[4:6], str(d)[6:8])

if __name__ == "__main__":
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in ("early", "check", "build")}

    def sc(k, st, sign):
        x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ("early", "check")]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ("early", "check")]); return round(max(round(H.score(x, d), 2), 0.0), 1)
    wu = {k: sc(k, 1, 1.0) for k in H.ALL}; wd = {k: sc(k, -1, -1.0) for k in H.ALL}
    D, F, Vd = P["build"]; D = D.copy(); D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL)
    alld = sorted(int(x) for x in D.d.unique() if LO <= x <= 20251119); nxt = dict(zip(alld[:-1], alld[1:]))
    D = D[(D.net >= 1 - 1e-9) & (D.d >= LO) & (D.d <= HI)].reset_index(drop=True); D["rv60"] = B.rv60_of("build", D); D = D[D.rv60 > D.t.map(lambda s: B.CUT[s][1])]
    PL = json.load(open(os.path.join(HOME, "dipq", "plan.json"))); F1 = {v["date"] for v in PL.values() if v["fund"] == "SPY"}
    S1 = set(json.load(open(os.path.join(HOME, "mm", "conf_v1", "setup1_call_result_v1.json")))["signal_days"])
    EC = {iso(t["d"]) for t in json.load(open(os.path.join(HERE, "ecr_result_v1.json")))["trade_list"]}
    win = {iso(d) for d in alld if d <= HI}; F1, S1, EC = F1 & win, S1 & win, EC & win; V3 = F1 | S1 | EC; years = len(win) / 252.0
    f1x = {iso(nxt[int(d.replace("-", ""))]) for d in F1 if int(d.replace("-", "")) in nxt}; v3x = {iso(nxt[int(d.replace("-", ""))]) for d in V3 if int(d.replace("-", "")) in nxt}
    out = dict(window="2022-05-02..2025-11-18", sessions=len(win), years=round(years, 2), parts_1_3=dict(days=len(V3), a_year=round(len(V3) / years, 1), F1=len(F1), S1=len(S1), ECR=len(EC)))
    for nm, bar in (("2 points", 2.0), ("1 point", 1.0)):
        X = D[D.net >= bar - 1e-9]; P4 = {iso(int(d)) for d in X.d.unique()}; U = V3 | P4
        out[nm] = dict(part4_trades=int(len(X)), part4_days=len(P4), part4_days_a_year=round(len(P4) / years, 1), same_day_as_a_parts_1_3_signal=len(P4 & V3), day_after_a_parts_1_3_signal=len(P4 & v3x),
                       while_an_F1_call_is_still_open=len(P4 & f1x), part4_days_with_no_other_part=len(P4 - V3 - v3x), all_days_with_an_entry=len(U), all_days_a_year=round(len(U) / years, 1),
                       by_year={y: dict(parts_1_3=sum(d[:4] == y for d in V3), part4=sum(d[:4] == y for d in P4), together=sum(d[:4] == y for d in U)) for y in ("2022", "2023", "2024", "2025")})
    print(json.dumps(out, indent=1)); json.dump(out, open(os.path.join(HERE, "v1cov_result_v1.json"), "w"), indent=1)
