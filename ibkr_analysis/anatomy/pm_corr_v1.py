# Description (owner question): does SPY's pre-market move relate to the regular-session move? SPY moomoo 1m, 2019 - 19 Nov 2025, reserved window and early closes out.
import os, sys, glob, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.expanduser("~/mm/ag_work")); import holdout_2021 as HO
EARLY = {20191129, 20191224, 20201127, 20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703}
m = pd.concat([pd.read_parquet(x, columns=["time_key", "open", "close"]) for x in sorted(glob.glob(os.path.expanduser("~/mm/in/moomoo/1m/SPY/*.parquet")))])
t = pd.to_datetime(m.time_key); m["di"] = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).astype(np.int64); m["mm"] = (t.dt.hour * 60 + t.dt.minute).astype(int)
m = m[(m.di >= 20190102) & (m.di <= 20251119) & HO.keep(m.di.to_numpy()) & ~m.di.isin(EARLY)].drop_duplicates(["di", "mm"]).set_index(["di", "mm"]).sort_index()
rows = []; prev_close = None; prev_day = None
for d, g in m.groupby(level=0):
    g = g.droplevel(0)
    if not all(k in g.index for k in (571, 660, 960)) or g[g.index < 571].empty: prev_close = g["close"].get(960); continue
    pre_first = float(g[g.index < 571]["open"].iloc[0]); o930 = float(g.loc[571, "open"]); c1100, c1600 = float(g.loc[660, "close"]), float(g.loc[960, "close"])
    if prev_close is not None and np.isfinite(prev_close):
        rows.append(dict(d=d, gap=(o930 / prev_close - 1) * 100, pre=(o930 / pre_first - 1) * 100, am=(c1100 / o930 - 1) * 100, day=(c1600 / o930 - 1) * 100))
    prev_close = c1600
T = pd.DataFrame(rows); out = dict(days=len(T))
for x in ("gap", "pre"):
    for y in ("am", "day"):
        k = (T[x] != 0) & (T[y] != 0)
        out[f"{x}->{y}"] = dict(corr=round(float(T[x].corr(T[y])), 3), same_direction_pct=round(float((np.sign(T[x][k]) == np.sign(T[y][k])).mean() * 100), 1))
T["b"] = pd.cut(T.gap, [-99, -1, -0.5, -0.2, 0.2, 0.5, 1, 99], labels=["<-1%", "-1..-0.5", "-0.5..-0.2", "flat +-0.2", "0.2..0.5", "0.5..1", ">1%"])
out["by_gap"] = {str(b): dict(days=int(len(g)), mean_open_to_close_pct=round(float(g.day.mean()), 3), up_day_pct=round(float((g.day > 0).mean() * 100), 1),
                              continues_pct=round(float((np.sign(g.gap) == np.sign(g.day)).mean() * 100), 1)) for b, g in T.groupby("b", observed=True)}
out["by_year_gap_day_corr"] = {str(y): round(float(g.gap.corr(g.day)), 3) for y, g in T.groupby(T.d // 10000)}
T["y"] = T.d // 10000
for lo, hi, nm in ((0.5, 99, "gap up > 0.5%"), (1, 99, "gap up > 1%"), (-99, -0.5, "gap down > 0.5%")):
    g = T[(T.gap > lo) & (T.gap <= hi)]; out["by_year " + nm] = {str(y): [int(len(h)), round(float((h.day > 0).mean() * 100)), round(float(h.day.mean()), 2)] for y, h in g.groupby("y")}
print(json.dumps({k: v for k, v in out.items() if k.startswith("by_year ")}, indent=0))
