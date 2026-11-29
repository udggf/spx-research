import json, os
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__))
Q = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_v1.parquet"))
P = pd.read_csv(os.path.join(AN, "owner_calls_options", "owner_calls_priced_v1.csv"))
K = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\replay_desk_key_v1.json"))


def path_exit(mid, right, maxm, take=0.08, cut=0.11):
    q = Q[Q.id == mid]; t = K[mid]["t"]; q1 = q[q.minute == t + 1]
    if q.und.iloc[0] == "SPY": S0 = q.s0.iloc[0]
    else:
        cc = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K"); pp = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
        j = pd.concat([((cc.bid + cc.ask) / 2).rename("C"), ((pp.bid + pp.ask) / 2).rename("P")], axis=1, join="inner").dropna()
        k0 = (j.C - j.P).abs().idxmin(); S0 = k0 + j.loc[k0, "C"] - j.loc[k0, "P"]
    kk = min(sorted(set(q1.K)), key=lambda k: abs(k - S0)); s = q[(q.right == right) & (q.K == kk)].set_index("minute").sort_index()
    a0 = float(s.loc[t + 1].ask)
    for mnt in range(t + 2, t + 2 + maxm):
        if mnt not in s.index or not s.loc[mnt].ask > 0: continue
        bd = max(np.nan_to_num(float(s.loc[mnt].bid)), 0)
        if bd >= a0 * (1 + take) or bd <= a0 * (1 - cut) or mnt == t + 1 + maxm: return (bd - a0) / a0 * 100
    x = s[(s.index <= t + 1 + maxm) & (s.ask > 0)].iloc[-1]; return (max(np.nan_to_num(float(x.bid)), 0) - a0) / a0 * 100


rng = np.random.default_rng(3)
for nm, mx in (("E1 (+8% / -11% / 5 min)", 5), ("E2 (+8% / -11% / 15 min)", 15)):
    C = np.array([path_exit(m, "C", mx) for m in P.id]); Pp = np.array([path_exit(m, "P", mx) for m in P.id])
    own = np.where(P.dir.values == "buy", C, Pp); sim = np.where(rng.integers(0, 2, (10000, len(P))).astype(bool), C, Pp).mean(1)
    print(f"{nm}: his calls {own.mean():+.1f}% a trade, win {np.mean(own > 0):.0%} | random >= it {np.mean(sim >= own.mean()):.2f} | "
          f"with 4h/D part {own[P.late.values].mean():+.1f}% | his own holds +2.2%")
