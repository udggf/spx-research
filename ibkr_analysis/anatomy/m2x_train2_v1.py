#!/usr/bin/env python3
"""PREREG_2026-12-08_m2-table-exit-on-filed-signals_v1.md: table exit fitted on trades to 2020, applied from 2022. ONE run."""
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
RES = os.path.join(HERE, "m2x_result_v1.json"); GB = [-1e9, -30, -15, -5, 5, 15, 30, 1e9]; TB = [0, 15, 30, 45, 1e9]


def px(job):
    inst, ds, cp, t0s = job; out = []; sg = 1 if cp == "C" else -1; X0 = {t0: (t0 + 61 if inst == "SPY" else min(t0 + 61, 955)) for t0 in t0s}
    Q = I.load(inst, ds, sorted({m for t0 in t0s for m in range(t0, X0[t0] + 4)}))
    for t0 in t0s:
        lv = O.level(Q, t0)
        if lv is None: continue
        g = O.valid(Q[(Q.qm == t0) & (Q.cp == cp)])
        if not len(g): continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
        if inst == "SPY":
            if abs(K - lv) >= 1.0: continue
            k = K - sg * 2.0
        else: k = float(ks[int(np.argmin(np.abs(ks - lv * (1 - sg * 0.005))))])
        gg = Q[(Q.cp == cp) & (Q.K == k)]; e = O.valid(gg[gg.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")
        if not len(e): continue
        a = float(e.ask.iloc[0]); m_in = int(e.qm.iloc[0]); x = gg[(gg.qm >= X0[t0]) & (gg.qm <= X0[t0] + 3)].sort_values("qm", kind="stable")
        if not len(x): continue
        bx = max(float(x.bid.iloc[0]), 0.0); v = O.valid(gg[(gg.qm > m_in) & (gg.qm < X0[t0])]).sort_values("qm", kind="stable")
        out.append(dict(inst=inst, ds=ds, t=t0, cp=cp, a=a, bx=bx, x0=X0[t0], path=[(int(m), float(b)) for m, b in zip(v.qm, v.bid) if b > 0]))
    return out


def st(x, d):
    x = np.asarray(x, float); d = np.asarray(d)
    return dict(n=int(len(x)), mean=round(float(x.mean()), 2), score=round(H.score(x, d), 2) if len(x) >= 20 else None, win=round(float((x > 0).mean() * 100), 1)) if len(x) else dict(n=0)


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"; T = pd.read_csv(os.path.join(HERE, "bho_trades_v1.csv"))[["d", "t", "ds", "inst", "cp", "ITM_filed"]]; HO.refuse(T.d.to_numpy(), "m2 table exit"); files = {}
    for p in ("early", "check", "build"):
        lo, hi = S5.SPAN[p]; files.update({os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi})
    assert files and not any(d.startswith("2021") for d in files); C.FILES = files
    with Pool(4) as pool: R = [r for rs in pool.map(px, [(inst, ds, cp, sorted(g.t.astype(int))) for (inst, ds, cp), g in T.groupby(["inst", "ds", "cp"])], chunksize=4) for r in rs]
    comm = lambda r: C.COMM if r["inst"] == "SPY" else O.COMM   # noqa: E731
    for r in R: r["hold"] = (r["bx"] - r["a"] - comm(r)) / r["a"] * 100
    chk = pd.DataFrame([{k: r[k] for k in ("inst", "ds", "t", "cp", "hold")} for r in R]).merge(T, on=["inst", "ds", "t", "cp"]); par = dict(n=int(len(chk)), of=int(len(T)), max_abs_diff=float(np.abs(chk.hold - chk.ITM_filed).max())); print("parity", par); assert par["max_abs_diff"] < 1e-6
    fit = [r for r in R if r["ds"] <= "2020-12-31"]; app = [r for r in R if r["ds"] >= "2022-01-01"]; rows = []
    for r in fit:
        for m, b in r["path"]: rows.append((np.digitize(r["x0"] - m, TB) - 1, np.digitize((b - r["a"]) / r["a"] * 100, GB) - 1, (r["bx"] - b) / r["a"] * 100))
    F = pd.DataFrame(rows, columns=["tb", "gb", "fut"]); tab = F.groupby(["tb", "gb"]).fut.agg(["mean", "size"]); sell = {k for k, v in tab.iterrows() if v["size"] >= 30 and v["mean"] <= -2.0}
    print("table (minutes-left bin, gain bin): mean further change, rows"); print(tab.round(2).to_string()); print("sell cells", sorted(sell)); res = []
    for r in app:
        o = dict(inst=r["inst"], ds=r["ds"], cp=r["cp"], hold=r["hold"], m2=r["hold"], sold=False)
        for m, b in r["path"]:
            cell = (int(np.digitize(r["x0"] - m, TB) - 1), int(np.digitize((b - r["a"]) / r["a"] * 100, GB) - 1))
            if cell in sell: o.update(m2=(b - r["a"] - comm(r)) / r["a"] * 100, sold=True, cell=str(cell), after=(r["bx"] - b) / r["a"] * 100); break
        res.append(o)
    A = pd.DataFrame(res); A["diff"] = A.m2 - A.hold
    def blk(X): return dict(trades=int(len(X)), early_sales=int(X.sold.sum()), hold=st(X.hold, X.ds), table_exit=st(X.m2, X.ds), paired=st(X["diff"], X.ds), after_the_sale=round(float(X.after[X.sold].mean()), 2) if X.sold.any() else None)
    out = dict(parity=par, fit_trades=len(fit), table={str(k): (round(float(v["mean"]), 2), int(v["size"])) for k, v in tab.iterrows()}, sell_cells=[str(s) for s in sorted(sell)], all=blk(A), calls=blk(A[A.cp == "C"]), puts=blk(A[A.cp == "P"]), by_cell={c: (int(len(v)), round(float(v.after.mean()), 2)) for c, v in A[A.sold].groupby("cell")} if A.sold.any() else {})
    a = out["all"]; ok = a["early_sales"] >= 50 and a["paired"]["mean"] > 0 and (a["paired"]["score"] or 0) >= 1.5 and out["calls"]["paired"].get("mean", -1) >= 0 and out["puts"]["paired"].get("mean", -1) >= 0; out["WORD"] = "BETTER EXIT" if ok else "NOT BETTER"
    for k in ("WORD", "all", "calls", "puts", "by_cell"): print(k, json.dumps(out[k]))
    json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
