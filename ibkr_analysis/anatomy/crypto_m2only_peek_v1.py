"""Unscored peek (owner 10 Dec: "through the M2 only now"): every recorded 15m window since 7 Dec, who cleared at the ask seen at decision,
held to the official result. Paper at the recorded best ask + fee 0.07 p (1 - p); no fill misses. Decides nothing; the 14 Dec read stands."""
import glob, json, math, datetime as dt
from collections import defaultdict

R = "/home/weatherbot/crypto_lab/data/newrule_paper"
out = {}
for l in open(f"{R}/outcomes.jsonl"):
    d = json.loads(l); out[(d["coin"], int(d["t0"]))] = int(d["up"])
T = []
for f in sorted(glob.glob(f"{R}/decisions_*.jsonl")):
    for l in open(f):
        try:
            d = json.loads(l)
        except Exception:
            continue
        m = (d.get("order") or {}).get("models") or {}
        s1, m2 = m.get("S1-base") or {}, m.get("M2") or {}
        ok1, ok2 = bool(s1.get("ok")), bool(m2.get("ok"))
        if not (ok1 or ok2):
            continue
        k = (d["coin"], int(d["t0"]))
        if k not in out:
            continue
        g = "both" if ok1 and ok2 else ("S1 only" if ok1 else "M2 only")
        mm = s1 if ok1 else m2
        side, p = mm.get("side"), float(mm.get("best") or 0)
        if not (0 < p < 1):
            continue
        if ok1 and ok2 and s1.get("side") != m2.get("side"):
            g = "both, opposite sides"
        won = (out[k] == 1) == (side == "Up")
        ret = ((1.0 if won else 0.0) - p - 0.07 * p * (1 - p)) / p
        h = dt.datetime.fromtimestamp(k[1] + 36000, dt.timezone.utc)
        T.append(dict(g=g, coin=k[0], t0=k[1], won=won, ret=ret, p=p, day=h.strftime("%d %b"), hb=h.hour // 6 * 6))


def line(v):
    if not v:
        return "0"
    n = len(v); m = sum(x["ret"] for x in v) / n
    sd = math.sqrt(sum((x["ret"] - m) ** 2 for x in v) / (n - 1)) if n > 1 else float("nan")
    return (f"{n:4d} won {sum(x['won'] for x in v) / n:5.1%} mean ask {sum(x['p'] for x in v) / n:.3f} {m:+6.1%} a trade "
            f"total {sum(x['ret'] for x in v):+6.1f} stakes (${3 * sum(x['ret'] for x in v):+7.2f} at $3) t {m / (sd / math.sqrt(n)) if n > 1 and sd > 0 else float('nan'):+.2f}")


print(f"windows with a clear: {len(T)}; {min(x['day'] for x in T)} - {max(x['day'] for x in T)} (AEST days)")
G = defaultdict(list)
for x in T:
    G[x["g"]].append(x)
for g in ("both", "S1 only", "M2 only", "both, opposite sides"):
    print(f"{g:22s} {line(G[g])}")
print(f"{'EITHER (as live)':22s} {line(T)}")
print(f"{'S1-base (S1 only+both)':22s} {line(G['S1 only'] + G['both'])}")
print("\nM2 only by day:")
for d in sorted({x['day'] for x in G['M2 only']}):
    print(f"   {d} {line([x for x in G['M2 only'] if x['day'] == d])}")
print("M2 only by coin:")
for c in ("BTC", "ETH", "SOL", "XRP"):
    print(f"   {c} {line([x for x in G['M2 only'] if x['coin'] == c])}")
print("S1 only by day:")
for d in sorted({x['day'] for x in G['S1 only']}):
    print(f"   {d} {line([x for x in G['S1 only'] if x['day'] == d])}")
