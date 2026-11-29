"""OPT-B Part AJ: take-profit / stop on the option itself for the dip-buy calls (PREREG_2026-11-24_optB-dip-buy-scrutiny_v1.md, Part AJ).
Laptop.  python -I -X utf8 optB_partAJ_option_exits_v1.py <anatomy dir> <option parquet>
Reuses Part AH's trades and quote table (exec of its top half).
"""
import json
import os
import sys

import numpy as np
import pandas as pd

A, OPT = sys.argv[1], sys.argv[2]; OUTD = os.path.join(A, "optB_out_v1"); COMM_O = 0.007
P = lambda *a: print(*a, flush=True)  # noqa: E731
src = open(os.path.join(A, "optB_partAH_options_max_v1.py"), encoding="utf-8").read().split("MULT, MIND = ")[0]
argv0 = sys.argv; sys.argv = ["x", A, OPT]; G = {}; exec(compile(src, "partAH_prep", "exec"), G); sys.argv = argv0
d, c, TT, Q, qdates, path = G["d"], G["c"], G["TT"], G["Q"], G["qdates"], G["path"]


def trade(i, x, mult, mind, tp, sl):
    dt, spot = d[i], c[i]
    if dt not in qdates:
        return None
    day = Q.loc[dt]
    exps = sorted(e for e in day.index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(dt)).days >= mind)
    if not exps:
        return None
    ex = exps[0]; ch = day.loc[ex]; ch = ch[(ch.ask >= 0.05) & (ch.ask >= ch.bid) & (ch.bid >= 0)]
    if not len(ch):
        return None
    K = float(ch.index.values[np.argmin(np.abs(ch.index.values - mult * spot))])
    if abs(K - mult * spot) > 2.0:
        return None
    ea = float(ch.loc[K, "ask"])
    days = [z for z in d[i + 1:x + 1] if z <= ex]
    if not days:
        return None
    last = days[-1]; how = "rule" if last == d[x] else "expiry"
    for k, z in enumerate(days):
        try:
            b = float(Q.loc[(z, ex, K), "bid"].iloc[0]) if isinstance(Q.loc[(z, ex, K), "bid"], pd.Series) else float(Q.loc[(z, ex, K), "bid"])
        except KeyError:
            if z == last:
                return None
            continue
        if not np.isfinite(b):
            continue
        if tp and b >= (1 + tp) * ea and z != last:
            return dict(signal=dt, exit=z, how="take_profit", r=(b - ea - 2 * COMM_O) / ea, held=k + 1)
        if sl and b <= (1 - sl) * ea and z != last:
            return dict(signal=dt, exit=z, how="stop", r=(b - ea - 2 * COMM_O) / ea, held=k + 1)
        if z == last:
            return dict(signal=dt, exit=z, how=how, r=(b - ea - 2 * COMM_O) / ea, held=k + 1)
    return None


LINES = (("X0 normal", 0, 0), ("X1 +25%", 0.25, 0), ("X2 +50%", 0.50, 0), ("X3 +100%", 1.00, 0), ("X4 -50% stop", 0, 0.50), ("X5 +50% / -50%", 0.50, 0.50))
RES = {}
for v in ("v1.1", "v1.2"):
    for clab, m, md in (("0.99 x >=21d", 0.99, 21), ("1.00 x >=7d", 1.00, 7)):
        base = None
        P(f"\n{v} {clab}")
        for lab, tp, sl in LINES:
            T = pd.DataFrame([p for p in (trade(i, x, m, md, tp, sl) for i, x in TT[v]) if p]); key = f"{v} | {clab} | {lab}"; RES[key] = {}
            for nm, a, b in (("2014-2019", "2014-01-01", "2019-12-31"), ("2020-2025", "2020-01-01", "2025-12-31"), ("all", "2014-01-01", "2025-12-31")):
                g = T[(T.signal >= a) & (T.signal <= b)]; e10, dd10 = path(g.r.values, 0.10)
                RES[key][nm] = dict(n=int(len(g)), mean=round(float(g.r.mean() * 100), 2), win=round(float((g.r > 0).mean() * 100), 1), worst=round(float(g.r.min() * 100), 1),
                                    held=round(float(g.held.mean()), 1), end_10=e10, drop_10=dd10, early=int(g.how.isin(["take_profit", "stop"]).sum()))
            r = RES[key]
            P(f"   {lab:15s} 2014-19 ${r['2014-2019']['end_10']:>7,} (mean {r['2014-2019']['mean']:+6.2f}%) | 2020-25 ${r['2020-2025']['end_10']:>7,} (mean {r['2020-2025']['mean']:+6.2f}%)"
              f" | all drop {r['all']['drop_10']:4.1f}% worst {r['all']['worst']:+6.1f}% win {r['all']['win']:4.1f}% held {r['all']['held']:.1f}d early exits {r['all']['early']}")
            if lab.startswith("X0"):
                base = r
            else:
                ok = all(r[h]["end_10"] > base[h]["end_10"] for h in ("2014-2019", "2020-2025")) and r["all"]["drop_10"] <= base["all"]["drop_10"]
                r["beats_X0"] = bool(ok)
        P("   READING: " + ", ".join(f"{lab.split()[0]} beats X0: {RES[f'{v} | {clab} | {lab}'].get('beats_X0')}" for lab, _, _ in LINES[1:]))
json.dump(RES, open(os.path.join(OUTD, "optB_partAJ_result_v1.json"), "w"), indent=1)
P("\ndone")
