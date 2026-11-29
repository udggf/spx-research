"""Full read of the owner's 120 Replay Desk decisions (27 Nov 2026). Reuses the candle / NEW0 code of replay_desk_read110_v1.py.
Controls on the SAME moments and horizons: 'always buy' and a 10,000-run random-direction placebo. Drift-adjusted = each call's move
minus (direction x the average move of all 120 moments at that horizon)."""
import json, random
import numpy as np
exec(open("replay_desk_read110_v1.py", encoding="utf8").read().split("tr = [")[0])


def mom(mo, tf, k=3):
    B = bars(mo, tf); c = [b[4] for b in B]; return c[-1] - c[-1 - k] if len(c) > k else np.nan


for r in out:
    a = A[r["id"]]; mo = M[r["id"]]
    r.update(h=a["horizon"], conf=a.get("conf"), v1=a.get("v1"), note=a.get("note", ""), mv={h: a.get(f"m{h}") for h in (5, 15, 30, 60)},
             m1h=mom(mo, 60), mD=mom(mo, 390, 1), secs=a.get("secs"), tf_act=a.get("tf_act"))
drift = {h: np.mean([r["mv"][h] for r in out]) for h in (5, 15, 30, 60)}
tr = [r for r in out if r["dir"] != "hold"]
sg = lambda r: 1 if r["dir"] == "buy" else -1
for r in tr: r["adj"] = r["mine"] - sg(r) * drift[r["h"]]


def line(name, R):
    if not R: return
    w = sum(r["mine"] > 0 for r in R); print(f"{name:44s} {w:3d}/{len(R):3d} right ({w / len(R):4.0%})  avg {np.mean([r['mine'] for r in R]):+.3f}%"
                                              f"  drift-adj {np.mean([r['adj'] for r in R]):+.3f}%")


print("drift per horizon (avg move of all 120 moments, %):", {h: round(v, 3) for h, v in drift.items()})
print("holds:", sum(r["dir"] == "hold" for r in out), " trades:", len(tr), " horizons:", {h: sum(r["h"] == h for r in tr) for h in (5, 15, 30, 60)})
line("ALL", tr); line("before 4h / D (m000-m068)", [r for r in tr if r["id"] < "m069"]); line("with 4h / D (m069-m119)", [r for r in tr if r["id"] >= "m069"])
line("buys", [r for r in tr if r["dir"] == "buy"]); line("sells", [r for r in tr if r["dir"] == "sell"])
for c in (1, 2, 3): line(f"confidence {c}", [r for r in tr if r["conf"] == c])
for h in (5, 15, 30, 60): line(f"horizon {h} min", [r for r in tr if r["h"] == h])
line("moments where the V1 rule fired", [r for r in tr if r["v1"]]); line("random moments", [r for r in tr if not r["v1"]])
line("V1 fired, he went WITH V1", [r for r in tr if r["v1"] and sg(r) == r["v1"]]); line("V1 fired, he went AGAINST V1", [r for r in tr if r["v1"] and sg(r) != r["v1"]])
line("without the best 2 trades", sorted(tr, key=lambda r: r["mine"])[:-2])
ab = [r["mv"][r["h"]] for r in tr]; print(f"\ncontrol 'always buy' on his trades and horizons: {sum(x > 0 for x in ab)}/{len(ab)} right, avg {np.mean(ab):+.3f}%")
w0 = sum(r["mine"] > 0 for r in tr); m0 = np.mean([r["mine"] for r in tr]); rng = random.Random(7); P = []
for _ in range(10000):
    s = [rng.choice((1, -1)) * r["mv"][r["h"]] for r in tr]; P.append((sum(x > 0 for x in s), np.mean(s)))
print(f"placebo (random buy / sell, 10,000 runs): share with >= {w0} right {np.mean([p[0] >= w0 for p in P]):.3f}; share with avg >= his {np.mean([p[1] >= m0 for p in P]):.3f}")
late = [r for r in tr if r["id"] >= "m069"]; w1 = sum(r["mine"] > 0 for r in late); m1 = np.mean([r["mine"] for r in late]); P = []
for _ in range(10000):
    s = [rng.choice((1, -1)) * r["mv"][r["h"]] for r in late]; P.append((sum(x > 0 for x in s), np.mean(s)))
print(f"placebo, with-4h/D part only: >= {w1} right {np.mean([p[0] >= w1 for p in P]):.3f}; avg >= his {np.mean([p[1] >= m1 for p in P]):.3f}")
print("\nhold moments: avg absolute 60-min move", round(np.mean([abs(r["mv"][60]) for r in out if r["dir"] == "hold"]), 3),
      "vs trades", round(np.mean([abs(r["mv"][60]) for r in tr]), 3))
print("\nNEW0 (中线) with trend / momentum, buys:")
B = [r for r in tr if r["dir"] == "buy"]
line("buys, 1h 看底", [r for r in B if r["z"][60] < 20]); line("buys, no 1h 看底", [r for r in B if not r["z"][60] < 20])
line("buys, 看底 on 1h/4h/D", [r for r in B if min(r["z"].values()) < 20])
line("  ... and 1h momentum up (last 3 1h closes)", [r for r in B if min(r["z"].values()) < 20 and r["m1h"] > 0])
line("  ... and 1h momentum still down", [r for r in B if min(r["z"].values()) < 20 and not r["m1h"] > 0])
line("buys, daily above its middle band", [r for r in B if r["above_dmid"]]); line("buys, daily below its middle band", [r for r in B if not r["above_dmid"]])
S = [r for r in tr if r["dir"] == "sell"]
line("sells, 看顶 on 1h/4h/D", [r for r in S if max(r["z"].values()) > 80]); line("sells, no 看顶", [r for r in S if not max(r["z"].values()) > 80])
line("sells, daily above its middle band", [r for r in S if r["above_dmid"]]); line("sells, daily below its middle band", [r for r in S if not r["above_dmid"]])
line("calls WITH the daily side (buy above / sell below mid)", [r for r in tr if (sg(r) > 0) == r["above_dmid"]])
line("calls AGAINST the daily side", [r for r in tr if (sg(r) > 0) != r["above_dmid"]])
print("\nworst 6 calls:"); [print(f"  {r['id']} {r['dir']:4s} h{r['h']:<2} {r['mine']:+.2f}%  {r['note'][:110]}") for r in sorted(tr, key=lambda r: r["mine"])[:6]]
print("best 6 calls:"); [print(f"  {r['id']} {r['dir']:4s} h{r['h']:<2} {r['mine']:+.2f}%  {r['note'][:110]}") for r in sorted(tr, key=lambda r: r["mine"])[-6:]]
