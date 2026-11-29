"""Step 2: replay the owner's SPX 0DTE RTH trades through price-matched SPY 0DTE quotes (PREREG_2026-11-21_owner-spx-replay.md).
python -I step2_replay.py <data_dir>"""
import os
import sys

import numpy as np
import pandas as pd

D = sys.argv[1]
COMM = 1.34                      # owner's actual SPX commission per contract per side
M0, M1 = 570, 960
T = pd.read_csv(os.path.join(D, "owner_spx_trades_all.csv"))
for c in ("t_in", "t_out"):
    T[c] = pd.to_datetime(T[c], utc=True).dt.tz_convert("America/New_York")
T = T[T["zero_dte"] & T["rth"] & (T["day"] < "2026-07-10")].copy()
T = T[T["day"].map(lambda d: os.path.exists(os.path.join(D, f"spy0dte_{d}.csv.gz")))].sort_values("t_in").reset_index(drop=True)
T["m_in"] = T["t_in"].dt.hour * 60 + T["t_in"].dt.minute
T["m_out"] = np.where(T["expired"], 959, T["t_out"].dt.hour * 60 + T["t_out"].dt.minute)

BOOK = {}   # day -> {right: (strikes array, bid[min, k], ask[min, k])}
for day in sorted(T["day"].unique()):
    q = pd.read_csv(os.path.join(D, f"spy0dte_{day}.csv.gz"))
    BOOK[day] = {}
    for r, g in q.groupby("right"):
        ks = np.sort(g["strike"].unique())
        bid = np.full((M1 - M0 + 1, len(ks)), np.nan); ask = bid.copy()
        ki = np.searchsorted(ks, g["strike"].values); mi = g["minute"].values - M0
        bid[mi, ki] = g["bid"].values; ask[mi, ki] = g["ask"].values
        bid = pd.DataFrame(bid).ffill().values; ask = pd.DataFrame(ask).ffill().values   # carry the last quote forward
        BOOK[day][r] = (ks, bid, ask)


def match(day, right, m, px):
    """Amendment 1: interpolated strike between the two SPY strikes whose 10 x mid brackets px (exact premium match).
    Returns ((j1, j2, w), matched_price); falls back to the nearest strike when px is outside the quoted range."""
    ks, bid, ask = BOOK[day][right]
    mid = 10 * (bid[m - M0] + ask[m - M0]) / 2.0
    ok = np.where(np.isfinite(mid) & (ask[m - M0] > 0))[0]
    if len(ok) == 0:
        return None
    mo = mid[ok]
    for a in range(len(ok) - 1):
        lo, hi = sorted((mo[a], mo[a + 1]))
        if lo <= px <= hi and hi > lo:
            w = (px - mo[a + 1]) / (mo[a] - mo[a + 1])
            return (ok[a], ok[a + 1], w), px
    j = ok[np.argmin(np.abs(mo - px))]
    return (j, j, 1.0), mid[j]


def value(day, right, jj, m, side):
    ks, bid, ask = BOOK[day][right]
    j1, j2, w = jj
    arr = bid if side > 0 else ask
    v = w * arr[m - M0, j1] + (1 - w) * arr[m - M0, j2]
    return 10 * v if np.isfinite(v) else np.nan


def exit_minute(day, right, j, m_in, px_in, side, rule, m_actual=None):
    if rule == "actual":
        return m_actual
    if rule in (5, 10, 15, 30):
        return min(m_in + rule, 959)
    for m in range(m_in + 1, min(m_in + 30, 959) + 1):      # stop -30% / target +30% within 30 min
        v = value(day, right, j, m, side)
        if np.isfinite(v) and (side * (v - px_in) >= 0.3 * px_in or side * (v - px_in) <= -0.3 * px_in):
            return m
    return min(m_in + 30, 959)


def pnl(day, right, j, m_in, px_in, side, qty, rule, m_actual=None):
    mx = exit_minute(day, right, j, m_in, px_in, side, rule, m_actual)
    v = value(day, right, j, mx, side)
    if not np.isfinite(v):
        return np.nan, mx
    return side * (v - px_in) * 100 * qty - 2 * COMM * qty, mx


RULES = ["actual", 5, 10, 15, 30, "stop/target 30%"]
rows = []
for i, x in T.iterrows():
    mt = match(x["day"], x["right"], int(x["m_in"]), x["px_in"])
    if mt is None:
        continue
    j, matched = mt
    r = dict(i=i, day=x["day"], t_in=x["t_in"], m_in=int(x["m_in"]), side=int(x["side"]), right=x["right"], qty=x["qty"],
             px_in=x["px_in"], match_err=matched / x["px_in"] - 1, real=x["pnl"], j=j)
    for rule in RULES:
        p, mx = pnl(x["day"], x["right"], j, int(x["m_in"]), x["px_in"], int(x["side"]), x["qty"], rule, int(x["m_out"]))
        r[f"p_{rule}"] = p; r[f"x_{rule}"] = mx
    rows.append(r)
R = pd.DataFrame(rows)
print(f"replayed {len(R)} of {len(T)} trades on {R['day'].nunique()} days; median |price match error| {R['match_err'].abs().median():.1%}")
ok = R["p_actual"].notna()
print(f"VALIDITY: replay at the owner's actual exit vs IBKR actual P&L: corr {np.corrcoef(R.loc[ok, 'p_actual'], R.loc[ok, 'real'])[0, 1]:+.2f}; "
      f"sum replay {R.loc[ok, 'p_actual'].sum():,.0f} vs actual {R.loc[ok, 'real'].sum():,.0f}; mean gap per trade "
      f"{(R.loc[ok, 'p_actual'] - R.loc[ok, 'real']).mean():+,.1f}")


def day_filter(df, col, mode):
    if mode == "all":
        return df
    keep = []
    for _, g in df.sort_values("t_in").groupby("day"):
        if mode == "first 2":
            keep.extend(g.index[:2]); continue
        stop_after = None
        for k, y in g.iterrows():
            if stop_after is not None and y["m_in"] > stop_after:
                break
            keep.append(k)
            if y[col] < 0 and stop_after is None:
                stop_after = y[f"x_{col[2:]}"]
    return df.loc[keep]


print("\nRESULTS (US$, owner's contract sizes; real = IBKR actual for the same trades)")
print(f"  {'exit rule':18s} {'day filter':16s} {'trades':>6s} {'total':>9s} {'per trade':>9s} {'win%':>5s} {'days +':>7s}")
print(f"  {'IBKR actual':18s} {'all':16s} {len(R):6d} {R['real'].sum():9,.0f} {R['real'].mean():9,.1f} {100 * (R['real'] > 0).mean():5.0f}")
for rule in RULES:
    col = f"p_{rule}"
    for mode in ("all", "first 2", "stop after loss"):
        s = day_filter(R[R[col].notna()], col, mode)
        dd = s.groupby("day")[col].sum()
        print(f"  {str(rule):18s} {mode:16s} {len(s):6d} {s[col].sum():9,.0f} {s[col].mean():9,.1f} {100 * (s[col] > 0).mean():5.0f} "
              f"{(dd > 0).sum():3d}/{len(dd):<3d}")

print("\nSKILL CHECK: owner's entries vs 200 random entries each (same day, +/-60 min, random call/put, same premium, same exit)")
rng = np.random.default_rng(21)
for rule in (15, 30, "stop/target 30%", 5):
    col = f"p_{rule}"
    base = R[R[col].notna()]
    owner_mean = base[col].mean()
    sims = np.full((200, len(base)), np.nan)
    opp = []
    for n, (_, x) in enumerate(base.iterrows()):
        h = rule if isinstance(rule, int) else 30
        lo, hi = max(571, x["m_in"] - 60), min(959 - h, x["m_in"] + 60)
        for k in range(200):
            m = int(rng.integers(lo, hi + 1)) if hi >= lo else x["m_in"]
            rt = "C" if rng.random() < 0.5 else "P"
            mt = match(x["day"], rt, m, x["px_in"])
            if mt is not None:
                sims[k, n] = pnl(x["day"], rt, mt[0], m, x["px_in"], 1, x["qty"], rule)[0]
        ort = "P" if x["right"] == "C" else "C"
        mt = match(x["day"], ort, int(x["m_in"]), x["px_in"])
        opp.append(pnl(x["day"], ort, mt[0], int(x["m_in"]), x["px_in"], int(x["side"]), x["qty"], rule)[0] if mt else np.nan)
    pm = np.nanmean(sims, axis=1)
    print(f"  exit {str(rule):16s}: owner {owner_mean:+8.1f}/trade | random entries {np.mean(pm):+8.1f} (5-95%: {np.percentile(pm, 5):+.1f} .. "
          f"{np.percentile(pm, 95):+.1f}) | share of random >= owner {np.mean(pm >= owner_mean):.3f} | same minute, opposite side {np.nanmean(opp):+8.1f}")
R.to_csv(os.path.join(D, "replay_results.csv"), index=False)
