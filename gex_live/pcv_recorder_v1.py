"""Who trades at the turn, forward and free (owner 9 Dec 2026: "All approved keep going"; rule "SPY quotes: try free moomoo OpenD first").
moomoo OpenD, QUOTE context only: no trade context, no orders. Every trade print of same-day SPY calls and puts within 5 whole-dollar
strikes of SPY (re-centred every 5 minutes), with moomoo's own buy / sell side, 09:40-16:01 New York (09:40-13:01 on half days).
  rec/pcv/<date>_SPY_opt_ticks.csv : recv, code, time, price, volume, direction, type
Judged by D:\\0dte\\ibkr_analysis\\anatomy\\PREREG_2026-12-09_who-trades-at-the-turn_v1.md once it holds 200 labelled turns.
Run: D:\\0dte\\gex_live\\venv\\Scripts\\python.exe -I pcv_recorder_v1.py [--day | --check]
  --day   : exit after the window (for the scheduled task "PCV recorder")
  --check : connect, find the next SPY expiry's chain, subscribe and unsubscribe one contract, exit (no file written)
"""
import csv, datetime as dt, os, sys, threading, time
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__)); NY = ZoneInfo("America/New_York"); LOG = os.path.join(HERE, "pcv_recorder.log")
HALF = {"2026-11-27", "2026-12-24", "2027-11-26", "2027-12-24"}; OUTD = os.path.join(HERE, "rec", "pcv"); os.makedirs(OUTD, exist_ok=True)
LOCK = threading.Lock(); COLS = ["recv", "code", "time", "price", "volume", "direction", "type"]; WIDTH = 5


def log(m):
    s = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {m}"; print(s, flush=True)
    with LOCK:
        open(LOG, "a", encoding="utf-8").write(s + "\n")


def write(path, row):
    with LOCK:
        new = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new: w.writerow(COLS)
            w.writerow([row.get(c, "") for c in COLS])


def window(day):
    return (9 * 60 + 40, 13 * 60 + 1) if day in HALF else (9 * 60 + 40, 16 * 60 + 1)


def main(mode):
    from moomoo import OpenQuoteContext, SubType, RET_OK, TickerHandlerBase
    q = OpenQuoteContext(host="127.0.0.1", port=11111)

    class Ticks(TickerHandlerBase):
        def on_recv_rsp(self, rsp):
            ret, df = super().on_recv_rsp(rsp)
            if ret == RET_OK and df is not None and mode != "check":
                now = dt.datetime.now(NY); d = now.strftime("%Y-%m-%d")
                for r in df.itertuples():
                    write(os.path.join(OUTD, f"{d}_SPY_opt_ticks.csv"), dict(recv=now.strftime("%H:%M:%S.%f"), code=r.code, time=r.time, price=r.price,
                          volume=r.volume, direction=r.ticker_direction, type=getattr(r, "type", "")))
            return ret, df

    q.set_handler(Ticks()); subs = set(); chain = None; chain_day = None; last_centre = 0.0
    try:
        if mode == "check":
            d = dt.datetime.now(NY).strftime("%Y-%m-%d"); end = (dt.datetime.now(NY) + dt.timedelta(days=7)).strftime("%Y-%m-%d")
            ret, ch = q.get_option_chain(code="US.SPY", start=d, end=end); log(f"check: chain {d}..{end}: ret {ret}, {len(ch) if ret == RET_OK else ch}")
            if ret == RET_OK and len(ch):
                c0 = ch.code.iloc[0]; ret, err = q.subscribe([c0], [SubType.TICKER], subscribe_push=True); log(f"check: subscribe {c0}: {'ok' if ret == RET_OK else err}")
                time.sleep(65); ret2, err2 = q.unsubscribe([c0], [SubType.TICKER]); log(f"check: unsubscribe: {'ok' if ret2 == RET_OK else err2}")
            return
        log("PCV recorder started (read-only quotes)")
        while True:
            now = dt.datetime.now(NY); d = now.strftime("%Y-%m-%d"); mins = now.hour * 60 + now.minute; a, b = window(d)
            inside = now.weekday() < 5 and a <= mins < b
            if inside:
                if chain_day != d:
                    ret, ch = q.get_option_chain(code="US.SPY", start=d, end=d)
                    chain = ch[ch.strike_time.astype(str).str[:10] == d] if ret == RET_OK and len(ch) else None; chain_day = d
                    log(f"SPY same-day chain: {0 if chain is None else len(chain)} contracts")
                if chain is not None and len(chain) and time.time() - last_centre > 300:
                    ret, s = q.get_market_snapshot(["US.SPY"])
                    if ret == RET_OK and len(s):
                        S = float(s.last_price.iloc[0]); k0 = round(S)
                        want = set(chain[(chain.strike_price >= k0 - WIDTH) & (chain.strike_price <= k0 + WIDTH)].code)
                        new = sorted(want - subs)
                        if new:
                            ret, err = q.subscribe(new, [SubType.TICKER], subscribe_push=True)
                            if ret == RET_OK: subs |= set(new)
                            else: log(f"subscribe failed: {err}")
                        old = sorted(subs - want)
                        if old:
                            ret, err = q.unsubscribe(old, [SubType.TICKER])      # may be refused within a minute of subscribing: kept and retried later
                            if ret == RET_OK: subs -= set(old)
                        last_centre = time.time(); log(f"centre {S:.2f}: {len(subs)} contracts subscribed")
                time.sleep(5)
            else:
                if subs:
                    q.unsubscribe(sorted(subs), [SubType.TICKER]); subs = set(); log("window closed: unsubscribed")
                if mode == "day" and now.weekday() < 5 and mins >= b:
                    log("day mode: window done, exiting"); return
                if mode == "day" and now.weekday() >= 5:
                    log("weekend in New York: exiting"); return
                time.sleep(20)
    finally:
        q.close()


if __name__ == "__main__":
    main("check" if "--check" in sys.argv else "day" if "--day" in sys.argv else "loop")
