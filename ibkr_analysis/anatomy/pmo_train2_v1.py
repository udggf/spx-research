#!/usr/bin/env python3
"""PREREG_2026-12-08_open-trade-from-premarket-hourly-candles_v1.md: a trade at the 09:30 open read from pre-market hourly candles. ONE run.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore pmo_train2_v1.py"""
import glob, json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import sft_train2_v1 as S
import svs_train2_v1 as V
import svs8_train2_v1 as H
import ag_a12_prep_train2_v1 as A12
G = S.G; RES = os.path.join(HERE, "pmo_result_v1.json"); PER = ("check", "build"); COST = 9.0; SCREEN = ((20190102, 20201222), (20220110, 20231229)); YRS = 5.83


def cell(X, sign=1.0, col="rem"):
    X = X[np.isfinite(X[col])]; n = len(X)
    if not n: return dict(n=0)
    y = sign * X[col].to_numpy() - COST; return dict(n=int(n), a_year=round(n / YRS, 1), after=round(float(y.mean()), 1), right=round(float((sign * X[col] > 0).mean() * 100)), score=round(H.score(y, X.d.to_numpy()), 2) if n >= 20 else None)


def days_of(p):
    kind, lo, hi, m0, m1, blo = V.PERIODS[p]; assert not kind
    fs = [f for f in sorted(glob.glob(os.path.join(G["MM"], "in", "moomoo", "1m", "SPY", "*.parquet"))) if m0 <= os.path.basename(f)[:7] <= m1]
    raw = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close"]) for f in fs], ignore_index=True); ts = pd.to_datetime(raw["time_key"].astype(str))
    raw["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); raw["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(np.int64)
    raw = raw[(raw.di >= blo) & (raw.di <= hi) & (raw.m >= 271) & (raw.m <= 960)].drop_duplicates(["di", "m"]).sort_values(["di", "m"]).reset_index(drop=True); HO.refuse(raw.di.to_numpy(), "pre-market hourly candles")
    full = raw[raw.m >= 571].groupby("di").m.size(); raw = raw[raw.di.isin(full[full >= 180].index)]                      # the builder's own day rule
    raw["b"] = np.where(raw.m <= 570, (raw.m - 271) // 60 - 5, (raw.m - 541) // 60)                                      # pre-market -5 .. -1, regular session 0 .. 6
    hb = raw.groupby(["di", "b"], sort=True).agg(o=("open", "first"), h=("high", "max"), l=("low", "min"), c=("close", "last"), n=("m", "size")).reset_index()
    hb = hb[(hb.b >= 0) | (hb.n >= 30)].reset_index(drop=True); h_, l_, c_ = (hb[k].to_numpy(np.float64) for k in ("h", "l", "c"))
    hb["n0"] = np.asarray(A12.calc_new0(h_, l_, c_), float); hb["rsi"] = np.asarray(A12.calc_rsi(c_, 14), float); hb["n0_prev"] = hb.n0.shift(1); hb["rsi_prev"] = hb.rsi.shift(1); hb["pos"] = np.arange(len(hb))
    L = hb[(hb.b == -1) & (hb.pos >= 40)].rename(columns=dict(di="d")).copy(); L["body"] = (L.c - L.o) / np.maximum(L.h - L.l, 1e-9)
    px = raw.set_index(["di", "m"])["close"]; at = lambda mm: px.reindex(pd.MultiIndex.from_arrays([L.d.to_numpy(), np.full(len(L), mm)])).to_numpy()   # noqa: E731
    L["rem"] = (at(631) / at(571) - 1.0) * 68000.0; L["rem5"] = (at(636) / at(576) - 1.0) * 68000.0
    Cc = raw[(raw.m >= 510) & (raw.m <= 570)].pivot(index="di", columns="m", values="close").reindex(index=L.d.to_numpy(), columns=range(510, 571)).to_numpy(float); lr = np.diff(np.log(Cc), axis=1)
    L["rv"] = np.where(np.isfinite(lr).sum(axis=1) >= 50, np.sqrt(np.nansum(lr ** 2, axis=1)), np.nan); L = L[(L.d >= lo) & (L.d <= hi)].copy(); L["p"] = p; return L[["d", "p", "o", "c", "body", "n0", "n0_prev", "rsi", "rsi_prev", "rem", "rem5", "rv"]]


if __name__ == "__main__":
    assert not os.path.exists(RES), "run already"
    A = pd.concat([days_of(p) for p in PER], ignore_index=True); HO.refuse(A.d.to_numpy(), "open trade"); A["y"] = A.d // 10000; b = A[A.p == "build"]
    c_n0 = float(np.quantile(b.n0[np.isfinite(b.n0)], 2 / 3)); c_rsi = float(np.quantile(b.rsi[np.isfinite(b.rsi)], 1 / 3)); scr = np.zeros(len(A), bool)
    for lo, hi in SCREEN: scr |= ((A.d >= lo) & (A.d <= hi)).to_numpy()
    c_rv = float(np.quantile(A.rv[scr & np.isfinite(A.rv).to_numpy()], 2 / 3)); A["busy"] = A.rv > c_rv
    A["buy"] = (A.n0 > c_n0) & (A.n0_prev <= c_n0); A["sell"] = (A.rsi < c_rsi) & (A.rsi_prev >= c_rsi)

    def word(c, per):
        pos = all(per[p].get("n", 0) > 0 and per[p]["after"] > 0 for p in PER); sc = c.get("score") or 0.0
        return "TOO FEW" if c.get("n", 0) < 40 else "ADDS" if (pos and c["n"] >= 60 and sc >= 2.0) else "LEANS" if (pos and sc >= 1.0) else "NO"
    out = dict(days=int(len(A)), days_with_return=int(np.isfinite(A.rem).sum()), cuts=dict(new0=c_n0, rsi=c_rsi, busy=c_rv), baseline=dict(every_day_buy=cell(A), every_busy_day_buy=cell(A[A.busy]), every_day_sell=cell(A, -1.0), every_busy_day_sell=cell(A[A.busy], -1.0)))
    for nm, col, sg in (("BUY (NEW0 turns high on the pre-market candle)", "buy", 1.0), ("SELL (RSI turns low on the pre-market candle)", "sell", -1.0)):
        X = A[A[col] & A.busy]; per = {p: cell(X[X.p == p], sg) for p in PER}; c = cell(X, sg); st = A[(A.n0 > c_n0)] if col == "buy" else A[(A.rsi < c_rsi)]
        out[nm] = dict(WORD=word(c, per), main=c, period=per, year={int(y): cell(g, sg) for y, g in X.groupby("y")}, no_busy_condition=cell(A[A[col]], sg), no_busy_period={p: cell(A[A[col] & (A.p == p)], sg) for p in PER},
                       entry_5_min_later=cell(X, sg, "rem5"), state_without_turn=cell(st, sg), state_without_turn_busy=cell(st[st.busy], sg))
        print(nm, out[nm]["WORD"], c, per); print("   year", out[nm]["year"]); print("   no busy", out[nm]["no_busy_condition"], out[nm]["no_busy_period"], "| +5 min", out[nm]["entry_5_min_later"], "| state", out[nm]["state_without_turn"], "state busy", out[nm]["state_without_turn_busy"])
    up, dn = A[A.c > A.o], A[A.c < A.o]
    out["premarket_candle_itself"] = dict(up_then_buy=cell(up), down_then_buy=cell(dn), solid_up_then_buy=cell(A[A.body >= 0.6]), solid_down_then_buy=cell(A[A.body <= -0.6]), solid_down_then_sell=cell(A[A.body <= -0.6], -1.0),
                                          busy_solid_up_then_buy=cell(A[A.busy & (A.body >= 0.6)]), busy_solid_down_then_sell=cell(A[A.busy & (A.body <= -0.6)], -1.0))
    print("baseline", out["baseline"]); print("candle itself", out["premarket_candle_itself"]); print("cuts", out["cuts"], "days", out["days"], out["days_with_return"])
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
