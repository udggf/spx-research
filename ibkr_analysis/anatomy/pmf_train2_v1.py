#!/usr/bin/env python3
"""PREREG_2026-12-08_open-fade-of-spent-premarket-run-other-funds_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore pmf_train2_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sft_train2_v1 as S
import svs_train2_v1 as V
import svs8_train2_v1 as H
import ag_a12_prep_train2_v1 as A12
G = S.G; RES = os.path.join(HERE, "pmf_result_v1.json"); PER = ("check", "build"); COST = 9.0; YRS = 5.83; FUNDS = ("QQQ", "IWM", "DIA")
CUT = float(json.load(open(os.path.join(HERE, "pmo_result_v1.json")))["cuts"]["new0"])


def cell(X):
    X = X[np.isfinite(X.rem)]; n = len(X)
    if not n: return dict(n=0)
    y = -X.rem.to_numpy() - COST; return dict(n=int(n), days=int(X.d.nunique()), a_year=round(n / YRS, 1), sold_after=round(float(y.mean()), 1), right=round(float((X.rem < 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


def days_of(sym, p):
    kind, lo, hi, m0, m1, blo = V.PERIODS[p]; assert not kind
    fs = [f for f in sorted(glob.glob(os.path.join(G["MM"], "in", "moomoo", "1m", sym, "*.parquet"))) if m0 <= os.path.basename(f)[:7] <= m1]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close"]) for f in fs], ignore_index=True); ts = pd.to_datetime(raw["time_key"].astype(str))
    raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
    raw = raw[(raw.di >= blo) & (raw.di <= hi) & (raw.m >= 271) & (raw.m <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True); HO.refuse(raw.di.to_numpy(), "pre-market candles " + sym)
    full = raw[raw.m >= 571].groupby("di").m.size(); raw = raw[raw.di.isin(full[full >= 180].index)]
    raw["b"] = np.where(raw.m <= 570, (raw.m - 271) // 60 - 5, (raw.m - 541) // 60)
    hb = raw.groupby(["di", "b"], sort=True).agg(h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("m", "size")).reset_index()
    hb = hb[(hb.b >= 0) | (hb.n >= 30)].reset_index(drop=True); hb["n0"] = np.asarray(A12.calc_new0(hb.h.to_numpy(np.float64), hb.l.to_numpy(np.float64), hb.c.to_numpy(np.float64)), float); hb["pos"] = np.arange(len(hb))
    for k in (1, 2, 3): hb["n0_%d" % k] = hb.n0.shift(k)
    L = hb[(hb.b == -1) & (hb.pos >= 40)].rename(columns=dict(di="d")).copy(); px = raw.set_index(["di", "m"])["close"]
    at = lambda mm: px.reindex(pd.MultiIndex.from_arrays([L.d.to_numpy(), np.full(len(L), mm)])).to_numpy()   # noqa: E731
    L["rem"] = (at(631) / at(571) - 1.0) * 68000.0; L = L[(L.d >= lo) & (L.d <= hi)].copy(); L["p"] = p; L["f"] = sym
    L["sig"] = (L.n0 > CUT) & (L.n0_1 > CUT) & ((L.n0_2 <= CUT) | (L.n0_3 <= CUT)); return L[["d", "p", "f", "rem", "sig"]]


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    spy = set(pd.concat([days_of("SPY", p) for p in PER]).query("sig").d.astype(int)); A = pd.concat([days_of(f, p) for f in FUNDS for p in PER], ignore_index=True); HO.refuse(A.d.to_numpy(), "open fade"); A["y"] = A.d // 10000
    X = A[A.sig]; out_ = X[~X.d.isin(spy)]; shared = X[X.d.isin(spy)]; per = {f: cell(X[X.f == f]) for f in FUNDS}; co = cell(out_); sc = co.get("score") or 0.0
    each = all(per[f].get("n", 0) > 0 and per[f]["sold_after"] > 0 for f in FUNDS)
    word = "CARRIES" if (each and co.get("n", 0) >= 40 and co["sold_after"] > 0 and sc >= 2.0) else "LEANS" if (co.get("n", 0) > 0 and co["sold_after"] > 0 and sc >= 1.0) else "NO"
    out = dict(WORD=word, spy_signal_days=len(spy), fund=per, fund_period={f: {p: cell(X[(X.f == f) & (X.p == p)]) for p in PER} for f in FUNDS}, outside_spy_days=co, outside_by_fund={f: cell(out_[out_.f == f]) for f in FUNDS},
               shared_with_spy_days=cell(shared), year={int(v): cell(g) for v, g in X.groupby("y")}, outside_year={int(v): cell(g) for v, g in out_.groupby("y")}, every_day_sold={f: cell(A[A.f == f]) for f in FUNDS})
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k, v in out.items(): print(k, v)
