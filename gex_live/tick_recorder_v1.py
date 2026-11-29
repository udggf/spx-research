"""Per-second / per-trade recorder (moomoo OpenD, QUOTE context only: no trade context, no orders). Owner 27 Nov 2026: record per-second
data going forward (moomoo keeps only the last 1,000 trades, so history cannot be fetched).
Windows (New York): 09:25-10:05 and 15:25-16:05 (12:25-13:05 on half days). Records, with the local receive time and moomoo's own time:
  ticks/<date>_SPY.csv        every SPY trade pushed (price, size, direction, type)
  book/<date>_SPY.csv         every best bid / ask change of SPY (level 1, pushed)
  opt/<date>_SPX.csv          best bid / ask of the at-the-money SPX same-day calls and puts (+/-3 strikes, re-centred every 5 minutes),
                              snapshot every second
Run: D:\\0dte\\gex_live\\venv\\Scripts\\python.exe tick_recorder_v1.py [--day]   (--day: exit after the closing window; for the scheduled task)
"""
import csv, datetime as dt, os, sys, threading, time
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); NY = ZoneInfo("America/New_York"); LOG = os.path.join(HERE, "tick_recorder.log")
HALF = {"2026-11-27", "2026-12-24", "2027-11-26", "2027-12-24"}
for sub in ("ticks", "book", "opt"):
    os.makedirs(os.path.join(HERE, "rec", sub), exist_ok=True)
LOCK = threading.Lock()


def log(m):
    s = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {m}"; print(s, flush=True)
    with LOCK:
        open(LOG, "a", encoding="utf-8").write(s + "\n")


def write(path, row, cols):
    with LOCK:
        new = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(cols)
            w.writerow([row.get(c, "") for c in cols])


def windows(day):
    if day in HALF:
        return [(9 * 60 + 25, 10 * 60 + 5), (12 * 60 + 25, 13 * 60 + 5)]
    return [(9 * 60 + 25, 10 * 60 + 5), (15 * 60 + 25, 16 * 60 + 5)]


def main(day_mode):
    from moomoo import OpenQuoteContext, SubType, RET_OK, TickerHandlerBase, OrderBookHandlerBase
    q = OpenQuoteContext(host="127.0.0.1", port=11111)

    class Ticks(TickerHandlerBase):
        def on_recv_rsp(self, rsp):
            ret, df = super().on_recv_rsp(rsp)
            if ret == RET_OK and df is not None:
                now = dt.datetime.now(NY); d = now.strftime("%Y-%m-%d")
                for r in df.itertuples():
                    write(os.path.join(HERE, "rec", "ticks", f"{d}_SPY.csv"), dict(recv=now.strftime("%H:%M:%S.%f"), time=r.time, price=r.price, volume=r.volume,
                          direction=r.ticker_direction, type=getattr(r, "type", "")), ["recv", "time", "price", "volume", "direction", "type"])
            return ret, df

    class Book(OrderBookHandlerBase):
        def on_recv_rsp(self, rsp):
            ret, data = super().on_recv_rsp(rsp)
            if ret == RET_OK and data:
                now = dt.datetime.now(NY); d = now.strftime("%Y-%m-%d"); b = data.get("Bid") or []; a = data.get("Ask") or []
                write(os.path.join(HERE, "rec", "book", f"{d}_SPY.csv"), dict(recv=now.strftime("%H:%M:%S.%f"), svr=data.get("svr_recv_time_bid", ""),
                      bid=b[0][0] if b else "", bid_sz=b[0][1] if b else "", ask=a[0][0] if a else "", ask_sz=a[0][1] if a else ""),
                      ["recv", "svr", "bid", "bid_sz", "ask", "ask_sz"])
            return ret, data

    q.set_handler(Ticks()); q.set_handler(Book()); subscribed = False; chain = None; chain_day = None; atm = []; last_centre = 0
    log("tick recorder started (read-only quotes)")
    try:
        while True:
            now = dt.datetime.now(NY); d = now.strftime("%Y-%m-%d"); mins = now.hour * 60 + now.minute; W = windows(d)
            inside = now.weekday() < 5 and any(a <= mins < b for a, b in W)
            if inside and not subscribed:
                ret, err = q.subscribe(["US.SPY"], [SubType.TICKER, SubType.ORDER_BOOK], subscribe_push=True, extended_time=True)
                subscribed = ret == RET_OK; log(f"SPY push subscription: {'ok' if subscribed else err}")
            if inside:
                if chain_day != d:
                    ret, ch = q.get_option_chain(code="US..SPX", start=d, end=d)
                    chain = ch[ch.strike_time.astype(str).str[:10] == d] if ret == RET_OK and len(ch) else pd.DataFrame(); chain_day = d
                    log(f"SPX same-day chain: {len(chain)} contracts")
                if len(chain) and time.time() - last_centre > 300:
                    ret, s = q.get_market_snapshot(["US.SPY"]); S = 10.03 * float(s.last_price.iloc[0]) if ret == RET_OK and len(s) else None
                    if S:
                        ks = np.sort(chain.strike_price.unique()); k0 = ks[np.argmin(np.abs(ks - S))]; near = ks[(ks >= k0 - 15) & (ks <= k0 + 15)]
                        atm = chain[chain.strike_price.isin(near)].code.tolist(); last_centre = time.time()
                if atm:
                    ret, s = q.get_market_snapshot(atm)
                    if ret == RET_OK and len(s):
                        stamp = now.strftime("%H:%M:%S.%f")
                        for r in s.itertuples():
                            write(os.path.join(HERE, "rec", "opt", f"{d}_SPX.csv"), dict(recv=stamp, code=r.code, update_time=r.update_time, bid=r.bid_price, ask=r.ask_price,
                                  last=r.last_price, delta=getattr(r, "option_delta", "")), ["recv", "code", "update_time", "bid", "ask", "last", "delta"])
                time.sleep(1.0)
            else:
                if subscribed:
                    q.unsubscribe(["US.SPY"], [SubType.TICKER, SubType.ORDER_BOOK]); subscribed = False; log("window closed: unsubscribed")
                if day_mode and now.weekday() < 5 and mins >= W[-1][1]:
                    log("day mode: last window done, exiting"); return
                if day_mode and now.weekday() >= 5:
                    log("weekend in New York: exiting"); return
                time.sleep(20)
    finally:
        q.close()


if __name__ == "__main__":
    main("--day" in sys.argv)
