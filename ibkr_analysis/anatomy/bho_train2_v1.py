#!/usr/bin/env python3
"""PREREG_2026-12-08_busy-hour-signals-out-of-the-money_v1.md: filed busy-hour buy (calls) and RSI-down (puts) signals priced at the money and 1-3 steps out. Seen data, description. ONE run."""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
RES = os.path.join(HERE, "bho_result_v1.json"); PERS = ("2017-18", "2019-20", "2022-23", "2024-25"); STEPS = ("ITM", "ATM", "OTM1", "OTM2", "OTM3"); N = dict(ITM=-2, ATM=0, OTM1=1, OTM2=2, OTM3=3)


def px(job):
    inst, ds, cp, t0s = job; comm = C.COMM if inst == "SPY" else O.COMM; out = []; sg = 1 if cp == "C" else -1
    X0 = {t0: (t0 + 61 if inst == "SPY" else min(t0 + 61, 955)) for t0 in t0s}; Q = I.load(inst, ds, sorted({s for t0 in t0s for s in (t0, t0 + 1, t0 + 2, t0 + 3, X0[t0], X0[t0] + 1, X0[t0] + 2, X0[t0] + 3)}))
    for t0 in t0s:
        r = dict(inst=inst, ds=ds, t=t0, cp=cp); out.append(r); lv = O.level(Q, t0)
        if lv is None: continue
        g = O.valid(Q[(Q.qm == t0) & (Q.cp == cp)])
        if not len(g): continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
        if inst == "SPY" and abs(K - lv) >= 1.0: continue
        for nm in STEPS:
            n = N[nm]; k = K + sg * n * 1.0 if inst == "SPY" else float(ks[int(np.argmin(np.abs(ks - lv * (1 + sg * n * 0.0025))))])
            if inst != "SPY" and n and abs(k / lv - 1 - sg * n * 0.0025) > 0.00125: r[nm + "_why"] = "no strike"; continue
            gg = Q[(Q.cp == cp) & (Q.K == k)]; e = O.valid(gg[gg.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")
            if not len(e): r[nm + "_why"] = "no entry quote"; continue
            a = float(e.ask.iloc[0]); r[nm + "_ask"] = a; x = gg[(gg.qm >= X0[t0]) & (gg.qm <= X0[t0] + 3)].sort_values("qm", kind="stable")
            b = float(x.bid.iloc[0]) if len(x) else 0.0; b = b if b > 0 else 0.0; r[nm + "_at0"] = (b - a - comm) / a * 100
            if len(x): r[nm] = r[nm + "_at0"]
    return out


def st(x, d):
    x = np.asarray(x, float); d = np.asarray(d); ok = np.isfinite(x); x, d = x[ok], d[ok]
    if not len(x): return dict(n=0)
    return dict(n=int(len(x)), mean=round(float(x.mean()), 2), win=round(float((x > 0).mean() * 100)), median=round(float(np.median(x)), 1), score=round(H.score(x, d), 2) if len(x) >= 20 else None, x2_pct=round(float((x >= 100).mean() * 100), 1), x5_pct=round(float((x >= 400).mean() * 100), 1), best=round(float(x.max())), worst=round(float(x.min())))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    a = pd.read_csv(os.path.join(HERE, "hbq_trades_v1.csv")); a["inst"] = "SPY"; b = pd.read_csv(os.path.join(HERE, "hbs_trades_v1.csv")); b["inst"] = "SPX"; Cc = pd.concat([a[["d", "t", "ds", "inst", "ITM", "ATM"]], b[["d", "t", "ds", "inst", "ITM", "ATM"]]], ignore_index=True); Cc["cp"] = "C"
    Pp = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv"))[["d", "t", "ds", "inst", "ITM"]]; Pp["cp"] = "P"; T = pd.concat([Cc, Pp], ignore_index=True); HO.refuse(T.d.to_numpy(), "busy hour signals out of the money")
    y = T.d.astype(int) // 10000; T["per"] = np.where(y <= 2018, "2017-18", np.where(y <= 2020, "2019-20", np.where(y <= 2023, "2022-23", "2024-25"))); files = {}
    for p in ("early", "check", "build"):
        lo, hi = S5.SPAN[p]; files.update({os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi})
    assert files and not any(d.startswith("2021") for d in files) and max(files) <= "2023-12-29" and max(O.FILES) <= "2025-11-19"; C.FILES = files
    with Pool(4) as pool: R = pd.DataFrame([r for rs in pool.map(px, [(inst, ds, cp, sorted(g.t.astype(int))) for (inst, ds, cp), g in T.groupby(["inst", "ds", "cp"])], chunksize=4) for r in rs])
    for s in STEPS:
        for c in (s, s + "_at0", s + "_ask", s + "_why"):
            if c not in R: R[c] = np.nan
    M = T.merge(R, on=["inst", "ds", "t", "cp"], how="left", validate="1:1", suffixes=("_filed", "")); out = {}
    for cp, name in (("C", "busy-hour buy as calls"), ("P", "RSI-down as puts")):
        X = M[M.cp == cp]; fin = np.isfinite(X.ITM_filed); par = dict(filed=int(fin.sum()), repriced=int(np.isfinite(X.ITM).sum()), both=int((fin & np.isfinite(X.ITM)).sum()), max_abs_diff=float(np.abs(X.ITM[fin] - X.ITM_filed[fin]).max()))
        o = dict(parity_with_filed_ITM=par, signals=int(len(X))); base = st(X.ITM, X.d)
        for s in STEPS:
            q = st(X[s], X.d); q["at0"] = st(X[s + "_at0"], X.d).get("mean"); q["median_ask"] = round(float(X[s + "_ask"].median()), 2) if X[s + "_ask"].notna().any() else None; q["missing"] = X[s + "_why"].value_counts().to_dict(); q["period"] = {p: (lambda v: (v.get("n"), v.get("mean")))(st(X[s][X.per == p], X.d[X.per == p])) for p in PERS}
            q["by_inst"] = {i: (lambda v: (v.get("n"), v.get("mean"), v.get("score")))(st(X[s][X.inst == i], X.d[X.inst == i])) for i in ("SPY", "SPX")}
            if s != "ITM" and q["n"]:
                pos = sum(1 for p in PERS if (q["period"][p][0] or 0) >= 10 and q["period"][p][1] > 0); q["WORD"] = "CARRIES" if (q["mean"] > base["mean"] and (q["score"] or -9) >= (base["score"] or 9) and pos >= 3) else "NO BETTER"
            o[s] = q; print(name, s, json.dumps(q))
        print(name, "parity", par); out[name] = o
    M.to_csv(os.path.join(HERE, "bho_trades_v1.csv"), index=False); json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
