"""Cycle 25: the fear dip widened with a relative VIX bar; next-session open to close on SPY. A measurement (see the design in CYCLE_LOG_0dte_v1.md).
Usage (train2, ~/mm/conf_v1): python cycle25_feardip_wide_v1.py spy_daily_2015_2026.csv"""
import sys, numpy as np, pandas as pd
A = pd.read_csv("/home/replay/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv"); B = pd.read_csv(sys.argv[1])
S = pd.concat([A, B[B.date > A.date.max()]]).drop_duplicates("date").sort_values("date").reset_index(drop=True); S = S[S.date <= "2026-10-31"].reset_index(drop=True)
V = pd.read_csv("/home/replay/mm/in/vix_family_yahoo/VIX_daily.csv"); dcol = [c for c in V.columns if "date" in c.lower()][0]; ccol = [c for c in V.columns if c.lower() in ("close", "adj close", "vix_close")][0]
V["date"] = pd.to_datetime(V[dcol]).dt.strftime("%Y-%m-%d"); S = S.merge(V[["date", ccol]].rename(columns={ccol: "vix"}), on="date", how="left")
c = S.close.values.astype(float); d = np.diff(c, prepend=np.nan); up, dn = np.clip(d, 0, None), np.clip(-d, 0, None)
au = pd.Series(up).ewm(alpha=1 / 2, adjust=False).mean().values; ad = pd.Series(dn).ewm(alpha=1 / 2, adjust=False).mean().values      # Wilder RSI(2)
rsi = 100 - 100 / (1 + au / np.where(ad > 0, ad, np.nan)); rsi = np.where(ad == 0, 100.0, rsi); cum = rsi + np.r_[np.nan, rsi[:-1]]
vx = S.vix.values.astype(float); p80 = pd.Series(vx).rolling(252).quantile(0.80).shift(1).values; p90 = pd.Series(vx).rolling(252).quantile(0.90).shift(1).values
nxt = np.r_[(S.close.values[1:] / S.open.values[1:] - 1) * 100, np.nan]                                   # next session open to close, %
S["cents"] = nxt / 100.0 * 680.0 * 100.0                                                       # fraction x $680 x 100 cents
SIG = {"A: VIX >= 30": (cum < 35) & (vx >= 30), "R80: VIX in its top 20% of the past year": (cum < 35) & (vx >= p80), "R90: VIX in its top 10% of the past year": (cum < 35) & (vx >= p90)}
PER = [("1994-2007", "1994-01-01", "2007-12-31"), ("2008-2015", "2008-01-01", "2015-12-31"), ("2016-2023", "2016-01-01", "2023-12-31"), ("2024-Oct 2026", "2024-01-01", "2026-10-31")]
print(f"check: a +1% session = {0.01 * 680 * 100:.0f} cents at $680. {len(S)} sessions {S.date.iloc[0]} .. {S.date.iloc[-1]}; VIX missing on {int(np.isnan(vx).sum())}")
for nm, m in SIG.items():
    m = np.asarray(m) & np.isfinite(S.cents.values) & np.isfinite(p90); print(f"\n{nm}  (RSI2 sum under 35 at the close; next session open to close; cents at $680)")
    for pn, a, b in PER + [("ALL 1994-Oct 2026", "1994-01-01", "2026-10-31")]:
        inp = (S.date >= a).values & (S.date <= b).values; x = S.cents.values[m & inp]; o = S.cents.values[~m & inp & np.isfinite(S.cents.values)]
        yrs = (pd.Timestamp(min(b, S.date.iloc[-1])) - pd.Timestamp(a)).days / 365.25
        if len(x) < 3: print(f"  {pn:18s} n {len(x)}"); continue
        mu, sd = x.mean(), x.std(ddof=1); t = mu / (sd / len(x) ** 0.5); q = (mu - 13.7) / sd
        print(f"  {pn:18s} days {len(x):4d} ({len(x) / yrs:4.1f} a year) | lean {mu:+6.1f}c (t {t:+.2f}; up {float((x > 0).mean()) * 100:3.0f}%; swing {sd:5.0f}c) | other days {o.mean():+5.1f}c | q {q:+.3f}, N x q^2 a year {len(x) / yrs * q * abs(q):+.3f}")
