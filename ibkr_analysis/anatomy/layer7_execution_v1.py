"""Layer 7 execution identification. PREREG_2026-11-22_layer7-execution-identification-v1.md. Owner's rule confidential, local only.
python -I layer7_execution_v1.py <panel parquet> <fills.jsonl> <out dir>"""
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from context_lib import Panel  # noqa: E402
from signals_v1 import build  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
np.seterr(all="ignore")
P = Panel(sys.argv[1]); FILLS, OUT = sys.argv[2], sys.argv[3]; G = P.G
DES, CON = [str(y) for y in range(2016, 2020)], [str(y) for y in range(2020, 2024)]
B, S1, S2, isH, isL = build(P); n = B["n"]
Cm, Hm, Lm, Om = G["close"], G["high"], G["low"], G["open"]


def z2(a, na, b, nb):
    p = (a + b) / (na + nb); se = np.sqrt(p * (1 - p) * (1 / na + 1 / nb)); return (a / na - b / nb) / se if se > 0 and na and nb else np.nan


lines = ["LAYER 7 EXECUTION - IDENTIFICATION", ""]
for nm, sigs in (("S1 owner's rule", S1), ("S2 pooled passing reversals", S2)):
    R = []
    for k, d in sigs:
        i, e = B["day"][k], B["endm"][k]
        if e >= 380 or k + 4 >= n:
            continue
        lim = Cm[i, e]; true_rev = any((isH if d < 0 else isL)[k + dk] for dk in range(4))
        fill = {}
        for w in (5, 15):
            seg_l, seg_h = Lm[i, e + 1:min(e + 1 + w, 390)], Hm[i, e + 1:min(e + 1 + w, 390)]
            fill[w] = bool((seg_l <= lim - 0.01).any()) if d > 0 else bool((seg_h >= lim + 0.01).any())
        loser = d * (Cm[i, min(e + 90, 389)] - lim) <= 0
        delay = d * (Om[i, e + 1] - lim) / lim * 1e4
        R.append(dict(yr=P.YEAR[i], f5=fill[5], f15=fill[15], true=true_rev, loser=loser, delay=delay))
    R = pd.DataFrame(R); lines.append(f"== {nm}: {len(R)} signals")
    lines.append(f"   L7-1(a) limit at the signal close fills (1-cent trade-through): within 5 min {100 * R.f5.mean():.0f}%, within 15 min {100 * R.f15.mean():.0f}%")
    for w in (5, 15):
        out, ok = [], True
        for per, yrs in (("2016-19", DES), ("2020-23", CON)):
            x = R[R.yr.isin(yrs)]; a = x[x[f"f{w}"]]
            z = z2(a.loser.sum(), len(a), x.loser.sum(), len(x)); ok &= len(a) >= 30 and a.loser.mean() > x.loser.mean() and z >= 2
            out.append(f"{per}: filled losers {100 * a.loser.mean():.1f}% vs all {100 * x.loser.mean():.1f}% (z {z:+.1f}); "
                       f"filled true reversals {100 * a.true.mean():.0f}% vs all {100 * x.true.mean():.0f}%; unfilled losers {100 * x[~x[f'f{w}']].loser.mean():.0f}%")
        ys = [y for y in DES + CON if R[(R.yr == y) & R[f"f{w}"]].shape[0] >= 5]
        good = sum(R[(R.yr == y) & R[f"f{w}"]].loser.mean() > R[R.yr == y].loser.mean() for y in ys); ok &= good >= 0.75 * len(ys)
        lines.append(f"   L7-1(b) adverse selection, {w}-min fills: " + " | ".join(out) + f" | years {good}/{len(ys)} -> "
                     + ("PASS (limit fills ARE adversely selected)" if ok else "FAIL (no clear adverse selection)"))
    for per, yrs in (("2016-19", DES), ("2020-23", CON)):
        x = R[R.yr.isin(yrs)].delay
        lines.append(f"   L7-2 one-minute delay {per}: next open vs signal close, in the trade's direction: mean {x.mean():+.2f} bp, median {x.median():+.2f} bp "
                     "(positive = price moved away before the fill)")
    lines.append("")

# ---- L7-3 owner's real option execution (aggregates only, never ids)
rows = []
for line in open(FILLS, encoding="utf-8"):
    f = json.loads(line)["fill"]; r = f.get("raw") or {}
    if f.get("asset_category") != "OPT":
        continue
    und = f.get("underlying") or (f.get("symbol") or "")[:4]
    try:
        q = abs(float(f.get("quantity") or 0)); com = abs(float(f.get("commission") or 0))
    except ValueError:
        continue
    lat = np.nan
    try:
        a_ = pd.to_datetime(str(r.get("orderTime", "")).replace(";", " ")); b_ = pd.to_datetime(str(r.get("dateTime", "")).replace(";", " "))
        lat = (b_ - a_).total_seconds()
    except Exception:
        pass
    rows.append(dict(und=und, ot=r.get("orderType") or "?", q=q, com=com, cur=f.get("currency"), lat=lat))
X = pd.DataFrame(rows); X = X[X.q > 0]
lines.append("== L7-3 owner's real option execution (IBKR record, aggregates only)")
for und in ("SPX", "K200", "N225M", "SPY"):
    g = X[X.und == und]
    if not len(g):
        continue
    parts = []
    for ot in ("LMT", "MKT"):
        gg = g[g.ot == ot]
        if len(gg):
            lt = gg.lat.dropna()
            parts.append(f"{ot} {len(gg)} fills ({100 * len(gg) / len(g):.0f}%), commission {gg.com.sum() / gg.q.sum():.2f} {gg.cur.iloc[0]}/contract, "
                         f"order->fill median {lt.median():.0f}s (75th pct {lt.quantile(0.75):.0f}s, n {len(lt)})")
    lines.append(f"   {und}: " + " | ".join(parts))
txt = "\n".join(lines); print(txt)
open(os.path.join(OUT, "layer7_execution_v1_report.txt"), "w", encoding="utf-8").write(txt)
