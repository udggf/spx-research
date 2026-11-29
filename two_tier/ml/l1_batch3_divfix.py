"""PREREG_2026-11-19_layer1-batch3-events-rebalancing.md: E1-E4 on SPY alone, 2016-2023 (2024 locked). Read-only."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent; MD = HERE.parent.parent / "market_data" / "hf_gemini"


def bars(path):
    s = pd.read_parquet(path, columns=["ts", "open", "close"])
    s["et"] = s.ts.dt.tz_convert("America/New_York"); s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
    s = s[(s.m >= 570) & (s.m < 960)].copy(); s["d"] = s.et.dt.strftime("%Y-%m-%d")
    return s[(s.d >= "2016-01-01") & (s.d < "2024-01-01")]


S = bars(HERE / "spy_stock_to2023.parquet"); B = bars(MD / "tlt_stock_1m_pre20251103.parquet")
assert S.d.max() < "2024-01-01" and B.d.max() < "2024-01-01"
nb = S.groupby("d").size(); days = sorted(set(nb.index) & set(B.d.unique())); full = set(nb[nb >= 380].index)
SP = S.set_index(["d", "m"]).close.to_dict(); BP = B.set_index(["d", "m"]).close.to_dict()
SC = S.sort_values("m").groupby("d").close.last().to_dict(); BC = B.sort_values("m").groupby("d").close.last().to_dict()
SO = S[S.m == 570].set_index("d").open.to_dict()
_dv = pd.read_csv(MD / "batch3" / "spy_dividends.csv"); DIV = {k: v for k, v in zip(_dv.ex_date, _dv.amount) if k < "2024-01-01"}


def px(d, hhmm, P=SP):
    return P.get((d, hhmm - 1))


def ols(df, xc="x", yc="ret", intercept=True):
    X = np.column_stack(([np.ones(len(df))] if intercept else []) + [df[xc].to_numpy(float)]); y = df[yc].to_numpy(float)
    XtX = np.linalg.inv(X.T @ X); b = XtX @ X.T @ y; e = y - X @ b; k = X.shape[1]
    wk = pd.to_datetime(df.index).strftime("%G-%V"); meat = np.zeros((k, k))
    for _, idx in pd.Series(range(len(df))).groupby(np.asarray(wk)).indices.items():
        sc = X[idx].T @ e[idx]; meat += np.outer(sc, sc)
    G = len(set(wk)); n = len(y); V = XtX @ meat @ XtX * G / max(G - 1, 1) * (n - 1) / (n - k)
    return b[-1], b[-1] / np.sqrt(V[-1, -1])


def judge(name, df, halves, years, need_years, intercept=True):
    yr = pd.Series(df.index.str[:4].astype(int), index=df.index)
    b, t = ols(df, intercept=intercept)
    h = [ols(df[yr.isin(hh)], intercept=intercept)[0] for hh in halves]
    rec = df[yr >= 2022]; brec, trec = ols(rec, intercept=intercept)
    ys = []
    for y_ in years:
        sub = df[yr == y_]
        ok_sub = len(sub) >= 3 and (sub.x != 0).sum() >= 2
        ys.append((y_, ols(sub, intercept=intercept)[0] if ok_sub else np.nan))
    npos = sum(1 for _, v in ys if v == v and v > 0)
    ok = b > 0 and t >= 2.5 and all(v > 0 for v in h) and npos >= need_years and brec > 0 and b >= 4
    on = df[df.x != 0]
    return ok, [f"{name}: n {len(df)} (signal days {len(on)}) | b {b:+.2f} bp t {t:+.2f} | halves " + " / ".join(f"{v:+.2f}" for v in h)
                + f" | 2022-23 {brec:+.2f} (t {trec:+.2f}) | years + {npos}/{len(years)} (need {need_years}) | right way {np.mean(np.sign(on.x) * on.ret > 0):.0%}",
                "   by year b: " + "; ".join(f"{y_} {v:+.1f}" for y_, v in ys), f"   -> {'PASS' if ok else 'FAIL'}"]


out = [f"SPY+TLT sessions {len(days)} ({days[0]} .. {days[-1]}), full {len(full & set(days))}"]
passed = []
ev = pd.read_csv(MD / "us_events_2018_2024.csv")
fomc = sorted(ev[(ev.event == "FOMC_RATE") & (ev.unscheduled == 0) & (ev.time_et == "14:00") & (ev.date < "2024-01-01")].date)


# ---- E1 Fed press-conference reversal
def e1_rows(dates, exit_hhmm):
    r = {}
    for d in dates:
        a, m, z = px(d, 13 * 60 + 59), px(d, 14 * 60 + 29), (px(d, exit_hhmm) if exit_hhmm else SC.get(d))
        if None in (a, m, z) or d not in full:
            continue
        r[d] = dict(x=-np.sign(m / a - 1), ret=(z / m - 1) * 1e4)
    return pd.DataFrame.from_dict(r, orient="index").query("x != 0")


e1d = [d for d in fomc if "2020-04-01" <= d]
E1 = e1_rows(e1d, 15 * 60 + 20)
ok, ln = judge("E1 Fed press-conference reversal 14:29->15:20 (Apr 2020-2023)", E1, [range(2020, 2022), range(2022, 2024)], range(2020, 2024), 3, intercept=False)
out += ln; passed += ["E1"] if ok else []
E1c = e1_rows(e1d, None); b_, t_ = ols(E1c, intercept=False)
pre = [d for d in fomc if d < "2020-03-01" and (d >= "2019-01-01" or d in ("2018-03-21", "2018-06-13", "2018-09-26", "2018-12-19"))]
E1p = e1_rows(pre, 15 * 60 + 20); bp_, tp_ = ols(E1p, intercept=False)
out.append(f"   beside: to the close b {b_:+.2f} t {t_:+.2f} (n {len(E1c)}); 2018-Jan 2020 pressers b {bp_:+.2f} t {tp_:+.2f} (n {len(E1p)})")

# ---- E2 / E3 60/40 rebalancing signals
month = pd.Series(days).str[:7]; month_end = set(pd.Series(days).groupby(month.values).last())
last5 = set(pd.Series(days).groupby(month.values).apply(lambda s: s.iloc[-5:]).explode())
deltas = np.round(np.arange(0, 2.51, 0.1), 2) / 100


def drift(w, rs, rb):
    return w * (1 + rs) / (w * (1 + rs) + (1 - w) * (1 + rb))


wC = 0.6; wT = np.full(len(deltas), 0.6); rows = {}
for i in range(1, len(days)):
    d, p = days[i], days[i - 1]
    rs_f, rb_f = (SC[d] + DIV.get(d, 0.0)) / SC[p] - 1, BC[d] / BC[p] - 1
    s5, b5 = px(d, 15 * 60 + 55), px(d, 15 * 60 + 55, BP)
    if s5 is not None and b5 is not None and i + 1 < len(days) and d in full:
        rs_p, rb_p = (s5 + DIV.get(d, 0.0)) / SC[p] - 1, b5 / BC[p] - 1
        cal = drift(wC, rs_p, rb_p) - 0.6; thr = float(np.mean(drift(wT, rs_p, rb_p) - 0.6))
        rows[d] = dict(cal=cal, thr=thr, ret=((SC[days[i + 1]] + DIV.get(days[i + 1], 0.0)) / s5 - 1) * 1e4)
    wC = drift(wC, rs_f, rb_f); wT = drift(wT, rs_f, rb_f)
    if d in month_end:
        wC = 0.6
    wT = np.where(np.abs(wT - 0.6) >= deltas, 0.6, wT)
R = pd.DataFrame.from_dict(rows, orient="index").sort_index()
H = [range(2016, 2020), range(2020, 2024)]; Y = range(2016, 2024)
E2 = R[R.index.isin(last5)].copy(); E2["x"] = -E2.cal / E2.cal.std()
ok, ln = judge("E2 Calendar 60/40 signal, last 5 trading days, 15:55 -> next close (bp per 1 SD)", E2, H, Y, 5)
out += ln; passed += ["E2"] if ok else []
A2 = R.copy(); A2["x"] = -A2.cal / A2.cal.std(); b_, t_ = ols(A2); out.append(f"   beside: Calendar on all days b {b_:+.2f} t {t_:+.2f}")
E3 = R.copy(); E3["x"] = -E3.thr / E3.thr.std()
ok, ln = judge("E3 Threshold 60/40 signal, every day, 15:55 -> next close (bp per 1 SD)", E3, H, Y, 5)
out += ln; passed += ["E3"] if ok else []

# ---- E4 monthly expiry Friday reversal
dset = set(days); exp_days = set()
for mth in sorted(set(month)):
    y_, m_ = int(mth[:4]), int(mth[5:])
    fr = [d for d in pd.date_range(f"{mth}-01", periods=31, freq="D") if d.month == m_ and d.weekday() == 4][2].strftime("%Y-%m-%d")
    thu = (pd.Timestamp(fr) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    exp_days.add(fr if fr in dset else thu)
r4 = {}
for d in days:
    a = px(d, 9 * 60 + 35)
    if d in full and a is not None:
        r4[d] = dict(x=-1.0 if d in exp_days else 0.0, ret=(SC[d] / a - 1) * 1e4)
E4 = pd.DataFrame.from_dict(r4, orient="index").sort_index()
ok, ln = judge("E4 monthly expiry Friday, 09:35 -> close, down", E4, H, Y, 5)
out += ln; passed += ["E4"] if ok else []
i4 = {d: i for i, d in enumerate(days)}
up = {d for d in exp_days if d in i4 and i4[d] > 0 and d in SO and SO[d] > SC[days[i4[d] - 1]]}
E4c = E4.copy(); E4c["x"] = np.where(E4c.index.isin(up), -1.0, 0.0); b_, t_ = ols(E4c)
out.append(f"   beside: only after an up overnight move b {b_:+.2f} t {t_:+.2f} (n {int((E4c.x != 0).sum())})")
out.append(f"PASSED: {passed if passed else 'none'}")
print("\n".join(out)); (HERE / "l1_batch3_divfix.log").write_text("\n".join(out) + "\n")
