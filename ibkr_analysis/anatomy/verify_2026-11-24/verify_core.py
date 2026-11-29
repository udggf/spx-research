"""Independent re-computation of the SPY RSI2 'book rule' back-test.

Written from the task definition only. Run: py -3.14 -I verify_core.py
Outputs (all in this folder): verify_out.json, trades_*.csv, data_checks.json
"""
import json
import math
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

BASE = Path(r"D:\0dte\ibkr_analysis\anatomy\verify_2026-11-24")
Y_DAILY = BASE / "in" / "spy_daily_1993_2014_yahoo.csv"
Y_DIV = BASE / "in" / "spy_dividends_1993_2014_yahoo.csv"
X_DAILY = Path(r"D:\0dte\ibkr_analysis\anatomy\ext\spy_daily.csv")
X_DIV1 = Path(r"D:\0dte\market_data\hf_gemini\batch3\spy_dividends_2015_2023_v1.csv")
X_DIV2 = Path(r"D:\0dte\market_data\hf_gemini\batch3\spy_dividends_2024_20260709_v1.csv")
END = pd.Timestamp("2026-07-09")
COST = 0.009

PERIODS = {
    "P1": ("1994-01-01", "2007-12-31"),
    "P2": ("2008-01-01", "2015-12-31"),
    "P3": ("2016-01-01", "2023-12-31"),
    "P4": ("2024-01-01", "2026-07-09"),
}
CONT = ("2016-01-01", "2026-07-09")


# ----------------------------------------------------------------------------- data
def load_data():
    y = pd.read_csv(Y_DAILY, parse_dates=["date"])
    x = pd.read_csv(X_DAILY, parse_dates=["date"])
    y_use = y[y["date"] <= "2014-12-31"].copy()
    y_use["src"] = "yahoo"
    x_use = x[(x["date"] >= "2015-01-02") & (x["date"] <= END)].copy()
    x_use["src"] = "ext"
    df = pd.concat([y_use, x_use], ignore_index=True)
    df = df.sort_values("date", kind="mergesort").reset_index(drop=True)

    d1 = pd.read_csv(Y_DIV, parse_dates=["ex_date"])[["ex_date", "amount"]]
    d1 = d1[d1["ex_date"] <= "2014-12-31"]
    d2 = pd.read_csv(X_DIV1, parse_dates=["ex_date"])[["ex_date", "amount"]]
    d3 = pd.read_csv(X_DIV2, parse_dates=["ex_date"])[["ex_date", "amount"]]
    divs = pd.concat([d1, d2, d3], ignore_index=True).sort_values("ex_date").reset_index(drop=True)

    dates = df["date"].values
    pos = np.searchsorted(dates, divs["ex_date"].values, side="left")  # first trading day >= ex_date
    div = np.zeros(len(df))
    attach = []
    for (exd, amt), p in zip(divs[["ex_date", "amount"]].itertuples(index=False), pos):
        if p >= len(df):
            attach.append((str(exd.date()), amt, None, "after data end - ignored"))
            continue
        div[p] += amt
        td = pd.Timestamp(dates[p])
        attach.append((str(exd.date()), amt, str(td.date()), "same day" if td == exd else "moved to next trading day"))
    df["div"] = div
    return y, x, df, divs, attach


def build_P(close, div):
    g = np.ones(len(close))
    g[1:] = (close[1:] + div[1:]) / close[:-1]
    return close[0] * np.cumprod(g)


# ----------------------------------------------------------------------------- indicators
def rsi_ewm(p, n):
    """Wilder RSI as exponential average alpha=1/n seeded by the first change (ewm adjust=False)."""
    d = np.diff(p)
    up = np.maximum(d, 0.0)
    dn = np.maximum(-d, 0.0)
    a = 1.0 / n
    au = np.empty(len(d))
    ad = np.empty(len(d))
    au[0], ad[0] = up[0], dn[0]
    for i in range(1, len(d)):
        au[i] = (1 - a) * au[i - 1] + a * up[i]
        ad[i] = (1 - a) * ad[i - 1] + a * dn[i]
    out = np.full(len(p), np.nan)
    tot = au + ad
    with np.errstate(invalid="ignore", divide="ignore"):
        out[1:] = np.where(tot > 0, 100.0 * au / tot, np.nan)
    return out


def rsi_pandas(p, n):
    s = pd.Series(p)
    d = s.diff()
    up = d.clip(lower=0)
    dn = (-d).clip(lower=0)
    au = up.ewm(alpha=1.0 / n, adjust=False).mean()
    ad = dn.ewm(alpha=1.0 / n, adjust=False).mean()
    return (100.0 * au / (au + ad)).values


def rsi_classic(p, n):
    """Classic Wilder: seed = simple average of the first n up/down moves, then Wilder recursion."""
    d = np.diff(p)
    up = np.maximum(d, 0.0)
    dn = np.maximum(-d, 0.0)
    out = np.full(len(p), np.nan)
    au = up[:n].mean()
    ad = dn[:n].mean()
    out[n] = 100.0 * au / (au + ad) if au + ad > 0 else np.nan
    for i in range(n, len(d)):
        au = (au * (n - 1) + up[i]) / n
        ad = (ad * (n - 1) + dn[i]) / n
        out[i + 1] = 100.0 * au / (au + ad) if au + ad > 0 else np.nan
    return out


def sma(p, k):
    return pd.Series(p).rolling(k).mean().values


def lag(a, k):
    out = np.full(len(a), np.nan)
    out[k:] = a[:-k]
    return out


def lt(a, b):
    with np.errstate(invalid="ignore"):
        return np.where(np.isnan(a) | np.isnan(b), False, a < b)


def gt(a, b):
    with np.errstate(invalid="ignore"):
        return np.where(np.isnan(a) | np.isnan(b), False, a > b)


def ge(a, b):
    with np.errstate(invalid="ignore"):
        return np.where(np.isnan(a) | np.isnan(b), False, a >= b)


class Ind:
    """Indicator bundle on one signal series s (P or close)."""

    def __init__(self, s, rsi_fn=rsi_ewm):
        self.s = s
        self.rsi = {n: rsi_fn(s, n) for n in (2, 4, 5, 7)}
        self.sma5 = sma(s, 5)
        self.sma200 = sma(s, 200)


def signals(ind, rule, sma200_op="gt", rsi_lag=0):
    r2, r4, r5, r7 = ind.rsi[2], ind.rsi[4], ind.rsi[5], ind.rsi[7]
    if rsi_lag:
        r2, r4, r5, r7 = (lag(r, rsi_lag) for r in (r2, r4, r5, r7))
    trend = (ge if sma200_op == "ge" else gt)(ind.s, ind.sma200)
    if rule == "book":
        return lt(r2 + lag(r2, 1), np.full(len(r2), 35.0)) & trend
    if rule == "D1":
        return lt(r2 + lag(r2, 1) + lag(r2, 2), np.full(len(r2), 90.0))
    if rule == "D2":
        return lt(r5, np.full(len(r5), 30.0))
    if rule == "D3":
        return lt(r4 + lag(r4, 1) + lag(r4, 2), np.full(len(r4), 105.0)) & trend
    if rule == "D4":
        return lt(r7, np.full(len(r7), 35.0))
    raise ValueError(rule)


def exit_spec(ind, rule):
    """Return ('cond', bool array) for 'first later day where cond', or ('hold', h)."""
    if rule in ("book", "D1"):
        return ("cond", gt(ind.s, ind.sma5))
    if rule == "D3":
        return ("cond", gt(ind.rsi[2], np.full(len(ind.s), 75.0)))
    if rule == "D2":
        return ("hold", 10)
    if rule == "D4":
        return ("hold", 5)
    raise ValueError(rule)


# ----------------------------------------------------------------------------- simulation
def simulate(i0, i1, sig, ex, buy_on_exit_day=False, same_day_exit=False):
    kind, val = ex
    trades = []
    in_pos = False
    e = -1
    n_sig = ign_hold = ign_exitday = 0
    for i in range(i0, i1 + 1):
        s = bool(sig[i])
        n_sig += s
        if in_pos:
            hit = (val[i] and i > e) if kind == "cond" else (i == e + val)
            if not hit:
                ign_hold += s
                continue
            trades.append((e, i))
            in_pos = False
            if not buy_on_exit_day:
                ign_exitday += s
                continue
        if s:
            if same_day_exit and kind == "cond" and val[i]:
                trades.append((i, i))  # zero-day trade
                continue
            in_pos = True
            e = i
    return {
        "trades": trades,
        "open_entry": e if in_pos else None,
        "n_signal_days": n_sig,
        "ignored_holding": ign_hold,
        "ignored_exit_day": ign_exitday,
    }


class Ctx:
    def __init__(self, df):
        self.df = df
        self.dates = pd.DatetimeIndex(df["date"])
        self.close = df["close"].values.astype(float)
        self.open = df["open"].values.astype(float)
        self.div = df["div"].values.astype(float)
        self.P = build_P(self.close, self.div)
        r = np.full(len(self.P), np.nan)
        r[1:] = self.P[1:] / self.P[:-1] - 1
        self.r = r
        rc = np.full(len(self.close), np.nan)
        rc[1:] = self.close[1:] / self.close[:-1] - 1
        self.rc = rc
        self.cumdiv = np.concatenate([[0.0], np.cumsum(self.div)])  # cumdiv[k] = sum div[0..k-1]

    def idx_range(self, a, b):
        a, b = pd.Timestamp(a), pd.Timestamp(b)
        i0 = int(np.searchsorted(self.dates.values, a.to_datetime64(), side="left"))
        i1 = int(np.searchsorted(self.dates.values, b.to_datetime64(), side="right")) - 1
        return i0, i1

    def divsum(self, a, b):
        """sum of div[a..b] inclusive"""
        if b < a:
            return 0.0
        return self.cumdiv[b + 1] - self.cumdiv[a]

    def mean_ret(self, e, end_offset=0, n_ret=252, series="P"):
        rr = self.r if series == "P" else self.rc
        last = e - end_offset
        first = max(1, last - (n_ret - 1))
        cnt = last - first + 1
        if cnt < 200:
            return np.nan, cnt
        return float(np.mean(rr[first:last + 1])), cnt


def trade_rows(ctx, trades, entry_px="close", div_window="after", m_offset=0, held_plus=0, entry_shift=0,
               ret_on_P=False, m_n=252, m_series="P"):
    rows = []
    for e, x in trades:
        if entry_px == "next_open":
            epx = ctx.open[e + 1]
        else:
            epx = ctx.close[e]
        if div_window == "after":
            dv = ctx.divsum(e + 1, x)
        elif div_window == "incl_entry":
            dv = ctx.divsum(e, x)
        elif div_window == "none":
            dv = 0.0
        elif div_window == "after_next_open":
            # buying at the next day's open: an ex-date on e+1 is already ex at that open
            dv = ctx.divsum(e + 2, x)
        else:
            raise ValueError(div_window)
        if ret_on_P:
            ret = ctx.P[x] / ctx.P[e] - 1 - COST / ctx.close[e]
        else:
            ret = (ctx.close[x] + dv - epx - COST) / epx
        held = x - e + held_plus
        m, mcnt = ctx.mean_ret(e, m_offset, m_n, m_series)
        rows.append({
            "entry_idx": e, "exit_idx": x,
            "entry_date": str(ctx.dates[e].date()), "exit_date": str(ctx.dates[x].date()),
            "entry_px": epx, "exit_close": ctx.close[x], "divs": dv,
            "ret": ret, "held": held, "m": m, "m_n": mcnt, "excess": ret - held * m,
        })
    return rows


def summarize(rows, ctx, i0, i1, a_nom, b_nom):
    n = len(rows)
    yrs_td = (ctx.dates[i1] - ctx.dates[i0]).days / 365.25
    yrs_nom = (pd.Timestamp(b_nom) - pd.Timestamp(a_nom)).days / 365.25
    out = {"trades": n, "first_day": str(ctx.dates[i0].date()), "last_day": str(ctx.dates[i1].date()),
           "years_tradingdates": yrs_td, "years_nominal": yrs_nom}
    if n == 0:
        out.update({"win_pct": np.nan, "mean_pct": np.nan, "median_pct": np.nan, "worst_pct": np.nan,
                    "worst_entry": None, "worst_exit": None, "compound_pct": 0.0, "E": 0.0, "E_nominal_years": 0.0,
                    "sum_excess": 0.0, "mean_held": np.nan})
        return out
    ret = np.array([r["ret"] for r in rows])
    exc = np.array([r["excess"] for r in rows])
    w = int(np.argmin(ret))
    out.update({
        "win_pct": 100.0 * np.mean(ret > 0),
        "mean_pct": 100.0 * ret.mean(),
        "median_pct": 100.0 * np.median(ret),
        "worst_pct": 100.0 * ret[w],
        "worst_entry": rows[w]["entry_date"], "worst_exit": rows[w]["exit_date"],
        "compound_pct": 100.0 * (np.prod(1 + ret) - 1),
        "sum_excess": float(exc.sum()),
        "E": float(exc.sum()) * 100.0 / yrs_td,
        "E_nominal_years": float(exc.sum()) * 100.0 / yrs_nom,
        "mean_held": float(np.mean([r["held"] for r in rows])),
        "n_m_short": int(sum(1 for r in rows if r["m_n"] < 252)),
    })
    return out


def max_drawdown(ctx, i0, i1, rows, open_entry=None, with_cost=True, include_open=True):
    eq = np.full(i1 - i0 + 1, np.nan)
    base = 1.0
    k = i0
    for r in rows:
        e, x = r["entry_idx"], r["exit_idx"]
        eq[k - i0:e - i0 + 1] = base
        for d in range(e + 1, x + 1):
            eq[d - i0] = base * ctx.P[d] / ctx.P[e]
        if with_cost:
            eq[x - i0] = base * (1 + r["ret"])
        base = eq[x - i0]
        k = x + 1
    if open_entry is not None and include_open:
        e = open_entry
        eq[k - i0:e - i0 + 1] = base
        for d in range(e + 1, i1 + 1):
            eq[d - i0] = base * ctx.P[d] / ctx.P[e]
    else:
        eq[k - i0:] = base
    peak = np.maximum.accumulate(eq)
    dd = 1 - eq / peak
    j = int(np.argmax(dd))
    pk = int(np.argmax(eq[:j + 1])) if j > 0 else 0
    return {"max_dd_pct": 100.0 * dd[j], "peak_date": str(ctx.dates[i0 + pk].date()),
            "trough_date": str(ctx.dates[i0 + j].date()), "final_equity": float(eq[-1])}


def run_rule(ctx, ind, rule, a, b, sim_kw=None, row_kw=None, sig=None, ex=None):
    sim_kw = sim_kw or {}
    row_kw = row_kw or {}
    i0, i1 = ctx.idx_range(a, b)
    if sig is None:
        sig = signals(ind, rule)
    sim = simulate(i0, i1, sig, ex if ex is not None else exit_spec(ind, rule), **sim_kw)
    rows = trade_rows(ctx, sim["trades"], **row_kw)
    summ = summarize(rows, ctx, i0, i1, a, b)
    summ["open_at_end"] = None if sim["open_entry"] is None else str(ctx.dates[sim["open_entry"]].date())
    summ["n_signal_days"] = sim["n_signal_days"]
    summ["ignored_holding"] = sim["ignored_holding"]
    summ["ignored_exit_day"] = sim["ignored_exit_day"]
    return {"summary": summ, "rows": rows, "sim": sim, "i0": i0, "i1": i1}


# ----------------------------------------------------------------------------- NYSE calendar (for data checks)
def easter(y):
    a = y % 19; b = y // 100; c = y % 100; d = b // 4; e = b % 4
    f = (b + 8) // 25; g = (b - f + 1) // 3; h = (19 * a + b - d - g + 15) % 30
    i = c // 4; k = c % 4; l_ = (32 + 2 * e + 2 * i - h - k) % 7; m = (a + 11 * h + 22 * l_) // 451
    month = (h + l_ - 7 * m + 114) // 31; day = ((h + l_ - 7 * m + 114) % 31) + 1
    return date(y, month, day)


def nth_wd(y, mo, wd, n):
    d = date(y, mo, 1)
    d += timedelta(days=(wd - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def last_wd(y, mo, wd):
    d = date(y + (mo == 12), mo % 12 + 1, 1) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - wd) % 7)


def obs(d):
    if d.weekday() == 5:
        return d - timedelta(days=1)
    if d.weekday() == 6:
        return d + timedelta(days=1)
    return d


def nyse_holidays(y):
    h = set()
    nyd = date(y, 1, 1)
    if nyd.weekday() == 6:
        h.add(nyd + timedelta(days=1))
    elif nyd.weekday() != 5:
        h.add(nyd)
    if y >= 1998:
        h.add(nth_wd(y, 1, 0, 3))
    h.add(nth_wd(y, 2, 0, 3))
    h.add(easter(y) - timedelta(days=2))
    h.add(last_wd(y, 5, 0))
    if y >= 2022:
        h.add(obs(date(y, 6, 19)))
    h.add(obs(date(y, 7, 4)))
    h.add(nth_wd(y, 9, 0, 1))
    h.add(nth_wd(y, 11, 3, 4))
    h.add(obs(date(y, 12, 25)))
    return h


SPECIAL_CLOSURES = {date(1994, 4, 27), date(2001, 9, 11), date(2001, 9, 12), date(2001, 9, 13), date(2001, 9, 14),
                    date(2004, 6, 11), date(2007, 1, 2), date(2012, 10, 29), date(2012, 10, 30), date(2018, 12, 5),
                    date(2025, 1, 9)}


def expected_days(a, b):
    out = []
    d = a
    hol = {}
    while d <= b:
        if d.year not in hol:
            hol[d.year] = nyse_holidays(d.year)
        if d.weekday() < 5 and d not in hol[d.year] and d not in SPECIAL_CLOSURES:
            out.append(d)
        d += timedelta(days=1)
    return out


def data_checks(y, x, df, divs, attach, ctx):
    chk = {}
    for name, raw in (("yahoo_file", y), ("ext_file", x)):
        c = {"rows": len(raw), "first": str(raw["date"].min().date()), "last": str(raw["date"].max().date()),
             "duplicate_dates": int(raw["date"].duplicated().sum()),
             "non_monotonic": int((raw["date"].diff().dt.days <= 0).sum()),
             "nan_cells": int(raw[["open", "high", "low", "close", "volume"]].isna().sum().sum()),
             "nonpositive_px": int((raw[["open", "high", "low", "close"]] <= 0).sum().sum())}
        chk[name] = c
    # used series
    o, h, l, c_, v = (df[k].values.astype(float) for k in ("open", "high", "low", "close", "volume"))
    prevc = np.r_[np.nan, c_[:-1]]
    eq_prev = (o == prevc)
    src = df["src"].values
    yrs = df["date"].dt.year.values
    by_year = {}
    for yr in np.unique(yrs):
        msk = yrs == yr
        by_year[int(yr)] = {"rows": int(msk.sum()), "open_eq_prev_close": int(eq_prev[msk].sum()),
                            "flat_bar_OHLC_equal": int(((o == h) & (h == l) & (l == c_))[msk].sum()),
                            "zero_volume": int((v == 0)[msk].sum())}
    chk["by_year"] = by_year
    chk["open_eq_prev_close_total"] = {"yahoo": int(eq_prev[src == "yahoo"].sum()), "ext": int(eq_prev[src == "ext"].sum())}
    bad_hl = (h < np.maximum(o, c_) - 1e-9) | (l > np.minimum(o, c_) + 1e-9) | (h < l)
    chk["ohlc_inconsistent"] = [str(d.date()) for d in df["date"][bad_hl]]
    ret = c_[1:] / c_[:-1] - 1
    big = np.where(np.abs(ret) > 0.08)[0] + 1
    chk["abs_close_move_gt_8pct"] = [(str(df["date"][i].date()), float(100 * ret[i - 1])) for i in big]
    gaps = df["date"].diff().dt.days.values
    chk["calendar_gaps_gt_4_days"] = [(str(df["date"][i - 1].date()), str(df["date"][i].date()), int(gaps[i]))
                                      for i in range(1, len(df)) if gaps[i] > 4]
    exp = expected_days(df["date"].iloc[0].date(), df["date"].iloc[-1].date())
    have = set(d.date() for d in df["date"])
    exps = set(exp)
    chk["expected_trading_days_missing"] = sorted(str(d) for d in exps - have)
    chk["unexpected_dates_present"] = sorted(str(d) for d in have - exps)
    chk["n_rows_used"] = len(df)
    chk["n_expected"] = len(exp)
    # seam
    iy = int(np.where(df["date"] == pd.Timestamp("2014-12-31"))[0][0])
    chk["seam"] = {"yahoo_last": {"date": "2014-12-31", "open": o[iy], "high": h[iy], "low": l[iy], "close": c_[iy],
                                  "volume": v[iy]},
                   "ext_first": {"date": str(df["date"][iy + 1].date()), "open": o[iy + 1], "high": h[iy + 1],
                                 "low": l[iy + 1], "close": c_[iy + 1], "volume": v[iy + 1]},
                   "close_to_close_pct": 100 * (c_[iy + 1] / c_[iy] - 1),
                   "ext_rows_before_2015": int((x["date"] < "2015-01-01").sum()),
                   "yahoo_rows_after_2014": int((y["date"] > "2014-12-31").sum())}
    # price-precision at seam: share of closes that are exact multiples of 1/64 (old fractional pricing) or 0.01
    def frac_share(arr, step, tol):
        q = arr / step
        return float(np.mean(np.abs(arr - np.round(q) * step) < tol))
    allpx = {"yahoo": df.loc[src == "yahoo", ["open", "high", "low", "close"]].values.ravel(),
             "ext": df.loc[src == "ext", ["open", "high", "low", "close"]].values.ravel()}
    chk["price_grid"] = {
        "yahoo_1993_2000_close_on_1/64_grid_exact": frac_share(c_[(src == "yahoo") & (yrs <= 2000)], 1 / 64, 1e-12),
        "yahoo_2002_2014_close_on_0.01_grid_tol1e-4": frac_share(c_[(src == "yahoo") & (yrs >= 2002)], 0.01, 1e-4),
        "ext_close_on_0.01_grid_tol1e-4": frac_share(c_[src == "ext"], 0.01, 1e-4),
        "yahoo_2002_2014_close_exact_float64_of_2dp": frac_share(c_[(src == "yahoo") & (yrs >= 2002)], 0.01, 1e-12),
        "ext_close_exact_float64_of_2dp": frac_share(c_[src == "ext"], 0.01, 1e-12),
        "max_abs_dev_from_2dp_ext_all_OHLC": float(np.max(np.abs(allpx["ext"] - np.round(allpx["ext"], 2)))),
        "max_abs_dev_from_2dp_yahoo2002plus_close": float(np.max(np.abs(c_[(src == "yahoo") & (yrs >= 2002)] - np.round(c_[(src == "yahoo") & (yrs >= 2002)], 2)))),
    }
    chk["open_eq_prev_close_dates_ext"] = [str(d.date()) for d in df["date"][eq_prev & (src == "ext")]]
    chk["open_eq_prev_close_dates_yahoo_first40"] = [str(d.date()) for d in df["date"][eq_prev & (src == "yahoo")]][:40]
    chk["ext_rows_after_END_excluded"] = int((x["date"] > END).sum())
    chk["dividends"] = {"n": len(divs), "attach": attach,
                        "dup_ex_dates": int(divs["ex_date"].duplicated().sum())}
    # dividends per calendar year
    dy = divs.groupby(divs["ex_date"].dt.year)["amount"].agg(["count", "sum"])
    chk["dividends_per_year"] = {int(k): (int(r["count"]), float(r["sum"])) for k, r in dy.iterrows()}
    # dividend vs ex-day open gap (price drop at the open of the ex-date)
    ex_rows = np.where(df["div"].values > 0)[0]
    gap = o - prevc
    ratio_ex = gap[ex_rows] / df["div"].values[ex_rows]
    ratio_next = gap[ex_rows + 1] / df["div"].values[ex_rows]
    ratio_prev = gap[ex_rows - 1] / df["div"].values[ex_rows]
    chk["exdate_open_gap_over_div"] = {
        era: {"n": int(msk.sum()),
              "mean_gap/div_on_ex_date": float(np.mean(ratio_ex[msk])),
              "median_gap/div_on_ex_date": float(np.median(ratio_ex[msk])),
              "mean_gap/div_day_before (placebo)": float(np.mean(ratio_prev[msk])),
              "mean_gap/div_day_after (placebo)": float(np.mean(ratio_next[msk]))}
        for era, msk in (("yahoo_1993_2014", src[ex_rows] == "yahoo"), ("ext_2015_2026", src[ex_rows] == "ext"))}
    return chk


# ----------------------------------------------------------------------------- main
def main():
    y, x, df, divs, attach = load_data()
    ctx = Ctx(df)
    P = ctx.P
    out = {}

    # RSI implementation cross-check
    rc = {}
    for n in (2, 4, 5, 7):
        a1 = rsi_ewm(P, n)
        a2 = rsi_pandas(P, n)
        rc[n] = float(np.nanmax(np.abs(a1 - a2)))
    out["rsi_numpy_vs_pandas_maxabs"] = rc

    indP = Ind(P)
    indC = Ind(ctx.close)
    indPc = Ind(P, rsi_classic)

    # ---------------- A
    A = {}
    allrows = {}
    for k, (a, b) in PERIODS.items():
        res = run_rule(ctx, indP, "book", a, b)
        s = res["summary"]
        s["ignored_holding"] = res["sim"]["ignored_holding"]
        s["ignored_exit_day"] = res["sim"]["ignored_exit_day"]
        s["n_signal_days"] = res["sim"]["n_signal_days"]
        A[k] = s
        allrows[k] = res
        pd.DataFrame(res["rows"]).to_csv(BASE / f"trades_book_{k}.csv", index=False)
    out["A"] = A

    # ---------------- B
    res = run_rule(ctx, indP, "book", *CONT)
    sim = res["sim"]
    out["B"] = {"n_signal_days": sim["n_signal_days"], "trades_completed": len(sim["trades"]),
                "open_at_end": res["summary"]["open_at_end"],
                "ignored_position_open": sim["ignored_holding"],
                "ignored_exit_day": sim["ignored_exit_day"],
                "entries_taken": len(sim["trades"]) + (sim["open_entry"] is not None),
                "summary": res["summary"]}
    pd.DataFrame(res["rows"]).to_csv(BASE / "trades_book_2016_2026.csv", index=False)
    cont_res = res

    # ---------------- C
    C = {}
    for k, (a, b) in PERIODS.items():
        r = allrows[k]
        C[k] = {
            "main": max_drawdown(ctx, r["i0"], r["i1"], r["rows"], r["sim"]["open_entry"], True, True),
            "no_cost_pure_P": max_drawdown(ctx, r["i0"], r["i1"], r["rows"], r["sim"]["open_entry"], False, True),
            "open_pos_excluded": max_drawdown(ctx, r["i0"], r["i1"], r["rows"], r["sim"]["open_entry"], True, False),
            "open_at_end": r["summary"]["open_at_end"],
        }
    r = cont_res
    C["2016-2026"] = {
        "main": max_drawdown(ctx, r["i0"], r["i1"], r["rows"], r["sim"]["open_entry"], True, True),
        "no_cost_pure_P": max_drawdown(ctx, r["i0"], r["i1"], r["rows"], r["sim"]["open_entry"], False, True),
        "open_pos_excluded": max_drawdown(ctx, r["i0"], r["i1"], r["rows"], r["sim"]["open_entry"], True, False),
        "open_at_end": r["summary"]["open_at_end"],
    }
    # buy-and-hold drawdown for reference (P marking)
    def bh_dd(a, b):
        i0, i1 = ctx.idx_range(a, b)
        eq = P[i0:i1 + 1] / P[i0]
        pk = np.maximum.accumulate(eq)
        return float(100 * np.max(1 - eq / pk))
    C["buy_hold_ref"] = {k: bh_dd(a, b) for k, (a, b) in {**PERIODS, "2016-2026": CONT}.items()}

    def closed_trade_dd(rows):
        eq = np.cumprod(np.r_[1.0, [1 + r["ret"] for r in rows]])
        return float(100 * np.max(1 - eq / np.maximum.accumulate(eq)))
    C["closed_trade_only_ref"] = {k: closed_trade_dd(allrows[k]["rows"]) for k in PERIODS}
    C["closed_trade_only_ref"]["2016-2026"] = closed_trade_dd(cont_res["rows"])
    out["C"] = C

    # ---------------- D
    D = {}
    for rule in ("D1", "D2", "D3", "D4"):
        D[rule] = {}
        for k, (a, b) in PERIODS.items():
            rr = run_rule(ctx, indP, rule, a, b)
            D[rule][k] = rr["summary"]
            pd.DataFrame(rr["rows"]).to_csv(BASE / f"trades_{rule}_{k}.csv", index=False)
        rr = run_rule(ctx, indP, rule, *CONT)
        D[rule]["2016-2026"] = rr["summary"]
        pd.DataFrame(rr["rows"]).to_csv(BASE / f"trades_{rule}_2016_2026.csv", index=False)
    out["D"] = D

    # D sensitivities: buy allowed on exit day; fixed holds +-1 day
    DS = {}
    for rule in ("D1", "D2", "D3", "D4"):
        DS[f"{rule}_buy_on_exit_day"] = {k: run_rule(ctx, indP, rule, a, b, sim_kw={"buy_on_exit_day": True})["summary"]
                                         for k, (a, b) in {**PERIODS, "2016-2026": CONT}.items()}
    for rule, h in (("D2", 10), ("D4", 5)):
        for dh in (-1, 1):
            DS[f"{rule}_hold_{h + dh}"] = {k: run_rule(ctx, indP, rule, a, b, ex=("hold", h + dh))["summary"]
                                           for k, (a, b) in {**PERIODS, "2016-2026": CONT}.items()}
    for rule in ("D1", "D2", "D3", "D4"):
        DS[f"{rule}_unadjusted_close_signals"] = {
            k: run_rule(ctx, indC, rule, a, b)["summary"] for k, (a, b) in {**PERIODS, "2016-2026": CONT}.items()}
    out["D_sens"] = DS

    # ---------------- E
    def tr(a, b):
        ia = int(np.where(ctx.dates == pd.Timestamp(a))[0][0])
        ib = int(np.where(ctx.dates == pd.Timestamp(b))[0][0])
        return {"from": a, "to": b, "P_from": P[ia], "P_to": P[ib], "total_return_pct": 100 * (P[ib] / P[ia] - 1),
                "price_only_pct": 100 * (ctx.close[ib] / ctx.close[ia] - 1),
                "dividends_sum": float(ctx.divsum(ia + 1, ib)),
                "cagr_pct": 100 * ((P[ib] / P[ia]) ** (365.25 / (ctx.dates[ib] - ctx.dates[ia]).days) - 1)}
    out["E"] = [tr("2016-01-04", "2023-12-29"), tr("2024-01-02", "2026-07-09")]

    # ---------------- F
    F = {}
    for lab, ind in (("classic_rsi_seed", indPc), ("unadjusted_close_signals", indC)):
        F[lab] = {}
        for k in ("P3", "P4"):
            a, b = PERIODS[k]
            F[lab][k] = run_rule(ctx, ind, "book", a, b)["summary"]
    # how different are the RSI series?
    i0 = ctx.idx_range("1994-01-01", "2026-07-09")[0]
    F["rsi2_classic_vs_ewm_maxabs_from_1994"] = float(np.nanmax(np.abs(indPc.rsi[2][i0:] - indP.rsi[2][i0:])))
    F["rsi2_classic_vs_ewm_maxabs_first_20_rows"] = float(np.nanmax(np.abs(indPc.rsi[2][:20] - indP.rsi[2][:20])))
    F["rsiN_classic_vs_ewm_maxabs_from_1994"] = {
        n: float(np.nanmax(np.abs(indPc.rsi[n][i0:] - indP.rsi[n][i0:]))) for n in (4, 5, 7)}
    F["rsiN_classic_vs_ewm_maxabs_first_60_rows"] = {
        n: float(np.nanmax(np.abs(indPc.rsi[n][:60] - indP.rsi[n][:60]))) for n in (2, 4, 5, 7)}
    # D variants under classic seeding (2016-2026) for completeness
    F["D_classic_2016_2026"] = {rule: run_rule(ctx, indPc, rule, *CONT)["summary"] for rule in ("D1", "D2", "D3", "D4")}
    out["F"] = F

    # ---------------- G sensitivities (book rule, all periods)
    G = {}

    def gvar(label, ind=indP, sig=None, sim_kw=None, row_kw=None, per_period_indicators=False):
        G[label] = {}
        for k, (a, b) in PERIODS.items():
            if per_period_indicators:
                i0, i1 = ctx.idx_range(a, b)
                # indicators computed only from the period's first day
                indsub = Ind(P[i0:])
                # pad to full length
                class _I: pass
                I = _I()
                I.s = P.copy()
                I.rsi = {n: np.r_[np.full(i0, np.nan), indsub.rsi[n]] for n in indsub.rsi}
                I.sma5 = np.r_[np.full(i0, np.nan), indsub.sma5]
                I.sma200 = np.r_[np.full(i0, np.nan), indsub.sma200]
                rr = run_rule(ctx, I, "book", a, b, sim_kw, row_kw)
            else:
                s = sig if sig is not None else None
                rr = run_rule(ctx, ind, "book", a, b, sim_kw, row_kw, sig=s)
            G[label][k] = rr["summary"]

    gvar("base")
    gvar("entry_next_open", row_kw={"entry_px": "next_open", "div_window": "after_next_open"})
    gvar("div_window_incl_entry_day", row_kw={"div_window": "incl_entry"})
    gvar("no_dividends_in_trade_return", row_kw={"div_window": "none"})
    gvar("trade_return_on_P", row_kw={"ret_on_P": True})
    gvar("m_window_ends_day_before_entry", row_kw={"m_offset": 1})
    gvar("held_days_inclusive_plus1", row_kw={"held_plus": 1})
    gvar("m_on_251_returns", row_kw={"m_n": 251})
    gvar("m_from_unadjusted_close_returns", row_kw={"m_series": "close"})
    gvar("buy_allowed_on_exit_day", sim_kw={"buy_on_exit_day": True})
    gvar("exit_checked_on_entry_day", sim_kw={"same_day_exit": True})
    gvar("sma200_ge", sig=signals(indP, "book", sma200_op="ge"))
    gvar("rsi_lagged_one_day", sig=signals(indP, "book", rsi_lag=1))
    gvar("indicators_restart_each_period", per_period_indicators=True)
    gvar("whole_signal_lagged_entry_next_close", sig=lag(signals(indP, "book").astype(float), 1) == 1.0)
    # sum-of-two-RSI using t and t+1 would be look-ahead; we test 'uses today only' variant: RSI2(t) < 17.5
    sig_single = lt(indP.rsi[2], np.full(len(P), 17.5)) & gt(P, indP.sma200)
    gvar("single_day_rsi2_lt_17.5", sig=sig_single)
    # open position at period end closed at last close instead of dropped
    G["open_closed_at_period_end"] = {}
    for k, (a, b) in PERIODS.items():
        i0, i1 = ctx.idx_range(a, b)
        sim = simulate(i0, i1, signals(indP, "book"), exit_spec(indP, "book"))
        tl = list(sim["trades"])
        if sim["open_entry"] is not None and sim["open_entry"] < i1:
            tl.append((sim["open_entry"], i1))
        G["open_closed_at_period_end"][k] = summarize(trade_rows(ctx, tl), ctx, i0, i1, a, b)
    # counts of signal days where exit condition already true on signal day
    sigb = signals(indP, "book")
    ex5 = gt(P, indP.sma5)
    G["count_signal_days_with_P_gt_SMA5_same_day"] = {}
    for k, (a, b) in {**PERIODS, "2016-2026": CONT}.items():
        i0, i1 = ctx.idx_range(a, b)
        G["count_signal_days_with_P_gt_SMA5_same_day"][k] = int((sigb[i0:i1 + 1] & ex5[i0:i1 + 1]).sum())
    out["G"] = G

    # ---------------- data checks
    out["data_checks"] = data_checks(y, x, df, divs, attach, ctx)

    def conv(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, (np.bool_,)):
            return bool(o)
        raise TypeError(type(o))

    (BASE / "verify_out.json").write_text(json.dumps(out, indent=1, default=conv))
    print("done; rows used:", len(df), "P last:", P[-1])


if __name__ == "__main__":
    main()
