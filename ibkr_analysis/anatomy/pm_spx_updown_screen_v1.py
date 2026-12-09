"""Screen: Polymarket S&P 500 daily Up / Down (15 Oct - 19 Nov 2025) against a simple S&P chance from SPY minutes.
Rules: PREREG_2026-12-09_polymarket-spx-daily-updown-screen_v1.md (written first). Runs on train2 in ~/mm:
  nice -n 10 ~/mm/venv/bin/python pm_spx_updown_screen_v1.py   (needs pm_spx_updown_trades_v1.json and holdout_2021.py beside it)"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(_v, "4")
import json
import math
import numpy as np
import pandas as pd
from holdout_2021 import keep

# ---------------------------------------------------------------- SPY minutes, kept-back rows dropped by the guard
S = pd.read_parquet(os.path.expanduser("~/mm/efeat/hf_spy_stock_1m_clean.parquet"), columns=["ts", "close"])
S["et"] = S.ts.dt.tz_convert("America/New_York")
S["d"] = S.et.dt.strftime("%Y%m%d").astype(int)
S = S[keep(S.d.values)].copy()
S["mod"] = S.et.dt.hour * 60 + S.et.dt.minute                                    # bar start, minutes after midnight ET
S = S[(S["mod"] >= 570) & (S["mod"] < 960)].sort_values("ts").reset_index(drop=True)
assert S.d.max() < 20251120 and not ((S.d >= 20210101) & (S.d <= 20211231)).any(), "guard failed"
day = S.groupby("d").close.last().rename("C").to_frame()
day["Cp"] = day.C.shift(1)
lr = np.log(day.C / day.Cp)
day["sd20"] = lr.shift(1).rolling(20).std()                                      # prior 20 sessions only
day["up"] = (day.C > day.Cp).astype(float)
S = S.merge(day[["Cp", "sd20", "up"]], left_on="d", right_index=True)
S = S.dropna(subset=["Cp", "sd20"])
S["tau"] = (960 - (S["mod"] + 1)) / 390.0                                          # minutes left after this bar closes


def xstate(close, cp, sd, tau):
    return np.log(close / cp) / (sd * np.sqrt(np.maximum(tau, 1 / 390)))


# ---------------------------------------------------------------- fit a, b on 2016 - 2020 and 2022 - 2023, every 5 minutes 09:35 - 15:55
F = S[(S.d >= 20160101) & (S.d <= 20231231) & ~((S.d >= 20210101) & (S.d <= 20220210)) & (S["mod"] % 5 == 4) & (S["mod"] >= 574) & (S["mod"] <= 954)]
x = xstate(F.close.values, F.Cp.values, F.sd20.values, F.tau.values); y = F.up.values
x = np.clip(x, -8, 8)
X = np.column_stack([np.ones_like(x), x]); b = np.zeros(2)
for _ in range(50):
    p = 1 / (1 + np.exp(-X @ b)); H = X.T @ (X * (p * (1 - p))[:, None]); st = np.linalg.solve(H, X.T @ (y - p)); b += st
    if np.abs(st).max() < 1e-10: break
A, B = b
print(f"fit rows {len(F)} on {F.d.nunique()} days (2016-2020, 2022-2023): a {A:+.4f}, b {B:.4f}  -- FROZEN before any Polymarket row")
p = 1 / (1 + np.exp(-(A + B * x)))
cal = pd.DataFrame({"p": p, "y": y}); cal["bin"] = np.minimum((cal.p * 10).astype(int), 9)
print("   calibration (fit rows): " + "; ".join(f"{int(k)/10:.1f}-{int(k)/10+0.1:.1f}: pred {g.p.mean():.3f} actual {g.y.mean():.3f}" for k, g in cal.groupby("bin")))

# ---------------------------------------------------------------- Polymarket trades of 15 Oct - 19 Nov 2025
PM = json.load(open("pm_spx_updown_trades_v1.json"))
rows = []
for slug, v in PM.items():
    for ts, side, oi, px, sz in v["trades"]:
        rows.append((slug, v["end"], v["up"], ts, side, oi, px, sz))
T = pd.DataFrame(rows, columns=["slug", "end", "up", "ts", "side", "oi", "p", "sz"])
T["d"] = pd.to_datetime(T.end).dt.strftime("%Y%m%d").astype(int)
assert T.d.max() < 20251120
T["tsu"] = pd.to_datetime(T.ts, unit="s", utc=True)
T["et"] = T.tsu.dt.tz_convert("America/New_York")
T["mod"] = T.et.dt.hour * 60 + T.et.dt.minute
T["tday"] = T.et.dt.strftime("%Y%m%d").astype(int)
print(f"Polymarket: {T.slug.nunique()} markets, {len(T)} trades; BUY {int((T.side == 'BUY').sum())}, SELL {int((T.side == 'SELL').sum())}; "
      f"in the session of their own day {int(((T.tday == T.d) & (T['mod'] >= 570) & (T['mod'] < 960)).sum())}")
T = T[(T.tday == T.d) & (T["mod"] >= 570) & (T["mod"] < 960) & (T.side == "BUY") & T.up.notna()].copy()
# last completed SPY bar before the trade: bar start <= trade time - 60 s
Sd = S[S.d.isin(T.d.unique())][["ts", "d", "close", "Cp", "sd20", "mod"]].copy()
Sd["bar_end"] = Sd.ts + pd.Timedelta(seconds=60)
T = T.sort_values("tsu")
T = pd.merge_asof(T, Sd.sort_values("bar_end")[["bar_end", "d", "close", "Cp", "sd20"]].rename(columns={"d": "d_bar"}),
                  left_on="tsu", right_on="bar_end", direction="backward")
T = T[T.d_bar == T.d].copy()
T["tau"] = (960 - (T.bar_end.dt.tz_convert("America/New_York").dt.hour * 60 + T.bar_end.dt.tz_convert("America/New_York").dt.minute)) / 390.0
T["q_up"] = 1 / (1 + np.exp(-(A + B * np.clip(xstate(T.close, T.Cp, T.sd20, T.tau), -8, 8))))
T["q"] = np.where(T.oi == 0, T.q_up, 1 - T.q_up)                                 # model chance of the side bought
T["won"] = np.where(T.oi == 0, T.up == 1, T.up == 0).astype(float)
T["fee"] = 0.05 * T.p * (1 - T.p)
T["ret"] = T.won / (T.p + T.fee) - 1
print(f"taker BUYs in the regular session with an SPY state: {len(T)} on {T.d.nunique()} days")
chk = day.loc[day.index.isin(T.d.unique()), "up"]; off = T.groupby("d").up.first()
print(f"   check: SPY close > prior close matches the official SPX result on {int((chk.reindex(off.index) == off).sum())} of {len(off)} days")


def report(R, lab):
    if len(R) == 0: print(f"   {lab}: 0 bets"); return
    dsum = R.groupby("d").ret.sum()
    t = R.ret.mean() / (R.groupby("d").ret.mean().std(ddof=1) / math.sqrt(R.d.nunique())) if R.d.nunique() > 1 else float("nan")
    print(f"   {lab}: {len(R)} bets on {R.d.nunique()} days, won {R.won.mean():.1%}, mean price {R.p.mean():.3f}, "
          f"{R.ret.mean():+.1%} a bet, total {R.ret.sum():+.1f} stakes, day-t {t:.2f}; Up {int((R.oi == 0).sum())} / Down {int((R.oi == 1).sum())}")


rule = (T.q >= T.p + T.fee + 0.03) & (T.p > 0) & (T.p <= 0.60) & (T.p * T.sz >= 3)
print("== MAIN: first qualifying taker BUY price each day (one bet a day), cap 0.60, trade covers $3")
M = T[rule].sort_values("tsu").groupby("d").head(1)
report(M, "MAIN")
for r in M.itertuples():
    print(f"      {r.d} {r.et:%H:%M} ET bought {'Up' if r.oi == 0 else 'Down'} at {r.p:.2f}, model {r.q:.2f}, {'WON' if r.won else 'lost'}")
print("== description only")
report(T[rule], "every qualifying trade, cap 0.60")
rule97 = (T.q >= T.p + T.fee + 0.03) & (T.p > 0) & (T.p <= 0.97) & (T.p * T.sz >= 3)
report(T[rule97].sort_values("tsu").groupby("d").head(1), "first a day, cap 0.97")
report(T[rule97], "every qualifying trade, cap 0.97")
report(T, "every taker BUY (what buyers got)")


# ---------------------------------------------------------------- information test
def lo(v): v = np.clip(np.asarray(v, float), 1e-4, 1 - 1e-4); return np.log(v / (1 - v))


I = T[(T.p > 0.005) & (T.p < 0.995)]
yv, xv, ov, g = I.won.values, lo(I.q), lo(I.p), I.d.values
Xi = np.column_stack([np.ones_like(xv), xv]); bi = np.zeros(2)
for _ in range(100):
    pi = 1 / (1 + np.exp(-(Xi @ bi + ov))); Hh = Xi.T @ (Xi * (pi * (1 - pi))[:, None]); st = np.linalg.solve(Hh, Xi.T @ (yv - pi)); bi += st
    if np.abs(st).max() < 1e-10: break
pi = 1 / (1 + np.exp(-(Xi @ bi + ov))); Hh = Xi.T @ (Xi * (pi * (1 - pi))[:, None]); Hi = np.linalg.inv(Hh)
_, gi = np.unique(g, return_inverse=True); G = gi.max() + 1; Sg = np.zeros((G, 2)); np.add.at(Sg, gi, Xi * (yv - pi)[:, None])
V = Hi @ (Sg.T @ Sg * G / (G - 1)) @ Hi; se = math.sqrt(V[1, 1]); z = bi[1] / se; pone = 0.5 * math.erfc(z / math.sqrt(2))
print(f"== information test on {len(I)} taker BUYs, {G} days: coef {bi[1]:+.3f} (SE {se:.3f}, z {z:.2f}, one-sided p {pone:.4f}) -> "
      f"{'KNOWS MORE THAN THE PRICE' if bi[1] > 0 and pone <= 0.025 else 'positive, not shown' if bi[1] > 0 else 'no'}")
ll_m = -np.mean(yv * np.log(np.clip(I.q, 1e-4, 1)) + (1 - yv) * np.log(np.clip(1 - I.q, 1e-4, 1)))
ll_p = -np.mean(yv * np.log(np.clip(I.p, 1e-4, 1)) + (1 - yv) * np.log(np.clip(1 - I.p, 1e-4, 1)))
print(f"   log loss: model {ll_m:.4f}, trade price {ll_p:.4f}")
n_m = len(M); m_m = M.ret.mean() if n_m else float("nan")
lead = n_m >= 10 and m_m >= 0.04 and bi[1] > 0
print(f"== VERDICT: {'LEAD - start a free forward recorder of the book' if lead else 'NO LEAD'} (MAIN {n_m} bets, {m_m:+.1%}; info coef {bi[1]:+.3f})")
