"""Forward paper tracker: Dip-buy calls v2.0, all three triggers in one book (STRATEGY_2026-11-25_dip-buy-calls-v2.0.md,
PREREG_2026-11-26_forward-paper-v20_v1.md; owner 26 Nov 2026 "All approved").
No AI, no key, no orders. train2 ~/fwdV, cron after the US close (after ~/fwdD has refreshed SPY).  python fwd_v20_tracker_v1.py [--force]

One position at a time; at each close the triggers are checked in this order and the first that fires is the trade:
  A fear      2-day RSI sum < 35 and VIX close >= 30                    call strike round(1.05 x close), first Friday >= 30 days; sold 5 trading days later; 15% of the account
  B deep      v1.2 dip and (close < lower Bollinger band or day <= -1.5 x prior 20-day sd), VIX < 30
                                                                         call strike round(1.02 x close), first weekday >= 7 days; sold at the first close above the 5-day average
                                                                         (at most 10 trading days); 10% of the account
  C ordinary  other v1.2 dips, VIX < 30                                 call strike round(1.00 x close), same expiry and exit as B; 5% of the account
v1.2 = RSI sum < 35, adjusted close above its 200-day average, fewer than 2 of EMA 20 / 60 / 120 / 250 broken that day, no EMA20 / EMA60 rejection in the last 6 days.
Signals are the functions of fwd_dipbuy_tracker_v1.py (prepare) and Part AS / BA (triggers, exits); premiums are Black-Scholes ESTIMATES as in the fear tracker
(VIX x skew factor, bought at 1.03 x, sold at 0.97 x). Real closing quotes are recorded beside them by ~/fwdQ/fwd_realquotes_v1.py.
Paper account $10,000 from GO_LIVE; the stake is a share of the account in premium (fractional contracts; whole contracts also shown)."""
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
GO_LIVE = "2026-11-20"; ACCOUNT = 10000.0
TRIG = {"A": dict(name="A fear", mult=1.05, mind=30, exit="X4", frac=0.15), "B": dict(name="B deep", mult=1.02, mind=7, exit="X0", frac=0.10),
        "C": dict(name="C ordinary", mult=1.00, mind=7, exit="X0", frac=0.05)}
UA = {"User-Agent": "Mozilla/5.0 (research script)"}; NY = zoneinfo.ZoneInfo("America/New_York")
B0 = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)  # noqa: E731
HOL = {"12-25", "01-01", "07-04"}


def get(url, tries=3):
    err = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = e
    raise RuntimeError(f"fetch failed {url}: {err}")


def yahoo_close(sym, start="2025-06-01"):
    p1 = int(pd.Timestamp(start, tz="UTC").timestamp()); p2 = int(pd.Timestamp.now("UTC").timestamp()) + 86400
    r = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval=1d"))["chart"]["result"][0]
    return pd.DataFrame({"date": pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY).strftime("%Y-%m-%d"),
                         "close": r["indicators"]["quote"][0]["close"]}).dropna().drop_duplicates("date", keep="last")


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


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


# SHADOW (paper only, no stake, 26 Nov 2026): a steadier contract beside every trade - a call about 7% in the money (delta roughly 0.85-0.9),
# first Friday at least 28 days out; same entry and exit days. It approximates the "return per unit of risk" pick of the option selector
# (PREREG_2026-11-26_vol-forecast-tests_v1.md); it is an observation, not a tested rule, and never changes the account.
SHADOW_MULT, SHADOW_DAYS = 0.93, 28


def expiry_for(d0, mind, friday):
    e = pd.Timestamp(d0) + pd.Timedelta(days=mind)
    if friday:
        while e.weekday() != 4:
            e += pd.Timedelta(days=1)
        return e - pd.Timedelta(days=1) if e.strftime("%m-%d") in HOL else e
    while e.weekday() >= 5 or e.strftime("%m-%d") in HOL:
        e += pd.Timedelta(days=1)
    return e


def signals(px, dv, vix):
    """same arithmetic as fwd_dipbuy_tracker_v1.prepare (v1.2) plus the Part AS / BB depth test and the VIX split."""
    d = px.date.astype(str).str[:10].values; o, h, c = (px[k].values.astype(float) for k in ("open", "high", "close")); n = len(d)
    Dv = np.zeros(n)
    for e, am in zip(dv.ex_date, dv.amount):
        k = int(np.searchsorted(d, str(e)[:10]))
        if k < n and d[k] == str(e)[:10]:
            Dv[k] += am
    ac = np.empty(n); ac[0] = c[0]
    for k in range(1, n):
        ac[k] = ac[k - 1] * (c[k] + Dv[k]) / c[k - 1]
    f = ac / c; ao, ah = o * f, h * f
    r2 = rsi(ac, 2); cum = r2 + shift(r2, 1); sma5, sma200 = (pd.Series(ac).rolling(k).mean().values for k in (5, 200))
    book = B0((cum < 35) & (ac > sma200)); ex5 = B0(ac > sma5)
    E = {L: pd.Series(ac).ewm(span=L, adjust=False).mean().to_numpy(copy=True) for L in (20, 60, 120, 250)}
    for L in E:
        E[L][:L] = np.nan
    pc = shift(ac, 1)
    two = sum(B0((pc > shift(E[L], 1)) & (ac < E[L])).astype(int) for L in E) >= 2
    rej = B0((pc < shift(E[20], 1)) & (ah >= E[20]) & (np.maximum(ao, ac) <= E[20])) | B0((pc < shift(E[60], 1)) & (ah >= E[60]) & (np.maximum(ao, ac) <= E[60]))
    rej6 = B0(pd.Series(rej.astype(float)).rolling(6, min_periods=1).max().values)
    v12 = book & ~two & ~rej6
    rtr = ac / shift(ac, 1) - 1; sdr = pd.Series(rtr).rolling(20).std().shift(1).values
    ma20, sd20 = pd.Series(ac).rolling(20).mean().values, pd.Series(ac).rolling(20).std(ddof=0).values
    deep = B0(ac < ma20 - 2 * sd20) | B0(rtr <= -1.5 * sdr); hv = B0(vix >= 30); vok = np.isfinite(vix)
    return dict(d=d, c=c, ac=ac, cum=cum, ex5=ex5, n=n, A=B0(cum < 35) & hv, B=v12 & deep & ~hv & vok, C=v12 & ~deep & ~hv & vok,
                below_band=B0(ac < ma20 - 2 * sd20), big_day=B0(rtr <= -1.5 * sdr), v12=v12)


def main():
    os.makedirs(OUT, exist_ok=True)
    now = dt.datetime.now(NY); today = now.strftime("%Y-%m-%d"); log = open(os.path.join(OUT, "v20.log"), "a"); done = os.path.join(OUT, f"done_{today}")
    if "--force" not in sys.argv and (os.path.exists(done) or now.hour * 60 + now.minute < 16 * 60 + 5 or now.weekday() >= 5):
        return
    S = pd.read_csv(os.path.join(SRC, "SPY_daily_current.csv")); S["date"] = S.date.astype(str).str[:10]
    dv = pd.read_csv(os.path.join(SRC, "SPY_div_current.csv"))
    if "--force" not in sys.argv and S.date.max() != today:
        print(f"{now:%F %T} SPY data (from ~/fwdD) not yet at {today}; last {S.date.max()}", file=log); return
    V = yahoo_close("%5EVIX"); vmap = dict(zip(V.date, V.close)); vix = np.array([vmap.get(x, np.nan) for x in S.date.values])
    G = signals(S, dv, vix); d, c, n, ex5 = G["d"], G["c"], G["n"], G["ex5"]
    t0 = int(np.searchsorted(d, GO_LIVE)); trades = []; pos = None; acct = ACCOUNT; last_exit = -1

    def premium(t, K, ex, side):
        T = max((ex - pd.Timestamp(d[t])).days, 0) / 365
        return bs_call(c[t], K, T, skew_vol(c[t], K, vix[t])) * (1.03 if side == "buy" else 0.97) if np.isfinite(vix[t]) else float("nan")

    for t in range(t0, n):
        if pos is not None:
            R = TRIG[pos["tg"]]; held = t - pos["i"]
            out = held >= 5 if R["exit"] == "X4" else (bool(ex5[t]) or held >= 10)
            if out:
                sp1 = premium(t, pos["sK"], pos["sex"], "sell"); sret = (sp1 - pos["sp0"]) / pos["sp0"] if pos["sp0"] > 0 else float("nan")
                p1 = premium(t, pos["K"], pos["exp"], "sell"); ret = (p1 - pos["p0"]) / pos["p0"]; pnl = pos["stake"] * ret if np.isfinite(ret) else 0.0; acct += pnl
                trades.append(dict(entry=d[pos["i"]], exit=d[t], trigger=pos["tg"], spy_in=round(c[pos["i"]], 2), spy_out=round(c[t], 2), strike=pos["K"], expiry=pos["exp"].strftime("%Y-%m-%d"),
                                   vix_in=round(float(vix[pos["i"]]), 2), vix_out=round(float(vix[t]), 2) if np.isfinite(vix[t]) else None, prem_in_est=round(pos["p0"], 2),
                                   prem_out_est=round(p1, 2) if np.isfinite(p1) else None, call_ret_pct=round(ret * 100, 1) if np.isfinite(ret) else None, stake=round(pos["stake"], 2),
                                   pnl=round(pnl, 2), account=round(acct, 2), whole_contracts=pos["whole"], days_held=held, note="estimate, not a quote",
                                   shadow_strike=pos["sK"], shadow_expiry=pos["sex"].strftime("%Y-%m-%d"), shadow_prem_in_est=round(pos["sp0"], 2),
                                   shadow_prem_out_est=round(sp1, 2) if np.isfinite(sp1) else None, shadow_ret_pct=round(sret * 100, 1) if np.isfinite(sret) else None))
                pos = None; last_exit = t
                continue                                                # no new entry on an exit day
        if pos is None and t > last_exit:
            for tg in ("A", "B", "C"):
                if G[tg][t]:
                    R = TRIG[tg]; K = float(round(R["mult"] * c[t])); ex = expiry_for(d[t], R["mind"], friday=(tg == "A")); p0 = premium(t, K, ex, "buy")
                    if not (np.isfinite(p0) and p0 > 0):
                        break
                    stake = acct * R["frac"]; pos = dict(i=t, tg=tg, K=K, exp=ex, p0=p0, stake=stake, whole=int(stake // (p0 * 100)))
                    sK = float(round(SHADOW_MULT * c[t])); sex = expiry_for(d[t], SHADOW_DAYS, friday=True); pos.update(sK=sK, sex=sex, sp0=premium(t, sK, sex, "buy"))
                    break
    openp = None
    if pos is not None:
        mark = premium(n - 1, pos["K"], pos["exp"], "sell"); R = TRIG[pos["tg"]]
        openp = dict(entry=d[pos["i"]], trigger=pos["tg"], spy_in=round(c[pos["i"]], 2), strike=pos["K"], expiry=pos["exp"].strftime("%Y-%m-%d"), prem_in_est=round(pos["p0"], 2),
                     mark_est=round(mark, 2) if np.isfinite(mark) else None, mark_ret_pct=round((mark / pos["p0"] - 1) * 100, 1) if np.isfinite(mark) else None,
                     days_held=n - 1 - pos["i"], exit_rule="close 5 trading days after entry" if R["exit"] == "X4" else "first close above the 5-day average (at most 10 days)",
                     stake=round(pos["stake"], 2), whole_contracts=pos["whole"])
        sm = premium(n - 1, pos["sK"], pos["sex"], "sell")
        openp.update(shadow_strike=pos["sK"], shadow_expiry=pos["sex"].strftime("%Y-%m-%d"), shadow_prem_in_est=round(pos["sp0"], 2),
                     shadow_mark_ret_pct=round((sm / pos["sp0"] - 1) * 100, 1) if np.isfinite(sm) and pos["sp0"] > 0 else None)
    per = {}
    for tg, R in TRIG.items():
        x = np.array([v["call_ret_pct"] for v in trades if v["trigger"] == tg and v["call_ret_pct"] is not None], float)
        xs = np.array([v["shadow_ret_pct"] for v in trades if v["trigger"] == tg and v.get("shadow_ret_pct") is not None], float)
        per[R["name"]] = dict(closed=int(len(x)), mean_call_ret_pct=round(float(x.mean()), 1) if len(x) else None, win_pct=round(float((x > 0).mean() * 100), 1) if len(x) else None,
                              shadow_mean_ret_pct=round(float(xs.mean()), 1) if len(xs) else None, shadow_win_pct=round(float((xs > 0).mean() * 100), 1) if len(xs) else None)
    today_sig = next((TRIG[tg]["name"] for tg in ("A", "B", "C") if G[tg][-1]), None)
    summ = dict(as_of=d[-1], go_live=GO_LIVE, signal_today=today_sig, rsi2_sum_today=round(float(G["cum"][-1]), 1), vix_today=round(float(vix[-1]), 2) if np.isfinite(vix[-1]) else None,
                v12_today=bool(G["v12"][-1]), below_band_today=bool(G["below_band"][-1]), big_day_today=bool(G["big_day"][-1]), closed_trades=len(trades), account=round(acct, 2),
                by_trigger=per, open=openp, sizes={R["name"]: R["frac"] for R in TRIG.values()},
                note="premiums are Black-Scholes estimates (VIX x calibrated skew factor), not quotes; real closing quotes are in ~/fwdQ/out")
    cols = ["entry", "exit", "trigger", "spy_in", "spy_out", "strike", "expiry", "vix_in", "vix_out", "prem_in_est", "prem_out_est", "call_ret_pct", "stake", "pnl", "account", "whole_contracts", "days_held", "note",
            "shadow_strike", "shadow_expiry", "shadow_prem_in_est", "shadow_prem_out_est", "shadow_ret_pct"]
    tmp = os.path.join(OUT, "v20_trades.csv.tmp"); pd.DataFrame(trades, columns=cols).to_csv(tmp, index=False); os.replace(tmp, os.path.join(OUT, "v20_trades.csv"))
    tmp = os.path.join(OUT, "v20_summary.json.tmp"); json.dump(summ, open(tmp, "w"), indent=1); os.replace(tmp, os.path.join(OUT, "v20_summary.json"))
    # every fear-signal day since GO_LIVE with the next trading day (for the morning-after record, PREREG_2026-11-26_forward-paper-z6_v1.md)
    fs = [dict(signal_day=d[t], vix=round(float(vix[t]), 2), spy_close=round(float(c[t]), 2), trade_day=(d[t + 1] if t + 1 < n else ""),
               trade_day_open=(round(float(S.open.values[t + 1]), 2) if t + 1 < n else "")) for t in range(t0, n) if G["A"][t]]
    tmp = os.path.join(OUT, "v20_fear_signal_days.csv.tmp")
    pd.DataFrame(fs, columns=["signal_day", "vix", "spy_close", "trade_day", "trade_day_open"]).to_csv(tmp, index=False); os.replace(tmp, os.path.join(OUT, "v20_fear_signal_days.csv"))
    print(f"{now:%F %T} {d[-1]}: RSI2 sum {G['cum'][-1]:.1f} VIX {summ['vix_today']} signal {today_sig} | closed {len(trades)} account ${acct:,.0f}"
          + (f" | OPEN {openp['trigger']} since {openp['entry']} K {openp['strike']} exp {openp['expiry']} est mark {openp['mark_ret_pct']}% day {openp['days_held']}" if openp else " | flat"), file=log)
    if d[-1] == today:
        open(done, "w").close()


if __name__ == "__main__":
    main()
