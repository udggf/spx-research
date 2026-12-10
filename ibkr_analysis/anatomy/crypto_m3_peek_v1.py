"""Unscored peek (owner 10 Dec: "M3 performance also"): recorded-only M3 v1 (p4) and M3 v2 (p5) on every recorded 15m window since they were
recorded. Same rule as the live models: clears when the best ask of its side <= floor(p_side - 0.0175 - 0.03, 2 dp), capped 0.60. Paper at the
recorded best ask + fee 0.07 p (1 - p), held to the official result. Decides nothing."""
import glob, json, math
from collections import defaultdict

R = "/home/weatherbot/crypto_lab/data/newrule_paper"
out = {}
for l in open(f"{R}/outcomes.jsonl"):
    d = json.loads(l); out[(d["coin"], int(d["t0"]))] = int(d["up"])
G = defaultdict(list)
n3 = n5 = 0
for f in sorted(glob.glob(f"{R}/decisions_*.jsonl")):
    for l in open(f):
        try:
            d = json.loads(l)
        except Exception:
            continue
        k = (d["coin"], int(d["t0"]))
        if k not in out or "books" not in d:
            continue
        m = (d.get("order") or {}).get("models") or {}
        s1 = bool((m.get("S1-base") or {}).get("ok")); m2 = bool((m.get("M2") or {}).get("ok"))
        for nm, sk, pk in (("M3 v1", "side4", "p4_side"), ("M3 v2", "side5", "p5_side")):
            if sk not in d or pk not in d:
                continue
            if nm == "M3 v1": n3 += 1
            else: n5 += 1
            side = d[sk]; asks = (d["books"].get(side) or {}).get("asks") or []
            if not asks:
                continue
            cap = min(math.floor((d[pk] - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60); p = float(asks[0][0])
            if p > cap + 1e-9 or not (0 < p < 1):
                continue
            won = (out[k] == 1) == (side == "Up")
            ret = ((1.0 if won else 0.0) - p - 0.07 * p * (1 - p)) / p
            s1side = (m.get("S1-base") or {}).get("side")
            x = dict(won=won, ret=ret, p=p)
            G[(nm, "all")].append(x)
            G[(nm, "alone (S1 and M2 did not clear)" if not (s1 or m2) else ("with S1-base, same side" if s1 and s1side == side else
                                                                         "with S1-base, opposite side" if s1 else "with M2 only"))].append(x)


def line(v):
    if not v: return "0"
    n = len(v); m = sum(x["ret"] for x in v) / n
    sd = math.sqrt(sum((x["ret"] - m) ** 2 for x in v) / (n - 1)) if n > 1 else 0
    t = m / (sd / math.sqrt(n)) if sd > 0 else float("nan")
    return f"{n:4d} won {sum(x['won'] for x in v) / n:5.1%} ask {sum(x['p'] for x in v) / n:.3f} {m:+6.1%} a trade ${3 * sum(x['ret'] for x in v):+7.2f} at $3  t {t:+.2f}"


print(f"windows with M3 v1 recorded {n3}, with M3 v2 {n5}")
for k in sorted(G):
    print(f"{k[0]:6s} {k[1]:34s} {line(G[k])}")
