#!/usr/bin/env python3
"""PREREG_2026-12-07_exhaustion-close-depth-size_v1.md: the frozen exhaustion close rule's trades split by the depth of the close (IBS at 15:56): DEEP <= 0.075,
SHALLOW 0.075-0.15. SPY shares, QQQ shares, and the priced SPX next-day calls (cycle 38 pricing, quotes already on train2). Writes ecrd_result_v1.json.
train2:  cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I ecrd_train2_v1.py"""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.expanduser("~/mm/conf_v1"))
import ecrx_train2_v1 as X
import ecrn_train2_v1 as N
from scipy import stats
S = X.S; CUT = 0.075


def with_ibs(sym):
    """The frozen rule's trades for one fund with the IBS of each entry (ecrn's loop with no block and IBS <= 0.15; checked against ecrx's trades)."""
    days, O, Hh, L, C = S.load_min(sym); core = X.run(sym); core.update(O=O, Hh=Hh, L=L); assert (core["days"] == days).all()
    T, _ = N.ring(core, set(), -np.inf, 0.15); Tc = core["T"]
    assert T.d.tolist() == Tc.d.tolist() and T.x.tolist() == Tc.x.tolist() and np.allclose(T.ret, Tc.ret), f"{sym}: loop mismatch"
    return T


def split(v, deep):
    v = np.asarray(v, float); deep = np.asarray(deep, bool); a, b = v[deep], v[~deep]; o = dict(all=X.st(v), deep=X.st(a), shallow=X.st(b))
    if len(a) >= 3 and len(b) >= 3:
        w = stats.ttest_ind(a, b, equal_var=False); o.update(diff=float(a.mean() - b.mean()), t=float(w.statistic))
    return o


if __name__ == "__main__":
    Ts = with_ibs("SPY"); ref = json.load(open(os.path.join(HERE, "ecr_result_v1.json"))); assert [t["d"] for t in ref["trade_list"]] == Ts.d.tolist() and len(Ts) == 79
    Tq = with_ibs("QQQ"); assert len(Tq) == 64; out = dict(cut=CUT, spy=split(Ts.ret, Ts.ibs <= CUT), qqq=split(Tq.ret, Tq.ibs <= CUT))
    out["spy_2016_2020"] = split(Ts.ret[Ts.d < 20210101], Ts.ibs[Ts.d < 20210101] <= CUT); out["spy_2023_2025"] = split(Ts.ret[Ts.d > 20220101], Ts.ibs[Ts.d > 20220101] <= CUT)
    import cycle38_exit_time_v1 as c38                                                                 # the block of ecr_train2_v1.py, per trade
    iso = lambda x: f"{x // 10000}-{x // 100 % 100:02d}-{x % 100:02d}"; ibs = {iso(int(d_)): float(i_) for d_, i_ in zip(Ts.d, Ts.ibs)}; B = []     # noqa: E731
    for x in sorted(k for k in ibs if k >= "2022-05-02"):
        if x not in c38.NEXT or x in c38.HALF or int(c38.NEXT[x].replace("-", "")) != S.NEXT_SES.get(int(x.replace("-", ""))): continue
        a = c38.one(x)
        if "E1" not in a: continue
        b = c38.one(c38.NEXT[x]); exn, K, ask, F = a["E1"]
        B.append({xn: (b["exit"][xn].get((exn, K), 0.0) - ask - c38.COMM) / ask * 100 for xn in c38.EXITS} | {"d": x, "ibs": ibs[x]})
    Bd = pd.DataFrame(B); s0 = ref["spx_call_info"]["X1555"]
    assert len(Bd) == s0["n"] and abs(float(Bd.X1555.mean()) - s0["mean"]) < 0.02, "SPX call self-check failed"
    out["spx_call_1555_pct"] = split(Bd.X1555, Bd.ibs <= CUT); out["spx_call_0936_pct_info"] = split(Bd.X0936, Bd.ibs <= CUT)
    s, q, c = out["spy"], out["qqq"], out["spx_call_1555_pct"]
    out["SIZE_LEAD"] = bool(s.get("diff", -1e9) >= 30 and s.get("t", 0) >= 2 and q.get("diff", -1e9) >= 15 and c.get("diff", -1e9) > 0)
    json.dump(out, open(os.path.join(HERE, "ecrd_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
