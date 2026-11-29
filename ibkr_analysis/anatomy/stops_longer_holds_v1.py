# PREREG_2026-11-28_stops-and-longer-holds_v1: stop-loss on his own holds, and holds past 60 min, on his 74 priced Desk calls.
import json, os
import numpy as np, pandas as pd
AN = r"D:\0dte\ibkr_analysis\anatomy"; IB = r"D:\0dte\ibkr_analysis"
K = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
Q = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_v2.parquet"))
P = pd.read_csv(os.path.join(AN, "owner_calls_options", "owner_calls_priced_v1.csv"))
CLOSE = 955  # 15:55 ET


def series(mid, right):
    q = Q[Q.id == mid]; t = K[mid]["t"]; q1 = q[q.minute == t + 1]
    if q.und.iloc[0] == "SPY": S0 = q.s0.iloc[0]
    else:
        cc = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K"); pp = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
        j = pd.concat([((cc.bid + cc.ask) / 2).rename("C"), ((pp.bid + pp.ask) / 2).rename("P")], axis=1, join="inner").dropna()
        k0 = (j.C - j.P).abs().idxmin(); S0 = k0 + j.loc[k0, "C"] - j.loc[k0, "P"]
    kk = min(sorted(set(q1.K)), key=lambda k: abs(k - S0))
    s = q[(q.right == right) & (q.K == kk)].set_index("minute").sort_index()
    return t, float(s.loc[t + 1].ask), s[s.ask > 0]


def ret_at(t, a0, s, h):  # sell at bid of latest quote <= t+1+h; holds longer than 60 min capped at 15:55 (prereg Q2)
    m = t + 1 + h if h <= 60 else min(t + 1 + h, CLOSE); x = s[s.index <= m].iloc[-1]; return (max(np.nan_to_num(float(x.bid)), 0) - a0) / a0 * 100


def stopped(t, a0, s, h, S):  # first minute in (t+1, t+1+h] with bid return <= -S, else exit at h
    m = t + 1 + h if h <= 60 else min(t + 1 + h, CLOSE); w = s[(s.index > t + 1) & (s.index <= m)]
    r = (np.maximum(np.nan_to_num(w.bid.to_numpy(float)), 0) - a0) / a0 * 100; hit = np.nonzero(r <= -S)[0]
    return float(r[hit[0]]) if len(hit) else ret_at(t, a0, s, h)


rows = []
for r in P.itertuples():
    t, a0, s = series(r.id, "C" if r.dir == "buy" else "P"); BIG = 10_000
    d = dict(id=r.id, late=r.late, h=r.h, own=r.own, mine=ret_at(t, a0, s, r.h))
    for S in (20, 35, 50): d[f"own_sl{S}"] = stopped(t, a0, s, r.h, S); d[f"f60_sl{S}"] = stopped(t, a0, s, 60, S)
    for h in (60, 90, 120): d[f"f{h}"] = ret_at(t, a0, s, h)
    d["fclose"] = ret_at(t, a0, s, BIG)
    d["own60to120"] = ret_at(t, a0, s, 120) if r.h == 60 else r.own
    d["own60toclose"] = ret_at(t, a0, s, BIG) if r.h == 60 else r.own
    d["mins_to_close"] = CLOSE - (t + 1)
    rows.append(d)
R = pd.DataFrame(rows)
err = (R.mine - R.own).abs().max(); print(f"reproduction of his own holds: max diff {err:.2e} on {len(R)} calls"); assert err < 1e-6


def trim(a, k=2):
    a = np.sort(np.asarray(a, float)); return a[k:-k].mean()


COLS = [("own", "his own holds"), ("own_sl20", "his holds + stop -20%"), ("own_sl35", "his holds + stop -35%"), ("own_sl50", "his holds + stop -50%"),
        ("f60", "fixed 60"), ("f60_sl20", "fixed 60 + stop -20%"), ("f60_sl35", "fixed 60 + stop -35%"), ("f60_sl50", "fixed 60 + stop -50%"),
        ("f90", "fixed 90"), ("f120", "fixed 120"), ("fclose", "to 15:55"), ("own60to120", "his holds, 60s held to 120"), ("own60toclose", "his holds, 60s held to 15:55")]
for name, S in (("FULL-SCREEN 36 (m069+)", R[R.late]), ("ALL 74", R)):
    print(f"\n{name}  (median minutes to 15:55 after entry: {S.mins_to_close.median():.0f})")
    print(f"{'exit':32s} {'mean':>7s} {'trim2':>7s} {'median':>7s} {'win%':>5s}")
    for c, lab in COLS:
        v = S[c]; print(f"{lab:32s} {v.mean():+7.1f} {trim(v):+7.1f} {v.median():+7.1f} {100 * (v > 0).mean():5.0f}")
F, A = R[R.late], R
print("\nVERDICT (prereg bars)")
for S in (20, 35, 50):
    c = f"own_sl{S}"; ok = (F[c].mean() - F.own.mean() >= 3) and (A[c].mean() - A.own.mean() >= 3) and trim(F[c]) > trim(F.own) and trim(A[c]) > trim(A.own)
    print(f"  stop -{S}% on his holds: {'LEAD' if ok else 'no'} (full {F[c].mean() - F.own.mean():+.1f}, all {A[c].mean() - A.own.mean():+.1f} pts)")
for c in ("f90", "f120", "fclose"):
    ok = (F[c].mean() - F.f60.mean() >= 3) and trim(F[c]) > trim(F.f60) and A[c].mean() >= A.f60.mean()
    print(f"  {c} vs fixed 60: {'LEAD' if ok else 'no'} (full {F[c].mean() - F.f60.mean():+.1f}, all {A[c].mean() - A.f60.mean():+.1f} pts)")
R.to_csv(os.path.join(AN, "stops_longer_holds_v1.csv"), index=False)
