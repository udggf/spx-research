#!/usr/bin/env python3
"""PREREG_2026-12-08_last-half-hour-momentum_v1.md: SPY move to 15:30 -> 15:31-16:00, shares. Screening periods only. ONE run."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import svs_train2_v1 as V
import svs5_train2_v1 as S5
import svs8_train2_v1 as H
import hen_train2_v1 as E
RES = os.path.join(HERE, "lhm_result_v1.json"); assert not os.path.exists(RES); out = {}


def st(x, d):
    x = np.asarray(x, float)
    return dict(n=int(len(x)), mean=round(float(x.mean()), 2), sd=round(float(x.std()), 1), ratio=round(float(x.mean() / x.std()), 3), right=round(float((x > 0).mean() * 100), 1), score=round(H.score(x, np.asarray(d)), 2)) if len(x) >= 20 else dict(n=int(len(x)))


for p, name in (("check", "2019-20"), ("build", "2022-23")):
    lo, hi = (int(s.replace("-", "")) for s in S5.SPAN[p]); assert lo >= 20190102 and hi <= 20231229; b = E.bars_of(V.PERIODS[p]).reset_index(); b = b[b.di <= hi]; g = b.pivot_table(index="di", columns="m", values="close", aggfunc="last")
    D = pd.DataFrame(dict(c930=g[930], c931=g[931], c960=g[960])).dropna(); D["prev"] = D.c960.shift(1); D["ret"] = D.c960.pct_change(); D["sd20"] = D.ret.rolling(20).std().shift(1); D = D.dropna(); D = D[D.index >= lo]
    D["r"] = D.c930 / D.prev - 1; D["out"] = np.sign(D.r) * (D.c960 / D.c931 - 1) * 68000; T = D[D.r.abs() > 0.75 * D.sd20]; yrs = (pd.Timestamp(str(D.index[-1])) - pd.Timestamp(str(D.index[0]))).days / 365.25
    o = dict(days=int(len(D)), signal_before_cost=st(T.out, T.index), signal_after_cost_mean=round(float(T.out.mean() - 9), 2), every_day_before_cost=st(D.out, D.index), trades_a_year=round(len(T) / yrs), up=st(T.out[T.r > 0], T.index[T.r > 0]), down=st(T.out[T.r < 0], T.index[T.r < 0]), by_year={int(y): (int(len(v)), round(float(v.mean()), 1)) for y, v in T.out.groupby(T.index // 10000)},
             big_move=st(T.out[T.r.abs() > 1.5 * T.sd20], T.index[T.r.abs() > 1.5 * T.sd20]))
    out[name] = o; print(name, json.dumps(o))
ok = all(out[n]["signal_before_cost"]["mean"] > 0 and out[n]["signal_before_cost"]["ratio"] >= 0.10 for n in out); out["WORD"] = "GOES ON" if ok else "CLOSED"; print(out["WORD"]); json.dump(out, open(RES, "w"), indent=1); os.chmod(RES, 0o444)
