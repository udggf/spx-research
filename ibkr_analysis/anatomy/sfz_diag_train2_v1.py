#!/usr/bin/env python3
"""Description only, seen years (2 Jan 2019 - 22 Dec 2020): why the rebuilt inputs did not reproduce the reviewed trades (sfz_check_v1.json FAILED).
No 2017-2018 row is read. train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I sfz_diag_train2_v1.py"""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sfz_train2_v1 as Z
import sft_train2_v1 as S
ARGS = (20190102, 20201222, "2018-11", "2020-12", 20181101); G = S.G


def votes(kind):
    old = (G["OLD"], G["MM"])
    if kind: G["OLD"], G["MM"] = Z.NPZ[kind], Z.ROOT[kind]
    try:
        dt, tm, X, X1 = G["rows_of"](G["OLD"], ARGS[0], ARGS[1], True); bars = G["load_bars"](ARGS[2], ARGS[3], ARGS[4], ARGS[1]); V, F = G["compute"](dt, tm, X, X1, bars)
    finally: G["OLD"], G["MM"] = old
    side, size = G["score_of"](V, S.kept_votes); D = pd.DataFrame(dict(d=dt, t=tm, side=side, size=size)); 
    for k in S.kept_votes: D[k] = np.asarray(V[k], float)
    return D, bars


VR, BR = votes(None); VN, BN = votes("overlap"); R, _ = S.trades(*ARGS); N, _ = Z.chain("overlap", *ARGS); out = {}
M = VR.merge(VN, on=["d", "t"], suffixes=("_r", "_n")); out["decision_rows"] = dict(reviewed=len(VR), rebuilt=len(VN), common=len(M))
out["vote_differs_pct_of_rows"] = {k: float((M[k + "_r"] != M[k + "_n"]).mean() * 100) for k in S.kept_votes}
out["vote_fires_pct_reviewed"] = {k: float((M[k + "_r"] != 0).mean() * 100) for k in S.kept_votes}
out["vote_differs_pct_of_firings"] = {k: float((M[k + "_r"] != M[k + "_n"]).sum() / max(((M[k + "_r"] != 0) | (M[k + "_n"] != 0)).sum(), 1) * 100) for k in S.kept_votes}
out["signal_2plus_rows"] = dict(reviewed=int((M.size_r >= 2).sum()), rebuilt=int((M.size_n >= 2).sum()), both=int(((M.size_r >= 2) & (M.size_n >= 2) & (M.side_r == M.side_n)).sum()))
# bars: where do the two sources differ (common minutes)
B = BR.merge(BN, on=["di", "m"], suffixes=("_r", "_n")); out["bars"] = dict(reviewed=len(BR), rebuilt=len(BN), common=len(B))
for k in ("open", "high", "low", "close"): out["bars"][k + "_over_1bp_pct"] = float(((B[k + "_r"] / B[k + "_n"] - 1).abs() > 1e-4).mean() * 100)
vr = B.volume_n / B.volume_r.replace(0, np.nan); out["bars"]["volume_ratio_median"] = float(vr.median()); out["bars"]["volume_off_over_10pct_pct"] = float(((vr - 1).abs() > 0.10).mean() * 100); out["bars"]["volume_off_over_50pct_pct"] = float(((vr - 1).abs() > 0.50).mean() * 100)
out["bars"]["volume_off_over_10pct_first_30min_pct"] = float(((vr - 1).abs() > 0.10)[B.m <= 600].mean() * 100)
# trades: classify every reviewed frozen-without-E trade
R3, N3 = R[Z.f3(R)], N[Z.f3(N)]; nd = N.set_index("d"); n3d = N3.set_index("d"); cls = {}; shifts = []; rows = []
for r in R3.itertuples():
    if r.d in n3d.index:
        n = n3d.loc[r.d]
        c = "same" if (n.t0 == r.t0 and n.s == r.s) else ("same_day_same_side_other_minute" if n.s == r.s else "same_day_other_side")
        if c == "same_day_same_side_other_minute": shifts.append(int(n.t0 - r.t0))
        rows.append((r.d, c, r.rc, float(n.rc), r.s))
    elif r.d in nd.index: c = "rebuilt_trade_fails_the_gates" if (nd.loc[r.d].t0 == r.t0 and nd.loc[r.d].s == r.s) else "rebuilt_trade_differs_and_fails_the_gates"; rows.append((r.d, c, r.rc, np.nan, r.s))
    else: c = "no_rebuilt_trade_that_day"; rows.append((r.d, c, r.rc, np.nan, r.s))
    cls[c] = cls.get(c, 0) + 1
out["reviewed_frozen3_trades"] = cls; out["minute_shift_when_same_day_same_side"] = sorted(shifts)
extra = N3[~N3.d.isin(R3.d)]; out["rebuilt_frozen3_on_days_without_a_reviewed_frozen3"] = dict(n=len(extra), reviewed_had_trade_that_day=int(extra.d.isin(R.d).sum()))
Q = pd.DataFrame(rows, columns=["d", "c", "rc_r", "rc_n", "s"]); sd = Q[Q.c == "same_day_same_side_other_minute"]; out["same_day_other_minute_result_cents"] = dict(reviewed=float(sd.rc_r.mean()) if len(sd) else None, rebuilt=float(sd.rc_n.mean()) if len(sd) else None)
st = lambda x: dict(n=int(len(x)), mean=float(np.mean(x)) if len(x) else None)   # noqa: E731
out["share_cents_to_1555"] = dict(reviewed_up=st(R3.rc[R3.s > 0]), rebuilt_up=st(N3.rc[N3.s > 0]), reviewed_down=st(R3.rc[R3.s < 0]), rebuilt_down=st(N3.rc[N3.s < 0]))
out["by_year_reproduced_pct"] = {int(y): float((g.c == "same").mean() * 100) for y, g in Q.groupby(Q.d // 10000)}
json.dump(out, open(os.path.join(HERE, "sfz_diag_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, default=float))
