"""Cycle 26 (direction B): Z8 day-types as next-day (and same-day) calls on the SPY chain year. A measurement; design in CYCLE_LOG_0dte_v1.md.
Usage (train2, ~/mm/conf_v1): python cycle26_daytype_1dte_v1.py spy_daily_2015_2026.csv"""
import os, sys, numpy as np, pandas as pd, confluence_bench_v1 as B
AN = os.path.dirname(os.path.abspath(B.__file__)); _orig = B.day_quotes; _c1 = {}
def dq(d, src):
    if src != "spy1": return _orig(d, src)
    if d in _c1: return _c1[d]
    _c1.clear(); f = os.path.join(AN, "claude_cache_spy1dte", f"{d}.parquet")
    _c1[d] = None if not os.path.exists(f) else {k: g.set_index("minute")[["bid", "ask"]] for k, g in pd.read_parquet(f).groupby(["right", "K"])}
    return _c1[d]
B.day_quotes = dq
S = pd.read_csv(sys.argv[1]).sort_values("date").reset_index(drop=True)
V = pd.read_csv("/home/replay/mm/in/vix_family_yahoo/VIX_daily.csv"); V["date"] = pd.to_datetime(V.date).dt.strftime("%Y-%m-%d"); S = S.merge(V[["date", "close"]].rename(columns={"close": "vix"}), on="date", how="left")
c = S.close.values; ret = np.r_[np.nan, c[1:] / c[:-1] - 1]; r5 = np.r_[[np.nan] * 5, c[5:] / c[:-5] - 1]
d = np.diff(c, prepend=np.nan); au = pd.Series(np.clip(d, 0, None)).ewm(alpha=0.5, adjust=False).mean().values; ad = pd.Series(np.clip(-d, 0, None)).ewm(alpha=0.5, adjust=False).mean().values
rsi = np.where(ad == 0, 100.0, 100 - 100 / (1 + au / np.where(ad > 0, ad, np.nan))); cum = rsi + np.r_[np.nan, rsi[:-1]]
pos = (S.close - S.low) / (S.high - S.low).replace(0, np.nan); vx = S.vix.values
SIG = {"05 down 2%+": ret <= -0.02, "09 5-day -5%": r5 <= -0.05, "14 VIX 30+ down day": (vx >= 30) & (ret < 0), "10 close bottom tenth": (pos <= 0.10).values, "20 trigger A": (cum < 35) & (vx >= 30)}
S["next"] = S.date.shift(-1); rows = []
for i, r in S.iterrows():
    D = r["next"]
    if not isinstance(D, str) or D < "2025-11-03" or D > "2026-10-30": continue
    flags = {k: bool(v[i]) for k, v in SIG.items()}
    for src, nm in (("spy1", "next-day"), ("spy", "same-day")):
        QQ = B.day_quotes(D, src)
        if QQ is None: continue
        t = B.price(QQ, 576, 1, (None, -9.0, 955 - 576), 10)
        if t is None: continue
        rows.append(dict(date=D, kind=nm, ret=t["ret"], net=t["ret"] - 1.40 / t["prem"], prem=t["prem"], **flags))
T = pd.DataFrame(rows); T.to_csv("cycle26_trades.csv", index=False)
def ts(x):
    x = np.asarray(x, float); return (x.mean(), x.mean() / (x.std(ddof=1) / len(x) ** 0.5), len(x)) if len(x) > 2 else (np.nan, np.nan, len(x))
print("SPY chain year (sessions 2025-11-03 .. 2026-10-30). At-the-money CALL bought 09:36, sold 15:55 bid, after $1.40 commission; % of premium.")
for nm in ("next-day", "same-day"):
    X = T[T.kind == nm]; m, t, n = ts(X.net); print(f"\n{nm}: every day {m:+6.1f}% (t {t:+.2f}, {n} days, wins {float((X.net > 0).mean()) * 100:.0f}%), mean premium ${X.prem.mean() * 100:.0f}")
    for k in SIG:
        Y = X[X[k]]; m, t, n = ts(Y.net)
        print(f"  {k:22s} days {n:3d} | {m:+7.1f}% (t {t:+.2f}; wins {float((Y.net > 0).mean()) * 100 if n else 0:3.0f}%; median {np.median(Y.net) if n else np.nan:+.1f}%) | dates: {' '.join(Y.date.str[5:].tolist()[:12])}")
