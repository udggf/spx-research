#!/usr/bin/env python3
"""PREREG_2026-12-08_open-buy-new0-turn-last-three-premarket-candles_v1.md. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore pmo2_train2_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sft_train2_v1 as S
import svs_train2_v1 as V
import svs8_train2_v1 as H
import ag_a12_prep_train2_v1 as A12
G = S.G; RES = os.path.join(HERE, "pmo2_result_v1.json"); PER = ("check", "build"); COST = 9.0; YRS = 5.83
F = json.load(open(os.path.join(HERE, "pmo_result_v1.json")))["cuts"]; CUT, CRV = float(F["new0"]), float(F["busy"])


def cell(X, col="rem"):
    X = X[np.isfinite(X[col])]; n = len(X)
    if not n: return dict(n=0)
    y = X[col].to_numpy() - COST; return dict(n=int(n), a_year=round(n / YRS, 1), after=round(float(y.mean()), 1), right=round(float((X[col] > 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


def days_of(p):
    """as pmo_train2_v1.days_of, with NEW0 at the three candles before the last one"""
    kind, lo, hi, m0, m1, blo = V.PERIODS[p]; assert not kind
    fs = [f for f in sorted(glob.glob(os.path.join(G["MM"], "in", "moomoo", "1m", "SPY", "*.parquet"))) if m0 <= os.path.basename(f)[:7] <= m1]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close"]) for f in fs], ignore_index=True); ts = pd.to_datetime(raw["time_key"].astype(str))
    raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
    raw = raw[(raw.di >= blo) & (raw.di <= hi) & (raw.m >= 271) & (raw.m <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True); HO.refuse(raw.di.to_numpy(), "pre-market hourly candles")
    full = raw[raw.m >= 571].groupby("di").m.size(); raw = raw[raw.di.isin(full[full >= 180].index)]
    raw["b"] = np.where(raw.m <= 570, (raw.m - 271) // 60 - 5, (raw.m - 541) // 60)
    hb = raw.groupby(["di", "b"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("m", "size")).reset_index()
    hb = hb[(hb.b >= 0) | (hb.n >= 30)].reset_index(drop=True); h_, l_, c_ = (hb[k].to_numpy(np.float64) for k in ("h", "l", "c"))
    hb["n0"] = np.asarray(A12.calc_new0(h_, l_, c_), float); hb["pos"] = np.arange(len(hb))
    for k in (1, 2, 3): hb["n0_%d" % k] = hb.n0.shift(k)
    L = hb[(hb.b == -1) & (hb.pos >= 40)].rename(columns=dict(di="d")).copy()
    px = raw.set_index(["di", "m"])["close"]; at = lambda mm: px.reindex(pd.MultiIndex.from_arrays([L.d.to_numpy(), np.full(len(L), mm)])).to_numpy()   # noqa: E731
    L["rem"] = (at(631) / at(571) - 1.0) * 68000.0; L["rem5"] = (at(636) / at(576) - 1.0) * 68000.0
    Cc = raw[(raw.m >= 510) & (raw.m <= 570)].pivot(index="di", columns="m", values="close").reindex(index=L.d.to_numpy(), columns=range(510, 571)).to_numpy(float); lr = np.diff(np.log(Cc), axis=1)
    L["rv"] = np.where(np.isfinite(lr).sum(axis=1) >= 50, np.sqrt(np.nansum(lr ** 2, axis=1)), np.nan); L = L[(L.d >= lo) & (L.d <= hi)].copy(); L["p"] = p; return L[["d", "p", "n0", "n0_1", "n0_2", "n0_3", "rem", "rem5", "rv"]]


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    A = pd.concat([days_of(p) for p in PER], ignore_index=True); HO.refuse(A.d.to_numpy(), "open buy"); A["y"] = A.d // 10000; on = A.n0 > CUT
    A["when"] = np.where(~on, "", np.where(A.n0_1 <= CUT, "last", np.where(A.n0_2 <= CUT, "second last", np.where(A.n0_3 <= CUT, "third last", "")))); A["sig"] = A.when != ""; A["old"] = A.when == "last"
    X = A[A.sig]; per = {p: cell(X[X.p == p]) for p in PER}; c = cell(X); new = X[~X.old]; cn = cell(new); rng = np.random.default_rng(8); y = A.rem.to_numpy(); yr = A.y.to_numpy(); obs = float(new.rem.mean()) if len(new) else np.nan
    pools = [(np.flatnonzero((yr == v) & np.isfinite(y)), int((new.y == v).sum())) for v in np.unique(yr)]; ge = 0
    for _ in range(10000): ge += np.concatenate([y[rng.choice(ii, k, replace=False)] for ii, k in pools if k]).mean() >= obs - 1e-12
    p_new = ge / 10000; pos = all(per[p].get("n", 0) > 0 and per[p]["after"] > 0 for p in PER); sc = c.get("score") or 0.0; newpos = cn.get("n", 0) > 0 and cn["after"] > 0
    word = "TOO FEW" if c.get("n", 0) < 40 else "ADDS" if (c["n"] >= 60 and pos and sc >= 2.0 and newpos and p_new <= 0.05) else "LEANS" if (pos and sc >= 1.0 and newpos) else "NO"
    out = dict(WORD=word, cut=CUT, all=c, period=per, new_trades=cn, new_trades_p=round(p_new, 4), new_period={p: cell(new[new.p == p]) for p in PER}, old_24=cell(X[X.old]), by_candle={w: cell(X[X.when == w]) for w in ("last", "second last", "third last")},
               year={int(v): cell(g) for v, g in X.groupby("y")}, busy_premarket=cell(X[X.rv > CRV]), entry_5_min_later=cell(X, "rem5"), every_day=cell(A))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    for k, v in out.items(): print(k, v)
