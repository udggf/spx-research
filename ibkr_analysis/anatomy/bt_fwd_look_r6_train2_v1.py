#!/usr/bin/env python3
"""Forward reading R6 / R6b (PREREG_2026-12-08_big-tech-veto-forward-reading-R6_v1.md): busy hour, card v3 BUY, split by the big-tech small vote. Shares, 9c.
Reads stored rows only; writes its own key and verdict files. No figure before 15 R6 trades; verdict on the first 45."""
import json, os
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); COST = 9.0; FIRST, VERDICT, BAR = 15, 45, 1.5; OUT = os.path.join(HERE, "bt_fwd", "reads")
UP = ("G2 contraction-day breakout", "F4 short stretch, daily far side", "N1 NEW0 1-hour turns high", "F3 solid candle through mid"); DOWN = ("N2 RSI 1-hour turns low", "N3 bigger chart turns stretched low", "N4 daily Bollinger turns low")


def score(x, d):
    x = np.asarray(x, float); m = x.mean(); s = pd.Series(x - m).groupby(np.asarray(d)).sum(); return float(m / (np.sqrt((s ** 2).sum()) / len(x)))


if __name__ == "__main__":
    hc, hb, bt = os.path.join(HERE, "hc_fwd", "hc_decisions.csv"), os.path.join(HERE, "hb_fwd", "hb_decisions.csv"), os.path.join(HERE, "bt_fwd", "bt_rows.csv")
    if not all(os.path.exists(p) for p in (hc, hb, bt)): raise SystemExit("no stored forward rows yet")
    A = pd.read_csv(hc).merge(pd.read_csv(hb)[["d", "t", "busy"]], on=["d", "t"], how="inner", validate="1:1").merge(pd.read_csv(bt)[["d", "t", "small"]], on=["d", "t"], how="left", validate="1:1")
    A = A[(A.d >= 20261208) & (A.busy == 1) & np.isfinite(A.move_c)].sort_values(["d", "t"]); A = A[~((A.early_close == 1) & (A.t + 61 > 780))]
    A = A[(sum((A[k] == 1).astype(int) for k in UP) >= 1) & (sum((A[k] == -1).astype(int) for k in DOWN) == 0)]; os.makedirs(OUT, exist_ok=True)
    out = dict(label="feed unchecked" if not os.path.exists(os.path.join(HERE, "bt_feed_check_v1.json")) else "feed checked", v3_buy_rows=int(len(A)), no_big_tech_row=int(A.small.isna().sum())); R6 = A[A.small >= -1e-9]; R6b = A[A.small < -1e-9]; n = len(R6)
    if n < FIRST: out["R6"] = dict(trades=int(n), figures_at=FIRST); out["R6b"] = dict(trades=int(len(R6b)))
    else:
        N = VERDICT if n >= VERDICT else FIRST; kp = os.path.join(OUT, "R6_keys_first%d.json" % N)
        if not os.path.exists(kp): json.dump([[int(d), int(t)] for d, t in zip(R6.d.head(N), R6.t.head(N))], open(kp, "w")); os.chmod(kp, 0o444)
        keys = json.load(open(kp)); ks = set(map(tuple, keys)); X = R6[[(int(d), int(t)) in ks for d, t in zip(R6.d, R6.t)]]; assert len(X) == N, "a trade of the fixed list is missing"; last = keys[-1]; Xb = R6b[(R6b.d < last[0]) | ((R6b.d == last[0]) & (R6b.t <= last[1]))]
        y = X.move_c.to_numpy() - COST; yb = Xb.move_c.to_numpy() - COST; o = dict(trades=int(n), read_on=int(N), after_cost_c=round(float(y.mean()), 1), right_pct=round(float((X.move_c > 0).mean() * 100))); ob = dict(trades=int(len(R6b)), read_on=int(len(Xb)), after_cost_c=round(float(yb.mean()), 1) if len(Xb) else None)
        if N >= 20: o["score"] = round(score(y, X.d), 2)
        if n >= VERDICT:
            cmp_ = bool(y.mean() > yb.mean()) if len(Xb) >= 10 else None; o["above_R6b"] = "not readable" if cmp_ is None else bool(cmp_); o["verdict"] = "VETO HOLDS" if (y.mean() > 0 and score(y, X.d) >= BAR and cmp_ is not False) else "FAILS"; vp = os.path.join(OUT, "R6_verdict.json")
            if not os.path.exists(vp): json.dump(dict(R6=o, R6b=ob), open(vp, "w"), indent=1); os.chmod(vp, 0o444)
        out["R6"] = o; out["R6b"] = ob
    print(json.dumps(out, indent=1))
