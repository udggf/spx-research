"""Exit simulator for one-week options (owner, 18 Nov 2026). Every entry in the w data set is followed every 15 minutes to expiry;
each exit policy = profit target x stop-loss x trailing stop x time limit x pattern exit. Stage 1 (this script): every entry, by side,
so the effect of the exit rule itself is measured on a very large sample. 2018-2023 only; 2024 locked.
Fills: entry last trade + 2 cents; exit last trade - 2 cents; $1.04 per trade; held to expiry = settled on SPY's close, no exit trade."""
import itertools
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
FEE, SLIP = 1.04, 0.02
GRID = np.arange(585, 961, 15); NG = len(GRID); L = 6 * NG                      # 26 points a day; up to 6 days (entry day + 5)
s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "high", "low", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York"); s = s[(s.et >= "2017-12-01") & (s.et < "2024-01-01")]
s["d"] = s.et.dt.strftime("%Y-%m-%d"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute; s = s[(s.m >= 570) & (s.m < 960)]
s["T"] = (((s.m - 570) // 15) + 1) * 15 + 570
g15 = s.sort_values(["d", "m"]).groupby(["d", "T"]).agg(c=("close", "last"), h=("high", "max"), lo=("low", "min")).reset_index()
g15["ema"] = g15.c.ewm(span=20, adjust=False).mean()                             # 20-bar average on 15-minute closes, running across days
days = sorted(g15.d.unique()); di = {d: i for i, d in enumerate(days)}
dl = g15.groupby("d").lo.min(); dh = g15.groupby("d").h.max()
SP = {}; EM = {}; RL = {}; RH = {}
for d, g in g15.groupby("d"):
    a = np.full(NG, np.nan, "float32"); e = a.copy(); idx = ((g["T"].to_numpy() - 585) // 15).astype(int)
    a[idx] = g.c.to_numpy(); e[idx] = g.ema.to_numpy(); SP[d] = pd.Series(a).ffill().to_numpy(); EM[d] = pd.Series(e).ffill().to_numpy()
    lo_ = np.full(NG, np.nan, "float32"); hi_ = lo_.copy(); lo_[idx] = g.lo.to_numpy(); hi_[idx] = g.h.to_numpy()
    RL[d] = np.fmin.accumulate(np.where(np.isnan(lo_), np.inf, lo_)).astype("float32"); RH[d] = np.fmax.accumulate(np.where(np.isnan(hi_), -np.inf, hi_)).astype("float32")

W = pd.concat([pd.read_parquet(HERE / f"w_{y}.parquet") for y in range(2018, 2024)], ignore_index=True); assert W.night.max() <= "2023-12-31"
W = W[W.usd_exp.notna()].reset_index(drop=True)
PX = {}
for y in range(2018, 2024):
    p = pd.read_parquet(HERE / f"paths_{y}.parquet")
    for (d, e, k, r), g in p.groupby(["d", "expiry", "strike", "right"], sort=False):
        a = np.full(NG, np.nan, "float32"); a[((g["T"].to_numpy() - 585) // 15).astype(int)] = g.px.to_numpy(); PX[(d, e, k, r)] = a
    print("paths", y, len(PX), flush=True)
N = len(W); O = np.full((N, L), np.nan, "float32"); U = np.full((N, L), np.nan, "float32"); E = np.full((N, L), np.nan, "float32")
YL = np.full((N, L), np.nan, "float32"); YH = np.full((N, L), np.nan, "float32"); DAYK = np.full((N, L), -1, "int8"); last = np.zeros(N, "int16")
e0 = ((W["T"].to_numpy() - 585) // 15).astype(int)
for n, r in enumerate(W.itertuples()):
    i0, i1 = di[r.night], di[r.expiry]; pos = 0
    for k, d in enumerate(days[i0:i1 + 1]):
        a = e0[n] if k == 0 else 0; seg = NG - a
        o = PX.get((d, r.expiry, r.strike, r.right))
        if o is not None:
            O[n, pos:pos + seg] = o[a:]
        U[n, pos:pos + seg] = SP[d][a:]; E[n, pos:pos + seg] = EM[d][a:]; DAYK[n, pos:pos + seg] = k
        pd_ = days[i0 + k - 1]; YL[n, pos:pos + seg] = dl[pd_]; YH[n, pos:pos + seg] = dh[pd_]
        pos += seg
    last[n] = pos - 1
print("matrices", O.shape, "priced share", round(float(np.mean(~np.isnan(O[DAYK >= 0]))), 3), flush=True)
sg = np.where(W.right.to_numpy() == "C", 1.0, -1.0).astype("float32")[:, None]; K = W.strike.to_numpy("float32")[:, None]
fill = (W.c_in.to_numpy("float32") + SLIP)[:, None]
intr = np.maximum(0, sg * (U - K))
Of = pd.DataFrame(O).ffill(axis=1).to_numpy("float32"); Of = np.where(np.isnan(Of), fill - SLIP, Of); Of = np.maximum(Of, intr)      # no trade in the window: last trade, never below intrinsic
valid = DAYK >= 0; steps = np.arange(L)[None, :]
R = Of / fill - 1
peak = np.maximum.accumulate(np.where(valid, Of, 0), axis=1)
s0 = U[:, :1]; elow = np.array([RL[d][i] for d, i in zip(W.night, e0)], "float32")[:, None]; ehigh = np.array([RH[d][i] for d, i in zip(W.night, e0)], "float32")[:, None]
adverse = lambda level_lo, level_hi: np.where(sg > 0, U < level_lo, U > level_hi)   # noqa: E731  for a call: SPY below the level; for a put: above its mirror
TECH = {"none": None, "entry-day low/high broken": adverse(elow, ehigh), "yesterday's low/high broken": adverse(YL, YH), "15-min close beyond 20-bar average": np.where(sg > 0, U < E, U > E),
        "SPY 0.5% against entry": np.where(sg > 0, U < s0 * 0.995, U > s0 * 1.005)}
exp_day = (DAYK == DAYK.max(axis=1, keepdims=True)) & valid
tday = ((steps + e0[:, None]) % NG)                                               # index of the time of day (0 = 09:45 ... 25 = 16:00) -- valid on day 0; later days restart at 0
tod = np.where(DAYK == 0, steps + e0[:, None], (steps - (NG - e0[:, None])) % NG)
TIME = {"hold to expiry": None, "out at 15:45 the day before expiry": (DAYK == DAYK.max(axis=1, keepdims=True) - 1) & (tod >= 24), "out at next day's close": (DAYK >= 1) & (tod >= 24),
        "out after 2 days": (DAYK >= 2) & (tod >= 24), "out at 10:30 on expiry day": exp_day & (tod >= 3)}
usd_exp = (intr[np.arange(N), last] * 100 - (fill[:, 0] * 100 + FEE))
night = W.night.to_numpy(); right = W.right.to_numpy(); post = night >= "2022-05-16"; yr = pd.Series(night).str[:4].to_numpy()
rows = []
for tp, sl, tr, tm, tc in itertools.product((None, 0.5, 1.0, 2.0), (None, 0.3, 0.5), (None, 0.3), TIME, TECH):
    trig = np.zeros((N, L), bool)
    if tp is not None:
        trig |= R >= tp
    if sl is not None:
        trig |= R <= -sl
    if tr is not None:
        trig |= (peak >= fill * 1.2) & (Of <= peak * (1 - tr))
    if TIME[tm] is not None:
        trig |= TIME[tm]
    if TECH[tc] is not None:
        trig |= TECH[tc]
    trig &= valid & (steps >= 1)
    has = trig.any(axis=1); ix = np.where(has, trig.argmax(axis=1), last)
    early = has & (ix < last)
    usd = np.where(early, (np.maximum(0, Of[np.arange(N), ix] - SLIP) * 100 - FEE) - (fill[:, 0] * 100 + FEE), usd_exp)
    hold = (ix + 1) * 15 / 60
    for side in ("C", "P"):
        m = right == side
        dayv = pd.Series(usd[m]).groupby(night[m]).mean(); dpost = pd.Series(usd[m & post]).groupby(night[m & post]).mean()
        by = pd.Series(usd[m]).groupby(yr[m]).mean()
        rows.append(dict(side="call" if side == "C" else "put", target=tp, stop=sl, trail=tr, time=tm, pattern=tc, mean=round(float(usd[m].mean()), 2), t=round(float(dayv.mean() / (dayv.std() / math.sqrt(len(dayv)))), 2),
                         after_may22=round(float(usd[m & post].mean()), 2), t_after=round(float(dpost.mean() / (dpost.std() / math.sqrt(len(dpost)))), 2), win=round(float((usd[m] > 0).mean()), 2),
                         worst=round(float(usd[m].min())), exited_early=round(float(early[m].mean()), 2), avg_hours_held=round(float(hold[m].mean()), 1), years_pos=int((by > 0).sum()), worst_year=round(float(by.min()), 1)))
R_ = pd.DataFrame(rows); R_.to_csv(HERE / "exit_sim_stage1.csv", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 200); pd.set_option("display.max_colwidth", 40)
with open(HERE / "exit_sim_stage1.txt", "w", encoding="utf-8") as fh:
    def P(*a):
        print(*a); print(*a, file=fh)
    P(f"EXIT POLICIES tested: {len(R_) // 2} on {N} entries ({int((right == 'C').sum())} calls, {int((right == 'P').sum())} puts); dollars per contract after costs, every entry (no model)")
    for side in ("call", "put"):
        x = R_[R_.side == side]; base = x[(x.target.isna()) & (x.stop.isna()) & (x.trail.isna()) & (x.time == "hold to expiry") & (x.pattern == "none")].iloc[0]
        P(f"\n===== {side.upper()}S: baseline (buy and hold to expiry) mean ${base['mean']}, after May 2022 ${base.after_may22}, win {base.win}, worst ${base.worst}, worst year ${base.worst_year} =====")
        P("TOP 15 by day-level t:\n" + x.sort_values("t", ascending=False).head(15).drop(columns=["side"]).to_string(index=False))
        P("\nTOP 10 by result after May 2022:\n" + x.sort_values("after_may22", ascending=False).head(10).drop(columns=["side"]).to_string(index=False))
        for dim in ("target", "stop", "trail", "time", "pattern"):
            P(f"\naverage over all policies, by {dim}:\n" + x.assign(**{dim: x[dim].fillna("none")}).groupby(dim)[["mean", "after_may22", "win", "worst_year"]].mean().round(2).to_string())
