#!/usr/bin/env python3
"""PREREG_2026-12-09_dark-pool-index-on-real-calls_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dxo_train2_v1.py"""
import glob, json, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sfc_train2_v1 as C
import sfo_train2_v1 as O
import sfi_train2_v1 as I
import svs5_train2_v1 as S5
import dix2_train2_v1 as D2
RES = os.path.join(HERE, "dxo_result_v1.json"); ENT = {"12:30": 750, "09:35": 575}; COMM = C.COMM


def day(ds):
    stamps = sorted({t + j for t in ENT.values() for j in range(4)} | {955, 956, 957, 958}); Q = I.load("SPY", ds, stamps); r = dict(ds=ds)
    for en, t0 in ENT.items():
        lv = O.level(Q, t0)
        if lv is None: continue
        g = O.valid(Q[(Q.qm == t0) & (Q.cp == "C")])
        if not len(g): continue
        ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
        if abs(K - lv) >= 1.0: continue
        for sn, kk in (("ATM", K), ("ITM2", K - 2.0)):
            a = I.leg(Q, "C", kk, t0, COMM)
            if a.get("miss") != "entry": r[f"{en}|{sn}"] = a["at0"]; r[f"{en}|{sn}|usd"] = (a["at0"] / 100) * a["ask"] * 100
    return r


def cell(x):
    x = x[np.isfinite(x)]
    if len(x) < 20: return dict(n=int(len(x)))
    se = float(x.std(ddof=1) / np.sqrt(len(x))); return dict(n=int(len(x)), mean=round(float(x.mean()), 2), median=round(float(np.median(x)), 1), win=round(float((x > 0).mean() * 100)), t=round(float(x.mean() / se), 2), se=round(se, 2))


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    rk = D2.ranks(250); sig = pd.Series(rk.to_numpy()[:-1], index=rk.index.to_numpy()[1:])   # yesterday's rank, by today's date
    files = {}; span_of = {}
    for k, (lo, hi) in S5.SPAN.items():
        for f in glob.glob(os.path.join(os.path.expanduser("~"), "mm", "in", "opra_0dte", "*.parquet")):
            d = os.path.basename(f)[:10]
            if lo <= d <= hi: files[d] = f; span_of[d] = k
    di = np.array([int(d.replace("-", "")) for d in files]); HO.refuse(di, "dix calls"); assert HO.keep(di).all(); C.FILES.clear(); C.FILES.update(files)
    days = sorted(d for d in files if np.isfinite(sig.get(int(d.replace("-", "")), np.nan)))
    with Pool(4) as p: R = pd.DataFrame(p.map(day, days, chunksize=4))
    R["span"] = R.ds.map(span_of); R["rank"] = [float(sig[int(d.replace("-", ""))]) for d in R.ds]; R["high"] = R["rank"] >= 2 / 3; R["y"] = R.ds.str[:4]; out = {}
    for en in ENT:
        for sn in ("ATM", "ITM2"):
            col = f"{en}|{sn}"
            if col not in R: out[col] = dict(WORD="NO DATA"); continue
            Hh, Ot = R[R.high], R[~R.high]; h, o = cell(Hh[col].to_numpy(float)), cell(Ot[col].to_numpy(float)); per = {k: cell(Hh[Hh.span == k][col].to_numpy(float)) for k in S5.SPAN}
            z = (h["mean"] - o["mean"]) / np.hypot(h["se"], o["se"]); pos = [v.get("mean", -1) > 0 for v in per.values()]
            word = "PASS" if h["n"] >= 60 and all(pos) and h["t"] >= 2.5 and z >= 2 else "LEAN" if h["mean"] > 0 and sum(pos) >= 2 and h["t"] >= 1.5 and z > 0 else "FAIL"
            out[col] = dict(WORD=word, high=h, other=o, z_high_minus_other=round(float(z), 2), spans=per, years={y: cell(g[col].to_numpy(float)) for y, g in Hh.groupby("y")}, usd_per_contract_high=round(float(np.nanmean(Hh[col + "|usd"])), 1), usd_per_contract_other=round(float(np.nanmean(Ot[col + "|usd"])), 1))
    res = dict(days=int(len(R)), high_days=int(R.high.sum()), cells=out); json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(res["days"], res["high_days"])
    for k, v in out.items(): print(k, v)
