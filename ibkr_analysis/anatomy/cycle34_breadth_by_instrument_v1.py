"""Cycle 34 (design: CYCLE_LOG_0dte_v1.md, "Cycle 34 design"; committed to git BEFORE the first run). Pure market data, train2, free.
Cycles 31-33 left one lead standing (weak closes bought and held overnight; on SPY options only the dip-buy v2.0 selection paid) and one open
route to breadth: more instruments. Question: does the lead exist on other liquid names with short-dated options, and do their signal days
fall on DIFFERENT days from SPY's? (More independent days is what the scoreboard needs; the same days at a bigger size is not.)
Instruments (fixed: those already held as 1-minute history on train2, less the two volatility products):
  SPY (reference) | equity funds QQQ DIA IWM SMH XLE XLF XLK | other assets GLD TLT HYG | single stocks AAPL AMZN GOOGL META MSFT NVDA TSLA
Data: Yahoo daily bars (split-adjusted) and dividends from 2005 or the listing date; VIX close. Two frozen rules, each on the instrument's own bars:
  V20  the dip-buy v2.0 signal (triggers A / B / C of ~/fwdV/fwd_v20_tracker_v1.signals, unchanged)                                 PRIMARY
  W3   at least 3 of the 8 weak-close events that led in cycle 32 (three closes down, 2-day RSI < 10, 2-day RSI sum < 35, lowest close of
       20 days, a down day beyond 1.5 x the prior 20-day sd, close under the lower Bollinger band, close in the bottom fifth of the range,
       widest range of 7 days)
Outcome: the instrument's own move from the signal day's close to the next close (dividends included), in %, minus that instrument's average
daily move over the same years (its drift). Also the overnight part.
Steps (train2, ~/mm/conf_v1/c34):  fetch (free Yahoo download -> data/)   run   (C34_SMOKE=<seed>: next-day outcomes shuffled across days,
the same shuffle for every instrument, so every figure must be near zero)"""
import json, os, sys
import numpy as np, pandas as pd

H = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); DD = os.path.join(HERE, "data"); SMOKE = os.environ.get("C34_SMOKE")
sys.path.insert(0, f"{H}/fwdV"); sys.path.insert(0, f"{H}/fwdD")
GROUPS = dict(SPY=["SPY"], equity_funds=["QQQ", "DIA", "IWM", "SMH", "XLE", "XLF", "XLK"], other_assets=["GLD", "TLT", "HYG"], single_stocks=["AAPL", "AMZN", "GOOGL", "META", "MSFT", "NVDA", "TSLA"])
TICK = [t for g in GROUPS.values() for t in g]; GOF = {t: g for g, ts in GROUPS.items() for t in ts}; START, END = "2005-01-01", "2026-11-25"
PER = (("2006-2015", "2006", "2015"), ("2016-2021", "2016", "2021"), ("2022-2026", "2022", "2026"))
S = pd.Series; sh = lambda x, m: S(x).shift(m).to_numpy()                       # noqa: E731
BL = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)    # noqa: E731


def fetch():
    import fwd_dipbuy_tracker_v1 as fd
    os.makedirs(DD, exist_ok=True)
    for t in TICK + ["%5EVIX"]:
        y, divs = fd.yahoo_daily(t, START); nm = t.replace("%5E", "")
        y.to_csv(os.path.join(DD, f"{nm}_daily.csv"), index=False); pd.DataFrame(divs, columns=["ex_date", "amount"]).to_csv(os.path.join(DD, f"{nm}_div.csv"), index=False)
        print(nm, len(y), y.date.iloc[0], y.date.iloc[-1], "dividends", len(divs), flush=True)


def ct(sd, nd):
    """mean and day-clustered t from per-day sums and counts"""
    sd, nd = np.asarray(sd, float), np.asarray(nd, float)
    if nd.sum() < 3: return [int(nd.sum()), None, None]
    m = sd.sum() / nd.sum(); return [int(nd.sum()), round(float(m), 3), round(float(sd.sum() / np.sqrt(max(((sd - m * nd) ** 2).sum(), 1e-12))), 2)]


def pooled(X, col="ex", drop2=False):
    """[events, mean %, day-clustered t] of rows pooled over instruments, overall and by period"""
    def f(Y):
        if not len(Y): return [0, None, None]
        g = Y.groupby("date")[col].agg(["sum", "size"])
        if drop2: g = g.drop(g["sum"].nlargest(2).index)                        # review note 2: without the 2 best days of the span (one market-wide day can carry a period)
        return ct(g["sum"].to_numpy(), g["size"].to_numpy())
    return dict(all=f(X), **{lab: f(X[(X.date.str[:4] >= a) & (X.date.str[:4] <= b)]) for lab, a, b in PER})


def book(X, years):
    """one row a day: the average drift-removed next-day move of the instruments that signalled -> days a year, mean, t, scoreboard"""
    d = X.groupby("date").ex.mean()
    if len(d) < 5: return dict(days=int(len(d)))
    q = d.mean() / d.std(ddof=1); return dict(days=int(len(d)), days_a_year=round(len(d) / years, 1), mean_pct=round(float(d.mean()), 3), t=round(float(q * np.sqrt(len(d))), 2),
                                                 strength_mean_over_sd=round(float(q), 3), scoreboard_days_a_year_x_strength_sq=round(float(len(d) / years * q * q), 3))


def run():
    import fwd_v20_tracker_v1 as trk
    vx = pd.read_csv(os.path.join(DD, "VIX_daily.csv")); vmap = dict(zip(vx.date.astype(str).str[:10], vx.close)); rows = []; info = {}
    perm = None
    for t in TICK:
        px = pd.read_csv(os.path.join(DD, f"{t}_daily.csv")); px["date"] = px.date.astype(str).str[:10]; px = px[px.date <= END].reset_index(drop=True)
        dv = pd.read_csv(os.path.join(DD, f"{t}_div.csv")); vix = np.array([vmap.get(x, np.nan) for x in px.date.values], float)
        G = trk.signals(px, dv, vix); ac = G["ac"]; n = G["n"]; o, h, l, c = (px[k].to_numpy(float) for k in ("open", "high", "low", "close")); f = ac / c
        ret = ac / sh(ac, 1) - 1; y = sh(ret, -1) * 100; y_on = (sh(o * f, -1) / ac - 1) * 100
        r2 = trk.rsi(ac, 2); rg = h - l; clv = (c - l) / np.maximum(rg, 1e-9)
        ev = [(ret < 0) & (sh(ret, 1) < 0) & (sh(ret, 2) < 0), r2 < 10, G["cum"] < 35, ac <= S(ac).rolling(20).min().to_numpy(), G["big_day"], G["below_band"],
              (rg > 0) & (clv <= 0.2), rg >= S(rg).rolling(7).max().to_numpy()]
        score = sum(BL(e).astype(int) for e in ev); sig = dict(V20=BL(G["A"]) | BL(G["B"]) | BL(G["C"]), W3=score >= 3)
        ok = np.isfinite(y) & np.isfinite(vix) & (np.arange(n) >= 260) & (px.date.values >= "2006-01-01")
        T = pd.DataFrame(dict(date=px.date.values, tick=t, y=y, on=y_on, ok=ok, V20=sig["V20"], W3=sig["W3"]))
        rows.append(T[T.ok]); info[t] = dict(first=str(px.date.iloc[0]), days=int(ok.sum()))
    A = pd.concat(rows, ignore_index=True)
    if SMOKE:                                                                   # the same shuffle of days for every instrument
        days = np.array(sorted(A.date.unique())); m = dict(zip(days, np.random.default_rng(int(SMOKE)).permutation(days)))
        Y = A.set_index(["date", "tick"])[["y", "on"]]; src = list(zip(A.date.map(m), A.tick)); got = Y.reindex(src); A["y"], A["on"] = got.y.to_numpy(), got.on.to_numpy(); A = A[np.isfinite(A.y)].copy()
    A["yr"] = A.date.str[:4]; A["ex"] = A.y - A.groupby("tick").y.transform("mean"); A["ex_on"] = A.on - A.groupby("tick").on.transform("mean")
    years = (pd.Timestamp(A.date.max()) - pd.Timestamp(A.date.min())).days / 365.25; out = dict(setup=dict(instruments=info, years=round(years, 1), end=END))
    for rule in ("V20", "W3"):
        X = A[A[rule]]; spy_days = set(X[X.tick == "SPY"].date); res = {}; per_t = {}
        for t in TICK:
            x = X[X.tick == t]; q = x.ex.mean() / (x.ex.std(ddof=1) / np.sqrt(len(x))) if len(x) > 2 else np.nan
            per_t[t] = dict(group=GOF[t], signals_a_year=round(len(x) / max(info[t]["days"] / 252, 1), 1), mean_pct=None if not len(x) else round(float(x.ex.mean()), 3), t=None if not np.isfinite(q) else round(float(q), 2),
                            overnight_pct=None if not len(x) else round(float(x.ex_on.mean()), 3), share_on_spy_signal_days_pct=None if not len(x) else round(float(x.date.isin(spy_days).mean() * 100), 0))
        res["per instrument (drift-removed next-day move)"] = per_t
        for g in GROUPS: res["pooled " + g] = pooled(X[X.tick.isin(GROUPS[g])])
        N = X[X.tick != "SPY"]; res["pooled all 17 non-SPY"] = pooled(N); res["pooled all 17 non-SPY, without the 2 best days of each span"] = pooled(N, drop2=True); res["pooled non-SPY, overnight part"] = pooled(N, "ex_on")
        res["pooled non-SPY on days with NO SPY signal"] = pooled(N[~N.date.isin(spy_days)]); res["pooled non-SPY on SPY signal days"] = pooled(N[N.date.isin(spy_days)])
        b_spy, b_all, b_new = book(X[X.tick == "SPY"], years), book(X, years), book(N[~N.date.isin(spy_days)], years)
        res["book SPY only"], res["book all 18"], res["book non-SPY signals on days with no SPY signal"] = b_spy, b_all, b_new
        ratio = b_all.get("scoreboard_days_a_year_x_strength_sq", 0) / max(b_spy.get("scoreboard_days_a_year_x_strength_sq", 0), 1e-9); res["scoreboard ratio, all 18 over SPY only"] = round(float(ratio), 2)
        p = res["pooled all 17 non-SPY"]; okp = lambda v: v[1] is not None and v[1] > 0                                    # noqa: E731
        p2 = res["pooled all 17 non-SPY, without the 2 best days of each span"]; both_up = b_spy.get("mean_pct", -1) > 0 and b_all.get("mean_pct", -1) > 0     # review note 3: the ratio ignores sign
        res["verdict"] = ("BREADTH" if okp(p["all"]) and p["all"][2] >= 2.5 and okp(p["2016-2021"]) and okp(p["2022-2026"]) and okp(p2["2016-2021"]) and okp(p2["2022-2026"])
                          and both_up and ratio >= 2 else "NO BREADTH")
        out[rule] = res; print("\n== rule " + rule, flush=True)
        for k_, v in res.items():
            if k_.startswith("per instrument"):
                [print("  ", t_, x_, flush=True) for t_, x_ in v.items()]
            else: print(k_, v, flush=True)
    json.dump(out, open(os.path.join(HERE, f"cycle34_smoke_{SMOKE}.json" if SMOKE else "cycle34_results_v1.json"), "w"), indent=1)


if __name__ == "__main__":
    {"fetch": fetch, "run": run}.get(sys.argv[1] if len(sys.argv) > 1 else "", lambda: sys.exit(__doc__))()
