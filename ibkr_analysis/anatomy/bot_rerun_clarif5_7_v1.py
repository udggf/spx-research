"""PREREG_2026-11-28_bot-rerun-clarif5-7_v1.md: reversal exit, 1m-confirmation entry for conditional calls, note-adjusted copy bot.
Laptop only (option quotes were cut on train2 by date and minute)."""
import json, os, sys, glob
import numpy as np, pandas as pd
AN = os.path.dirname(os.path.abspath(__file__)); IB = os.path.dirname(AN); sys.path.insert(0, AN)
src = open(os.path.join(AN, "candle_shape_copy_v1.py"), encoding="utf8").read()
exec(src.split("# ---- examples")[0])                                       # BY, bars(), feats64(), SPEC (no trade records)
exec("def fit(" + src.split("def fit(")[1].split("ud = np.array")[0])
src2 = open(os.path.join(AN, "copy_model_v2_rules.py"), encoding="utf8").read()
exec("def rules(" + src2.split("def rules(")[1].split("\n\n\nexec(")[0])

COND = ["wait", "confirm", "also hold", "can hold", "could hold", "or hold", "maybe hold", "hold is reasonable", "hold as well",
        "no clear sign", "unclear", "hard to say", "not sure", "??"]
CLOSE = 955

# ---- moments
M = []
KD = json.load(open(os.path.join(IB, "paper_bots", "replay_desk_key_v1.json")))
for f in sorted(glob.glob(os.path.join(AN, "replay_desk_answers", "data", "users", "me", "m*.json"))):
    a = json.load(open(f, encoding="utf8"))
    if int(a["mid"][1:]) >= 69: M.append(dict(id=a["mid"], src="replay", date=KD[a["mid"]]["date"], t=KD[a["mid"]]["t"], dir=a["dir"], h=a.get("horizon"), note=a.get("note") or ""))
KS = json.load(open(os.path.join(IB, "paper_bots", "spx_desk_key_LOCAL_ONLY.json")))
for f in sorted(glob.glob(os.path.join(AN, "spx_desk_answers", "data", "users", "me", "s*.json"))):
    j = json.load(open(f, encoding="utf8")); a = j.get("data", j)
    M.append(dict(id=a["mid"], src="spx", date=KS[a["mid"]]["date"], t=KS[a["mid"]]["t"], dir=a["dir"], h=a.get("horizon"), note=a.get("note") or ""))
M = pd.DataFrame(M)
M["cond"] = M.note.str.lower().apply(lambda s: any(k in s for k in COND)) & (M.dir != "hold")
M["dir2"] = np.where(M.cond, "hold", M.dir)
print("moments", len(M), M.src.value_counts().to_dict(), "| conditional Buy/Sell by note:", int(M.cond.sum()), M[M.cond].id.tolist())

QR = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_v2.parquet"))
QS = pd.read_parquet(os.path.join(AN, "owner_calls_options", "extract_quotes_spxdesk_v1.parquet"))


def opt_series(mid, t, right):
    Q = QS if mid.startswith("s") else QR; q = Q[Q.id == mid]
    if not len(q): return None
    q1 = q[q.minute == t + 1]
    if not len(q1): return None
    if q.und.iloc[0] == "SPY": S0 = q.s0.iloc[0]
    else:
        cc = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K"); pp = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
        j = pd.concat([((cc.bid + cc.ask) / 2).rename("C"), ((pp.bid + pp.ask) / 2).rename("P")], axis=1, join="inner").dropna()
        if not len(j): return None
        k0 = (j.C - j.P).abs().idxmin(); S0 = k0 + j.loc[k0, "C"] - j.loc[k0, "P"]
    kk = min(sorted(set(q1.K)), key=lambda k: abs(k - S0))
    s = q[(q.right == right) & (q.K == kk)].set_index("minute").sort_index()
    return s if (t + 1) in s.index else None


def ret(s, t_in, m_out):   # buy at ask at minute t_in + 1, sell at bid of latest quote <= m_out
    a0 = float(s.loc[t_in + 1].ask) if (t_in + 1) in s.index else np.nan
    x = s[(s.index <= m_out) & (s.ask > 0)]
    if not (a0 > 0) or not len(x): return np.nan
    return (max(np.nan_to_num(float(x.iloc[-1].bid)), 0) - a0) / a0 * 100


def day1m(d):  # yesterday + today 1m, minute index for today (yesterday's minutes negative)
    i = di[d]; P = BY[days[i - 1]].assign(m=lambda g: g.m - 1440); T = BY[d]
    return pd.concat([P, T], ignore_index=True)


HR = {}
def hours_before(d):  # hourly highs / lows of the 5 previous days (completed hours)
    if d not in HR:
        i = di[d]; hh, ll = [], []
        for x in days[i - 5:i]:
            g = BY[x].assign(b=lambda z: (z.m - 570) // 60).groupby("b"); hh += list(g.h.max()); ll += list(g.l.min())
        HR[d] = (hh, ll)
    return HR[d]


def reversal_exit(d, t_dec, sgn, cap):
    """first minute the bot's exit fires after decision minute t_dec (fill at the returned minute's quotes)."""
    X = day1m(d); c, h, l, o, m = X.c.values, X.h.values, X.l.values, X.o.values, X.m.values
    mid = pd.Series(c).rolling(20).mean().values; idx = {mm: k for k, mm in enumerate(m)}
    hh0, ll0 = hours_before(d); T = BY[d]; Tm = T.m.values
    end = min(t_dec + 1 + cap, CLOSE)
    for j in range(t_dec, end):
        k = idx.get(j)
        if k is None or k + 1 >= len(c): break
        # (a) 1m crosses against the middle line and the next close stays against (confirmed when bar j+1 finishes -> fill j+3)
        if sgn * (c[k] - mid[k]) < 0 and sgn * (c[k - 1] - mid[k - 1]) >= 0 and sgn * (c[k + 1] - mid[k + 1]) < 0 and j + 3 <= end:
            return j + 3
        # (b) 1h candle so far turns against from an extreme (confirmed when bar j finishes -> fill j+2)
        b = (j - 570) // 60; seg = T[(Tm >= 570 + 60 * b) & (Tm <= j)]
        prev = T[Tm < 570 + 60 * b].assign(b=lambda z: (z.m - 570) // 60).groupby("b")
        ph, pl = (hh0 + list(prev.h.max()))[-19:], (ll0 + list(prev.l.min()))[-19:]
        if sgn > 0 and seg.c.iloc[-1] < seg.o.iloc[0] and seg.h.max() >= max(ph) and j + 2 <= end: return j + 2
        if sgn < 0 and seg.c.iloc[-1] > seg.o.iloc[0] and seg.l.min() <= min(pl) and j + 2 <= end: return j + 2
    return end


def confirm_entry(d, t, sgn):
    X = day1m(d); c, h, l, m = X.c.values, X.h.values, X.l.values, X.m.values
    mid = pd.Series(c).rolling(20).mean().values; idx = {mm: k for k, mm in enumerate(m)}
    for j in range(t, t + 15):
        k = idx.get(j)
        if k is None: return None
        if (sgn > 0 and c[k] > h[k - 1] and c[k] > mid[k]) or (sgn < 0 and c[k] < l[k - 1] and c[k] < mid[k]): return j + 1   # new decision minute
    return None


# ---- Tests 1 and 2: his calls
rows = []
for r in M[M.dir != "hold"].itertuples():
    sgn = 1 if r.dir == "buy" else -1; s = opt_series(r.id, r.t, "C" if sgn > 0 else "P")
    if s is None: continue
    d = dict(id=r.id, src=r.src, cond=r.cond, own=ret(s, r.t, r.t + 1 + int(r.h)), f60=ret(s, r.t, r.t + 61),
             rev60=ret(s, r.t, reversal_exit(r.date, r.t, sgn, 60)), rev120=ret(s, r.t, reversal_exit(r.date, r.t, sgn, 120)),
             rev_close=ret(s, r.t, reversal_exit(r.date, r.t, sgn, 999)))
    d["rev_min"] = reversal_exit(r.date, r.t, sgn, 60) - (r.t + 1)
    if r.cond:
        t2 = confirm_entry(r.date, r.t, sgn)
        if t2 is None: d["cond_entry"] = 0.0; d["cond_skip"] = True
        else:
            s2 = opt_series(r.id, r.t, "C" if sgn > 0 else "P")   # same strike, entry at the confirmation minute
            d["cond_entry"] = ret(s2, t2, reversal_exit(r.date, t2, sgn, 60)); d["cond_skip"] = False
    rows.append(d)
R = pd.DataFrame(rows)


def trim(a, k=2):
    a = np.sort(np.asarray(a, float)[np.isfinite(a)]); return a[k:-k].mean() if len(a) > 2 * k else np.nan


print("\nTEST 1: exit on his Buy / Sell calls (% of premium a trade)")
for nm, S in (("Replay full-screen", R[R.src == "replay"]), ("SPX desk", R[R.src == "spx"]), ("POOLED", R)):
    print(f"  {nm:18s} n {len(S):2d} | own {S.own.mean():+6.1f} (trim {trim(S.own):+5.1f}) | fixed60 {S.f60.mean():+6.1f} (trim {trim(S.f60):+5.1f}) | "
          f"reversal cap60 {S.rev60.mean():+6.1f} (trim {trim(S.rev60):+5.1f}) | cap120 {S.rev120.mean():+6.1f} | to-close {S.rev_close.mean():+6.1f} | median minutes held {S.rev_min.median():.0f}")
lead1 = R.rev60.mean() - max(R.own.mean(), R.f60.mean()) >= 3 and trim(R.rev60) > max(trim(R.own), trim(R.f60))
print("  LEAD 1:", lead1)
C = R[R.cond]
if len(C):
    print(f"\nTEST 2: {len(C)} conditional calls | entered at once + reversal exit {C.rev60.mean():+.1f} | on 1m confirmation {C.cond_entry.mean():+.1f} "
          f"(skipped {int(C.cond_skip.sum())}) | his own holds {C.own.mean():+.1f}")
    print("  LEAD 2:", C.cond_entry.mean() - C.rev60.mean() >= 3)

# ---- Test 3: copy bot, 3-class leave-one-out, labels as clicked vs note-adjusted
Fv = []
for r in M.itertuples():
    fv = []
    for w, nd, fm, tag in SPEC: fv += feats64(bars(r.date, r.t, w, nd, fm))
    Fv.append(fv + rules(r.date, r.t)[0])
X = np.nan_to_num(np.array(Fv, float)); CL = ["buy", "hold", "sell"]


def loo3(lab):
    yv = np.array([CL.index(x) for x in lab]); n = len(yv); P = np.zeros((n, 3))
    for i in range(n):
        tr = np.arange(n) != i
        for k in range(3): P[i, k] = fit(X[tr], (yv[tr] == k).astype(float), 1.0)(X[i:i + 1])[0]
    return yv, P.argmax(1)


def kappa(a, b):
    po = np.mean(a == b); pe = sum(np.mean(a == k) * np.mean(b == k) for k in range(3)); return (po - pe) / (1 - pe)


res = {}
for nm, lab in (("as clicked", M.dir.values), ("note-adjusted", M.dir2.values)):
    yv, pv = loo3(lab); res[nm] = (yv, pv)
    print(f"\nTEST 3 copy bot [{nm}] n {len(yv)} mix {np.bincount(yv, minlength=3).tolist()} | exact {np.mean(yv == pv):.1%} | kappa {kappa(yv, pv):+.3f} | "
          f"majority {np.bincount(yv).max() / len(yv):.1%} | bot calls {np.bincount(pv, minlength=3).tolist()}")
print("  LEAD 3:", kappa(*res["note-adjusted"]) >= kappa(*res["as clicked"]) + 0.10)

# ---- Test 4: the bot's own calls (note-adjusted model), priced
yv, pv = res["note-adjusted"]; B = []
for r, p in zip(M.itertuples(), pv):
    if CL[p] == "hold": continue
    sgn = 1 if CL[p] == "buy" else -1; s = opt_series(r.id, r.t, "C" if sgn > 0 else "P")
    if s is None: continue
    B.append(dict(f60=ret(s, r.t, r.t + 61), rev60=ret(s, r.t, reversal_exit(r.date, r.t, sgn, 60))))
B = pd.DataFrame(B)
print(f"\nTEST 4 bot's own {len(B)} priced calls: fixed 60 {B.f60.mean():+.1f} (trim {trim(B.f60):+.1f}) | reversal exit {B.rev60.mean():+.1f} (trim {trim(B.rev60):+.1f})")
R.to_csv(os.path.join(AN, "bot_rerun_clarif5_7_v1.csv"), index=False)
