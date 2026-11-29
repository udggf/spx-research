"""v2 (29 Nov 2026): moomoo deals split into round trips (moomoo_trips.split_trips); otherwise identical to v1.
Owner 27 Nov "i want to make sure we can also trade like what i did": (1) entry edge (SPY move after the fill) for trades in the
good-run weeks vs other weeks; (2) exit profile of moomoo SPX trades (seconds held, % of premium at exit). Local only."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "guardrails"))
from spy_chart import load  # noqa: E402
rng = np.random.default_rng(3)
M = load(); M = M[M.date >= "2024-01-01"]; PX = {d: pd.Series(x.close.values, index=x.minute.values) for d, x in M.groupby("date")}; days = sorted(PX)
D = pd.read_csv(os.path.join(HERE, "moomoo_records", "moomoo_deals_v2.csv")); D["t"] = pd.to_datetime(D.create_time).dt.tz_localize("America/New_York")
D = D[D.code.str.match(r"US\.(SPXW|SPX|SPY)\d{6}[CP]\d+")].sort_values("t"); D["sgn"] = np.where(D.trd_side.astype(str).str.contains("BUY"), 1, -1)
import sys as _s; _s.path.insert(0, 'D:/0dte/ibkr_analysis'); from moomoo_trips import split_trips; D = split_trips(D)  # v2: one row per round trip
rows = []
for code, g in D.groupby("code"):
    if g.sgn.iloc[0] != 1:
        continue
    b, s = g[g.sgn > 0], g[g.sgn < 0]; net = (g.sgn * g.qty).sum(); pin = np.average(b.price, weights=b.qty)
    pout = np.average(s.price, weights=s.qty) if len(s) else 0.0; t_exit = s.t.iloc[0] if len(s) else pd.NaT
    rows.append(dict(code=code, t=g.t.iloc[0], dr=1 if pd.Series([code]).str.extract(r"\d{6}([CP])")[0][0] == "C" else -1, flat=abs(net) < 1e-9,
                     secs=(t_exit - g.t.iloc[0]).total_seconds() if len(s) else np.nan, ret=(pout / pin - 1) * 100, pnl=(-(g.sgn * g.qty * g.price * 100)).sum()))
T = pd.DataFrame(rows); T["week"] = T.t.dt.tz_convert("Australia/Brisbane").dt.tz_localize(None).dt.to_period("W-SUN").dt.start_time
good = set()
for st, k in (("2024-01-29", 8), ("2025-06-23", 8), ("2025-09-01", 5), ("2024-12-30", 4)):
    good |= set(pd.date_range(st, periods=k, freq="W-MON"))
T["good"] = T.week.isin(good); T["date"] = T.t.dt.strftime("%Y-%m-%d"); T["em"] = T.t.dt.hour * 60 + T.t.dt.minute


def mv(d, m0, h, dr):
    s = PX.get(d)
    return dr * (s[m0 + h] / s[m0] - 1) * 100 if s is not None and m0 in s.index and (m0 + h) in s.index else np.nan


print("(1) SPY move in the trade's direction AFTER the fill (% of SPY), vs 200 random same-minute-of-day draws each")
for lab, G in (("good-run weeks", T[T.good]), ("other weeks", T[~T.good])):
    for h in (1, 5, 15):
        v = np.array([mv(d, m, h, dr) for d, m, dr in zip(G.date, G.em, G.dr)]); ok = np.isfinite(v)
        C = np.array([[mv(x, m, h, dr) for x in rng.choice(days, 200)] for m, dr in zip(G.em[ok], G.dr[ok])]); cm = np.nanmean(C, 0)
        print(f"  {lab:15s} {h:2d} min: n {ok.sum():3d} mean {np.nanmean(v):+.4f}% hit {np.nanmean(v[ok] > 0) * 100:3.0f}% | random mean {np.nanmean(cm):+.4f}%, "
              f"share of random >= owner {(cm >= np.nanmean(v)).mean():.3f}")
print("\n(2) exit profile, closed SPX / SPY trades")
F = T[T.flat & T.secs.notna()].copy(); F["band"] = pd.cut(F.secs, [-1, 30, 60, 120, 300, 900, 3600, 1e9], labels=["<30s", "30-60s", "1-2m", "2-5m", "5-15m", "15-60m", ">1h"])
print(F.groupby(["good", "band"], observed=True).agg(n=("ret", "size"), win=("ret", lambda s: round((s > 0).mean() * 100)), mean_ret=("ret", "mean"),
      med_ret=("ret", "median"), usd=("pnl", "sum")).round(1).to_string())
w = F[F.ret > 0]; l = F[F.ret <= 0]
print(f"\n  winners: median gain {w.ret.median():.1f}% of premium, median hold {w.secs.median():.0f}s | losers: median loss {l.ret.median():.1f}%, median hold {l.secs.median():.0f}s")
for lab, G in (("good weeks", F[F.good]), ("other weeks", F[~F.good])):
    w = G[G.ret > 0]; l = G[G.ret <= 0]
    print(f"  {lab:11s}: winners median +{w.ret.median():.1f}% after {w.secs.median():.0f}s; losers median {l.ret.median():.1f}% after {l.secs.median():.0f}s; "
          f"worst 5% of trades {G.ret.quantile(0.05):.0f}%")
