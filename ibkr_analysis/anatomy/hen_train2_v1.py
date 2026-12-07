#!/usr/bin/env python3
"""PREREG_2026-12-08_hourly-entry_v1.md: the hourly card's entry, a resting bid on a dip (three variants) against buying at once. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hen_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import sfz_train2_v1 as Z
import sft_train2_v1 as S
import svs_train2_v1 as V
import svs4_train2_v1 as W
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
G = S.G; RES = os.path.join(HERE, "hen_result_v1.json"); VAR = dict(A=(0.0, 3), B=(0.0003, 5), C=(0.0006, 10)); COMM = C.COMM


def bars_of(args):
    kind, lo, hi, m0, m1, blo = args; old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z.NPZ[kind], Z.ROOT[kind]
    try: b = G["load_bars"](m0, m1, blo, hi)
    finally: G["OLD"], G["MM"] = old
    HO.refuse(b.di.to_numpy(), "entry test bars"); return b.set_index(["di", "m"])


def day(job):
    ds, rows = job; stamps = sorted({s for t0, fills in rows for s in [t0, t0 + 61, t0 + 62, t0 + 63, t0 + 64] + [m + j for m in fills.values() for j in range(3)]}); Q = I.load("SPY", ds, stamps); out = []
    for t0, fills in rows:
        r = dict(ds=ds, t=t0); out.append(r); lv = O.level(Q, t0)
        if lv is None: continue
        g = O.valid(Q[(Q.qm == t0) & (Q.cp == "C")])
        if not len(g): continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
        if abs(K - lv) >= 1.0: continue
        gg = Q[(Q.cp == "C") & (Q.K == K - 2.0)]; x = gg[(gg.qm >= t0 + 61) & (gg.qm <= t0 + 64)].sort_values("qm", kind="stable")
        for v, m in fills.items():
            e = O.valid(gg[gg.qm.isin([m, m + 1, m + 2])]).sort_values("qm", kind="stable")
            if not len(e) or not len(x): continue
            a = float(e.ask.iloc[0]); b = float(x.bid.iloc[0]); b = b if b > 0 else 0.0; r[v] = (b - a - COMM) / a * 100
    return out


if __name__ == "__main__":
    assert not os.path.exists(RES), "the entry test has been run"
    Fb0 = V.load(*V.PERIODS["build"])[1]
    for nm, (j, how, sg) in W.NEW.items():
        if how != "pos": q = np.quantile(Fb0[:, j][np.isfinite(Fb0[:, j])], [1 / 3, 2 / 3]); W.CUT[nm] = float(q[1] if how == "hi" else q[0])
    R8 = json.load(open(os.path.join(HERE, "svs8_result_v1.json"))); WU, WD = R8["weights_up"], R8["weights_down"]; R9 = json.load(open(os.path.join(HERE, "svs9_result_v1.json"))); out = {}; ok = {v: True for v in VAR}
    for k, args in V.PERIODS.items():
        D, F, Vd = H.load(*args); D = D.copy(); D["net"] = sum(np.where(Vd[v] == 1, WU[v], np.where(Vd[v] == -1, -WD[v], 0.0)) for v in H.ALL); T = D[D.net >= 3 - 1e-9].reset_index(drop=True)
        assert len(T) == R8["card"][k]["3 | all"]["n"], ("parity with the filed card failed", k)
        T["ds"] = T.d.astype(str).str[:4] + "-" + T.d.astype(str).str[4:6] + "-" + T.d.astype(str).str[6:8]; B = bars_of(args); d, t = T.d.to_numpy(), T.t.to_numpy(int)
        at = lambda col, mm: B[col].reindex(pd.MultiIndex.from_arrays([d, mm])).to_numpy(float)   # noqa: E731
        c0, cx = at("close", t), at("close", t + 61)
        for v, (x, N) in VAR.items():
            bid = c0 * (1 - x); fm = np.full(len(T), -1); 
            for j in range(N, 0, -1): hit = at("low", t + j) < bid; fm = np.where(hit, t + j, fm)
            T[v + "_m"] = fm; T[v + "_rem"] = np.where(fm > 0, (cx / bid - 1.0) * 68000.0, np.nan)
        lo, hi = S5.SPAN[k]; files = {os.path.basename(f)[:10]: f for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")) if lo <= os.path.basename(f)[:10] <= hi}
        assert files and not any(z.startswith("2021") for z in files) and max(files) <= "2023-12-29"; C.FILES = files; qdays = set(T.ds) & set(files) - S5.HALF; TQ = T[T.ds.isin(qdays)]; qy = R9["periods"][k]["years"]
        assert len(TQ) == R9["periods"][k]["ladder"]["3 | all"]["trades"], ("parity with the filed option run failed", k)
        jobs = [(ds, [(int(r.t), {v: int(getattr(r, v + "_m")) for v in VAR if getattr(r, v + "_m") > 0}) for r in g.itertuples()]) for ds, g in TQ.groupby("ds")]
        with Pool(4) as p: res = pd.DataFrame([r for rs in p.map(day, jobs, chunksize=4) for r in rs]).reindex(columns=["ds", "t"] + list(VAR))
        S9 = pd.read_csv(os.path.join(HERE, "svs9_trades_%s_v1.csv" % k), usecols=["d", "t", "ITM"]); T = T.merge(res.rename(columns={v: v + "_call" for v in VAR}), on=["ds", "t"], how="left").merge(S9, on=["d", "t"], how="left"); T["q"] = T.ds.isin(qdays)
        yrs = H.YEARS[k]; fz = T.rem - H.COST; cq = T[T.q & np.isfinite(T.ITM)]; o = dict(frozen=dict(n=int(len(T)), after_cost=round(float(fz.mean()), 1), money_a_year=round(float(fz.sum() / yrs)), call_n=int(len(cq)), call=round(float(cq.ITM.mean()), 2), call_sum_a_year=round(float(cq.ITM.sum() / qy))))
        for v in VAR:
            f = T[v + "_m"] > 0; dip = T[v + "_rem"][f] - H.COST; cf = cq[np.isfinite(cq[v + "_call"])]; cm = cq[~(cq[v + "_m"] > 0)]; up = T.rem > 0
            o[v] = dict(filled=int(f.sum()), filled_pct=round(float(f.mean() * 100)), after_cost=round(float(dip.mean()), 1), money_a_year=round(float(dip.sum() / yrs)), right=round(float((T[v + "_rem"][f] > 0).mean() * 100)),
                        filled_frozen_entry=round(float(fz[f].mean()), 1), missed_n=int((~f).sum()), missed_frozen_entry=round(float(fz[~f].mean()), 1) if (~f).sum() else None, missed_money_a_year=round(float(fz[~f].sum() / yrs)),
                        filled_pct_up_hours=round(float(f[up].mean() * 100)), filled_pct_down_hours=round(float(f[~up].mean() * 100)),
                        call_n=int(len(cf)), call=round(float(cf[v + "_call"].mean()), 2) if len(cf) else None, call_sum_a_year=round(float(cf[v + "_call"].sum() / qy)), call_same_trades_frozen=round(float(cf.ITM.mean()), 2) if len(cf) else None,
                        call_missed_n=int(len(cm)), call_missed_frozen=round(float(cm.ITM.mean()), 2) if len(cm) else None)
            ok[v] &= bool(o[v]["money_a_year"] >= o["frozen"]["money_a_year"] and o[v]["call_sum_a_year"] >= o["frozen"]["call_sum_a_year"] and o[v]["call"] is not None and o[v]["call"] > o["frozen"]["call"])
        out[k] = o; T.to_csv(os.path.join(HERE, "hen_trades_%s_v1.csv" % k), index=False); print("==", k, json.dumps(o["frozen"]), flush=True)
        for v in VAR: print("   ", v, json.dumps(o[v]), flush=True)
    out["verdict"] = {v: "PASS" if ok[v] else "FAIL" for v in VAR}; out["READING"] = "ENTRY ON A DIP WINS" if any(ok.values()) else "BUY AT ONCE STAYS"
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(out["verdict"], out["READING"])
