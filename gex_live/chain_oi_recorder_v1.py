"""Daily full SPY option chain snapshot with open interest (for an own dealer-gamma measure; see
RESEARCH_2026-12-10_deep-research_dealer-gamma-from-free-data_v1.md, method A). Read-only moomoo quotes, no orders.
Once a day at 09:40 New York: every SPY option expiring within 60 calendar days, strikes within 15% of the price, with open interest
(the previous night's settlement), IV, delta, gamma, bid, ask. SPX index options are not available on moomoo (SPY only).
  rec/chainoi/<date>_SPY_chain.csv : recv_ny, spy, code, expiry, type, strike, oi, iv, delta, gamma, bid, ask
modes: --day (wait for 09:40 NY today, store once, exit) | --check (one snapshot now, counts only, nothing kept)
"""
import csv, datetime as dt, os, sys, time
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__)); NY = ZoneInfo("America/New_York"); OUTD = os.path.join(HERE, "rec", "chainoi"); os.makedirs(OUTD, exist_ok=True)
LOG = os.path.join(HERE, "chain_oi_recorder.log"); DAYS, BAND = 60, 0.15
COLS = ["recv_ny", "spy", "code", "expiry", "type", "strike", "oi", "iv", "delta", "gamma", "bid", "ask"]


def log(m):
    s = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {m}"; print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")


def grab(q, RET_OK, d):
    ret, s = q.get_market_snapshot(["US.SPY"])
    if ret != RET_OK or not len(s): log(f"SPY snapshot failed: {s}"); return None, None
    S = float(s.last_price.iloc[0]); parts = []; start = dt.date.fromisoformat(d)
    for k in range(0, DAYS + 1, 25):                                   # the chain call takes at most ~30 days a request
        a, b = start + dt.timedelta(days=k), min(start + dt.timedelta(days=k + 24), start + dt.timedelta(days=DAYS))
        for t in range(5):
            ret, ch = q.get_option_chain(code="US.SPY", start=a.isoformat(), end=b.isoformat())
            if ret == RET_OK: parts.append(ch); break
            log(f"chain {a}..{b} try {t + 1}: {ch}"); time.sleep(10)
        time.sleep(1)
    if not parts: return S, None
    import pandas as pd
    ch = pd.concat(parts).drop_duplicates("code"); ch = ch[(ch.strike_price >= S * (1 - BAND)) & (ch.strike_price <= S * (1 + BAND))]
    info = ch.set_index("code"); codes = list(ch.code); rows = []; now = dt.datetime.now(NY).strftime("%Y-%m-%d %H:%M:%S")
    for i in range(0, len(codes), 300):
        for t in range(3):
            ret, o = q.get_market_snapshot(codes[i:i + 300])
            if ret == RET_OK: break
            log(f"snapshot batch {i} try {t + 1}: {o}"); time.sleep(5)
        if ret != RET_OK: continue
        for r in o.itertuples():
            rows.append([now, S, r.code, str(info.at[r.code, "strike_time"])[:10], info.at[r.code, "option_type"], info.at[r.code, "strike_price"],
                         getattr(r, "option_open_interest", ""), getattr(r, "option_implied_volatility", ""), getattr(r, "option_delta", ""),
                         getattr(r, "option_gamma", ""), r.bid_price, r.ask_price])
        time.sleep(0.6)
    return S, rows


def main(mode):
    from moomoo import OpenQuoteContext, RET_OK
    q = OpenQuoteContext(host="127.0.0.1", port=11111)
    try:
        d = dt.datetime.now(NY).strftime("%Y-%m-%d")
        if mode == "check":
            S, rows = grab(q, RET_OK, d)
            log(f"check: SPY {S}, {0 if rows is None else len(rows)} options, expiries {len(set(r[3] for r in rows or []))}, with OI {sum(1 for r in rows or [] if str(r[6]) not in ('', 'nan') and float(r[6]) > 0)}"); return
        log("chain OI recorder started (read-only quotes)")
        while True:
            now = dt.datetime.now(NY)
            if now.weekday() >= 5: log("weekend: exiting"); return
            m = now.hour * 60 + now.minute
            if m >= 9 * 60 + 40:
                if m > 11 * 60: log("past 11:00 NY without a snapshot: exiting"); return
                S, rows = grab(q, RET_OK, now.strftime("%Y-%m-%d"))
                if rows:
                    path = os.path.join(OUTD, f"{now:%Y-%m-%d}_SPY_chain.csv")
                    with open(path, "w", newline="", encoding="utf-8") as f:
                        w = csv.writer(f); w.writerow(COLS); w.writerows(rows)
                    log(f"stored {len(rows)} options at SPY {S:.2f}"); return
                time.sleep(60); continue
            time.sleep(20)
    finally:
        q.close()


if __name__ == "__main__":
    main("check" if "--check" in sys.argv else "day")
