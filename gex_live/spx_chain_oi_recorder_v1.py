"""Daily full SPX index option chain snapshot with open interest, the SPX twin of chain_oi_recorder_v1.py (owner 10 Dec 2026: "All approved",
"Moomoo has option chain as weell"). Read-only moomoo quotes, no orders, never a trade context.
Once a day at 09:40 New York: every SPX-family option (roots SPX, SPXW, and any other moomoo lists under US..SPX) expiring within 60 calendar
days, strikes within 15% of the index, with open interest (the previous night's settlement), IV, delta, gamma, bid, ask.
Spot: moomoo refuses quotes on US..SPX itself ("US stock indices are not supported"), so the index level is put-call parity on the nearest
PM-settled expiry: median of K + mid(call) - mid(put) over the 5 two-sided strikes with the smallest |mid(call) - mid(put)|.
The options are snapshotted within 17% of 10 x SPY first (SPX/SPY is about 10.02), then kept within 15% of the parity level.
  rec/chainoi_spx/<date>_SPX_chain.csv : recv_ny, spx, code, root, settle, expiry, type, strike, oi, iv, delta, gamma, bid, ask
modes: --day (wait for 09:40 NY today, store once, exit) | --now (one snapshot now, written to rec/chainoi_spx_test/, for tests)
"""
import csv, datetime as dt, os, re, statistics, sys, time
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__)); NY = ZoneInfo("America/New_York")
OUTD = os.path.join(HERE, "rec", "chainoi_spx"); TESTD = os.path.join(HERE, "rec", "chainoi_spx_test")
LOG = os.path.join(HERE, "spx_chain_oi_recorder.log"); DAYS, BAND, PRE = 60, 0.15, 0.17
COLS = ["recv_ny", "spx", "code", "root", "settle", "expiry", "type", "strike", "oi", "iv", "delta", "gamma", "bid", "ask"]


def log(m):
    s = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {m}"; print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")


def parity_spot(rows):
    """rows: [expiry, settle, type, strike, bid, ask]. Index level from the nearest PM expiry with two-sided call and put quotes."""
    pm = [r for r in rows if r[1] == "PM" and r[4] > 0 and r[5] > 0]
    for e in sorted(set(r[0] for r in pm)):
        mid = {}
        for r in pm:
            if r[0] == e: mid[(r[2], r[3])] = (r[4] + r[5]) / 2
        pairs = sorted((abs(mid[("CALL", k)] - mid[("PUT", k)]), k + mid[("CALL", k)] - mid[("PUT", k)])
                       for (t, k) in mid if t == "CALL" and ("PUT", k) in mid)
        if len(pairs) >= 5: return statistics.median(f for _, f in pairs[:5]), e
    return None, None


def grab(q, RET_OK, d):
    ret, s = q.get_market_snapshot(["US.SPY"])
    if ret != RET_OK or not len(s): log(f"SPY snapshot failed: {s}"); return None, None
    G = 10 * float(s.last_price.iloc[0]); parts = []; start = dt.date.fromisoformat(d)
    for k in range(0, DAYS + 1, 25):                                   # the chain call takes at most ~30 days a request
        a, b = start + dt.timedelta(days=k), min(start + dt.timedelta(days=k + 24), start + dt.timedelta(days=DAYS))
        for t in range(5):
            ret, ch = q.get_option_chain(code="US..SPX", start=a.isoformat(), end=b.isoformat())
            if ret == RET_OK: parts.append(ch); break
            log(f"chain {a}..{b} try {t + 1}: {ch}"); time.sleep(10)
        time.sleep(1)
    if not parts: return None, None
    import pandas as pd
    ch = pd.concat(parts).drop_duplicates("code"); ch = ch[(ch.strike_price >= G * (1 - PRE)) & (ch.strike_price <= G * (1 + PRE))]
    info = ch.set_index("code"); codes = list(ch.code); raw = []; now = dt.datetime.now(NY).strftime("%Y-%m-%d %H:%M:%S")
    for i in range(0, len(codes), 400):                                # moomoo: at most 400 codes a snapshot, 60 snapshots per 30 s
        for t in range(3):
            ret, o = q.get_market_snapshot(codes[i:i + 400])
            if ret == RET_OK: break
            log(f"snapshot batch {i} try {t + 1}: {o}"); time.sleep(5 * (t + 1))
        if ret != RET_OK: continue
        for r in o.itertuples():
            raw.append([str(info.at[r.code, "strike_time"])[:10], info.at[r.code, "option_settlement_mode"], info.at[r.code, "option_type"],
                        float(info.at[r.code, "strike_price"]), float(r.bid_price), float(r.ask_price), r])
        time.sleep(1.0)
    S, e = parity_spot(raw)
    if S is None: log(f"no parity level from {len(raw)} options (10 x SPY {G:.1f})"); return None, None
    log(f"SPX by parity on {e}: {S:.2f} (10 x SPY {G:.1f}); {len(raw)} options snapshotted of {len(codes)} asked")
    rows = []
    for exp, settle, typ, K, bid, ask, r in raw:
        if not S * (1 - BAND) <= K <= S * (1 + BAND): continue
        m = re.match(r"US\.([A-Z]+)\d", r.code)
        rows.append([now, round(S, 2), r.code, m.group(1) if m else "", settle, exp, typ, K,
                     getattr(r, "option_open_interest", ""), getattr(r, "option_implied_volatility", ""), getattr(r, "option_delta", ""),
                     getattr(r, "option_gamma", ""), bid, ask])
    return S, rows


def store(outd, day, rows):
    os.makedirs(outd, exist_ok=True); path = os.path.join(outd, f"{day}_SPX_chain.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(COLS); w.writerows(rows)
    return path


def main(mode):
    from moomoo import OpenQuoteContext, RET_OK
    q = OpenQuoteContext(host="127.0.0.1", port=11111)
    try:
        if mode == "now":
            t0 = time.time(); d = dt.datetime.now(NY).strftime("%Y-%m-%d"); S, rows = grab(q, RET_OK, d)
            if not rows: log("now: nothing stored"); return
            path = store(TESTD, d, rows)
            log(f"now: {len(rows)} options at SPX {S:.2f}, expiries {len(set(r[5] for r in rows))}, {time.time() - t0:.0f} s, test file {path}"); return
        log("SPX chain OI recorder started (read-only quotes)")
        while True:
            now = dt.datetime.now(NY)
            if now.weekday() >= 5: log("weekend: exiting"); return
            m = now.hour * 60 + now.minute
            if m >= 9 * 60 + 40:
                if m > 11 * 60: log("past 11:00 NY without a snapshot: exiting"); return
                S, rows = grab(q, RET_OK, now.strftime("%Y-%m-%d"))
                if rows:
                    store(OUTD, f"{now:%Y-%m-%d}", rows); log(f"stored {len(rows)} options at SPX {S:.2f}"); return
                time.sleep(60); continue
            time.sleep(20)
    finally:
        q.close()


if __name__ == "__main__":
    main("now" if "--now" in sys.argv else "day")
