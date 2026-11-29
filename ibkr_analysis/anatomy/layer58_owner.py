"""Layer 5 + 8 - owner's reversal rule as a costed trade (SPY shares, MES). PREREG_2026-11-22_layer5-8-owner-rule.md.
Owner's rule is confidential and stays local.  python -I layer58_owner.py <panel parquet> <out dir>"""
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); OUT = sys.argv[2]; G = P.G; rng = np.random.default_rng(8)
DES = [str(y) for y in range(2016, 2020)]; CON = [str(y) for y in range(2020, 2024)]
B = P.bars("15m"); H = P.bars("1h")
c, h, l = B["c"], B["h"], B["l"]; s = pd.Series(c)
ma, sd = s.rolling(20).mean().values, s.rolling(20).std(ddof=0).values
d_ = s.diff(); up = d_.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); dn = (-d_.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
rsi = (100 * up / (up + dn)).values
hh, ll = pd.Series(h).rolling(21).max().values, pd.Series(l).rolling(21).min().values
mid = pd.Series(np.where(hh > ll, (c - ll) / np.where(hh > ll, hh - ll, 1) * 100, 50.0)).ewm(alpha=1 / 5, adjust=False).mean().values
hs = pd.Series(H["c"]).diff(); hu = hs.clip(lower=0).ewm(alpha=1 / 6, adjust=False).mean(); hd = (-hs.clip(upper=0)).ewm(alpha=1 / 6, adjust=False).mean()
hrsi = (100 * hu / (hu + hd)).values; j = np.searchsorted(H["key"], B["key"], side="right") - 1; hr = np.where(j >= 0, hrsi[np.clip(j, 0, None)], np.nan)
bear = (c > ma + 2 * sd) & (rsi > 80) & (mid > 80) & (hr > 80); bull = (c < ma - 2 * sd) & (rsi < 25) & (mid < 20) & (hr < 25)
SIG = [(k, 1) for k in np.where(bull)[0]] + [(k, -1) for k in np.where(bear)[0]]
SIG = [(k, d) for k, d in SIG if B["endm"][k] < 389]
# 15m swing lows / highs confirmed (frozen Layer 1) as minute keys for the trailing stop
sw = [(B["day"][kn], B["endm"][kn], kind, p) for kn, i, kind, p in B["piv"]]
SW = pd.DataFrame(sw, columns=["day", "m", "kind", "px"])
SWd = {k: g for k, g in SW.groupby("day")}
Cm, Hm, Lm, Om = G["close"], G["high"], G["low"], G["open"]
EXITS = ["T30", "T60", "T90", "TCL", "STOP90", "TRAIL", "GETAWAY"]


def trade(i, e, d, entry_mode, ex, sig_hi, sig_lo):
    """i day, e = signal bar end minute index, d direction. returns gross bp."""
    t0 = e if entry_mode == "close" else e + 1
    p0 = Cm[i, e] if entry_mode == "close" else Om[i, e + 1]
    last = 389
    if ex in ("T30", "T60", "T90"):
        t1 = min(t0 + int(ex[1:]), last); return d * (Cm[i, t1] / p0 - 1) * 1e4
    if ex == "TCL":
        return d * (Cm[i, last] / p0 - 1) * 1e4
    if ex == "STOP90":
        stop = sig_lo if d > 0 else sig_hi; t1 = min(t0 + 90, last)
        for t in range(t0 + 1, t1 + 1):
            if (d > 0 and Lm[i, t] <= stop) or (d < 0 and Hm[i, t] >= stop):
                px = min(stop, Om[i, t]) if d > 0 else max(stop, Om[i, t]); return d * (px / p0 - 1) * 1e4
        return d * (Cm[i, t1] / p0 - 1) * 1e4
    if ex == "TRAIL":
        stop = sig_lo if d > 0 else sig_hi; g = SWd.get(i)
        for t in range(t0 + 1, last + 1):
            if g is not None:
                new = g[(g.m == t) & (g.kind == ("L" if d > 0 else "H"))]
                for px_ in new.px:
                    stop = max(stop, px_) if d > 0 else min(stop, px_)
            if (d > 0 and Lm[i, t] <= stop) or (d < 0 and Hm[i, t] >= stop):
                px = min(stop, Om[i, t]) if d > 0 else max(stop, Om[i, t]); return d * (px / p0 - 1) * 1e4
        return d * (Cm[i, last] / p0 - 1) * 1e4
    if ex == "GETAWAY":
        t10 = min(t0 + 10, last)
        if d * (Cm[i, t10] - p0) <= 0:
            return d * (Cm[i, t10] / p0 - 1) * 1e4
        return d * (Cm[i, min(t0 + 90, last)] / p0 - 1) * 1e4


def run(sigs, entry_mode, ex, day_override=None):
    out = []
    for n_, (k, d) in enumerate(sigs):
        i = B["day"][k] if day_override is None else day_override[n_]; e = B["endm"][k]
        g = trade(i, e, d, entry_mode, ex, h[k] if day_override is None else Hm[i, e - 14:e + 1].max(), l[k] if day_override is None else Lm[i, e - 14:e + 1].min())
        cost = 2 * (0.0035 + 0.001) / Cm[i, e] * 1e4
        out.append((B["day"][k] if day_override is None else i, P.YEAR[i], g, cost))
    return pd.DataFrame(out, columns=["day", "yr", "gross", "cost"])


def summ(T, mult=1.0, mes=False):
    net = T.gross - (0.71 if mes else T.cost * mult)
    g = net.groupby(T.day).sum(); t = g.mean() / (g.std(ddof=1) + 1e-12) * np.sqrt(len(g))
    w, lo_ = net[net > 0], net[net < 0]; cum = np.cumsum(net.values)
    return dict(n=len(T), mean=net.mean(), t=t, win=100 * (net > 0).mean(), aw=w.mean(), al=lo_.mean(),
                pf=w.sum() / -lo_.sum() if len(lo_) else np.nan, dd=(cum - np.maximum.accumulate(np.r_[0, cum])[1:]).min(), tot=net.sum())


fmt = lambda s: (f"n {s['n']:4d} | net {s['mean']:+6.2f} bp/trade (day t {s['t']:+5.2f}) | win {s['win']:4.1f}% | avg win {s['aw']:+6.1f} / loss {s['al']:+6.1f} | "
                 f"PF {s['pf']:.2f} | total {s['tot']:+7.0f} bp | max DD {s['dd']:+6.0f} bp")
lines = ["LAYER 5 + 8 - OWNER'S REVERSAL RULE AS A COSTED TRADE (15m signals; SPY-share costs unless stated)", ""]
sd_ = [(k, d) for k, d in SIG if P.YEAR[B["day"][k]] in DES]; sc_ = [(k, d) for k, d in SIG if P.YEAR[B["day"][k]] in CON]
lines.append(f"signals 2016-19: {len(sd_)} ({sum(1 for _, d in sd_ if d > 0)} buys) | 2020-23: {len(sc_)} | months 96 -> ~{len(SIG) / 96:.1f} per month")
best = None
for em in ("close", "next-open"):
    for ex in EXITS:
        s_ = summ(run(sd_, em, ex)); lines.append(f"  DESIGN {em:9s} {ex:8s} {fmt(s_)}")
        if best is None or s_["mean"] > best[2]["mean"]:
            best = (em, ex, s_)
em, ex, _ = best
lines.append(f"\nCHOSEN ON DESIGN: entry at {em}, exit {ex}")
Tc = run(sc_, em, ex); sC = summ(Tc); s2 = summ(Tc, 2.0); sM = summ(Tc, mes=True)
py = {y: summ(Tc[Tc.yr == y])["mean"] for y in CON}
draws = []
con_days = np.array([P.di[d] for d in P.DAYS if d[:4] in CON])
for _ in range(200):
    rd = rng.choice(con_days, len(sc_)); draws.append(summ(run(sc_, em, ex, day_override=rd))["mean"])
p95 = np.percentile(draws, 95)
ok = sC["mean"] > 0 and sC["t"] >= 2 and sC["mean"] > p95 and s2["mean"] > 0 and sum(v > 0 for v in py.values()) >= 3
lines += [f"  CONFIRM 2020-23 SPY shares : {fmt(sC)}", f"  CONFIRM 2020-23 2x costs   : {fmt(s2)}", f"  CONFIRM 2020-23 MES        : {fmt(sM)}",
          f"  by year: " + " ".join(f"{y} {v:+.2f}" for y, v in py.items()) + f" | placebo mean {np.mean(draws):+.2f}, 95th pct {p95:+.2f}",
          f"  VERDICT: {'PASS' if ok else 'FAIL'}"]
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer58_owner_report.txt"), "w", encoding="utf-8").write(txt)
