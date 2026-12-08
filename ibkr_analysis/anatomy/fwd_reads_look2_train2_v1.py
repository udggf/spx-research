#!/usr/bin/env python3
"""Forward paper readings, the description lines added on 8 Dec 2026 (additions 2 and 3 of PREREG_2026-12-08_card-v3-simple-and-forward-reads_v1.md). Reads stored rows only; writes nothing.
 - R1 (RSI-down sell) and R3 (v3 SELL) split by the prior session's VIX close: above 20 / 20 or below.
 - R1c: the first RSI-down busy signal of each day, sold at the close of t+1 and bought back (i) at t+61, (ii) at the 15:55 close; each split the same way. Early-close days left out of R1c.
Shares, 9c. Description only: no verdict is written here; the verdicts of R1-R3 stay in fwd_reads_look_train2_v1.py. Figures appear only once the whole reading has 15 trades.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore fwd_reads_look2_train2_v1.py [selftest]"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); COST = 9.0; FIRST, FULL = 15, 45; START = 20261208
UP = ("G2 contraction-day breakout", "F4 short stretch, daily far side", "N1 NEW0 1-hour turns high", "F3 solid candle through mid"); N2 = "N2 RSI 1-hour turns low"


def score(x, d):
    x = np.asarray(x, float); m = x.mean(); s = pd.Series(x - m).groupby(np.asarray(d)).sum(); q = float(np.sqrt((s ** 2).sum()) / len(x)); return float(m / q) if q > 0 else None


def prior_vix(days, V):
    """the last published close strictly before each day (V: columns di, close, sorted)"""
    j = np.searchsorted(V.di.to_numpy(), np.asarray(days), side="left") - 1; c = V.close.to_numpy(float); return np.where(j >= 0, c[np.clip(j, 0, len(c) - 1)], np.nan)


def cell(y, d):
    y = np.asarray(y, float); o = dict(n=int(len(y)))
    if len(y): o.update(after_cost_c=round(float(y.mean()), 1), right_pct=round(float((y > -COST).mean() * 100)))
    if len(y) >= 20: s = score(y, d); o["score"] = round(s, 2) if s is not None else None
    return o


def build(A, V, B):
    """A: stored busy rows (d, t, entry, move_c, early_close, vote columns); V: VIX closes; B: minute bars (d, m, close)"""
    A = A.sort_values(["d", "t"]).reset_index(drop=True); A["vix"] = prior_vix(A.d.to_numpy(), V); A["hi"] = A.vix > 20; ups = sum((A[k] == 1).astype(int) for k in UP); n2 = A[N2] == -1; out = {}
    for nm, m in (("R1 RSI-down sell", n2), ("R3 v3 SELL", n2 & (ups == 0))):
        X = A[m]; n = len(X); o = dict(trades=int(n), vix_above_20=int(X.hi.sum()), vix_20_or_below=int((~X.hi & np.isfinite(X.vix)).sum()), no_vix=int((~np.isfinite(X.vix)).sum()))
        if n >= FIRST:
            X = X.head(FULL if n >= FULL else FIRST); o["read_on_first"] = int(len(X))
            for lab, g in (("above 20", X[X.hi]), ("20 or below", X[~X.hi & np.isfinite(X.vix)])): o[lab] = cell(-g.move_c.to_numpy() - COST, g.d)
        else: o["figures_at"] = FIRST
        out[nm] = o
    px = dict(zip(zip(B.d.astype(int), B.m.astype(int)), B.close.astype(float))); F = A[n2 & (A.early_close != 1)].drop_duplicates("d").copy(); F["c955"] = [px.get((int(d), 955), np.nan) for d in F.d]; F = F[np.isfinite(F.c955) & np.isfinite(F.entry)]
    F["close_c"] = (F.c955 / F.entry - 1.0) * 68000.0; n = len(F); o = dict(first_signals=int(n), vix_above_20=int(F.hi.sum()), vix_20_or_below=int((~F.hi & np.isfinite(F.vix)).sum()))
    if n >= FIRST:
        X = F.head(FULL if n >= FULL else FIRST); o["read_on_first"] = int(len(X))
        for lab, g in (("above 20", X[X.hi]), ("20 or below", X[~X.hi & np.isfinite(X.vix)])):
            o[lab] = dict(at_60_min=cell(-g.move_c.to_numpy() - COST, g.d), at_the_close=cell(-g.close_c.to_numpy() - COST, g.d), close_minus_60_c=round(float((g.move_c - g.close_c).mean()), 1) if len(g) else None)
        if n >= FULL:
            a, b = o["above 20"], o["20 or below"]; ok = a["at_60_min"]["n"] >= 10 and b["at_60_min"]["n"] >= 10
            o["HYPOTHESIS"] = "not enough signals in one half" if not ok else "AS WRITTEN" if (a["at_the_close"]["after_cost_c"] > a["at_60_min"]["after_cost_c"] > 0 and b["at_the_close"]["after_cost_c"] <= b["at_60_min"]["after_cost_c"]) else "NOT AS WRITTEN: the sell-off explanation is withdrawn"
    else: o["figures_at"] = FIRST
    out["R1c first signal, 60 min and close"] = o; return out


def selftest():
    rng = np.random.default_rng(3); days = [20300102 + i for i in range(25)] + [20300201 + i for i in range(25)]; rows = []
    for i, d in enumerate(days):
        for t in (695, 815): rows.append({"d": d, "t": t, "entry": 500.0, "move_c": (-100.0 if i < 25 else 20.0) + rng.normal(0, 5), "early_close": 0, N2: -1, **{k: (1 if (t == 815 and k == UP[0]) else 0) for k in UP}})
    A = pd.DataFrame(rows); V = pd.DataFrame(dict(di=[20300101] + days, close=[30.0] + [30.0 if i < 24 else 12.0 for i in range(len(days))])); B = pd.DataFrame(dict(d=days, m=955, close=[497.0 if i < 25 else 500.5 for i in range(len(days))]))
    assert list(prior_vix([20300102, 20300103], V)) == [30.0, 30.0] and np.isnan(prior_vix([20290101], V)[0])
    o = build(A, V, B); r1, r3, c = o["R1 RSI-down sell"], o["R3 v3 SELL"], o["R1c first signal, 60 min and close"]
    assert r1["trades"] == 100 and r1["read_on_first"] == 45 and r3["trades"] == 50 and c["first_signals"] == 50 and c["read_on_first"] == 45, (r1, r3, c)
    assert c["above 20"]["at_60_min"]["n"] == 25 and c["20 or below"]["at_60_min"]["n"] == 20 and abs(c["above 20"]["at_the_close"]["after_cost_c"] - (408.0 - 9.0)) < 0.01 and c["HYPOTHESIS"] == "AS WRITTEN", c
    o2 = build(A.head(20), V, B); assert "figures_at" in o2["R1c first signal, 60 min and close"] and "above 20" not in o2["R1 RSI-down sell"] or o2["R1 RSI-down sell"]["trades"] >= FIRST
    assert "figures_at" in build(A.head(10), V, B)["R1 RSI-down sell"]; print("SELFTEST PASS")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "selftest": selftest(); sys.exit(0)
    hc, hb = os.path.join(HERE, "hc_fwd", "hc_decisions.csv"), os.path.join(HERE, "hb_fwd", "hb_decisions.csv")
    if not (os.path.exists(hc) and os.path.exists(hb)): raise SystemExit("no stored forward rows yet")
    C = pd.read_csv(hc); Bz = pd.read_csv(hb)[["d", "t", "busy", "rv60"]]; A = C.merge(Bz, on=["d", "t"], how="inner", validate="1:1"); A = A[(A.d >= START) & (A.busy == 1) & np.isfinite(A.move_c)]; A = A[~((A.early_close == 1) & (A.t + 61 > 780))]
    v = pd.read_csv(os.path.join(HERE, "a17_fwd", "VIX_History_fwd.csv")); k = pd.to_datetime(v["DATE"], format="%m/%d/%Y"); V = pd.DataFrame(dict(di=(k.dt.year * 10000 + k.dt.month * 100 + k.dt.day).astype(int), close=v["CLOSE"].astype(float))).sort_values("di").drop_duplicates("di")
    b = pd.read_parquet(os.path.join(HERE, "a17_fwd", "yahoo_SPY_1m.parquet"), columns=["date", "m", "close"]); B = pd.DataFrame(dict(d=b["date"].str.replace("-", "").astype(int), m=b["m"].astype(int), close=b["close"].astype(float)))
    print(json.dumps(build(A, V, B), indent=1))
