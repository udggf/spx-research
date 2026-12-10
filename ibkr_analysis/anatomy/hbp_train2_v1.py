#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-busy-calm-sell-puts_v1.md: busy-hour sell (net <= -3) as single SPY same-day puts, calm uptrend vs the rest. ONE run."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import hbc_train2_v1 as B
import hbr_train2_v1 as Rg
RES = os.path.join(HERE, "hbp_result_v1.json"); PER = ("early", "check", "build"); COMM = C.COMM; IN = Rg.IN
COLS = ["ITM", "ITM_at0", "ITM_usd", "ITM_ask", "ITM_spread", "ITM_miss", "ATM", "why"]


def day(job):
    d, t0s = job; Q = I.load("SPY", d, sorted({s for t0 in t0s for s in (t0, t0 + 1, t0 + 2, t0 + 3, t0 + 61, t0 + 62, t0 + 63, t0 + 64)})); out = []
    for t0 in t0s:
        r = dict(ds=d, t=t0, why=None); out.append(r); lv = O.level(Q, t0)
        if lv is None: r["why"] = "no_level"; continue
        g = O.valid(Q[(Q.qm == t0) & (Q.cp == "P")])
        if not len(g): r["why"] = "no_atm_quote"; continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
        if abs(K - lv) >= 1.0: r["why"] = "atm_strike_not_next_to_level"; continue
        for nm, k in (("ATM", K), ("ITM", K + 2.0)):
            gg = Q[(Q.cp == "P") & (Q.K == k)]; e = O.valid(gg[gg.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable"); x = gg[(gg.qm >= t0 + 61) & (gg.qm <= t0 + 64)].sort_values("qm", kind="stable")
            if not len(e): r[nm + "_miss"] = "entry"; continue
            a = float(e.ask.iloc[0]); r[nm + "_ask"] = a; r[nm + "_spread"] = float((a - e.bid.iloc[0]) / a * 100)
            if not len(x): r[nm + "_miss"] = "exit"; r[nm + "_at0"] = (0.0 - a - COMM) / a * 100; continue
            b = float(x.bid.iloc[0]); b = b if b > 0 else 0.0
            r[nm] = (b - a - COMM) / a * 100; r[nm + "_at0"] = r[nm]; r[nm + "_usd"] = (b - a - COMM) * 100
    return out


def cell(X):
    o = B.cell(X.assign(rem=-X.rem)); return o


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; allP = []
    sp = pd.read_csv(os.path.join(IN, "spy_daily_to2023.csv")); sp["di"] = Rg.di_of(sp["date"]); sp = sp.sort_values("di"); sp["rel"] = sp.close / sp.close.rolling(200, min_periods=200).mean()
    vx = pd.read_csv(os.path.join(IN, "cboe_vix_daily_pre20251103.csv")); vx.columns = [c.lower() for c in vx.columns]; vx["di"] = Rg.di_of(vx["date"]); vx = vx.sort_values("di")
    for k in PER:
        D, F, Vd = H.load(*V.PERIODS[k]); D = D.copy(); D["net"] = sum(np.where(Vd[v] == 1, WU[v], np.where(Vd[v] == -1, -WD[v], 0.0)) for v in H.ALL); D = D[(D.net <= -3 + 1e-9) & (D.d <= 20231229)].reset_index(drop=True)
        D["rv60"] = B.rv60_of(k, D); D = D[D.rv60 > D.t.map(lambda s: B.CUT[s][1])].reset_index(drop=True); D["ds"] = D.d.astype(str).str[:4] + "-" + D.d.astype(str).str[4:6] + "-" + D.d.astype(str).str[6:8]
        D["rel"] = Rg.prior_flag(D.d.to_numpy(), sp.di.to_numpy(), sp.rel.to_numpy()); D["vix"] = Rg.prior_flag(D.d.to_numpy(), vx.di.to_numpy(), vx["close"].to_numpy(float)); D["calm"] = (D.rel > 1) & (D.vix <= 20)
        lo, hi = S5.SPAN[k]; files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}
        assert files and not any(d.startswith("2021") for d in files) and max(files) <= "2023-12-29"; C.FILES = files; qdays = sorted(set(files) - S5.HALF); cand = D[D.ds.isin(qdays)]
        with Pool(4) as p: res = [r for rs in p.map(day, [(ds, sorted(g.t.astype(int))) for ds, g in cand.groupby("ds")], chunksize=4) for r in rs]
        P = cand.merge(pd.DataFrame(res).reindex(columns=["ds", "t"] + COLS), on=["ds", "t"], how="left", validate="1:1")
        for c in COLS:
            if c not in ("ITM_miss", "why"): P[c] = P[c].astype(float)
        P["p"] = k; allP.append(P); print(k, "busy sells", len(D), "on quote days", len(cand), "calm", int(cand.calm.sum()))
    A = pd.concat(allP, ignore_index=True); A["y"] = A.d // 10000; A.to_csv(os.path.join(HERE, "hbp_trades_v1.csv"), index=False); out = {}
    for nm, X in (("calm uptrend", A[A.calm]), ("the rest", A[~A.calm])):
        x = X[np.isfinite(X.ITM)]; per = {k: cell(X[X.p == k]) for k in PER}; sc = H.score(x.ITM.to_numpy(), x.d.to_numpy()); pos = all(per[k].get("priced", 0) > 0 and per[k]["ITM"] > 0 for k in PER)
        word = "HOLDS" if (pos and sc >= 2.0) else "WEAK" if (pos and sc >= 1.0) else "DOES NOT PAY"; dn = x[x.rem < 0]; up = x[x.rem >= 0]
        out[nm] = dict(word=word, score=round(sc, 2), pooled=cell(X), days=int(x.d.nunique()), period=per, year={int(y): cell(g) for y, g in X.groupby("y")}, slot={int(s): cell(g) for s, g in X.groupby("t")},
                       by_move=dict(spy_down=dict(n=int(len(dn)), ITM=round(float(dn.ITM.mean()), 1) if len(dn) else None), spy_up=dict(n=int(len(up)), ITM=round(float(up.ITM.mean()), 1) if len(up) else None)))
        print(nm, word, json.dumps(out[nm]))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
