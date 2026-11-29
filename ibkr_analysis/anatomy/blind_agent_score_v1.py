"""Score PREREG_2026-11-27_blind-agent-trade_v1.md: the agent's blind calls vs the owner's on Desk moments m060-m119."""
import glob, json
import numpy as np, pandas as pd

G = json.load(open(r"agent_blind_trade\agent_calls.json", encoding="utf8")); MAP = json.load(open("agent_blind_trade_MAPPING_do_not_share.json"))
A = {}
for f in glob.glob(r"replay_desk_answers\data\users\me\m*.json"):
    a = json.load(open(f, encoding="utf8")); A[a["mid"]] = a
K = json.load(open(r"D:\0dte\ibkr_analysis\paper_bots\replay_desk_key_v1.json")); Q = pd.read_parquet(r"owner_calls_options\extract_quotes_v1.parquet")
rows = []
for c in G["calls"]:
    mid = MAP[c["id"]]; a = A[mid]
    rows.append(dict(xid=c["id"], mid=mid, ag=c["call"], ag_h=c.get("hold_min"), conf=c.get("confidence"), own=a["dir"], own_h=a["horizon"],
                     **{f"m{h}": a[f"m{h}"] for h in (5, 15, 30, 60)}))
R = pd.DataFrame(rows); assert len(R) >= 25 and R.mid.nunique() == len(R)
print("agent calls:", R.ag.value_counts().to_dict(), "| his calls:", R.own.value_counts().to_dict(), "| agent holds (min):", R.ag_h.value_counts().to_dict())
agree = (R.ag == R.own).mean(); pa, po = R.ag.value_counts(normalize=True), R.own.value_counts(normalize=True)
chance = sum(pa.get(k, 0) * po.get(k, 0) for k in ("buy", "hold", "sell"))
both = R[(R.ag != "hold") & (R.own != "hold")]
print(f"\n1. SAME CALL (buy / hold / sell): {agree:.0%} (chance given their call mixes {chance:.0%}); kappa {(agree - chance) / (1 - chance):+.2f}")
print(f"   where both trade ({len(both)}): same direction {(both.ag == both.own).mean():.0%}")
print(pd.crosstab(R.own, R.ag, rownames=["his call"], colnames=["agent call"]))
sg = lambda s: s.map({"buy": 1, "sell": -1, "hold": 0})   # noqa: E731
R["ag_mv"] = [sg(pd.Series([x]))[0] * r[f"m{int(h)}"] if x != "hold" else np.nan for x, h, (_, r) in zip(R.ag, R.ag_h.fillna(60), R.iterrows())]
R["own_mv"] = [sg(pd.Series([x]))[0] * r[f"m{int(h)}"] if x != "hold" else np.nan for x, h, (_, r) in zip(R.own, R.own_h, R.iterrows())]
print("\n2. SPY DIRECTION at each one's holding time")
for nm, col in (("owner", "own_mv"), ("agent", "ag_mv")):
    x = R[col].dropna(); print(f"   {nm}: trades {len(x)} right {np.mean(x > 0):.0%} mean {x.mean():+.3f}%")


def leg(mid, h, right):
    q = Q[Q.id == mid]; t = K[mid]["t"]; q1 = q[q.minute == t + 1]
    if not len(q1): return None
    if q.und.iloc[0] == "SPY": S = q.s0.iloc[0]
    else:
        c = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K"); p = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
        j = pd.concat([((c.bid + c.ask) / 2).rename("C"), ((p.bid + p.ask) / 2).rename("P")], axis=1, join="inner").dropna()
        if not len(j): return None
        k0 = (j.C - j.P).abs().idxmin(); S = k0 + j.loc[k0, "C"] - j.loc[k0, "P"]
    kk = min(sorted(set(q1.K)), key=lambda k: abs(k - S)); s = q[(q.right == right) & (q.K == kk)].set_index("minute").sort_index()
    if (t + 1) not in s.index or not s.loc[t + 1].ask > 0: return None
    a0 = float(s.loc[t + 1].ask); x = s[(s.index <= t + 1 + h) & (s.ask > 0)].iloc[-1]; return (max(np.nan_to_num(float(x.bid)), 0) - a0) / a0 * 100


print("\n3. REAL SAME-DAY OPTIONS (ask in / bid out; moments with no same-day option left out)")
rng = np.random.default_rng(9)
for nm, dc, hc in (("owner", "own", "own_h"), ("agent", "ag", "ag_h")):
    out, plc = [], []
    for _, r in R[R[dc] != "hold"].iterrows():
        h = int(r[hc]); c, p = leg(r.mid, h, "C"), leg(r.mid, h, "P")
        if c is None or p is None: continue
        out.append(c if r[dc] == "buy" else p); plc.append((c, p))
    out = np.array(out); P = np.array(plc)
    if not len(out): continue
    sim = np.where(rng.integers(0, 2, (10000, len(P))).astype(bool), P[:, 0], P[:, 1]).mean(1); s = np.sort(out)
    print(f"   {nm}: priced {len(out)} | win {np.mean(out > 0):.0%} | mean {out.mean():+.1f}% | trimmed (2 best + 2 worst out) {s[2:-2].mean():+.1f}% | random >= it {np.mean(sim >= out.mean()):.2f}")
R.to_csv(r"agent_blind_trade_scored_v1.csv", index=False)
