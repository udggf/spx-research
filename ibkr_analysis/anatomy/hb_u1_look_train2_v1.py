#!/usr/bin/env python3
"""Part 4 forward shares reading at 1 point (ADDENDUM_2026-12-08_part4-bar-1-point_v1.md): first look on the first 15 stored trades, verdict on the first 45
(HOLDS: after-cost mean above zero and day-unit score 1.5+), 2 points beside by the same counts.
The 1-point verdict file governs (the addendum); the 2-point file is the beside reading and only matters as written there (2 points HOLDS while 1 point does not = put to the owner). Reads hb_fwd/hb_trades.csv, never writes to the recorder's files.
The trades read are fixed in a read-only key file the first time a count is reached; the verdict is written once. Nothing is shown before 15 trades.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hb_u1_look_train2_v1.py"""
import json, os, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "fwd_reads"); FIRST, VERDICT, BAR = 15, 45, 1.5
def score(x, d):
    x = np.asarray(x, float); m = x.mean(); s = pd.Series(x - m).groupby(np.asarray(d)).sum(); return float(m / (np.sqrt((s ** 2).sum()) / len(x)))
if __name__ == "__main__":
    tp = os.path.join(HERE, "hb_fwd", "hb_trades.csv")
    if not os.path.exists(tp): raise SystemExit("no stored trades yet")
    A = pd.read_csv(tp).drop_duplicates(["d", "t"]).sort_values(["d", "t"]); os.makedirs(OUT, exist_ok=True); out = {}
    for nm, X in (("part4_1_point", A), ("beside_2_points", A[A.U2 == 1])):
        n = len(X)
        if n < FIRST: out[nm] = dict(trades=int(n), figures_at=FIRST); continue
        N = VERDICT if n >= VERDICT else FIRST; kp = os.path.join(OUT, "%s_keys_first%d.json" % (nm, N))
        if not os.path.exists(kp): json.dump([[int(d), int(t)] for d, t in zip(X.d.head(N), X.t.head(N))], open(kp, "w")); os.chmod(kp, 0o444)
        keys = set(map(tuple, json.load(open(kp)))); X = X[[(int(d), int(t)) in keys for d, t in zip(X.d, X.t)]]; assert len(X) == N, "a trade of the fixed list is missing from the stored trades"; y = X.after_cost_c.to_numpy(float)
        o = dict(trades=int(n), read_on_first=int(len(X)), after_cost_c=round(float(y.mean()), 1), right_pct=round(float(X.right.mean() * 100)))
        if len(X) >= 20: o["score"] = round(score(y, X.d), 2)
        if N == VERDICT:
            o["WORD"] = "HOLDS" if (y.mean() > 0 and o["score"] >= BAR) else "FAILS"; vp = os.path.join(OUT, nm + "_verdict.json")
            if not os.path.exists(vp): json.dump(dict(o, written=time.strftime("%FT%TZ", time.gmtime())), open(vp, "w"), indent=1); os.chmod(vp, 0o444)
        out[nm] = o
    print(json.dumps(out, indent=1))
