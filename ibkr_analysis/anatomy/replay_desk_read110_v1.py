"""Read the owner's Replay Desk decisions (110 so far, 27 Nov 2026) and check NEW0 中线 (SMA(RSV21,5,1)) on 1h / 4h / D at each decision.
Same candles as the page: earlier days from the stored bars, today's candle built from today's 1-minute bars before the decision
(1h: finished candles only; 4h / D: the forming candle included, as the page shows them)."""
import glob, json, math
import numpy as np

A = {}
for f in glob.glob(r"replay_desk_answers\data\users\me\m*.json"):
    d = json.load(open(f, encoding="utf8")); d = d.get("data", d); A[d.get("mid") or f[-9:-5]] = d
M = {}
for f in glob.glob(r"replay_desk_src\c*.json"):
    for mo in json.load(open(f)): M[mo["id"]] = mo


def sma_cn(x, n):
    y, p = [], math.nan
    for v in x:
        if np.isfinite(v): p = v if not np.isfinite(p) else (v + (n - 1) * p) / n
        y.append(p)
    return y


def mid(bars):
    h = [b[2] for b in bars]; l = [b[3] for b in bars]; c = [b[4] for b in bars]; r = []
    for i in range(len(c)):
        if i < 20: r.append(math.nan); continue
        H, L = max(h[i - 20:i + 1]), min(l[i - 20:i + 1]); r.append((c[i] - L) / (H - L) * 100 if H > L else math.nan)
    return sma_cn(r, 5)[-1] if c else math.nan


def rows(o): return [(o["d"][i], o["m"][i], o["h"][i], o["l"][i], o["c"][i], o["o"][i]) for i in range(len(o["m"]))]


def today_agg(m1, w, t, forming):
    out = {}
    for d, m, h, l, c, o in m1:
        if d != 0 or m >= t: continue
        k = 570 + w * ((m - 570) // w)
        if k not in out: out[k] = [0, k, h, l, c, o]
        else: out[k][2] = max(out[k][2], h); out[k][3] = min(out[k][3], l); out[k][4] = c
    return [tuple(v) for k, v in sorted(out.items()) if forming or k + w <= t]


def bars(mo, tf):
    m1 = [(d, m, h, l, c, o) for d, m, h, l, c, o in rows(mo["m1"])]
    prior = [b for b in rows(mo[{60: "m60", 240: "h4", 390: "dy"}[tf]]) if b[0] < 0]
    return prior + today_agg(m1, tf, mo["t"], tf >= 240)


out = []
for k, a in sorted(A.items()):
    mo = M[k]; z = {tf: mid(bars(mo, tf)) for tf in (60, 240, 390)}
    D = bars(mo, 390); c = [b[4] for b in D]; mb = np.mean(c[-20:])
    out.append(dict(id=k, dir=a["dir"], mine=a.get("mine"), z=z, above_dmid=c[-1] > mb))

tr = [r for r in out if r["dir"] != "hold" and r["mine"] is not None]
right = lambda R: (sum(r["mine"] > 0 for r in R), len(R), np.mean([r["mine"] for r in R]) if R else float("nan"))
print("decisions", len(out), "holds", sum(r["dir"] == "hold" for r in out))
for name, R in (("all", tr), ("m000-m068", [r for r in tr if r["id"] < "m069"]), ("m069+", [r for r in tr if r["id"] >= "m069"]),
                ("buys", [r for r in tr if r["dir"] == "buy"]), ("sells", [r for r in tr if r["dir"] == "sell"])):
    w, n, mu = right(R); print(f"{name:10s} {w}/{n} right ({w / n:.0%}), avg {mu:+.3f}%")
print("\nNEW0 看底 (中线 < 20) on 1h / 4h / D at the decision, buys only:")
B = [r for r in tr if r["dir"] == "buy"]
for tf in (60, 240, 390):
    on = [r for r in B if r["z"][tf] < 20]; off = [r for r in B if not r["z"][tf] < 20]
    for lab, R in (("看底", on), ("no 看底", off)):
        if R: w, n, mu = right(R); print(f"  {tf:>3}: {lab:7s} {w}/{n} right, avg {mu:+.3f}%")
anyb = [r for r in B if min(r["z"].values()) < 20]
for lab, R in (("看底 on any of 1h/4h/D", anyb), ("看底 on any, daily above its middle band", [r for r in anyb if r["above_dmid"]]),
               ("看底 on any, daily below its middle band", [r for r in anyb if not r["above_dmid"]])):
    if R: w, n, mu = right(R); print(f"  {lab}: {w}/{n} right, avg {mu:+.3f}%")
S = [r for r in tr if r["dir"] == "sell"]; tp = [r for r in S if max(r["z"].values()) > 80]
if tp: w, n, mu = right(tp); print(f"\nSells with 看顶 on any of 1h/4h/D: {w}/{n} right, avg {mu:+.3f}%  (all sells {right(S)[0]}/{len(S)})")
