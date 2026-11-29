"""Bot (Claude's rule copies) vs owner, priced the same way as price_owner_calls_v1 on real SPXW same-day quotes (27 Nov 2026, not pre-registered:
a descriptive comparison for the owner's question "how close am I vs my bot")."""
import glob, json, os
import numpy as np, pandas as pd
Q = pd.read_parquet("extract_quotes_tb_v1.parquet")
K = {}
for kf in ("teachback_key_v1_LOCAL_ONLY.json", "teachback_r2_key_LOCAL_ONLY.json"):
    K.update(json.load(open(os.path.join("D:/0dte/ibkr_analysis/paper_bots", kf))))
R1 = {json.load(open(f, encoding="utf8"))["mid"]: json.load(open(f, encoding="utf8")) for f in glob.glob(r"..\teachback_answers\data\users\me\t*.json")}
R2 = {c["id"]: c["claude"] for f in sorted(glob.glob(r"..\teachback_r2_src\r[0-9].json")) for c in json.load(open(f, encoding="utf8"))}


def legs(mid_, h):
    q = Q[Q.id == mid_]; t = K[mid_]["t"]; q1 = q[q.minute == t + 1]
    c = q1[(q1.right == "C") & (q1.bid > 0)].set_index("K"); p = q1[(q1.right == "P") & (q1.bid > 0)].set_index("K")
    j = pd.concat([((c.bid + c.ask) / 2).rename("C"), ((p.bid + p.ask) / 2).rename("P")], axis=1, join="inner").dropna()
    if not len(j): return None
    k0 = (j.C - j.P).abs().idxmin(); S = k0 + j.loc[k0, "C"] - j.loc[k0, "P"]; kk = min(sorted(set(q1.K)), key=lambda k: abs(k - S)); out = {}
    for r in "CP":
        s = q[(q.right == r) & (q.K == kk)].set_index("minute").sort_index()
        if (t + 1) not in s.index: return None
        a0 = float(s.loc[t + 1].ask); x = s[(s.index <= t + 1 + h) & (s.ask > 0)].iloc[-1]; out[r] = (max(np.nan_to_num(float(x.bid)), 0) - a0) / a0 * 100
    return out


def book(name, calls):
    rows = []
    for mid_, d, h in calls:
        L = legs(mid_, h)
        if L: rows.append(dict(own=L["C"] if d == "buy" else L["P"], C=L["C"], P=L["P"]))
    T = pd.DataFrame(rows)
    if not len(T): return
    rng = np.random.default_rng(5); f = rng.integers(0, 2, size=(10000, len(T))).astype(bool); p = np.where(f, T.C.values, T.P.values).mean(axis=1)
    s = np.sort(T.own.values)
    print(f"{name:44s} n {len(T):2d} | win {np.mean(T.own > 0):4.0%} | mean {T.own.mean():+6.1f}% | trimmed (drop 2 best + 2 worst) {s[2:-2].mean() if len(s) > 4 else float('nan'):+6.1f}% | random >= it {np.mean(p >= T.own.mean()):.2f}")


book("BOT v1 (round 1 rules, 60 min)", [(m, a["claude_dir"], 60) for m, a in R1.items() if a["claude_dir"] != "hold"])
book("BOT v2 (round 2 rules, its own exit)", [(m, c["dir"], c["exit_min"]) for m, c in R2.items() if c["dir"] != "hold"])
book("BOT v2 (round 2 rules, held 60 min)", [(m, c["dir"], 60) for m, c in R2.items() if c["dir"] != "hold"])
book("OWNER on round 1 moments (his own call, 60 min)", [(m, a["own"], 60) for m, a in R1.items() if a.get("own") in ("buy", "sell")])
book("OWNER on round 1 moments (his own call, 15 min)", [(m, a["own"], 15) for m, a in R1.items() if a.get("own") in ("buy", "sell")])
