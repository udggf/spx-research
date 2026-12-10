#!/usr/bin/env python3
"""PREREG_2026-12-03_reversal-hold-money-test_v1.md (`rev_hold_money_train2_v1.py`). Event code copied from the counting script; no model; allowed dates only."""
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
for sg in (1, -1):
    stretch = (sg * pos1 >= 1.0) & (sg * pos15 >= 1.0) & np.isfinite(pos15) & (m >= 600) & (m <= 930); last = {}
    for a in np.flatnonzero(stretch):
        e = day_end[dix[a]]
        if a + 6 >= e: continue
        b = None
        for k in range(a + 1, a + 6):
            if sg * (c[k] - ma1[k]) < 0:
                if any((sg * (c[t] - o[t]) < 0) and body[t] >= 2 * avgb[t] for t in range(a + 1, k + 1)): b = k
                break
        if b is None: continue
        if g[a] in last and m[a] - last[g[a]] < 30: continue
        last[g[a]] = m[a]
        hold = all(sg * (c[t] - ma1[t]) < 0 for t in range(b + 1, min(b + 6, e)))
        ent = b + 6
        if ent >= e - 1 or m[ent] > 950: continue
        top = (h if sg > 0 else -l)[max(day_start[dix[a]], a - 15):b + 1].max(); px = c[ent]; xp = None; why = "time"
        for t in range(ent + 1, e):
            if (h[t] if sg > 0 else -l[t]) > top: xp = c[t]; why = "stop"; break
            if np.isfinite(ma15[t]) and sg * ((l[t] if sg > 0 else h[t]) - ma15[t]) <= 0: xp = c[t]; why = "target"; break
            if m[t] >= 955: xp = c[t]; break
        if xp is None: xp = c[e - 1]
        rows.append({"date": int(di[a]), "side": "top" if sg > 0 else "bottom", "hold": bool(hold), "why": why, "res": -sg * (xp - px) / px * 68000.0, "mins": int(t - ent)})
R = pd.DataFrame(rows); R.to_csv(os.path.join(HERE, "n6_out", "rev_hold_money_trades_v1.csv"), index=False)
R["wk"] = pd.to_datetime(R["date"].astype(str)).dt.strftime("%G%V"); COST = 9.0


def cr1(v, gg):
    v = np.asarray(v, float); qq = pd.Series(v - v.mean()).groupby(np.asarray(gg)).sum().to_numpy(); n = len(qq)
    return float(np.sqrt((qq ** 2).sum()) / len(v) * np.sqrt(n / max(n - 1, 1))) if n > 1 else float("nan")


out = {}
for per, lo, hi in (("Dec 2018-2020", 0, 20201231), ("2022-2024", 20220110, 20241231), ("2025", 20250101, 20251119)):
    x = R[(R["date"] >= lo) & (R["date"] <= hi)]; out[per] = {}; P("\n== %s" % per)
    for nm, mk in (("middle band HOLDS", x["hold"]), ("reclaimed", ~x["hold"]), ("every fast break", x["hold"] | ~x["hold"])):
        y = x[mk]
        if not len(y): continue
        v = y["res"].to_numpy() - COST; ws = pd.Series(v - v.mean()).groupby(y["wk"].to_numpy()).sum().to_numpy() / len(v)
        p = float(((np.random.default_rng(20261203).choice([-1.0, 1.0], size=(10000, len(ws))) @ ws) >= v.mean()).mean())
        out[per][nm] = {"n": int(len(y)), "after_cost_c": round(float(v.mean()), 1), "se": round(cr1(v, y["date"]), 1), "p": p, "win_pct": round(100 * float((y["res"] > 0).mean()), 1),
                        "exits": y["why"].value_counts().to_dict(), "median_minutes": int(y["mins"].median())}
        q = out[per][nm]; P("   %-20s n %4d | after cost %+7.1f +- %5.1f cents (p %.4f) | winners %4.1f%% | exits %s | median %d min" % (nm, q["n"], q["after_cost_c"], q["se"], p, q["win_pct"], q["exits"], q["median_minutes"]))
c_ = out["2022-2024"].get("middle band HOLDS", {}); l_ = out["Dec 2018-2020"].get("middle band HOLDS", {})
out["pass"] = bool(c_.get("n", 0) >= 50 and c_.get("after_cost_c", -1) > 0 and c_.get("p", 1) <= 0.05 and l_.get("after_cost_c", -1) > 0)
P("\nRULE: %s" % ("PASS" if out["pass"] else "NO PASS")); json.dump(out, open(os.path.join(HERE, "n6_out", "rev_hold_money_v1.json"), "w"), indent=1, default=str); P("MONEY_END")
