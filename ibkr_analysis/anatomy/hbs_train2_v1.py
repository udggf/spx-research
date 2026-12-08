#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-buy-spx-calls-2024-25_v1.md: busy-hour buy (points fitted on 2017-20) as SPX same-day ITM calls, 2 Jan 2024 - 19 Nov 2025. ONE run."""
import json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfo_train2_v1 as O
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hox_train2_v1 as X
RES = os.path.join(HERE, "hbs_result_v1.json"); VIOLENT = 0.00583; PC = ["ITM", "ITM_at0", "ITM_usd", "ITM_ask", "ITM_miss", "ATM", "ATM_at0", "ATM_usd", "ATM_ask", "ATM_miss"]


def word(Xs):
    x = Xs[np.isfinite(Xs.ITM)]
    if len(x) < 20: return "TOO FEW"
    y = {yy: float(g.ITM.mean()) for yy, g in x.groupby(x.ds.str[:4])}; sc = H.score(x.ITM.to_numpy(), x.d.to_numpy())
    return "HOLDS" if (y.get("2024", -1) > 0 and y.get("2025", -1) > 0 and sc >= 1.0) else "LEAN" if x.ITM.mean() > 0 else "FAILS"


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in ("early", "check", "build")}

    def sc(k, st, sign):
        x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ("early", "check")]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ("early", "check")]); return round(max(round(H.score(x, d), 2), 0.0), 1)
    wu, wd = {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    D, F, Vd = P["build"]; D = D.copy(); D["net"] = sum(np.where(Vd[v] == 1, wu[v], np.where(Vd[v] == -1, -wd[v], 0.0)) for v in H.ALL); D = D[D.net >= 1 - 1e-9].reset_index(drop=True); D["rv60"] = B.rv60_of("build", D)
    D = D[D.rv60 > D.t.map(lambda s: B.CUT[s][1])].reset_index(drop=True); D["ds"] = D.d.astype(str).str[:4] + "-" + D.d.astype(str).str[4:6] + "-" + D.d.astype(str).str[6:8]; HO.refuse(D.d.to_numpy(), "hbs rows"); assert max(O.FILES) <= "2025-11-19"
    D = D[D.ds.isin(set(O.FILES) - O.HALF)].reset_index(drop=True)
    with Pool(4) as p: res = p.map(X.price, [(ds, int(t)) for ds, t in zip(D.ds, D.t)], chunksize=4)
    T = D.merge(pd.DataFrame(res).reindex(columns=["ds", "t"] + PC), on=["ds", "t"], how="left", validate="1:1")
    for c in PC:
        if not c.endswith("_miss"): T[c] = T[c].astype(float)
    old = pd.read_csv(os.path.join(HERE, "hox_trades_new_v1.csv"), usecols=["d", "t"]); T["priced_before"] = [(d, t) in set(zip(old.d, old.t)) for d, t in zip(T.d, T.t)]; T.to_csv(os.path.join(HERE, "hbs_trades_v1.csv"), index=False)
    N = T[T.ds >= "2024-01-02"]; Bq = T[T.ds <= "2023-12-29"]; yrs = N.ds.nunique() and len(set(d for d in O.FILES if d >= "2024-01-02") - O.HALF) / 252.0; out = dict(years=round(yrs, 2), readings={})

    def block(Xs):
        x = Xs[np.isfinite(Xs.ITM)]; o = dict(WORD=word(Xs), all=X.stats(Xs, yrs), days=int(x.d.nunique()), by_year={y: X.stats(g) for y, g in Xs.groupby(Xs.ds.str[:4])}, by_slot={int(t): X.stats(g) for t, g in Xs.groupby("t")},
                                              by_move=dict(spy_up=dict(n=int((x.rem > 0).sum()), ITM=round(float(x.ITM[x.rem > 0].mean()), 1) if (x.rem > 0).any() else None), spy_down=dict(n=int((x.rem <= 0).sum()), ITM=round(float(x.ITM[x.rem <= 0].mean()), 1) if (x.rem <= 0).any() else None)),
                                              never_priced_before=X.stats(Xs[~Xs.priced_before]), priced_before=X.stats(Xs[Xs.priced_before]), most_violent_quarter=X.stats(Xs[Xs.rv60 > VIOLENT]), the_rest=X.stats(Xs[Xs.rv60 <= VIOLENT]))
        return o
    for nm, m in (("MAIN 2 points", N.net >= 2 - 1e-9), ("1 point", N.net >= 1 - 1e-9), ("2 points, 11:35-13:35", (N.net >= 2 - 1e-9) & N.t.isin((695, 755, 815)))):
        o = block(N[m]); out["readings"][nm] = o; a = o["all"]
        print(nm, o["WORD"], json.dumps(a)); print("   year", {y: (v.get("priced"), v.get("ITM"), v.get("shares_after_cost")) for y, v in o["by_year"].items()}, "| slot", {s: (v.get("priced"), v.get("ITM")) for s, v in o["by_slot"].items()}, "| move", o["by_move"])
        print("   never priced", (o["never_priced_before"].get("priced"), o["never_priced_before"].get("ITM")), "priced before", (o["priced_before"].get("priced"), o["priced_before"].get("ITM")), "| violent quarter", (o["most_violent_quarter"].get("priced"), o["most_violent_quarter"].get("ITM")), "rest", (o["the_rest"].get("priced"), o["the_rest"].get("ITM")))
    S = pd.read_csv(os.path.join(HERE, "hbq_trades_v1.csv"), usecols=["d", "t", "ITM"]).rename(columns=dict(ITM="ITM_spy")); J = Bq.merge(S, on=["d", "t"], how="inner"); J = J[np.isfinite(J.ITM) & np.isfinite(J.ITM_spy)]
    out["bridge_2022_23_seen"] = dict(n=int(len(J)), ITM_spx=round(float(J.ITM.mean()), 2), ITM_spy=round(float(J.ITM_spy.mean()), 2), corr=round(float(np.corrcoef(J.ITM, J.ITM_spy)[0, 1]), 3) if len(J) > 2 else None, spx_all=X.stats(Bq)); print("bridge (seen)", json.dumps(out["bridge_2022_23_seen"]))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
