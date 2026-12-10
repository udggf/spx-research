#!/usr/bin/env python3
"""PREREG_2026-12-03_reversal-vs-retrace-counting_v1.md (`rev_vs_retrace_count_train2_v1.py`). Counting only; allowed dates only."""
import json, os, sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as H
import n6_inputs_lib as L

P = lambda *a: print(*a, flush=True)  # noqa: E731
r = L.load_rth("SPY"); r["di"] = L.date_int(r["date"]); r = r[H.keep(r["di"].to_numpy())].reset_index(drop=True)
nb = r.groupby("date")["m"].size(); r = r[r["date"].isin(nb.index[nb >= 380])].reset_index(drop=True)
o, h, l, c, m, di = (r[x].to_numpy() for x in ("open", "high", "low", "close", "m", "di")); o, h, l, c = (np.asarray(x, float) for x in (o, h, l, c)); g = r["date"].to_numpy()
G = lambda x: pd.Series(x).groupby(g)  # noqa: E731
ma1 = G(c).transform(lambda x: x.rolling(20, min_periods=10).mean()).to_numpy(); sd1 = G(c).transform(lambda x: x.rolling(20, min_periods=10).std(ddof=0)).to_numpy()
body = np.abs(c - o); avgb = G(body).transform(lambda x: x.rolling(20, min_periods=10).mean().shift(1)).to_numpy()
pos1 = (c - ma1) / np.maximum(2 * sd1, 1e-9)
# 15-minute forming band: last 19 complete 15-minute closes (continuous across days) plus the current price
q = r.assign(b15=(r["m"] - 571) // 15).groupby(["date", "b15"], sort=True).agg(c=("close", "last"), n=("m", "size")).reset_index()
q = q[q["n"] == 15].reset_index(drop=True); qc = q["c"].to_numpy(float); s19 = pd.Series(qc).rolling(19).sum().to_numpy(); q19 = pd.Series(qc ** 2).rolling(19).sum().to_numpy()
qkey = L.date_int(q["date"]) * 100 + q["b15"].to_numpy(); mkey = di * 100 + (m - 571) // 15
j = np.searchsorted(qkey, mkey, side="left") - 1                              # last complete 15-minute bar strictly before the current one
ok = j >= 18
S = np.where(ok, s19[np.maximum(j, 0)] + c, np.nan); Q = np.where(ok, q19[np.maximum(j, 0)] + c ** 2, np.nan)
ma15 = S / 20.0; sd15 = np.sqrt(np.maximum(Q / 20.0 - ma15 ** 2, 1e-12)); pos15 = (c - ma15) / (2 * sd15)
# daily band at the previous close
dc = r.groupby("date", sort=True)["close"].last(); dpos = ((dc - dc.rolling(20).mean()) / (2 * dc.rolling(20).std(ddof=0))).shift(1)
dmap = dict(zip(L.date_int(pd.Series(dc.index)), dpos.to_numpy())); dday = np.array([dmap.get(x, np.nan) for x in di])
day_start = np.r_[0, np.flatnonzero(g[1:] != g[:-1]) + 1]; day_end = np.r_[day_start[1:], len(c)]; dix = np.repeat(np.arange(len(day_start)), day_end - day_start)

rows = []
for sg in (1, -1):                                                                  # +1 = a top (stretched up), -1 = a bottom
    stretch = (sg * pos1 >= 1.0) & (sg * pos15 >= 1.0) & np.isfinite(pos15) & (m >= 600) & (m <= 930)
    last_ev = {}; last_ct = {}
    for a in np.flatnonzero(stretch):
        e = day_end[dix[a]]
        if a + 6 >= e: continue
        b = None
        for k in range(a + 1, a + 6):
            if sg * (c[k] - ma1[k]) < 0:
                strong = any((sg * (c[t] - o[t]) < 0) and body[t] >= 2 * avgb[t] for t in range(a + 1, k + 1))
                if strong: b = k
                break
        kind = "fast break" if b is not None else "control"; start = b if b is not None else a + 5
        lastd = (last_ev if b is not None else last_ct)
        if g[a] in lastd and m[a] - lastd[g[a]] < 30: continue
        lastd[g[a]] = m[a]
        top = (h if sg > 0 else -l)[max(day_start[dix[a]], a - 15):start + 1].max(); lab = "unresolved"
        for t in range(start + 1, e):
            if (h[t] if sg > 0 else -l[t]) > top: lab = "retrace"; break
            if np.isfinite(ma15[t]) and sg * ((l[t] if sg > 0 else h[t]) - ma15[t]) <= 0: lab = "reversal"; break
        hold = bool(all(sg * (c[t] - ma1[t]) < 0 for t in range(start + 1, min(start + 6, e)))) if b is not None else None
        dd = dday[a]; dz = "unknown" if not np.isfinite(dd) else ("daily low" if dd <= -0.33 else ("daily high" if dd >= 0.33 else "daily middle"))
        rows.append({"date": int(di[a]), "side": "top" if sg > 0 else "bottom", "kind": kind, "label": lab, "hold": hold, "daily": dz})
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "n6_out", "rev_vs_retrace_events_v1.csv"), index=False)


def share(x):
    n = len(x); return (n, 100.0 * (x["label"] == "reversal").mean() if n else np.nan, 100.0 * (x["label"] == "retrace").mean() if n else np.nan)


out = {}
for per, lo, hi in (("Dec 2018-2020", 0, 20201231), ("2022-2024", 20220110, 20241231), ("2025", 20250101, 20251119)):
    x = R[(R["date"] >= lo) & (R["date"] <= hi)]; out[per] = {}; P("\n== %s" % per)
    groups = [("all fast breaks", x["kind"] == "fast break"), ("control (no fast break)", x["kind"] == "control"),
              ("fast break, middle band HOLDS", (x["kind"] == "fast break") & (x["hold"] == True)), ("fast break, reclaimed", (x["kind"] == "fast break") & (x["hold"] == False))]  # noqa: E712
    for side in ("top", "bottom"):
        for dz in ("daily low", "daily middle", "daily high"):
            groups.append(("fast break, %s, %s" % (side, dz), (x["kind"] == "fast break") & (x["side"] == side) & (x["daily"] == dz)))
    for nm, mk in groups:
        n, rv, rt = share(x[mk]); out[per][nm] = {"n": int(n), "reversal_pct": None if n == 0 else round(rv, 1), "retrace_pct": None if n == 0 else round(rt, 1)}
        P("   %-40s n %5d | reversal %5.1f%% | retrace %5.1f%%" % (nm, n, rv, rt))
json.dump(out, open(os.path.join(HERE, "n6_out", "rev_vs_retrace_count_v1.json"), "w"), indent=1); P("COUNT_END")
