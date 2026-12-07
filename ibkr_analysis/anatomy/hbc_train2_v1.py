#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-busy-calls-real-quotes_v1.md: U2 / U1 busy-hour buys as single SPY same-day calls, real quotes. ONE run."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfc_train2_v1 as C
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import svs9_train2_v1 as S9
import hen_train2_v1 as E
RES = os.path.join(HERE, "hbc_result_v1.json"); CUT = {int(k): v for k, v in json.load(open(os.path.join(HERE, "hbz_cuts_v1.json"))).items()}; PER = ("early", "check", "build")
COLS = ["ITM", "ITM_at0", "ITM_usd", "ITM_ask", "ITM_spread", "ITM_miss", "ATM", "why"]


def rv60_of(p, T):
    b = E.bars_of(V.PERIODS[p]).reset_index(); days = np.sort(T.d.unique()); b = b[b.di.isin(days)]
    Cc = b.pivot(index="di", columns="m", values="close").reindex(index=days, columns=range(571, 961)).ffill(axis=1, limit=5).to_numpy(float)
    lr = np.diff(np.log(Cc), axis=1, prepend=np.nan); lr[:, 0] = np.nan; di = np.searchsorted(days, T.d.to_numpy()); k = T.t.to_numpy() - 571
    return np.array([np.sqrt(np.nansum(lr[i, j - 59:j + 1] ** 2)) for i, j in zip(di, k)])


def cell(X):
    x = X[np.isfinite(X.ITM)]; a0 = X.ITM_at0[np.isfinite(X.ITM_at0)]
    if not len(x): return dict(signals=int(len(X)), priced=0)
    return dict(signals=int(len(X)), priced=int(len(x)), ITM=round(float(x.ITM.mean()), 2), win=round(float((x.ITM > 0).mean() * 100)), median=round(float(x.ITM.median()), 1), at0=round(float(a0.mean()), 2),
                usd=round(float(x.ITM_usd.mean()), 1), price_usd=round(float(x.ITM_ask.median() * 100)), spread_pct=round(float(x.ITM_spread.median()), 2), ATM=round(float(X.ATM.mean()), 2) if X.ATM.notna().any() else None,
                ATM_n=int(X.ATM.notna().sum()), shares_after_cost=round(float(x.rem.mean() - H.COST), 1), best=round(float(x.ITM.max())), worst=round(float(x.ITM.min())))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; allP = []; qd = {}
    for k in PER:
        D, F, Vd = H.load(*V.PERIODS[k]); D = D.copy(); D["net"] = sum(np.where(Vd[v] == 1, WU[v], np.where(Vd[v] == -1, -WD[v], 0.0)) for v in H.ALL); D = D[(D.net >= 1 - 1e-9) & (D.d <= 20231229)].reset_index(drop=True)
        D["rv60"] = rv60_of(k, D); D = D[D.rv60 > D.t.map(lambda s: CUT[s][1])].reset_index(drop=True); D["ds"] = D.d.astype(str).str[:4] + "-" + D.d.astype(str).str[4:6] + "-" + D.d.astype(str).str[6:8]
        lo, hi = S5.SPAN[k]; files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}
        assert files and not any(d.startswith("2021") for d in files) and max(files) <= "2023-12-29"; C.FILES = files; qdays = sorted(set(files) - S5.HALF); qd[k] = len(qdays); cand = D[D.ds.isin(qdays)]
        with Pool(4) as p: res = [r for rs in p.map(S9.day, [(ds, sorted(g.t.astype(int))) for ds, g in cand.groupby("ds")], chunksize=4) for r in rs]
        P = cand.merge(pd.DataFrame(res).reindex(columns=["ds", "t"] + COLS), on=["ds", "t"], how="left", validate="1:1")
        for c in COLS:
            if c not in ("ITM_miss", "why"): P[c] = P[c].astype(float)
        P["p"] = k; P["busy_signals_all_days"] = len(D); allP.append(P); print(k, "busy signals", len(D), "on quote days", len(cand), "quote days", len(qdays))
    A = pd.concat(allP, ignore_index=True); A["y"] = A.d // 10000; A.to_csv(os.path.join(HERE, "hbc_trades_v1.csv"), index=False); out = dict(quote_days=qd, forms={})
    for nm, bar in (("U2", 2.0), ("U1", 1.0)):
        X = A[A.net >= bar - 1e-9]; x = X[np.isfinite(X.ITM)]; per = {k: cell(X[X.p == k]) for k in PER}; sc = H.score(x.ITM.to_numpy(), x.d.to_numpy())
        pos = all(per[k].get("priced", 0) > 0 and per[k]["ITM"] > 0 for k in PER); n15 = all(per[k].get("priced", 0) >= 15 for k in PER)
        word = "PASS" if (pos and n15 and sc >= 2.0) else "LEAN" if (pos and sc >= 1.0) else "FAIL"
        up = x[x.rem > 0]; dn = x[x.rem <= 0]
        out["forms"][nm] = dict(word=word, score=round(sc, 2), pooled=cell(X), days=int(x.d.nunique()), period=per, year={int(y): cell(g) for y, g in X.groupby("y")}, slot={int(s): cell(g) for s, g in X.groupby("t")},
                                by_move=dict(spy_up=dict(n=int(len(up)), ITM=round(float(up.ITM.mean()), 1) if len(up) else None), spy_down=dict(n=int(len(dn)), ITM=round(float(dn.ITM.mean()), 1) if len(dn) else None)))
        print(nm, word, json.dumps(out["forms"][nm]))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
