"""Cycle 50 (design: CYCLE_LOG_0dte_v1.md, "Cycle 50 design"; committed to git BEFORE the first run). Free, files already on the laptop.
The many-stocks direction, the one part of it the 19 Nov project did not test: the move AFTER an earnings report.
Universe: the 178 stocks of D:\\0dte\\mag7\\data\\universe_200.csv (fixed on 19 Nov). Earnings: data\\earnings_broad.csv (regulator filings,
kind = earnings, released after the close or before the open). Daily bars: data\\univ178_daily_2015_2023.parquet (2024 onward is LOCKED and
is not in the file).
  reaction day R   the first session that trades on the report (after-close release -> next session; before-open release -> same session)
  surprise         the stock's close-to-close move on R minus the average move of all the stocks that day
  signal           |surprise| at least 1.5 x the stock's average daily range of the 20 sessions before R (range as % of price)
  trade            in the direction of the surprise, from the OPEN of R+1 to the CLOSE of R+5 (primary); also to the close of R+1 and R+10
  result           the stock's move minus the average move of all the stocks over the same sessions, signed, in %
Discovery 2016-2021, validation 2022-2023, t clustered by the week of entry.
PASS = discovery mean >= +0.30% with t >= 2.5 AND validation mean >= +0.15% with t >= 1.5. Only then is 2024 - Nov 2026 fetched and read once.
Usage (laptop, light): python -I cycle50_post_earnings_drift_v1.py"""
import json, math, os
import numpy as np, pandas as pd

M7 = r"D:\0dte\mag7\data"; HERE = os.path.dirname(os.path.abspath(__file__)); K_ATR, HOLDS = 1.5, (1, 5, 10)
P = pd.read_parquet(os.path.join(M7, "univ178_daily_2015_2023.parquet")); P["date"] = P.date.astype(str).str[:10]; assert P.date.max() < "2024-01-01", "the locked years are in the file"
P = P.dropna(subset=["open", "close"]).drop_duplicates(["ticker", "date"]).sort_values(["ticker", "date"]).reset_index(drop=True)
O = P.pivot(index="date", columns="ticker", values="open"); C = P.pivot(index="date", columns="ticker", values="close"); H = P.pivot(index="date", columns="ticker", values="high"); L = P.pivot(index="date", columns="ticker", values="low")
days = np.array(C.index); pos = {d: i for i, d in enumerate(days)}
cc = C / C.shift(1) - 1.0; mkt_cc = cc.mean(axis=1)                              # the average stock's close-to-close move of the day
tr = pd.concat([(H - L), (H - C.shift(1)).abs(), (L - C.shift(1)).abs()]).groupby(level=0).max() / C.shift(1); atr20 = tr.rolling(20, min_periods=15).mean().shift(1)   # 20 sessions BEFORE the day
E = pd.read_csv(os.path.join(M7, "earnings_broad.csv")); E = E[(E.kind == "earnings") & E.timing.isin(["after_close", "before_open"]) & E.ticker.isin(C.columns)].copy()
rows = []; drop = dict(no_session=0, no_prices=0, small=0, hold_past_file=0)
for r in E.itertuples():
    d0 = str(r.accepted_et)[:10]; i = int(np.searchsorted(days, d0, side="right" if r.timing == "after_close" else "left"))   # after the close: the next session; before the open: that session
    if i >= len(days) or i < 25: drop["no_session"] += 1; continue
    R = days[i]; s = cc.at[R, r.ticker] - mkt_cc[R]; a = atr20.at[R, r.ticker]
    if not (np.isfinite(s) and np.isfinite(a) and a > 0): drop["no_prices"] += 1; continue
    if abs(s) < K_ATR * a: drop["small"] += 1; continue
    if i + max(HOLDS) >= len(days): drop["hold_past_file"] += 1; continue
    o1 = O.at[days[i + 1], r.ticker]; row = dict(ticker=r.ticker, R=R, entry=days[i + 1], side=int(np.sign(s)), surprise=float(s * 100), atr_mult=float(abs(s) / a))
    for h in HOLDS:
        x = days[i + h]; own = C.at[x, r.ticker] / o1 - 1.0; allm = (C.loc[x] / O.loc[days[i + 1]] - 1.0).mean()       # the average stock over the same sessions, open of R+1 to close of R+h
        row["r%d" % h] = float(np.sign(s) * (own - allm) * 100) if np.isfinite(own) else np.nan
    rows.append(row)
A = pd.DataFrame(rows).drop_duplicates(["ticker", "R"]); A["yr"] = A.entry.str[:4].astype(int); A["wk"] = pd.to_datetime(A.entry).dt.strftime("%G-%V")


def ct(v, g):
    m = np.isfinite(v); v, g = np.asarray(v[m], float), np.asarray(g[m])
    if len(v) < 10: return [int(len(v)), None, None]
    mu = v.mean(); dev = pd.Series(v - mu).groupby(g).sum().to_numpy(); se = math.sqrt(float(np.sum(dev ** 2))) / len(v); return [int(len(v)), round(float(mu), 3), round(float(mu / se), 2) if se > 0 else None]


def block(X):
    o = {("to the close of R+%d" % h): ct(X["r%d" % h].to_numpy(), X.wk.to_numpy()) for h in HOLDS}
    o["up surprises, R+5"] = ct(X[X.side > 0].r5.to_numpy(), X[X.side > 0].wk.to_numpy()); o["down surprises, R+5"] = ct(X[X.side < 0].r5.to_numpy(), X[X.side < 0].wk.to_numpy())
    wk = X.groupby("wk").r5.sum().sort_values(ascending=False); o["R+5 without the 5 best weeks"] = round(float(X[~X.wk.isin(wk.head(5).index)].r5.mean()), 3) if len(wk) > 8 else None
    o["by year, R+5"] = {str(y): [int(len(g)), round(float(g.r5.mean()), 3)] for y, g in X.groupby("yr")}; o["winners_pct_R+5"] = round(float((X.r5 > 0).mean() * 100), 1); return o


disc, val = A[A.yr <= 2021], A[A.yr >= 2022]; d5, v5 = ct(disc.r5.to_numpy(), disc.wk.to_numpy()), ct(val.r5.to_numpy(), val.wk.to_numpy())
ok = bool(d5[1] is not None and v5[1] is not None and disc.r5.mean() >= 0.30 and (d5[2] or 0) >= 2.5 and val.r5.mean() >= 0.15 and (v5[2] or 0) >= 1.5)
res = dict(setup=dict(stocks=int(C.shape[1]), earnings_events=int(len(E)), signals=int(len(A)), signals_per_year=round(len(A) / 8.0, 1), drops=drop, median_surprise_pct=round(float(A.surprise.abs().median()), 2), swing_sd_R5_pct=round(float(A.r5.std()), 2)),
           discovery_2016_2021=block(disc), validation_2022_2023=block(val), verdict="PASS (the locked years may be read once)" if ok else "FAIL (the locked years stay closed)")
print(json.dumps(res, indent=1)); json.dump(res, open(os.path.join(HERE, "cycle50_results_v1.json"), "w"), indent=1)
