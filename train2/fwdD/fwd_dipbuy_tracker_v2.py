"""Forward paper tracker v2: the v1 books plus SPY/QQQ/DIA v1.2 (PREREG_2026-11-25_forward-paper-dipbuy_v2-addbook.md; v1 rules unchanged).
No AI, no key, no orders. train2, cron after the US close.  python fwd_dipbuy_tracker_v1.py [--force]
Base files: data/{SPY,QQQ,DIA}_daily.csv + _div.csv (copies of ~/mm/betf_out, to 2026-11-23); newer sessions from Yahoo's free chart API.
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

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(HERE, "data"); OUT = os.path.join(HERE, "out_v2")
GO_LIVE = "2026-11-24"; COMM = 0.009; TICK = ("SPY", "QQQ", "DIA"); ACCOUNT = 10000.0; CALL_FRAC = 0.10
UA = {"User-Agent": "Mozilla/5.0 (research script)"}; NY = zoneinfo.ZoneInfo("America/New_York")
B0 = lambda x: np.nan_to_num(np.asarray(x, dtype=float), nan=0).astype(bool)  # noqa: E731


def get(url, tries=3):
    err = None
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = e
    raise RuntimeError(f"fetch failed {url}: {err}")


def yahoo_daily(sym, start="2026-10-01"):
    p1 = int(pd.Timestamp(start, tz="UTC").timestamp()); p2 = int(pd.Timestamp.now("UTC").timestamp()) + 86400
    j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval=1d&events=div"))
    r = j["chart"]["result"][0]; q = r["indicators"]["quote"][0]
    d = pd.DataFrame({"date": pd.to_datetime(r["timestamp"], unit="s", utc=True).tz_convert(NY).strftime("%Y-%m-%d"),
                      "open": q["open"], "high": q["high"], "low": q["low"], "close": q["close"], "volume": q["volume"]}).dropna()
    divs = [(pd.Timestamp(int(v["date"]), unit="s", tz="UTC").tz_convert(NY).strftime("%Y-%m-%d"), float(v["amount"]))
            for v in (r.get("events", {}) or {}).get("dividends", {}).values()]
    return d.drop_duplicates("date", keep="last"), divs


def shift(x, k):
    y = np.full(len(x), np.nan); y[k:] = x[:-k]; return y


def rsi(x, p):
    s = pd.Series(x); dd = s.diff(); u = dd.clip(lower=0).ewm(alpha=1 / p, adjust=False).mean(); dn = (-dd.clip(upper=0)).ewm(alpha=1 / p, adjust=False).mean()
    return (100 * u / (u + dn)).values


def prepare(px, dv):
    d = px.date.astype(str).str[:10].values; o, h, l, c = (px[k].values.astype(float) for k in ("open", "high", "low", "close")); n = len(d)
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
    return dict(d=d, c=c, ac=ac, cum=cum, ex5=ex5, v11=book & ~two, v12=book & ~two & ~rej6, sma5=sma5)


def book_run(M, markets, ver):
    """One position at a time across `markets`; returns trades, per-date state, open position."""
    dates = M[markets[0]]["d"]; pos, T, rows = None, [], []
    for t in range(len(dates)):
        action, exited = "flat", None
        if pos is not None and t > pos["i"] and M[pos["tk"]]["ex5"][t]:
            tk, i = pos["tk"], pos["i"]; raw = M[tk]["ac"][t] / M[tk]["ac"][i] - 1 - COMM / M[tk]["c"][i]
            T.append(dict(ticker=tk, entry=dates[i], exit=dates[t], entry_close=M[tk]["c"][i], exit_close=M[tk]["c"][t], raw=raw, forward=dates[i] >= GO_LIVE))
            action, exited, pos = f"SELL {tk} at close", tk, None
        elif pos is not None:
            action = f"HOLD {pos['tk']} (since {dates[pos['i']]})"
        if pos is None:
            cand = [tk for tk in markets if tk != exited and M[tk][ver][t]]      # a market is never re-bought on its own exit day
            if cand:
                tk = min(cand, key=lambda k: M[k]["cum"][t]); pos = dict(tk=tk, i=t)
                action = (action + "; " if exited else "") + f"BUY {tk} at close"
        rows.append((dates[t], action))
    return T, rows, pos


def bs_call(S, K, T, sig, r=0.04):
    if T <= 0 or sig <= 0:
        return max(S - K, 0.0)
    d1 = (math.log(S / K) + (r + sig * sig / 2) * T) / (sig * math.sqrt(T)); d2 = d1 - sig * math.sqrt(T)
    N = lambda x: 0.5 * (1 + math.erf(x / math.sqrt(2)))  # noqa: E731
    return S * N(d1) - K * math.exp(-r * T) * N(d2)


def main():
    os.makedirs(OUT, exist_ok=True)
    now = dt.datetime.now(NY); today = now.strftime("%Y-%m-%d"); log = open(os.path.join(OUT, "fwd.log"), "a")
    done = os.path.join(OUT, f"done_{today}")
    if "--force" not in sys.argv and (os.path.exists(done) or now.hour * 60 + now.minute < 16 * 60 + 5 or now.weekday() >= 5):
        return
    M, notes = {}, []
    for tk in TICK:
        S = pd.read_csv(os.path.join(DATA, f"{tk}_daily.csv")); S["date"] = S.date.astype(str).str[:10]
        dv = pd.read_csv(os.path.join(DATA, f"{tk}_div.csv"))
        y, ydiv = yahoo_daily(tk)
        if "--force" not in sys.argv and today not in set(y.date):
            print(f"{now:%F %T} {today} not a completed session in Yahoo data for {tk} yet", file=log); return
        ov = y.merge(S[["date", "close"]], on="date", suffixes=("_y", "_f")); diff = float((ov.close_y - ov.close_f).abs().max()) if len(ov) else float("nan")
        S = pd.concat([S, y[y.date > S.date.max()][S.columns.intersection(y.columns)]], ignore_index=True)
        extra = pd.DataFrame([(a, b) for a, b in ydiv if a > str(dv.ex_date.max())[:10]], columns=["ex_date", "amount"])
        dv = pd.concat([dv[["ex_date", "amount"]], extra], ignore_index=True).drop_duplicates("ex_date").sort_values("ex_date")
        S.to_csv(os.path.join(OUT, f"{tk}_daily_current.csv"), index=False); dv.to_csv(os.path.join(OUT, f"{tk}_div_current.csv"), index=False)
        M[tk] = prepare(S, dv); notes.append(f"{tk} to {S.date.max()} (yahoo overlap max diff {diff:.4f})")
    dates = M["SPY"]["d"]
    for tk in TICK:
        assert (M[tk]["d"] == dates).all(), f"date mismatch {tk}"
    vix, _ = yahoo_daily("%5EVIX"); vmap = dict(zip(vix.date, vix.close))
    BOOKS = {"SPY v1.1": (["SPY"], "v11"), "SPY v1.2": (["SPY"], "v12"), "SPY/QQQ/DIA v1.1": (list(TICK), "v11"), "SPY/QQQ/DIA v1.2": (list(TICK), "v12")}
    allT, daily, summ, calls = [], {}, {}, []
    for name, (mk, ver) in BOOKS.items():
        T, rows, pos = book_run(M, mk, ver)
        for x in T:
            x["book"] = name
        allT += T; daily[name] = dict(rows)
        F = [x for x in T if x["forward"]]; R = np.array([x["raw"] for x in F]) if F else np.array([])
        summ[name] = dict(forward_closed=len(F), forward_total_pct=round(float((np.prod(1 + R) - 1) * 100), 3) if len(R) else 0.0,
                          forward_mean_pct=round(float(R.mean() * 100), 3) if len(R) else None, forward_win_pct=round(float((R > 0).mean() * 100), 1) if len(R) else None,
                          forward_worst_pct=round(float(R.min() * 100), 3) if len(R) else None,
                          open=(dict(ticker=pos["tk"], entry=dates[pos["i"]], entry_close=float(M[pos["tk"]]["c"][pos["i"]]), counts=dates[pos["i"]] >= GO_LIVE,
                                     mark_pct=round(float((M[pos["tk"]]["ac"][-1] / M[pos["tk"]]["ac"][pos["i"]] - 1) * 100), 3)) if pos else None),
                          today_action=rows[-1][1])
        if name in ("SPY v1.1", "SPY v1.2"):
            for x in [x for x in T if x["forward"]] + ([dict(ticker="SPY", entry=dates[pos["i"]], exit=None, entry_close=float(M["SPY"]["c"][pos["i"]]))] if pos and dates[pos["i"]] >= GO_LIVE else []):
                e = pd.Timestamp(x["entry"]); ex = e + pd.Timedelta(days=21)
                while ex.weekday() >= 5:
                    ex += pd.Timedelta(days=1)
                K = round(0.99 * x["entry_close"]); iv = vmap.get(x["entry"], np.nan) / 100
                est = bs_call(x["entry_close"], K, (ex - e).days / 365, iv) if np.isfinite(iv) else np.nan
                n_c = int((ACCOUNT * CALL_FRAC) // (est * 100)) if np.isfinite(est) and est > 0 else 0
                calls.append(dict(book=name, entry=x["entry"], exit=x.get("exit"), spot=round(x["entry_close"], 2), expiry=ex.strftime("%Y-%m-%d"), strike=K,
                                  vix=round(iv * 100, 2) if np.isfinite(iv) else None, premium_estimate=round(est, 2) if np.isfinite(est) else None,
                                  contracts_at_10pct_of_10k=n_c, note="estimate, not a quote (Black-Scholes, VIX/100 as vol, r 4%)"))
    pd.DataFrame(allT).to_csv(os.path.join(OUT, "paper_trades.csv"), index=False)
    pd.DataFrame({"date": dates, **{nm: [daily[nm][x] for x in dates] for nm in BOOKS}}).query("date >= '2026-07-01'").to_csv(os.path.join(OUT, "paper_daily.csv"), index=False)
    pd.DataFrame(calls).to_csv(os.path.join(OUT, "paper_calls.csv"), index=False)
    json.dump(dict(as_of=dates[-1], go_live=GO_LIVE, books=summ, data=notes), open(os.path.join(OUT, "paper_summary.json"), "w"), indent=1)
    line = " | ".join(f"{nm}: {s['today_action']} (forward closed {s['forward_closed']}, total {s['forward_total_pct']:+.2f}%)" for nm, s in summ.items())
    print(f"{now:%F %T} {dates[-1]}: {line} | {'; '.join(notes)}", file=log)
    if dates[-1] == today:
        open(done, "w").close()


if __name__ == "__main__":
    main()
