"""First look at Gemini's ideas 1, 2 and 8 (18 Nov 2026), BLIND versions (no model filter) on 2018-2023 trade bars. 2024 locked.
 I1: 15:55, sell a $2-wide call spread expiring next trading day (short strike about 0.75 x straddle above spot), hold to expiry. Mirror put spread too.
 I2: 10:00, sell the 0DTE at-the-money put, buy the same strike expiring 2 trading days later; 0DTE settles, back leg sold 15:45-16:00.
 I8: 10:30, 0DTE iron fly: sell ATM call + put, buy $5 wings; all settle at the close (one extra leg cost charged for closing the body).
Fills: sell at last trade - 2c, buy at last trade + 2c (uncalibrated for spreads), $1.04 per leg."""
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent; ROOT = HERE.parent; FEE, SL = 1.04, 0.02
s = pd.read_parquet(r"D:\0dte\market_data\hf_spy_stock_1m_pre20251103.parquet", columns=["ts", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et >= "2018-01-01") & (s.et < "2024-01-01")]
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute; s = s[(s.m >= 570) & (s.m < 960)]
SP = s.set_index(["d", "m"]).close.to_dict(); CL = s.sort_values("m").groupby("d").close.last().to_dict(); days = sorted(CL); di = {d: i for i, d in enumerate(days)}
rows = []


def last(z, lo, hi):
    x = z[(z.m >= lo) & (z.m < hi)].sort_values("m")
    return x.groupby(["d", "expiry", "strike", "right"]).close.last().to_dict()


for y in range(2018, 2024):
    a = pd.read_parquet(ROOT / f"hf_dte15_{y}.parquet", columns=["d", "m", "expiry", "strike", "right", "close"])
    b = pd.read_parquet(ROOT / f"hf_0dte_{y}.parquet", columns=["d", "hm", "strike", "right", "close"]); b["m"] = b.hm.str[:2].astype(int) * 60 + b.hm.str[3:].astype(int); b["expiry"] = b.d
    assert max(a.d.max(), b.d.max()) < "2024-01-01"
    A955, A1000, A1600 = last(a, 950, 955), last(a, 595, 600), last(a, 945, 960); B1000, B1030 = last(b, 595, 600), last(b, 625, 630)
    for d in [x for x in days if x.startswith(str(y))]:
        i = di[d]
        # ---- I1: overnight credit spreads, 1 trading day to expiry
        if i + 1 < len(days) and (d, 954) in SP:
            e = days[i + 1]; S = SP[(d, 954)]; K0 = float(round(S)); c0, p0 = A955.get((d, e, K0, "C")), A955.get((d, e, K0, "P"))
            if c0 and p0:
                off = max(1.0, round(0.75 * (c0 + p0)))
                for rt, sg in (("C", 1.0), ("P", -1.0)):
                    ks = K0 + sg * off; kl = ks + sg * 2; ps, pl = A955.get((d, e, ks, rt)), A955.get((d, e, kl, rt))
                    if ps and pl and ps - pl - 2 * SL > 0.05:
                        cr = ps - pl - 2 * SL; loss = min(2.0, max(0.0, sg * (CL[e] - ks)))
                        rows.append(dict(idea=f"I1 overnight {'call' if rt == 'C' else 'put'} credit spread", d=d, usd=(cr - loss) * 100 - 2 * FEE, risk=(2 - cr) * 100))
        # ---- I2: 0DTE / 2DTE put calendar at 10:00
        if i + 2 < len(days) and (d, 599) in SP:
            e2 = days[i + 2]; S = SP[(d, 599)]; K = float(round(S)); p0 = B1000.get((d, d, K, "P")); p2 = A1000.get((d, e2, K, "P"))
            if p0 and p2 and p2 > p0:
                x = A1600.get((d, e2, K, "P")); x = max(0.0, K - CL[d]) if x is None else x
                usd = ((p0 - SL) - max(0.0, K - CL[d]) - (p2 + SL) + max(0.0, x - SL)) * 100 - 3 * FEE
                rows.append(dict(idea="I2 0DTE/2DTE put calendar", d=d, usd=usd, risk=(p2 - p0 + 2 * SL) * 100))
        # ---- I8: 0DTE iron fly at 10:30, $5 wings
        if (d, 629) in SP:
            S = SP[(d, 629)]; K = float(round(S)); q = [B1030.get((d, d, K, "C")), B1030.get((d, d, K, "P")), B1030.get((d, d, K + 5, "C")), B1030.get((d, d, K - 5, "P"))]
            if all(v is not None for v in q) and q[0] + q[1] - q[2] - q[3] - 4 * SL > 0.3:
                cr = q[0] + q[1] - q[2] - q[3] - 4 * SL; loss = min(5.0, abs(CL[d] - K))
                rows.append(dict(idea="I8 0DTE iron fly $5 wings", d=d, usd=(cr - loss) * 100 - 4 * FEE - (FEE + 2), risk=(5 - cr) * 100, absmove=abs(CL[d] / S - 1) * 100))
    print(y, len(rows), flush=True)
R = pd.DataFrame(rows); R.to_parquet(HERE / "gem_ideas.parquet", index=False)


def st(v):
    n = len(v); return dict(n=n, mean=round(v.mean(), 1), median=round(float(np.median(v)), 1), t=round(v.mean() / (v.std(ddof=1) / math.sqrt(n)), 2), win=round((v > 0).mean(), 2), worst=round(v.min()), total=round(v.sum()))


out = []
for idea, g in R.groupby("idea"):
    out.append(dict(idea=idea, period="2018-2023", avg_risk=round(g.risk.mean()), **st(g.usd.to_numpy()))); p = g[g.d >= "2022-05-16"]
    out.append(dict(idea=idea, period="after May 2022", avg_risk=round(p.risk.mean()), **st(p.usd.to_numpy())))
pd.set_option("display.width", 220)
txt = pd.DataFrame(out).to_string(index=False) + "\n\nmean $ by year:\n" + R.groupby(["idea", R.d.str[:4]]).usd.mean().round(1).unstack().to_string()
f = R[R.idea.str.startswith("I8")].copy(); f["move_bucket"] = pd.qcut(f.absmove, 5, labels=["smallest moves", "2", "3", "4", "largest moves"])
txt += "\n\nI8 iron fly by ACTUAL size of the rest-of-day move (hindsight, shows what a perfect move filter is worth):\n" + f.groupby("move_bucket", observed=True).usd.agg(["count", "mean"]).round(1).to_string()
open(HERE / "gem_ideas.txt", "w", encoding="utf-8").write(txt); print(txt)
