#!/usr/bin/env python3
"""Forward paper readings R1-R3 (PREREG_2026-12-08_card-v3-simple-and-forward-reads_v1.md), read from the stored rows of the frozen recorders. Writes nothing to them.
R1: busy hour, N2 down -> sold. R2: card v3 BUY (a kept up vote, no kept down vote). R3: card v3 SELL (N2 down, no kept up vote). Shares, 9c.
A reading's figures are printed only once it has 15 trades; the verdict is on its first 45 trades and is written once to a read-only file.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore fwd_reads_look_train2_v1.py"""
import json, os, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); COST = 9.0; FIRST, VERDICT, BAR = 15, 45, 1.5; OUT = os.path.join(HERE, "fwd_reads")
UP = ("G2 contraction-day breakout", "F4 short stretch, daily far side", "N1 NEW0 1-hour turns high", "F3 solid candle through mid"); DOWN = ("N2 RSI 1-hour turns low", "N3 bigger chart turns stretched low", "N4 daily Bollinger turns low")


def score(x, d):
    x = np.asarray(x, float); m = x.mean(); s = pd.Series(x - m).groupby(np.asarray(d)).sum(); return float(m / (np.sqrt((s ** 2).sum()) / len(x)))


if __name__ == "__main__":
    hc, hb = os.path.join(HERE, "hc_fwd", "hc_decisions.csv"), os.path.join(HERE, "hb_fwd", "hb_decisions.csv")
    if not (os.path.exists(hc) and os.path.exists(hb)): raise SystemExit("no stored forward rows yet")
    C = pd.read_csv(hc); Bz = pd.read_csv(hb)[["d", "t", "busy", "rv60"]]; assert all(k in C.columns for k in UP + DOWN), "a vote column is missing from hc_decisions.csv"
    A = C.merge(Bz, on=["d", "t"], how="inner", validate="1:1"); A = A[(A.d >= 20261208) & (A.busy == 1) & np.isfinite(A.move_c)].sort_values(["d", "t"])
    A = A[~((A.early_close == 1) & (A.t + 61 > 780))]; ups = sum((A[k] == 1).astype(int) for k in UP); downs = sum((A[k] == -1).astype(int) for k in DOWN); n2 = A[DOWN[0]] == -1
    os.makedirs(OUT, exist_ok=True); out = dict(sessions=int(C.d[C.d >= 20261208].nunique()), busy_rows=int(len(A)))
    for nm, m, sg in (("R1 RSI-down sell", n2, -1.0), ("R2 v3 BUY", (ups >= 1) & (downs == 0), 1.0), ("R3 v3 SELL", n2 & (ups == 0), -1.0)):
        X = A[m]; n = len(X)
        if n < FIRST: out[nm] = dict(trades=int(n), figures_at=FIRST); continue
        N = VERDICT if n >= VERDICT else FIRST; kp = os.path.join(OUT, nm.split()[0] + "_keys_first%d.json" % N)                                   # the trades read are fixed the first time a count is reached (review round 3)
        if not os.path.exists(kp): json.dump([[int(d), int(t)] for d, t in zip(X.d.head(N), X.t.head(N))], open(kp, "w")); os.chmod(kp, 0o444)
        keys = set(map(tuple, json.load(open(kp)))); X = X[[(int(d), int(t)) in keys for d, t in zip(X.d, X.t)]]; assert len(X) == N, "a trade of the fixed list is missing from the stored rows"; y = sg * X.move_c.to_numpy() - COST; o = dict(trades=int(n), read_on_first=int(len(X)), after_cost_c=round(float(y.mean()), 1), right_pct=round(float((sg * X.move_c > 0).mean() * 100)))
        if len(X) >= 20: o["score"] = round(score(y, X.d), 2)
        if n >= VERDICT:
            o["WORD"] = "HOLDS" if (y.mean() > 0 and o["score"] >= BAR) else "FAILS"; p = os.path.join(OUT, nm.split()[0] + "_verdict.json")
            if not os.path.exists(p): json.dump(dict(o, written=time.strftime("%FT%TZ", time.gmtime())), open(p, "w"), indent=1); os.chmod(p, 0o444)
        out[nm] = o
    print(json.dumps(out, indent=1))
