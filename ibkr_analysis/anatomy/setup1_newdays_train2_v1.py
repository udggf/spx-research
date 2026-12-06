#!/usr/bin/env python3
"""PREREG_2026-12-06_setup1-other-funds-new-days_v1.md: setup 1 on QQQ / DIA / IWM: overlap with Model V1 days and bounce rate on new days."""
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, "."); import rss_train2_v1 as R
data, VIX = R.load(); ix = {k: i for i, k in enumerate(R.NAMES)}
P = json.load(open(os.path.expanduser("~/dipq/plan.json"))); F1 = {pd.Timestamp(v["date"]) for v in P.values() if v["fund"] == "SPY"}
def days(f):
    parts = R.build(data[f][data[f]["d"] >= 20130701].reset_index(drop=True), VIX); dd, MM, uu, _, _ = (np.concatenate([p[i] for p in parts]) for i in range(5))
    w = (dd >= 20180101) & (dd <= R.C_HI); a = MM[w][:, ix["S5"]] & MM[w][:, ix["C7"]]; return dd[w], a, uu[w]
sd, sa, _ = days("SPY"); V1 = {pd.Timestamp(str(d)) for d in sd[sa]} | F1
SES = sorted({pd.Timestamp(str(d)) for d in data["SPY"]["d"]}); POS = {t: i for i, t in enumerate(SES)}; V1i = {POS[v] for v in V1 if v in POS}
near = lambda t: t in POS and any(POS[t] + k in V1i for k in (-1, 0, 1))      # same session, or the session before / after (as the prereg)
YEARS = 7.0; out = {}; U = {}
for f in ("QQQ", "DIA", "IWM"):
    dd, a, uu = days(f); base = float(uu.mean()); sig = [(pd.Timestamp(str(d)), bool(y)) for d, y in zip(dd[a], uu[a])]
    new = [(t, y) for t, y in sig if not near(t)]
    for t, y in new: U.setdefault(t, []).append(y)
    out[f] = dict(signal_days=len(sig), new_days=len(new), new_per_year=round(len(new) / YEARS, 1), base=round(base * 100, 1),
                  all_rate=round(100 * np.mean([y for _, y in sig]), 1), new_rate=round(100 * np.mean([y for _, y in new]), 1) if new else None,
                  new_by_year={str(yr): [sum(1 for t, _ in new if t.year == yr), round(100 * np.mean([y for t, y in new if t.year == yr]))] for yr in sorted({t.year for t, _ in new})},
                  new_dates=[t.strftime("%Y-%m-%d") for t, _ in new])
out["union_new"] = dict(dates=len(U), per_year=round(len(U) / YEARS, 1), rate=round(100 * np.mean([np.mean(v) for v in U.values()]), 1) if U else None)
for f in ("QQQ", "DIA", "IWM"):
    o = out[f]; o["worth_options_test"] = bool(o["new_per_year"] >= 2 and (o["new_rate"] or 0) >= 55 and (o["new_rate"] or 0) >= o["base"] + 5)
json.dump(out, open("rss/setup1_newdays_v1.json", "w"), indent=1); print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "new_dates"} if isinstance(v, dict) else v) for k, v in out.items()}, indent=1))
