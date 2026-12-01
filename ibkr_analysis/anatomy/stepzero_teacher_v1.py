"""Step zero (independent review of 1 Dec 2026, step 2): the owner's method as ONE frozen rule set, run directly on real SPY minutes.
Design: CYCLE_LOG_0dte_v1.md, "Step zero design". Committed to git BEFORE the first run. No search, no fitted parameter, no owner data.
Source of the rules: OWNER_PROCESS_2026-11-27_from-replay-notes_v1.md (teach-back notes 1-6, clarifications 1-11).

Data: moomoo SPY 1-minute bars (time_key = bar END, New York time), regular hours only. MOO_1M env = folder holding SPY/*.parquet.
Every indicator uses bars up to and including the decision bar t only. Higher frames use the FORMING candle (current price as its close).
Band position b = (price - 20-bar mean) / (2 * 20-bar sd): +1 = upper Bollinger band, -1 = lower, 0 = middle line.

CALL signal at the close of 1-minute bar t (puts are the exact mirror), 09:50-15:30:
  G1 confirm, middle line (teach-back 2, clarif. 2): close[t] and close[t-1] both above the 1m middle line, and at least one close in
     bars t-10..t-2 was below its line (a reclaim that held one more candle).
  G2 solid candle (clarif. 11): bar t closes up, body >= 50% of its range and >= the median body of the last 20 bars.
  G3 lower lows stopped (clarif. 3): min low of bars t-2..t  >  min low of bars t-10..t-3.
  G4 no chase (clarif. 8, teach-back 6): b1 < 0.9 and b5 < 0.9.
  G5 not all stretched (clarif. 1): not (b15 > 0.8 and b60 > 0.8 and bD > 0.8).
  G6 not into an earlier high (clarif. 10, hold rule "testing a previous high"): wall = max(yesterday's high, today's high up to t-15);
     wait if the close is below the wall by less than 0.10% of price.
  and ONE playbook:
  R stretched reversal (structure 3, clarif. 11): at least two of b15, b60, b240, bD are <= -0.7 (higher frames low in their bands).
  T trend pullback (structure 3, teach-back 5): bD > 0, the daily middle line is above its value 5 sessions ago, b60 > 0, and b5 <= 0 at
     some bar in t-15..t-1 (a dip to the 5m middle line). Used only when R does not apply.
Not coded (said so in the log): forming 4h / D candle shape (clarif. 9), NEW0, gaps, 1h candle flip, 2-3 candle rejection plans (clarif. 6).

Trade: enter at the close of bar t+1 (one minute late); ONE position at a time.
  X15 (the scored exit): close of bar t+16.  XR (secondary): his reversal exit: first close on the wrong side of the 1m middle line that is
  still on the wrong side one bar later, sold one bar after that; cap 60 minutes; never after 15:59.
Score: signed SPY move in cents at $680 = (exit / entry - 1) * side * 68000. Day-clustered t. Control: same days, same sides, same number
  of trades, random entry minutes 09:51-15:31, 500 draws.
Blocks: (a) 2018-12-03 .. 2024-07-31; (b) 2024-08-01 .. 2026-04-30. Nothing after 2026-04-30 is read.
Bars: (a) >= 12 cents with t >= 3; (b) >= 5.7 cents. Under 5.7 cents in (a) closes the Transformer pilot (a learner cannot beat its teacher).
Usage (train2): MOO_1M=~/mm/in/moomoo/1m nice -n 10 python stepzero_teacher_v1.py"""
import glob, json, os
import numpy as np, pandas as pd

MOO = os.path.expanduser(os.environ.get("MOO_1M", "~/mm/in/moomoo/1m")); END = "2026-04-30"; rng = np.random.default_rng(20261201)
M = pd.concat([pd.read_parquet(f, columns=["time_key", "open", "high", "low", "close"]) for f in sorted(glob.glob(os.path.join(MOO, "SPY", "*.parquet")))], ignore_index=True)
for c in ("open", "high", "low", "close"): M[c] = pd.to_numeric(M[c], errors="coerce")
tk = pd.to_datetime(M.time_key) - pd.Timedelta(minutes=1)                       # bar START
M["date"] = tk.dt.strftime("%Y-%m-%d"); M["k"] = tk.dt.hour * 60 + tk.dt.minute
M = M[(M.k >= 570) & (M.k < 960) & (M.date >= "2018-11-20") & (M.date <= END)].dropna().drop_duplicates(["date", "k"]).sort_values(["date", "k"]).reset_index(drop=True)
days = np.array(M.date.unique(), dtype=object); M["di"] = M.date.map({d: i for i, d in enumerate(days)}).astype(int)
c, o, h, l = (M[x].to_numpy(float) for x in ("close", "open", "high", "low")); n = len(M)


def band_forming(bar_id):
    """Band position with the forming candle: mean / sd over the last 19 COMPLETED bars' closes plus the current price."""
    b = pd.Series(bar_id); last = (b != b.shift(-1)).to_numpy()                 # last minute of each bar = its close
    cc = pd.Series(c[last]); S = cc.rolling(19).sum().shift(1).to_numpy(); Q = (cc ** 2).rolling(19).sum().shift(1).to_numpy()
    j = (b != b.shift()).cumsum().to_numpy() - 1                                # bar index per minute
    mean = (S[j] + c) / 20; var = (Q[j] + c ** 2) / 20 - mean ** 2
    return (c - mean) / (2 * np.sqrt(np.maximum(var, 1e-12))), mean


s1 = pd.Series(c); mid1 = s1.rolling(20).mean().to_numpy(); sd1 = s1.rolling(20).std(ddof=0).to_numpy(); b1 = (c - mid1) / (2 * np.maximum(sd1, 1e-9))
di, k = M.di.to_numpy(), M.k.to_numpy()
b5, _ = band_forming(di * 1000 + (k - 570) // 5); b15, _ = band_forming(di * 1000 + (k - 570) // 15)
b60, _ = band_forming(di * 1000 + (k - 570) // 60); b240, _ = band_forming(di * 10 + (k >= 810)); bD, _ = band_forming(di)
dclose = M.groupby("di").close.last(); dmid = dclose.rolling(20).mean()         # completed days only
dmid_up = ((dmid.shift(1) > dmid.shift(6)).reindex(range(len(days))).fillna(False).to_numpy())[di]
dmid_dn = ((dmid.shift(1) < dmid.shift(6)).reindex(range(len(days))).fillna(False).to_numpy())[di]
yhi = M.groupby("di").high.max().shift(1).to_numpy()[di]; ylo = M.groupby("di").low.min().shift(1).to_numpy()[di]
thi15 = M.groupby("di").high.transform(lambda x: x.cummax().shift(15)).to_numpy(); tlo15 = M.groupby("di").low.transform(lambda x: x.cummin().shift(15)).to_numpy()
wall_hi = np.fmax(yhi, thi15); wall_lo = np.fmin(ylo, tlo15)
body = np.abs(c - o); rngb = np.maximum(h - l, 1e-9); medbody = pd.Series(body).rolling(20).median().to_numpy()
sh = lambda x, m: pd.Series(x).shift(m).to_numpy()
rmin = lambda x, w, m: pd.Series(x).rolling(w).min().shift(m).to_numpy(); rmax = lambda x, w, m: pd.Series(x).rolling(w).max().shift(m).to_numpy()
dev = c - mid1
same_day10 = sh(di, 10) == di                                                   # the 1m window stays inside today


def signal(sd):
    """sd = +1 call, -1 put. Returns (take, playbook R mask)."""
    d = dev * sd; B1, B5, B15, B60, B240, BD = (x * sd for x in (b1, b5, b15, b60, b240, bD))
    g1 = (d > 0) & (sh(d, 1) > 0) & (rmin(d, 9, 2) < 0)
    g2 = ((c - o) * sd > 0) & (body >= 0.5 * rngb) & (body >= medbody)
    g3 = (rmin(l, 3, 0) > rmin(l, 8, 3)) if sd > 0 else (rmax(h, 3, 0) < rmax(h, 8, 3))
    g4 = (B1 < 0.9) & (B5 < 0.9); g5 = ~((B15 > 0.8) & (B60 > 0.8) & (BD > 0.8))
    gap = (wall_hi - c) if sd > 0 else (c - wall_lo); g6 = ~((gap > 0) & (gap < 0.001 * c))
    R = ((B15 <= -0.7).astype(int) + (B60 <= -0.7) + (B240 <= -0.7) + (BD <= -0.7)) >= 2
    T = (~R) & (BD > 0) & (dmid_up if sd > 0 else dmid_dn) & (B60 > 0) & (rmin(B5, 15, 1) <= 0)
    ok = g1 & g2 & g3 & g4 & g5 & g6 & (R | T) & same_day10 & (k >= 589) & (k <= 929)   # bar start 09:49..15:29 = close 09:50..15:30
    return np.nan_to_num(ok, nan=0).astype(bool), R


call, Rc = signal(1); put, Rp = signal(-1)
idx_day_end = M.groupby("di").tail(1).index.to_numpy(); day_end = np.empty(len(days), int); day_end[M.di.to_numpy()[idx_day_end]] = idx_day_end
T = []
for i in np.flatnonzero(call | put):
    T.append((i, 1 if call[i] else -1, bool(Rc[i] if call[i] else Rp[i])))
trades, busy_until, busy_day = [], -1, -1
for i, sd, isR in T:
    e = i + 1                                                                    # one minute late
    if e + 15 > day_end[di[i]] or di[e] != di[i]: continue
    if di[i] == busy_day and e < busy_until: continue
    x15 = e + 15; xr = None
    for j in range(e + 1, min(e + 59, day_end[di[i]] - 1)):
        if (c[j] - mid1[j]) * sd < 0 and (c[j + 1] - mid1[j + 1]) * sd < 0: xr = j + 2; break
    xr = min(xr if xr is not None else e + 60, e + 60, day_end[di[i]])
    trades.append(dict(date=days[di[i]], k=int(k[e]), side=sd, pb="R" if isR else "T", m15=(c[x15] / c[e] - 1) * sd * 68000, mr=(c[xr] / c[e] - 1) * sd * 68000, hold_r=int(xr - e)))
    busy_until, busy_day = x15, di[i]
R = pd.DataFrame(trades)


def ct(x, d):
    x = pd.Series(np.asarray(x, float), index=np.asarray(d)).dropna()
    if len(x) < 5: return float("nan"), float("nan")
    dv = (x - x.mean()).groupby(level=0).sum(); se = np.sqrt((dv ** 2).sum()) / len(x)
    return float(x.mean()), float(x.mean() / se) if se > 0 else float("nan")


pos = {d: g.index.to_numpy() for d, g in M[(M.k >= 590) & (M.k <= 930)].groupby("date")}     # control entry bars: start 09:50..15:30


def control(G, draws=500):
    per = []
    for d, g in G.groupby("date"):
        p = pos[d]; per.append((p[p + 15 <= day_end[di[p[0]]]], g.side.to_numpy()))
    out = np.empty(draws)
    for q in range(draws):
        tot = 0.0
        for p, sides in per:
            e = rng.choice(p, size=len(sides), replace=True); tot += ((c[e + 15] / c[e] - 1) * sides * 68000).sum()
        out[q] = tot / len(G)
    return out


res = {}
for name, a, b in (("(a) 2018-12-03 .. 2024-07-31", "2018-12-03", "2024-07-31"), ("(b) 2024-08-01 .. 2026-04-30", "2024-08-01", "2026-04-30")):
    G = R[(R.date >= a) & (R.date <= b)]; nd = int(((days >= a) & (days <= b)).sum())
    m, t = ct(G.m15, G.date); mr, tr = ct(G.mr, G.date); ctl = control(G)
    best = G.groupby("date").m15.sum().nlargest(5).index; wo = G[~G.date.isin(best)].m15.mean()
    by = {f"{pb}{'+' if s > 0 else '-'}": [int(len(x)), round(float(x.m15.mean()), 2)] for (pb, s), x in G.groupby(["pb", "side"])}
    yr = {y: round(float(x.m15.mean()), 2) for y, x in G.groupby(G.date.str[:4])}
    res[name] = dict(trades=int(len(G)), days_in_block=nd, trades_a_day=round(len(G) / nd, 2), x15_cents=round(m, 2), x15_t=round(t, 2), right=round(float((G.m15 > 0).mean()), 3),
                     without_best_5_days=round(float(wo), 2), control_mean=round(float(ctl.mean()), 2), share_of_random_draws_at_or_above=round(float((ctl >= m).mean()), 3),
                     xr_cents=round(mr, 2), xr_t=round(tr, 2), xr_mean_hold_min=round(float(G.hold_r.mean()), 1), by_playbook_side=by, by_year=yr)
    print(name); [print("  ", kk, vv) for kk, vv in res[name].items()]
A = res["(a) 2018-12-03 .. 2024-07-31"]; B = res["(b) 2024-08-01 .. 2026-04-30"]
verdict = ("PASS both bars" if A["x15_cents"] >= 12 and A["x15_t"] >= 3 and B["x15_cents"] >= 5.7 else
           "CLOSED: under the 5.7-cent cost wall in block (a)" if A["x15_cents"] < 5.7 else "NOT A PASS: between the cost wall and the bars")
print("VERDICT:", verdict); res["verdict"] = verdict
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "stepzero_teacher_results_v1.json"), "w"), indent=1)
