"""Forward record for the gamma-gate test (PREREG_2026-12-09_forward-gamma-gate-record_v1.md). Read-only moomoo quotes.
At each decision time (NY) it stores SPY's price and the bid / ask of every SAME-DAY SPY option within 6 strikes of the price;
after the close it stores the day's SPY 1-minute bars and daily bars. No orders, no account access.
  rec/optsnap/<date>_SPY_snap.csv : recv_ny, slot, spy, code, type, strike, bid, ask, last
  rec/optsnap/<date>_SPY_1m.csv   : the session's 1-minute bars (moomoo; time_key = bar end)
  rec/optsnap/SPY_daily.csv       : daily bars (rewritten each run from moomoo history, last 400 days)
modes: --day (wait for today's session, snapshot every slot, store bars after 16:05, exit) | --check (one snapshot now, nothing kept)
"""
import csv, datetime as dt, os, sys, time
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__)); NY = ZoneInfo("America/New_York"); OUTD = os.path.join(HERE, "rec", "optsnap"); os.makedirs(OUTD, exist_ok=True)
LOG = os.path.join(HERE, "opt_snap_recorder.log"); WIDTH = 6
HALF = {"2026-11-27", "2026-12-24", "2027-11-26", "2027-12-24"}
SLOTS = [(10, 30), (11, 30), (12, 30), (13, 30), (14, 30), (15, 30), (15, 55)]; SLOTS_HALF = [(10, 30), (11, 30), (12, 30), (12, 55)]
COLS = ["recv_ny", "slot", "spy", "code", "type", "strike", "bid", "ask", "last"]


def log(m):
    s = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {m}"; print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")


def snapshot(q, RET_OK, chain, slot, path):
    ret, s = q.get_market_snapshot(["US.SPY"])
    if ret != RET_OK or not len(s): log(f"{slot}: SPY snapshot failed: {s}"); return False
    S = float(s.last_price.iloc[0]); k0 = round(S)
    codes = list(chain[(chain.strike_price >= k0 - WIDTH) & (chain.strike_price <= k0 + WIDTH)].code)
    ret, o = q.get_market_snapshot(codes)
    if ret != RET_OK: log(f"{slot}: option snapshot failed: {o}"); return False
    info = chain.set_index("code"); now = dt.datetime.now(NY).strftime("%Y-%m-%d %H:%M:%S")
    rows = [[now, slot, S, r.code, info.at[r.code, "option_type"], info.at[r.code, "strike_price"], r.bid_price, r.ask_price, r.last_price] for r in o.itertuples()]
    if path:
        new = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new: w.writerow(COLS)
            w.writerows(rows)
    log(f"{slot}: SPY {S:.2f}, {len(rows)} options stored" if path else f"check: SPY {S:.2f}, {len(rows)} options, first {rows[0] if rows else None}")
    return True


def bars(q, RET_OK, KLType, d):
    ret, k, _ = q.request_history_kline("US.SPY", start=d, end=d, ktype=KLType.K_1M, max_count=1000)
    if ret == RET_OK and len(k): k.to_csv(os.path.join(OUTD, f"{d}_SPY_1m.csv"), index=False); log(f"bars: {len(k)} 1-minute bars stored")
    else: log(f"bars: 1-minute fetch failed: {k}")
    start = (dt.date.fromisoformat(d) - dt.timedelta(days=400)).isoformat()
    ret, k, _ = q.request_history_kline("US.SPY", start=start, end=d, ktype=KLType.K_DAY, max_count=1000)
    if ret == RET_OK and len(k): k.to_csv(os.path.join(OUTD, "SPY_daily.csv"), index=False); log(f"bars: {len(k)} daily bars stored")
    else: log(f"bars: daily fetch failed: {k}")


def main(mode):
    from moomoo import OpenQuoteContext, RET_OK, KLType
    q = OpenQuoteContext(host="127.0.0.1", port=11111)
    try:
        d = dt.datetime.now(NY).strftime("%Y-%m-%d")
        if mode == "check":
            ret, ch = q.get_option_chain(code="US.SPY", start=d, end=(dt.date.fromisoformat(d) + dt.timedelta(days=6)).isoformat())
            if ret != RET_OK or not len(ch): log(f"check: chain failed: {ch}"); return
            e0 = ch.strike_time.astype(str).str[:10].min(); snapshot(q, RET_OK, ch[ch.strike_time.astype(str).str[:10] == e0], "check", None); return
        log("opt snap recorder started (read-only quotes)"); done = set(); chain = None; chain_day = None
        while True:
            now = dt.datetime.now(NY); d = now.strftime("%Y-%m-%d"); m = now.hour * 60 + now.minute
            if now.weekday() >= 5: log("weekend: exiting"); return
            slots = SLOTS_HALF if d in HALF else SLOTS; close_m = 13 * 60 + 5 if d in HALF else 16 * 60 + 5
            if 9 * 60 + 35 <= m < close_m and chain_day != d:
                ret, ch = q.get_option_chain(code="US.SPY", start=d, end=d)
                chain = ch[ch.strike_time.astype(str).str[:10] == d] if ret == RET_OK and len(ch) else None; chain_day = d
                log(f"same-day chain: {0 if chain is None else len(chain)} contracts")
            for h, mi in slots:
                key = f"{h:02d}:{mi:02d}"
                if key not in done and h * 60 + mi <= m < h * 60 + mi + 3 and chain is not None and len(chain):
                    if snapshot(q, RET_OK, chain, key, os.path.join(OUTD, f"{d}_SPY_snap.csv")): done.add(key)
            if m >= close_m:
                if done: bars(q, RET_OK, KLType, d); log("day done: exiting"); return
                if m >= close_m + 60: log("no slot stored today: exiting"); return
            time.sleep(5)
    finally:
        q.close()


if __name__ == "__main__":
    main("check" if "--check" in sys.argv else "day")
