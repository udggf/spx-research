#!/usr/bin/env python3
"""Forward reading R5 / R5b (PREREG_2026-12-08_big-tech-confirmed-sell-forward-paper_v1.md): busy hour, RSI vote down, split by the big-tech small vote. Shares, 9c.
Reads the stored rows of the frozen recorders and bt_fwd/bt_rows.csv; writes only its own key and verdict files. No figure before 15 R5 trades; verdict on the first 45."""
import json, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); COST = 9.0; FIRST, VERDICT, BAR = 15, 45, 1.5; OUT = os.path.join(HERE, "bt_fwd", "reads"); N2 = "N2 RSI 1-hour turns low"


def score(x, d):
    x = np.asarray(x, float); m = x.mean(); s = pd.Series(x - m).groupby(np.asarray(d)).sum(); return float(m / (np.sqrt((s ** 2).sum()) / len(x)))


if __name__ == "__main__":
    hc, hb, bt = os.path.join(HERE, "hc_fwd", "hc_decisions.csv"), os.path.join(HERE, "hb_fwd", "hb_decisions.csv"), os.path.join(HERE, "bt_fwd", "bt_rows.csv")
    if not all(os.path.exists(p) for p in (hc, hb, bt)): raise SystemExit("no stored forward rows yet")
    A = pd.read_csv(hc).merge(pd.read_csv(hb)[["d", "t", "busy"]], on=["d", "t"], how="inner", validate="1:1").merge(pd.read_csv(bt)[["d", "t", "small"]], on=["d", "t"], how="left", validate="1:1")
    A = A[(A.d >= 20261208) & (A.busy == 1) & np.isfinite(A.move_c) & (A[N2] == -1)].sort_values(["d", "t"]); A = A[~((A.early_close == 1) & (A.t + 61 > 780))]
    os.makedirs(OUT, exist_ok=True); out = dict(label="feed unchecked" if not os.path.exists(os.path.join(HERE, "bt_feed_check_v1.json")) else "feed checked", rsi_down_busy_rows=int(len(A)), no_big_tech_row=int(A.small.isna().sum()))
    for nm, m in (("R5 big tech lagging", A.small < -1e-9), ("R5b big tech not lagging", A.small >= -1e-9)):
        X = A[m]; n = len(X)
        if (A.small < -1e-9).sum() < FIRST: out[nm] = dict(trades=int(n), figures_at="%d R5 trades" % FIRST); continue
        if nm.startswith("R5 "):
            N = VERDICT if n >= VERDICT else FIRST; kp = os.path.join(OUT, "R5_keys_first%d.json" % N)
            if not os.path.exists(kp): json.dump([[int(d), int(t)] for d, t in zip(X.d.head(N), X.t.head(N))], open(kp, "w")); os.chmod(kp, 0o444)
            keys = set(map(tuple, json.load(open(kp)))); X = X[[(int(d), int(t)) in keys for d, t in zip(X.d, X.t)]]; assert len(X) == N, "a trade of the fixed list is missing"
        else:
            last = json.load(open(os.path.join(OUT, "R5_keys_first%d.json" % (VERDICT if (A.small < -1e-9).sum() >= VERDICT else FIRST))))[-1]; X = X[(X.d < last[0]) | ((X.d == last[0]) & (X.t <= last[1]))]
        y = -X.move_c.to_numpy() - COST; o = dict(trades=int(n), read_on=int(len(X)), after_cost_c=round(float(y.mean()), 1) if len(X) else None, right_pct=round(float((X.move_c < 0).mean() * 100)) if len(X) else None)
        if len(X) >= 20: o["score"] = round(score(y, X.d), 2)
        if nm.startswith("R5 ") and n >= VERDICT:
            vp = os.path.join(OUT, "R5_verdict.json"); o["verdict"] = "HOLDS" if (y.mean() > 0 and score(y, X.d) >= BAR) else "FAILS"
            if not os.path.exists(vp): json.dump(o, open(vp, "w"), indent=1); os.chmod(vp, 0o444)
        out[nm] = o
    print(json.dumps(out, indent=1))
