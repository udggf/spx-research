# EXPLORATORY (not pre-registered, 28 Nov 2026): owner says he sometimes takes profit at 5 min.
# Rule family: check the option bid at t+1+5; if return >= X%, sell there; otherwise hold to 60 min (t+61 bid).
# Same pricing as price_owner_calls_v1.py (ATM at t+1, ask in / bid out). His priced desk calls only.
import json, os
import numpy as np, pandas as pd
AN = r"D:\0dte\ibkr_analysis\anatomy"; IB = r"D:\0dte\ibkr_analysis"
K = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
Q = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_v1.parquet"))
P = pd.read_csv(os.path.join(AN, "owner_calls_options", "owner_calls_priced_v1.csv"))


def path(mid, right):
    q = Q[Q.id == mid]; t = K[mid]["t"]; q1 = q[q.minute == t + 1]
    if q.und.iloc[0] == "SPY": S0 = q.s0.iloc[0]
    else:
        cc = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K"); pp = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
        j = pd.concat([((cc.bid + cc.ask) / 2).rename("C"), ((pp.bid + pp.ask) / 2).rename("P")], axis=1, join="inner").dropna()
        k0 = (j.C - j.P).abs().idxmin(); S0 = k0 + j.loc[k0, "C"] - j.loc[k0, "P"]
    kk = min(sorted(set(q1.K)), key=lambda k: abs(k - S0)); s = q[(q.right == right) & (q.K == kk)].set_index("minute").sort_index()
    a0 = float(s.loc[t + 1].ask)
    def at(h):
        x = s[(s.index <= t + 1 + h) & (s.ask > 0)].iloc[-1]; return (max(np.nan_to_num(float(x.bid)), 0) - a0) / a0 * 100
    return {h: at(h) for h in (5, 15, 30, 60)}


rows = []
for r in P.itertuples():
    p = path(r.id, "C" if r.dir == "buy" else "P")
    rows.append(dict(id=r.id, late=r.late, own=r.own, h=r.h, r5=p[5], r15=p[15], r30=p[30], r60=p[60]))
R = pd.DataFrame(rows)
assert np.allclose(R.apply(lambda x: {5: x.r5, 15: x.r15, 30: x.r30, 60: x.r60}[x.h], axis=1), R.own)


def trim(a, k=2):
    a = np.sort(np.asarray(a)); return a[k:-k].mean()


for name, S in (("all 74 priced calls", R), ("full-screen 36 (m069+)", R[R.late])):
    print(f"\n{name}: his own holds {S.own.mean():+.1f}% (trim {trim(S.own):+.1f}) | fixed 5 {S.r5.mean():+.1f}% | fixed 60 {S.r60.mean():+.1f}% (trim {trim(S.r60):+.1f})")
    print(f"   at 5 min the trade was in profit on {int((S.r5 > 0).sum())}/{len(S)}")
    for X in (0, 10, 20, 30, 50):
        v = np.where(S.r5 >= X, S.r5, S.r60); n = int((S.r5 >= X).sum())
        print(f"   take profit at 5 min if >= {X:>2}% (else hold 60): {v.mean():+.1f}% a trade (trim {trim(v):+.1f}), took early on {n}")
    # his actual 5-min calls: what if he had held them to 60 instead
    f = S[S.h == 5]
    if len(f): print(f"   his {len(f)} five-minute calls: as taken {f.own.mean():+.1f}% | same calls held 60 {f.r60.mean():+.1f}%")
R.to_csv(os.path.join(AN, "pt5_explore_v1.csv"), index=False)
