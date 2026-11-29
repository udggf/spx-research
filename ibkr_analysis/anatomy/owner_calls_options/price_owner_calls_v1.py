"""PREREG_2026-11-27_owner-calls-real-options_v1.md: price the owner's Buy / Sell calls on real same-day option quotes (laptop only)."""
import glob, json
import numpy as np, pandas as pd

Q = pd.read_parquet("extract_quotes_v1.parquet")
K = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\replay_desk_key_v1.json"))
A = {}
for f in glob.glob(r"..\replay_desk_answers\data\users\me\m*.json"):
    a = json.load(open(f, encoding="utf8")); A[a["mid"]] = a


def leg(q, t, h, right, strike):
    s = q[(q.right == right) & (q.K == strike)].set_index("minute").sort_index()
    if (t + 1) not in s.index: return None
    e = s.loc[t + 1]; ask0, bid0 = float(e.ask), float(e.bid)
    if not (ask0 > 0 and bid0 >= 0): return None
    x = s[(s.index <= t + 1 + h) & (s.ask > 0)]
    x = x.iloc[-1]; bid1, ask1 = max(np.nan_to_num(float(x.bid)), 0.0), float(x.ask)
    return dict(ret=(bid1 - ask0) / ask0 * 100, mid=((bid1 + ask1) / 2 - (bid0 + ask0) / 2) / ((bid0 + ask0) / 2) * 100, usd=(bid1 - ask0) * 100,
                ask0=ask0, spread0=(ask0 - bid0) / ((ask0 + bid0) / 2) * 100)


rows = []
for mid_, a in sorted(A.items()):
    if a["dir"] == "hold": continue
    q = Q[Q.id == mid_]
    if not len(q): continue
    t, h = K[mid_]["t"], a["horizon"]; und = q.und.iloc[0]
    q1 = q[q.minute == t + 1]
    if und == "SPY":
        S = q.s0.iloc[0]
    else:
        c = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K"); p = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
        j = pd.concat([((c.bid + c.ask) / 2).rename("C"), ((p.bid + p.ask) / 2).rename("P")], axis=1, join="inner").dropna()
        if not len(j): continue
        k0 = (j.C - j.P).abs().idxmin(); S = k0 + j.loc[k0, "C"] - j.loc[k0, "P"]
    strikes = sorted(set(q1.K)); 
    if not strikes: continue
    kk = min(strikes, key=lambda k: abs(k - S))
    L = {r: leg(q, t, h, r, kk) for r in "CP"}
    if L["C"] is None or L["P"] is None: continue
    own = L["C"] if a["dir"] == "buy" else L["P"]
    rows.append(dict(id=mid_, und=und, dir=a["dir"], h=h, late=mid_ >= "m069", own=own["ret"], own_mid=own["mid"], usd=own["usd"],
                     call=L["C"]["ret"], put=L["P"]["ret"], ask0=own["ask0"], spread0=own["spread0"], spy_move=a["mine"]))
T = pd.DataFrame(rows); T.to_csv("owner_calls_priced_v1.csv", index=False)
rng = np.random.default_rng(7)
flip = rng.integers(0, 2, size=(10000, len(T))).astype(bool)
plac = np.where(flip, T.call.values, T.put.values).mean(axis=1)


def line(name, R):
    if not len(R): return
    print(f"{name:34s} n {len(R):3d} | win {np.mean(R.own > 0):4.0%} | mean {R.own.mean():+6.1f}% (mid {R.own_mid.mean():+6.1f}%) | median {R.own.median():+6.1f}% | $ {R.usd.sum():+8.0f} | SPY move right {np.mean(R.spy_move > 0):4.0%}")


print("priced calls:", len(T), "of", sum(a["dir"] != "hold" for a in A.values()), "| SPY", int((T.und == "SPY").sum()), "SPX", int((T.und == "SPX").sum()))
print("entry spread (% of mid): median", round(T.spread0.median(), 1))
line("ALL", T); line("without the 2 best", T.sort_values("own").iloc[:-2])
line("before 4h/D (m000-m068)", T[~T.late]); line("with 4h/D (m069-m119)", T[T.late])
line("buys", T[T.dir == "buy"]); line("sells", T[T.dir == "sell"])
for h in (5, 15, 30, 60): line(f"holding {h} min", T[T.h == h])
line("SPY options (2018-2023)", T[T.und == "SPY"]); line("SPX options (2024-2025)", T[T.und == "SPX"])
print(f"\nplacebo (random Buy / Sell, same moments, 10,000 runs): mean {plac.mean():+.1f}%, 95th pct {np.percentile(plac, 95):+.1f}%; "
      f"share >= his mean {np.mean(plac >= T.own.mean()):.3f}")
print("always buy calls:", round(T.call.mean(), 1), "% | always buy puts:", round(T.put.mean(), 1), "%")
ok = T.own.mean() > 0 and T.own.mean() > np.percentile(plac, 95) and T.sort_values("own").iloc[:-2].own.mean() > 0
print("PASS (prereg):", ok)
