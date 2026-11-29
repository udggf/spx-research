"""Forward paper tracker: fear-dip calls on SPY (STRATEGY_2026-11-25_fear-dip-calls_v1.md, PREREG_2026-11-25_forward-paper-feardip_v1.md).
No AI, no key, no orders. train2 ~/fwdF, cron after the US close (after ~/fwdD's tracker has refreshed SPY).  python fwd_feardip_tracker_v1.py [--force]
Signal: SPY 2-day RSI (dividend-adjusted close) today + yesterday < 35 AND VIX close >= 30. One position at a time.
Paper trade: buy a call at strike round(1.05 x close), expiry = first Friday >= 30 days out, at the close; sell at the close 5 trading days later.
Premium = Black-Scholes ESTIMATE, bought at 1.03 x and sold at 0.97 x - not a quote. Volatility = VIX / 100 x a skew factor calibrated on the 21
fear-dip trades 2014-25 (real SPY quotes: implied vol / VIX was 0.70 at 1.05 x moneyness and about 0.78-0.80 near the money):
factor = clip(0.80 - 2 x (K / S - 1), 0.55, 1.0).
Paper account $10,000 from GO_LIVE; 10% of the account in premium a trade (fractional contracts allowed, whole contracts also shown).
"""
import datetime as dt
import json
import math
import os
import sys
import urllib.request
import zoneinfo

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); SRC = os.path.expanduser("~/fwdD/data")
GO_LIVE = "2026-11-20"; ACCOUNT = 10000.0; FRAC = 0.10; HOLD = 5; MULT = 1.05; MIND = 30
UA = {"User-Agent": "Mozilla/5.0 (research script)"}; NY = zoneinfo.ZoneInfo("America/New_York")


def get(url, tries=3):
    err = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = e
    raise RuntimeError(f"fetch failed {url}: {err}")


def yahoo_close(sym, start="2026-06-01"):
    p1 = int(pd.Timestamp(start, tz="UTC").timestamp()); p2 = int(pd.Timestamp.now("UTC").timestamp()) + 86400
    r = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval=1d"))["chart"]["result"][0]
    return pd.DataFrame({"date": pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY).strftime("%Y-%m-%d"),
                         "close": r["indicators"]["quote"][0]["close"]}).dropna().drop_duplicates("date", keep="last")


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


def bs_call(S, K, T, sig, r=0.04):
    if T <= 0 or sig <= 0:
        return max(S - K, 0.0)
    d1 = (math.log(S / K) + (r + sig * sig / 2) * T) / (sig * math.sqrt(T)); d2 = d1 - sig * math.sqrt(T)
    N = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))  # noqa: E731
    return S * N(d1) - K * math.exp(-r * T) * N(d2)


def skew_vol(S, K, v):
    return v / 100 * min(max(0.80 - 2 * (K / S - 1), 0.55), 1.0)


HOL = {"12-25", "01-01", "07-04"}


def first_friday(d0, days):
    e = pd.Timestamp(d0) + pd.Timedelta(days=days)
    while e.weekday() != 4:
        e += pd.Timedelta(days=1)
    return e - pd.Timedelta(days=1) if e.strftime("%m-%d") in HOL else e


def main():
    os.makedirs(OUT, exist_ok=True)
    now = dt.datetime.now(NY); today = now.strftime("%Y-%m-%d"); log = open(os.path.join(OUT, "fear.log"), "a"); done = os.path.join(OUT, f"done_{today}")
    if "--force" not in sys.argv and (os.path.exists(done) or now.hour * 60 + now.minute < 16 * 60 + 5 or now.weekday() >= 5):
        return
    S = pd.read_csv(os.path.join(SRC, "SPY_daily_current.csv")); S["date"] = S.date.astype(str).str[:10]
    dv = pd.read_csv(os.path.join(SRC, "SPY_div_current.csv"))
    if "--force" not in sys.argv and S.date.max() != today:
        print(f"{now:%F %T} SPY data (from ~/fwdD) not yet at {today}; last {S.date.max()}", file=log); return
    d = S.date.values; c = S.close.values.astype(float); n = len(d); Dv = np.zeros(n)
    for e, am in zip(dv.ex_date, dv.amount):
        k = int(np.searchsorted(d, str(e)[:10]))
        if k < n and d[k] == str(e)[:10]:
            Dv[k] += am
    ac = np.empty(n); ac[0] = c[0]
    for k in range(1, n):
        ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
    r2 = rsi(ac, 2); cum = r2 + np.r_[np.nan, r2[:-1]]
    V = yahoo_close("%5EVIX"); vmap = dict(zip(V.date, V.close)); vix = np.array([vmap.get(x, np.nan) for x in d])
    sig = (cum < 35) & (vix >= 30)
    t0 = int(np.searchsorted(d, GO_LIVE)); trades = []; pos = None; acct = ACCOUNT
    for t in range(t0, n):
        if pos is not None and t - pos["i"] >= HOLD:
            ex = pos["exp"]; T1 = max((ex - pd.Timestamp(d[t])).days, 0) / 365
            p1 = bs_call(c[t], pos["K"], T1, skew_vol(c[t], pos["K"], vix[t])) * 0.97 if np.isfinite(vix[t]) else np.nan
            ret = (p1 - pos["p0"]) / pos["p0"]; pnl = pos["stake"] * ret; acct += pnl
            trades.append(dict(entry=d[pos["i"]], exit=d[t], spy_in=round(c[pos["i"]], 2), spy_out=round(c[t], 2), strike=pos["K"], expiry=ex.strftime("%Y-%m-%d"),
                               vix_in=round(vix[pos["i"]], 2), vix_out=round(vix[t], 2), prem_in_est=round(pos["p0"], 2), prem_out_est=round(p1, 2),
                               call_ret_pct=round(ret * 100, 1), stake=round(pos["stake"], 2), pnl=round(pnl, 2), account=round(acct, 2),
                               whole_contracts=pos["whole"], note="estimate, not a quote"))
            pos = None
            continue                                                    # no new entry on an exit day
        if pos is None and sig[t]:
            K = float(round(MULT * c[t])); ex = first_friday(d[t], MIND)
            p0 = bs_call(c[t], K, (ex - pd.Timestamp(d[t])).days / 365, skew_vol(c[t], K, vix[t])) * 1.03
            stake = acct * FRAC; pos = dict(i=t, K=K, exp=ex, p0=p0, stake=stake, whole=int(stake // (p0 * 100)))
    openp = None
    if pos is not None:
        ex = pos["exp"]; mark = bs_call(c[-1], pos["K"], max((ex - pd.Timestamp(d[-1])).days, 0) / 365, skew_vol(c[-1], pos["K"], vix[-1])) * 0.97 if np.isfinite(vix[-1]) else np.nan
        openp = dict(entry=d[pos["i"]], spy_in=round(c[pos["i"]], 2), strike=pos["K"], expiry=ex.strftime("%Y-%m-%d"), prem_in_est=round(pos["p0"], 2),
                     mark_est=round(mark, 2), mark_ret_pct=round((mark / pos["p0"] - 1) * 100, 1), days_held=n - 1 - pos["i"], sells_on_day=HOLD,
                     stake=round(pos["stake"], 2), whole_contracts=pos["whole"])
    R = np.array([x["call_ret_pct"] for x in trades])
    summ = dict(as_of=d[-1], go_live=GO_LIVE, signal_today=bool(sig[-1]), rsi2_sum_today=round(float(cum[-1]), 1), vix_today=round(float(vix[-1]), 2) if np.isfinite(vix[-1]) else None,
                closed_trades=len(trades), account=round(acct, 2), mean_call_ret_pct=round(float(R.mean()), 1) if len(R) else None,
                win_pct=round(float((R > 0).mean() * 100), 1) if len(R) else None, open=openp, backtest_ref="2014-25: 20 trades, 75% winners, +51% a trade (real quotes)",
                note="premiums are Black-Scholes estimates (VIX x calibrated skew factor), not quotes")
    pd.DataFrame(trades).to_csv(os.path.join(OUT, "fear_trades.csv"), index=False)
    json.dump(summ, open(os.path.join(OUT, "fear_summary.json"), "w"), indent=1)
    print(f"{now:%F %T} {d[-1]}: RSI2 sum {cum[-1]:.1f} VIX {summ['vix_today']} signal {summ['signal_today']} | closed {len(trades)} account ${acct:,.0f}"
          + (f" | OPEN since {openp['entry']} K {openp['strike']} exp {openp['expiry']} mark {openp['mark_ret_pct']:+.1f}% day {openp['days_held']}/{HOLD}" if openp else " | flat"), file=log)
    if d[-1] == today:
        open(done, "w").close()


if __name__ == "__main__":
    main()
