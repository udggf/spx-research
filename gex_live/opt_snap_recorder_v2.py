"""Forward record v2 for the gamma rules (PREREG_2026-12-09_forward-gamma-gate-record_v3.md). Read-only moomoo quotes, no orders.
v2 over v1: also the next three expiries (1-3 trading days out), 8 strikes each side; delta / IV / gamma / open interest per option;
the chain request is retried. At each decision time (NY) stores SPY's price and every listed option in range; after the close the day's
SPY 1-minute and daily bars.
  rec/optsnap2/<date>_SPY_snap.csv : recv_ny, slot, spy, code, expiry, type, strike, bid, ask, last, delta, iv, gamma, oi
  rec/optsnap2/<date>_SPY_1m.csv, rec/optsnap2/SPY_daily.csv
modes: --day (wait for today's session, snapshot every slot, store bars after the close, exit) | --check (one snapshot now, nothing kept)
"""
import csv, datetime as dt, os, sys, time
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__)); NY = ZoneInfo("America/New_York"); OUTD = os.path.join(HERE, "rec", "optsnap2"); os.makedirs(OUTD, exist_ok=True)
LOG = os.path.join(HERE, "opt_snap_recorder_v2.log"); W0, W1 = 6, 8; NEXP = 3
HALF = {"2026-11-27", "2026-12-24", "2027-11-26", "2027-12-24"}
SLOTS = [(10, 30), (11, 30), (12, 30), (13, 30), (14, 30), (15, 30), (15, 55)]; SLOTS_HALF = [(10, 30), (11, 30), (12, 30), (12, 55)]
COLS = ["recv_ny", "slot", "spy", "code", "expiry", "type", "strike", "bid", "ask", "last", "delta", "iv", "gamma", "oi"]


def log(m):
    s = f"{dt.datetime.now(dt.timezone.utc):%Y-%m-%d %H:%M:%S}Z {m}"; print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")


def get_chain(q, RET_OK, d):
    end = (dt.date.fromisoformat(d) + dt.timedelta(days=10)).isoformat()
    for k in range(5):
        ret, ch = q.get_option_chain(code="US.SPY", start=d, end=end)
        if ret == RET_OK and len(ch):
            ch = ch.copy(); ch["exp"] = ch.strike_time.astype(str).str[:10]
            exps = sorted(e for e in ch.exp.unique() if e >= d)
            keep = ([d] if d in exps else []) + [e for e in exps if e > d][:NEXP]
            return ch[ch.exp.isin(keep)], keep
        log(f"chain try {k + 1} failed: {ch}"); time.sleep(10)
    return None, []


def snapshot(q, RET_OK, chain, d, slot, path):
    ret, s = q.get_market_snapshot(["US.SPY"])
    if ret != RET_OK or not len(s): log(f"{slot}: SPY snapshot failed: {s}"); return False
    S = float(s.last_price.iloc[0]); k0 = round(S)
    w = chain[((chain.exp == d) & (abs(chain.strike_price - k0) <= W0)) | ((chain.exp != d) & (abs(chain.strike_price - k0) <= W1))]
    codes = list(w.code); info = w.set_index("code"); rows = []
    for i in range(0, len(codes), 300):
        ret, o = q.get_market_snapshot(codes[i:i + 300])
        if ret != RET_OK: log(f"{slot}: option snapshot failed: {o}"); return False
        now = dt.datetime.now(NY).strftime("%Y-%m-%d %H:%M:%S")
        for r in o.itertuples():
            rows.append([now, slot, S, r.code, info.at[r.code, "exp"], info.at[r.code, "option_type"], info.at[r.code, "strike_price"], r.bid_price, r.ask_price,
                         r.last_price, getattr(r, "option_delta", ""), getattr(r, "option_implied_volatility", ""), getattr(r, "option_gamma", ""),
                         getattr(r, "option_open_interest", "")])
    if path:
        new = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as f:
            wr = csv.writer(f)
            if new: wr.writerow(COLS)
            wr.writerows(rows)
    log(f"{slot}: SPY {S:.2f}, {len(rows)} options stored ({len(set(r[4] for r in rows))} expiries)" if path else f"check: SPY {S:.2f}, {len(rows)} options, expiries {sorted(set(r[4] for r in rows))}, first {rows[0] if rows else None}")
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
            ch, keep = get_chain(q, RET_OK, d)
            if ch is None: log("check: no chain"); return
            if d not in keep: ch = ch.copy(); ch.loc[ch.exp == keep[0], "exp"] = keep[0]
            snapshot(q, RET_OK, ch, keep[0], "check", None); return
        log("opt snap recorder v2 started (read-only quotes)"); done = set(); chain = None; chain_day = None
        while True:
            now = dt.datetime.now(NY); d = now.strftime("%Y-%m-%d"); m = now.hour * 60 + now.minute
            if now.weekday() >= 5: log("weekend: exiting"); return
            slots = SLOTS_HALF if d in HALF else SLOTS; close_m = 13 * 60 + 5 if d in HALF else 16 * 60 + 5
            if 9 * 60 + 35 <= m < close_m and chain_day != d:
                chain, keep = get_chain(q, RET_OK, d); chain_day = d
                log(f"chain: {0 if chain is None else len(chain)} contracts, expiries {keep}")
            for h, mi in slots:
                key = f"{h:02d}:{mi:02d}"
                if key not in done and h * 60 + mi <= m < h * 60 + mi + 3 and chain is not None and len(chain):
                    if snapshot(q, RET_OK, chain, d, key, os.path.join(OUTD, f"{d}_SPY_snap.csv")): done.add(key)
            if m >= close_m:
                if done: bars(q, RET_OK, KLType, d); log("day done: exiting"); return
                if m >= close_m + 60: log("no slot stored today: exiting"); return
            time.sleep(5)
    finally:
        q.close()


if __name__ == "__main__":
    main("check" if "--check" in sys.argv else "day")
