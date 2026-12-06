#!/usr/bin/env python3
"""PREREG_2026-12-06_quarter-end-rebalance_v1.md: quarter-end rebalancing signals on SPY vs TLT quarter-to-date returns. Writes qer_result_v1.json."""
import os, sys, json
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
H = os.path.expanduser("~")
def load(f):
    m = pd.read_parquet(os.path.join(H, "mm", "in", "moomoo", "daily", f"{f}_qfq.parquet")); m["d"] = pd.to_datetime(m["time_key"]).dt.strftime("%Y%m%d").astype(np.int64)
    m = m[HO.keep(m["d"].to_numpy())].drop_duplicates("d"); return m.set_index("d")["close"].astype(float)
S, T = load("SPY"), load("TLT"); idx = S.index.intersection(T.index).sort_values(); idx = idx[(idx >= 20100101) & (idx <= 20251119)]; S, T = S[idx], T[idx]; d = idx.to_numpy()   # review 2
r1 = (S.shift(-1) / S - 1) * 1e4                                                                        # close -> next close (bp)
gap = np.r_[False, np.diff(pd.to_datetime(pd.Series(d).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10]
r1[np.r_[gap[1:], True]] = np.nan                                                                     # review 1: no return across a gap or past the end
q = pd.Series(d // 100, index=idx).map(lambda ym: ym // 100 * 10 + (ym % 100 - 1) // 3)               # yyyy*10 + quarter index
m_ = pd.Series(d // 100, index=idx)
def table(period):
    out = []
    keys = period.unique()
    for k in keys:
        rows = np.where(period.to_numpy() == k)[0]
        if len(rows) < 10 or rows[0] == 0: continue
        prev_last = rows[0] - 1                                                                         # last close of the previous period
        if gap[rows[0]] or gap[rows].any() or rows[-1] + 1 >= len(d) or gap[rows[-1] + 1]: continue  # period touching the reserved gap: out
        t, t4 = rows[-1], rows[-1] - 4
        dR = (S.iloc[t] / S.iloc[prev_last] - T.iloc[t] / T.iloc[prev_last]) * 100; dR4 = (S.iloc[t4] / S.iloc[prev_last] - T.iloc[t4] / T.iloc[prev_last]) * 100
        out.append(dict(k=int(k), T=int(d[t]), dR=dR, dR4=dR4, bounce=float(r1.iloc[t]), pre=float((S.iloc[t] / S.iloc[t4] - 1) * 1e4)))
    return pd.DataFrame(out)
def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 2: return dict(n=int(len(a)))
    return dict(n=int(len(a)), mean=round(float(a.mean()), 1), pos=round(float((a > 0).mean()), 2), median=round(float(np.median(a)), 1),
                t=round(float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))), 2) if len(a) > 2 else None, values=[round(float(x), 1) for x in a])
Q = table(q); M = table(m_); ctl = r1[~pd.Series(d, index=idx).isin(Q["T"])].dropna()
out = dict(quarters=int(len(Q)), control_close_to_next=st(ctl.values) | {"values": None},
           a_bounce_dR_ge5=st(Q[Q.dR >= 5].bounce) | {"days": [int(x) for x in Q.loc[Q.dR >= 5, "T"]]}, b_pre_dR4_le_minus5=st(Q[Q.dR4 <= -5].pre) | {"days": [int(x) for x in Q.loc[Q.dR4 <= -5, "T"]]},
           c_bounce_dR_le_minus5=st(Q[Q.dR <= -5].bounce), c_pre_dR4_ge5=st(Q[Q.dR4 >= 5].pre),
           c_month_bounce_dR_ge3=st(M[M.dR >= 3].bounce), c_month_bounce_dR_le_minus3=st(M[M.dR <= -3].bounce))
a = out["a_bounce_dR_ge5"]; out["JUDGEABLE"] = bool(a.get("n", 0) >= 8)
out["PASS"] = bool(out["JUDGEABLE"] and a.get("mean", -1) >= 10 and a.get("pos", 0) >= 0.6 and a.get("mean", -1) > out["control_close_to_next"].get("mean", 0))
json.dump(out, open(os.path.join(HERE, "qer_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
