#!/usr/bin/env python3
"""PREREG_2026-12-08_dia-signal-as-spy-calls_v1.md: DIA 1-point busy-hour buy priced as single SPY same-day ITM calls, verdict on hours SPY's own signal does not show. ONE run."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import svs9_train2_v1 as S9
import hbc_train2_v1 as B
import xf_train2_v1 as X
RES = os.path.join(HERE, "dxc_result_v1.json"); PER = ("check", "build"); COLS = B.COLS; YRS = 3.94

if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    P = {p: H.load(*V.PERIODS[p]) for p in ("early", "check", "build")}

    def weights(ps):
        def sc(k, st, sign):
            x = np.concatenate([P[p][0].exc.to_numpy()[P[p][2][k] == st] * sign for p in ps]); d = np.concatenate([P[p][0].d.to_numpy()[P[p][2][k] == st] for p in ps]); return round(max(round(H.score(x, d), 2), 0.0), 1)
        return {k: sc(k, 1, 1.0) for k in H.ALL}, {k: sc(k, -1, -1.0) for k in H.ALL}
    fr = {}
    for f in ("SPY", "DIA"):
        Ds = []
        for p in PER:
            D, Vd = X.load(f, p); wu, wd = weights([q for q in ("early", "check", "build") if q != p]); D["net"] = sum(np.where(Vd[k] == 1, wu[k], np.where(Vd[k] == -1, -wd[k], 0.0)) for k in H.ALL); D["p"] = p; Ds.append(D)
        fr[f] = pd.concat(Ds, ignore_index=True)
    S, Dd = fr["SPY"], fr["DIA"]; S["sig_spy"] = (S.rv60 > S.t.map(lambda s: B.CUT[s][1])) & (S.net >= 1 - 1e-9)
    scr = np.zeros(len(Dd), bool)
    for lo, hi in X.SCREEN: scr |= ((Dd.d >= lo) & (Dd.d <= hi)).to_numpy()
    own = {s: float(np.quantile(Dd.rv60[scr & (Dd.t == s).to_numpy() & np.isfinite(Dd.rv60).to_numpy()], 2 / 3)) for s in H.SLOTS}; assert {str(int(s)): round(v, 5) for s, v in own.items()} == {"635": 0.00417, "695": 0.00322, "755": 0.00276, "815": 0.00253, "875": 0.00265}, own
    T = Dd[(Dd.rv60 > Dd.t.map(own)) & (Dd.net >= 1 - 1e-9) & (Dd.d <= 20231229)].rename(columns=dict(rem="rem_dia", net="net_dia"))[["d", "t", "p", "net_dia", "rem_dia"]]
    T = T.merge(S[["d", "t", "rem", "sig_spy", "net"]].rename(columns=dict(net="net_spy")), on=["d", "t"], how="left", validate="1:1"); T["ds"] = T.d.astype(str).str[:4] + "-" + T.d.astype(str).str[4:6] + "-" + T.d.astype(str).str[6:8]; HO.refuse(T.d.to_numpy(), "DIA signal SPY calls")
    spy_days = set(S.d[S.sig_spy]); allP, qd = [], {}
    for k in PER:
        lo, hi = S5.SPAN[k]; files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}
        assert files and not any(d.startswith("2021") for d in files) and max(files) <= "2023-12-29"; C.FILES = files; qdays = sorted(set(files) - S5.HALF); qd[k] = len(qdays); cand = T[(T.p == k) & T.ds.isin(qdays)]
        with Pool(4) as p: res = [r for rs in p.map(S9.day, [(ds, sorted(g.t.astype(int))) for ds, g in cand.groupby("ds")], chunksize=4) for r in rs]
        Xk = cand.merge(pd.DataFrame(res).reindex(columns=["ds", "t"] + COLS), on=["ds", "t"], how="left", validate="1:1")
        for c in COLS:
            if c not in ("ITM_miss", "why"): Xk[c] = Xk[c].astype(float)
        allP.append(Xk); print(k, "DIA signals", int((T.p == k).sum()), "on quote days", len(cand), "quote days", len(qdays))
    A = pd.concat(allP, ignore_index=True); A["y"] = A.d // 10000; A["new"] = ~A.sig_spy.fillna(False).astype(bool); A["new_day"] = ~A.d.isin(spy_days); A.to_csv(os.path.join(HERE, "dxc_trades_v1.csv"), index=False)

    def block(Xs):
        x = Xs[np.isfinite(Xs.ITM)]; per = {k: B.cell(Xs[Xs.p == k]) for k in PER}; sc = H.score(x.ITM.to_numpy(), x.d.to_numpy()) if len(x) >= 20 else 0.0
        pos = all(per[k].get("priced", 0) > 0 and per[k]["ITM"] > 0 for k in PER); n15 = all(per[k].get("priced", 0) >= 15 for k in PER); word = "PASS" if (pos and n15 and sc >= 2.0) else "LEAN" if (pos and sc >= 1.0) else "FAIL"
        up = x[x.rem > 0]; dn = x[x.rem <= 0]; cheap = x[x.ITM_ask <= x.ITM_ask.median()]; dear = x[x.ITM_ask > x.ITM_ask.median()]
        return dict(word=word, score=round(sc, 2), pooled=B.cell(Xs), days=int(x.d.nunique()), a_year=round(len(x) / YRS, 1), days_a_year=round(x.d.nunique() / YRS, 1), period=per, year={int(y): B.cell(g) for y, g in Xs.groupby("y")}, slot={int(s): B.cell(g) for s, g in Xs.groupby("t")},
                    by_move=dict(spy_up_hours_pct=round(float((x.rem > 0).mean() * 100)) if len(x) else None, spy_up=dict(n=int(len(up)), ITM=round(float(up.ITM.mean()), 1) if len(up) else None), spy_down=dict(n=int(len(dn)), ITM=round(float(dn.ITM.mean()), 1) if len(dn) else None)),
                    shares=dict(spy_c=round(float(x.rem.mean()), 1) if len(x) else None, dia_c=round(float(x.rem_dia.mean()), 1) if len(x) else None, spy_net_mean=round(float(x.net_spy.mean()), 2) if len(x) else None),
                    cheaper_half=B.cell(cheap), dearer_half=B.cell(dear), middle_slots=B.cell(Xs[Xs.t.isin((695, 755, 815))]), why=Xs.why.fillna("ok").value_counts().to_dict())
    out = dict(quote_days=qd, NEW_HOURS_1_point=block(A[A.new]), beside=dict(shared_hours_1_point=block(A[~A.new]), new_hours_2_points=block(A[A.new & (A.net_dia >= 2 - 1e-9)]), new_days_1_point=block(A[A.new_day]), all_1_point=block(A)))
    for k, v in [("NEW HOURS 1 point", out["NEW_HOURS_1_point"])] + list(out["beside"].items()):
        print(k, v["word"] if k.startswith("NEW HOURS") else "(no verdict)", "score", v["score"], json.dumps(v["pooled"])); print("   period", {p: (c.get("priced"), c.get("ITM")) for p, c in v["period"].items()}, "| a year", v["a_year"], "days a year", v["days_a_year"], "| move", v["by_move"], "| shares", v["shares"])
        print("   year", {y: (c.get("priced"), c.get("ITM")) for y, c in v["year"].items()}, "| slot", {s: (c.get("priced"), c.get("ITM")) for s, c in v["slot"].items()}); print("   cheaper", (v["cheaper_half"].get("priced"), v["cheaper_half"].get("ITM")), "dearer", (v["dearer_half"].get("priced"), v["dearer_half"].get("ITM")), "middle slots", (v["middle_slots"].get("priced"), v["middle_slots"].get("ITM")), "why", v["why"])
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
