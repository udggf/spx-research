"""DIPT: dip-buy v1.1 ONLY when the 3-Pillar CTA signal is long that coin (candidate of PREREG_2026-11-26_perp-combine_v1.md;
started on the owner's "I leave it to you", 26 Nov 2026). CTA sign = sign of the package's combined signal at the 4H bar
ending at the daily close (the backtest used the held position's sign, which can differ near zero / inside the deadband).

Crypto dip-buy v1.1 FORWARD PAPER book (PREREG_2026-11-26_perp-night_v1.md, item "apply 1"; started 26 Nov 2026 on the owner's
overnight go-ahead). Paper only: public Binance USDT-M data, no keys, no orders.

Rule (SPY v1.1, unchanged): at each daily close (00:00 UTC) a coin signals when close > SMA200, Wilder RSI(2) today + yesterday
< 35, and the close did not break >= 2 of EMA 20/60/120/250. Buy at that close; sell at the first later close above SMA5.
Book: $2,000 paper, each position f = 15% of equity, at most K = 5 open (deepest RSI-sum first), taker fee 5 bps a side,
real funding (longs pay positive funding). Forward only: the first run records the latest closed day without trading.

cron (train2, replay): 5 0 * * *  cd ~/cdip_paper && ~/venv/bin/python -I dip_paper.py >> dip_paper.log 2>&1
"""
import csv
import datetime as dt
import json
import os
import time
import urllib.request

import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.expanduser("~/crypto_perp_cta_live"))
from crypto_perp_cta.config import CTAConfig  # noqa: E402
from crypto_perp_cta.signals import prepare_bars, sig_donchian, sig_ewmac, sig_atr_breakout  # noqa: E402
H4MS = 4 * 3600 * 1000

HERE = os.path.dirname(os.path.abspath(__file__))
STATE = os.path.join(HERE, "state.json")
COINS = ["BTC", "ETH", "SOL", "XRP", "AAVE", "ADA", "ARB", "ATOM", "AVAX", "BCH", "BNB", "DOGE", "DOT", "LINK", "LTC", "NEAR", "SUI", "UNI"]
F, K, FEE, START = 0.15, 5, 0.0005, 2000.0
DAY = 86400000


def get(url):
    for a in range(4):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=30))
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(3 * (a + 1))
    raise RuntimeError(f"{url}: {err}")


def klines(sym):
    k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}USDT&interval=1d&limit=420")
    now = int(time.time() * 1000)
    k = [r for r in k if int(r[6]) < now]                      # closed days only
    d = pd.DataFrame([(int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in k], columns=["t", "open", "high", "low", "close"])
    return d.set_index("t")


def cta_signal(sym):
    k = get(f"https://fapi.binance.com/fapi/v1/klines?symbol={sym}USDT&interval=4h&limit=1000")
    now = int(time.time() * 1000)
    k = [r for r in k if int(r[6]) < now]
    b = pd.DataFrame([(int(r[0]), float(r[1]), float(r[2]), float(r[3]), float(r[4])) for r in k],
                     columns=["t", "open", "high", "low", "close"]).set_index("t")
    cfg = CTAConfig()
    h = prepare_bars(b, cfg)
    comb = ((sig_donchian(h, cfg) + sig_ewmac(h, cfg) + sig_atr_breakout(h, cfg)) / 3.0).clip(-1, 1)
    return comb.where(pd.Series(np.arange(len(h)) >= cfg.warmup_bars, index=h.index))


def funding(sym, t0, t1):
    r = get(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}USDT&startTime={t0}&endTime={t1 - 1}&limit=1000")
    return sum(float(x["fundingRate"]) for x in r)


def rsi(c, n=2):
    d = c.diff(); u = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(); dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 * u / (u + dn)


def prep(b):
    c = b.close; r = rsi(c); cum = r + r.shift(1)
    E = {L: c.ewm(span=L, adjust=False).mean() for L in (20, 60, 120, 250)}
    pc = c.shift(1)
    two = sum(((pc > E[L].shift(1)) & (c < E[L])).astype(int) for L in E) >= 2
    sig = (c > c.rolling(200).mean()) & (cum < 35) & ~two
    return pd.DataFrame(dict(c=c, cum=cum, sig=sig.fillna(False), ex=(c > c.rolling(5).mean()).fillna(False)))


def main():
    now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    P, C = {}, {}
    for s in COINS:
        try:
            P[s] = prep(klines(s))
            C[s] = cta_signal(s)
        except Exception as e:  # noqa: BLE001
            print(f"{now} {s}: data error {e}", flush=True)
    last_closed = max(int(p.index[-1]) for p in P.values())
    st = json.load(open(STATE)) if os.path.exists(STATE) else None
    if st is None:
        st = dict(created=now, equity=START, positions={}, last_day=last_closed)
        json.dump(st, open(STATE, "w"), indent=1)
        print(f"{now} START: paper equity ${START:,.0f}, forward from the day after {dt.datetime.utcfromtimestamp(last_closed/1000).date()}", flush=True)
        return
    days = sorted({int(t) for p in P.values() for t in p.index if int(t) > st["last_day"]})
    for d in days:
        ds = dt.datetime.utcfromtimestamp(d / 1000).date()
        eq = st["equity"]; notes = []
        for s, q in list(st["positions"].items()):               # mark to market + funding over day d
            if s not in P or d not in P[s].index:
                continue
            c = float(P[s].at[d, "c"]); fr = funding(s, d, d + DAY)
            eq += q["n"] * (c - q["last"]) - q["n"] * q["last"] * fr; q["last"] = c; q["fund"] = q.get("fund", 0) + q["n"] * q["last"] * fr
        for s, q in list(st["positions"].items()):               # exits at this close
            if s in P and d in P[s].index and d > q["d0"] and bool(P[s].at[d, "ex"]):
                c = float(P[s].at[d, "c"]); eq -= q["n"] * c * FEE
                pnl = q["n"] * (c - q["entry"]) - q["fees"] - q["n"] * c * FEE - q.get("fund", 0)
                with open(os.path.join(HERE, "trades.csv"), "a", newline="") as f:
                    w = csv.writer(f)
                    if f.tell() == 0:
                        w.writerow(["coin", "entry_day", "exit_day", "entry", "exit", "usd", "pnl_usd", "ret"])
                    w.writerow([s, dt.datetime.utcfromtimestamp(q["d0"] / 1000).date(), ds, q["entry"], c, round(q["n"] * q["entry"], 2), round(pnl, 2),
                                round(pnl / (q["n"] * q["entry"]), 5)])
                notes.append(f"SELL {s} {c:g} pnl ${pnl:+.2f}"); del st["positions"][s]
        def trend_long(s):
            v = C.get(s, pd.Series(dtype=float)).get(d + 5 * H4MS)   # the 4H bar opening 20:00, ending at the daily close
            return v is not None and not pd.isna(v) and float(v) > 0
        sigs = [s for s in P if s not in st["positions"] and d in P[s].index and bool(P[s].at[d, "sig"])]
        notes += [f"skip {s} (CTA not long)" for s in sigs if not trend_long(s)]
        cand = sorted((float(P[s].at[d, "cum"]), s) for s in sigs if trend_long(s))
        for _, s in cand:                                         # entries at this close
            if len(st["positions"]) >= K:
                notes.append(f"skip {s} (K={K} full)"); continue
            c = float(P[s].at[d, "c"]); n = F * eq / c; fee = n * c * FEE; eq -= fee
            st["positions"][s] = dict(n=n, entry=c, last=c, d0=d, fees=fee, fund=0.0); notes.append(f"BUY {s} {c:g} ${n*c:,.2f}")
        st["equity"], st["last_day"] = eq, d
        expo = sum(q["n"] * q["last"] for q in st["positions"].values())
        with open(os.path.join(HERE, "equity.csv"), "a", newline="") as f:
            w = csv.writer(f)
            if f.tell() == 0:
                w.writerow(["day", "equity", "open", "exposure_usd"])
            w.writerow([ds, round(eq, 2), len(st["positions"]), round(expo, 2)])
        print(f"{now} day {ds}: equity ${eq:,.2f} ({eq/START-1:+.2%}), open {len(st['positions'])}, exposure ${expo:,.0f} | {'; '.join(notes) or 'no action'}", flush=True)
    json.dump(st, open(STATE, "w"), indent=1)


if __name__ == "__main__":
    main()
