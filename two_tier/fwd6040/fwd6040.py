"""Forward PAPER record for the 60/40 rebalancing option trade (PREREG_2026-11-19_forward-6040.md).

Runs on train2 from cron after the US close. Paper only: no broker, no orders, no keys. Data: CBOE delayed option
chains (SPY, TLT) and Yahoo daily closes + dividends. Acts only between 16:05 and 16:25 ET on a US trading day
(or with --force, which writes to the *_test files). Standard library only.
"""
import csv
import gzip
import json
import math
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
BASE = Path.home() / "fwd6040"
FORCE = "--force" in sys.argv
SFX = "_test" if (FORCE or "--test-e1" in sys.argv) else ""
SD_T, SD_C = 0.00385, 0.01014            # fixed: 2016-2017 SDs from the backtest
DELTAS = [round(0.001 * i, 3) for i in range(26)]  # 0.0% .. 2.5%
WARM_START = "2025-11-03"
HOLIDAYS = {  # NYSE full-day closures
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07",
    "2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
    "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"}
# Scheduled 2-day FOMC rate-decision meetings w/ 14:00 ET statement + 14:30 press conference (PREREG_2026-11-19_forward-e1-fomc.md)
FOMC_DATES = {
    "2026-12-09", "2027-01-27", "2027-03-17", "2027-04-28", "2027-06-09", "2027-07-28", "2027-09-15", "2027-11-17"}
UA = {"User-Agent": "Mozilla/5.0"}


def log(msg):
    BASE.mkdir(exist_ok=True)
    with open(BASE / f"fwd{SFX}.log", "a") as f:
        f.write(f"{datetime.now(ET):%Y-%m-%d %H:%M:%S} ET  {msg}\n")


def get(url, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001
            err = e; time.sleep(10 * (k + 1))
    raise RuntimeError(f"fetch failed {url}: {err}")


def trading_day(d):
    return d.weekday() < 5 and d.isoformat() not in HOLIDAYS


def month_trading_days(d):
    x = date(d.year, d.month, 1); out = []
    while x.month == d.month:
        if trading_day(x):
            out.append(x.isoformat())
        x += timedelta(days=1)
    return out


def yahoo_daily(sym, today):
    p1 = int(datetime(2025, 10, 1, tzinfo=ET).timestamp()); p2 = int(datetime.now(ET).timestamp())
    j = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval=1d&events=div"))
    r = j["chart"]["result"][0]; ts = r["timestamp"]; cl = r["indicators"]["quote"][0]["close"]
    closes = {datetime.fromtimestamp(t, ET).date().isoformat(): c for t, c in zip(ts, cl) if c is not None}
    divs = {datetime.fromtimestamp(int(t), ET).date().isoformat(): v["amount"] for t, v in r.get("events", {}).get("dividends", {}).items()}
    closes = {k: v for k, v in closes.items() if k < today}  # completed days only
    return closes, divs


def drift(w, rs, rb):
    return w * (1 + rs) / (w * (1 + rs) + (1 - w) * (1 + rb))


def signals(today, S_now, B_now):
    sc, sdv = yahoo_daily("SPY", today); bc, bdv = yahoo_daily("TLT", today)
    days = sorted(d for d in set(sc) & set(bc) if d >= WARM_START)
    month_end = {days[i] for i in range(len(days)) if i + 1 == len(days) or days[i + 1][:7] != days[i][:7]}
    month_end.discard(days[-1])  # yesterday is a month end only if today is in a new month
    if days[-1][:7] != today[:7]:
        month_end.add(days[-1])
    wC = 0.6; wT = [0.6] * len(DELTAS)
    for i in range(1, len(days)):
        d, p = days[i], days[i - 1]
        rs = (sc[d] + sdv.get(d, 0.0)) / sc[p] - 1; rb = (bc[d] + bdv.get(d, 0.0)) / bc[p] - 1
        wC = drift(wC, rs, rb); wT = [drift(w, rs, rb) for w in wT]
        if d in month_end:
            wC = 0.6
        wT = [0.6 if abs(w - 0.6) >= dl else w for w, dl in zip(wT, DELTAS)]
    p = days[-1]
    rs = (S_now + sdv.get(today, 0.0)) / sc[p] - 1; rb = (B_now + bdv.get(today, 0.0)) / bc[p] - 1
    cal = drift(wC, rs, rb) - 0.6; thr = sum(drift(w, rs, rb) - 0.6 for w in wT) / len(wT)
    wk4 = today in month_trading_days(date.fromisoformat(today))[-5:]
    zT, zC = thr / SD_T, cal / SD_C
    return dict(prev_day=p, prev_spy_close=sc[p], prev_tlt_close=bc[p], div_spy_today=sdv.get(today, 0.0), div_tlt_today=bdv.get(today, 0.0),
                thr=thr, cal=cal, zT=zT, zC=zC, week4=int(wk4), s=zT + (zC if wk4 else 0.0), n_hist_days=len(days))


def parse(sym):  # SPY261119C00730000
    root = sym[:-15]; ymd = sym[-15:-9]; cp = sym[-9]; k = int(sym[-8:]) / 1000
    return root, f"20{ymd[:2]}-{ymd[2:4]}-{ymd[4:]}", cp, k


def gamma(S, K, tau, iv):
    iv = min(max(iv, 0.03), 3.0); tau = max(tau, 5 / (60 * 24 * 365)); sq = iv * math.sqrt(tau)
    d1 = (math.log(S / K) + 0.5 * iv * iv * tau) / sq
    return math.exp(-0.5 * d1 * d1) / (math.sqrt(2 * math.pi) * S * sq)


def gex_open(opts, today, S_open, iv_prev):
    net = 0.0; n = fb = 0; td = date.fromisoformat(today)
    for o in opts:
        root, exp, cp, K = parse(o["option"])
        if root != "SPY" or exp < today:
            continue
        dte = (date.fromisoformat(exp) - td).days; oi = o.get("open_interest") or 0
        if dte > 60 or oi <= 0 or abs(K / S_open - 1) >= 0.10:
            continue
        iv = iv_prev.get(o["option"])
        if iv is None:
            iv = o.get("iv"); fb += 1
        if not iv:
            continue
        tau = (dte + (960 - 570) / 1440) / 365
        net += gamma(S_open, K, tau, iv) * oi * 100 * S_open * S_open * 0.01 / 1e9 * (1 if cp == "C" else -1); n += 1
    return net, n, fb


def append(path, row):
    new = not path.exists()
    with open(path, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(row)); new and w.writeheader(); w.writerow(row)


def main():
    now = datetime.now(ET); today = now.date().isoformat()
    if not FORCE and not (trading_day(now.date()) and (16 * 60 + 5) <= now.hour * 60 + now.minute <= (16 * 60 + 25)):
        return
    if (BASE / f"done_{today}{SFX}").exists():
        return
    raw = {s: get(f"https://cdn.cboe.com/api/global/delayed_quotes/options/{s}.json") for s in ("SPY", "TLT")}
    (BASE / "raw").mkdir(parents=True, exist_ok=True)
    for s, b in raw.items():
        (BASE / "raw" / f"{today}_{s}{SFX}.json.gz").write_bytes(gzip.compress(b))
    spy = json.loads(raw["SPY"]); tlt = json.loads(raw["TLT"]); d = spy["data"]; opts = d["options"]
    if not str(d.get("last_trade_time", "")).startswith(today):
        log(f"SPY feed not from today ({d.get('last_trade_time')}); stop"); return
    S_now, B_now, S_open = float(d["current_price"]), float(tlt["data"]["current_price"]), float(d["open"])
    q = {o["option"]: o for o in opts}
    ivp_path = BASE / f"iv_prev{SFX}.json"; iv_prev = json.loads(ivp_path.read_text()) if ivp_path.exists() else {}
    net, n_ct, fb = gex_open(opts, today, S_open, iv_prev)
    sig = signals(today, S_now, B_now); sig_div_today = sig["div_spy_today"]
    srow = dict(day=today, feed_ts=spy.get("timestamp"), spy_last_trade=d.get("last_trade_time"), S_now=S_now, B_now=B_now, S_open=S_open,
                **{k: (round(v, 6) if isinstance(v, float) else v) for k, v in sig.items()}, gx_net_open=round(net, 4), short_gamma=int(net < 0),
                gx_contracts=n_ct, gx_iv_fallbacks=fb)
    append(BASE / f"signals{SFX}.csv", srow)

    # resolve trades opened on the previous trading day
    tp = BASE / f"trades{SFX}.csv"
    if tp.exists():
        rows = list(csv.DictReader(open(tp)))
        changed = False
        for r in rows:
            if r["status"] != "open" or r["entry_day"] >= today:
                continue
            out = {}
            for leg in ("C", "P"):
                sym = r[f"sym_{leg}"]; K = float(r["K"]); iv_ = max(S_now - K, 0.0) if leg == "C" else max(K - S_now, 0.0)
                o = q.get(sym)
                bid = max(float(o["bid"]), iv_) if o and o.get("bid") is not None else iv_
                last = max(float(o["last_trade_price"]), iv_) if o and o.get("last_trade_price") else iv_
                out[f"exit_bid_{leg}"] = bid; out[f"exit_last_{leg}"] = last; out[f"exit_found_{leg}"] = int(o is not None)
            r.update({k: str(v) for k, v in out.items()}); r["exit_day"] = today; r["exit_S"] = str(S_now); r["status"] = "closed"
            for leg in ("C", "P"):
                ea, el = float(r[f"entry_ask_{leg}"]), float(r[f"entry_last_{leg}"])
                xb, xl = out[f"exit_bid_{leg}"], out[f"exit_last_{leg}"]
                r[f"usd_quote_{leg}"] = str(round(((xb * 100 - 0.65) if xb >= 0.05 else 0.0) - (ea * 100 + 0.65), 2))
                r[f"usd_last_{leg}"] = str(round((((xl - 0.01) * 100 - 0.65) if xl >= 0.05 else 0.0) - ((el + 0.01) * 100 + 0.65), 2))
            r["usd_quote"] = r[f"usd_quote_{r['side']}"]; r["usd_last"] = r[f"usd_last_{r['side']}"]
            # L-stock: SPY position in the trade direction, dividends added back
            sgn = 1.0 if r["side"] == "C" else -1.0; S0 = float(r["entry_S"])
            stock_bp = sgn * ((S_now + sig_div_today) / S0 - 1) * 1e4
            r["stock_bp"] = str(round(stock_bp, 3)); r["stock_usd100"] = str(round(stock_bp / 1e4 * S0 * 100, 2))
            # L-spread: $5 debit vertical
            K = float(r["K"]); side = r["side"]; Kw = K + 5 if side == "C" else K - 5
            def intr(k, leg): return max(S_now - k, 0.0) if leg == "C" else max(k - S_now, 0.0)
            ol, os_ = q.get(r["sym_long"]), q.get(r["sym_short"])
            xl = max(float(ol["bid"]), intr(K, side)) if ol and ol.get("bid") is not None else intr(K, side)
            xs = max(float(os_["ask"]), intr(Kw, side)) if os_ and os_.get("ask") else intr(Kw, side)
            if r.get("sym_longexp"):
                o10 = q.get(r["sym_longexp"]); iv10 = intr(K, side)
                b10 = max(float(o10["bid"]), iv10) if o10 and o10.get("bid") is not None else iv10
                r["longexp_exit_bid"] = str(b10)
                r["usd_longexp"] = str(round(((b10 * 100 - 0.65) if b10 >= 0.05 else 0.0) - (float(r["longexp_ask"]) * 100 + 0.65), 2))
            if r.get("spread_debit"):
                debit = float(r["spread_debit"])
                r["spread_exit_value"] = str(round(xl - xs, 4))
                r["usd_spread"] = str(round((xl - xs - debit) * 100 - 4 * 0.65, 2))
            changed = True
        if changed:
            with open(tp, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

    # new paper trade
    if abs(sig["s"]) >= 1:
        exps = sorted({parse(o["option"])[1] for o in opts if parse(o["option"])[0] == "SPY" and parse(o["option"])[1] > today})
        e = exps[0]; K = float(round(S_now)); yymmdd = e[2:4] + e[5:7] + e[8:10]
        sym = {leg: f"SPY{yymmdd}{leg}{int(round(K * 1000)):08d}" for leg in ("C", "P")}
        if all(s_ in q and q[s_].get("ask") for s_ in sym.values()):
            row = dict(entry_day=today, status="open", side="P" if sig["s"] >= 1 else "C", s=round(sig["s"], 3), short_gamma=int(net < 0),
                       rule="R2" if net < 0 else "R1", expiry=e, K=K, entry_S=S_now, sym_C=sym["C"], sym_P=sym["P"])
            for leg in ("C", "P"):
                o = q[sym[leg]]
                row.update({f"entry_bid_{leg}": o["bid"], f"entry_ask_{leg}": o["ask"], f"entry_last_{leg}": o.get("last_trade_price") or o["ask"],
                            f"entry_iv_{leg}": o.get("iv")})
            side = row["side"]
            def bdays(a, b):
                x, n = date.fromisoformat(a), 0
                while x < date.fromisoformat(b):
                    x += timedelta(days=1); n += trading_day(x)
                return n
            e10 = next((x for x in exps if 6 <= bdays(today, x) <= 10), "")
            o10 = q.get(f"SPY{e10[2:4]}{e10[5:7]}{e10[8:10]}{side}{int(round(K * 1000)):08d}") if e10 else None
            if o10 and o10.get("ask"):
                row.update(expiry_long=e10, sym_longexp=o10["option"], longexp_bid=o10["bid"], longexp_ask=o10["ask"], longexp_bdays=bdays(today, e10))
            else:
                row.update(expiry_long=e10, sym_longexp="", longexp_bid="", longexp_ask="", longexp_bdays="")
            Kw = K + 5 if side == "C" else K - 5
            sym_l = sym[side]; sym_s = f"SPY{yymmdd}{side}{int(round(Kw * 1000)):08d}"
            ol, os_ = q.get(sym_l), q.get(sym_s)
            if os_ and os_.get("bid") is not None and ol.get("ask"):
                row.update(sym_long=sym_l, sym_short=sym_s, short_bid=os_["bid"], short_ask=os_.get("ask"),
                           spread_debit=round(float(ol["ask"]) - float(os_["bid"]), 4))
            else:
                row.update(sym_long=sym_l, sym_short=sym_s, short_bid="", short_ask="", spread_debit="")
            cols = ["exit_day", "exit_S", "exit_bid_C", "exit_last_C", "exit_found_C", "exit_bid_P", "exit_last_P", "exit_found_P",
                    "usd_quote_C", "usd_last_C", "usd_quote_P", "usd_last_P", "usd_quote", "usd_last",
                    "stock_bp", "stock_usd100", "spread_exit_value", "usd_spread", "longexp_exit_bid", "usd_longexp"]
            row.update({c: "" for c in cols})
            if tp.exists():
                rows = list(csv.DictReader(open(tp))) + [{k: str(v) for k, v in row.items()}]
                with open(tp, "w", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=list(row)); w.writeheader(); w.writerows(rows)
            else:
                append(tp, row)
        else:
            log(f"no quotes for {sym}; no trade")
    ivp_path.write_text(json.dumps({o["option"]: o.get("iv") for o in opts if o.get("iv")}))
    if today in FOMC_DATES:
        try:
            record_e1_fomc(today)
        except Exception as ex:  # noqa: BLE001
            log(f"E1 ERROR {type(ex).__name__}: {ex}")
    (BASE / f"done_{today}{SFX}").write_text("ok")
    log(f"ok s {sig['s']:+.3f} (zT {sig['zT']:+.2f} zC {sig['zC']:+.2f} wk4 {sig['week4']}) gx {net:+.3f} short {int(net < 0)} S {S_now}")


def record_e1_fomc(today, test_only=False):
    raw_1m = get("https://query1.finance.yahoo.com/v8/finance/chart/SPY?range=5d&interval=1m")
    (BASE / "raw").mkdir(parents=True, exist_ok=True)
    (BASE / "raw" / f"{today}_SPY_1m{SFX}.json.gz").write_bytes(gzip.compress(raw_1m))
    r = json.loads(raw_1m)["chart"]["result"][0]
    ts = r["timestamp"]; q1 = r["indicators"]["quote"][0]
    by_day = {}
    for t, o, c in zip(ts, q1["open"], q1["close"]):
        if o is None or c is None:
            continue
        dt_et = datetime.fromtimestamp(t, ET)
        m = dt_et.hour * 60 + dt_et.minute
        if 570 <= m < 960:
            by_day.setdefault(dt_et.date().isoformat(), {})[m] = (float(o), float(c))
    target_day = today if today in by_day else (max(by_day) if test_only and by_day else today)
    bars = by_day.get(target_day, {})
    def px_at(hhmm):
        for off in (1, 2, 3):
            if (hhmm - off) in bars:
                return bars[hhmm - off][1]
        return None
    p1359, p1429, p1520 = px_at(13 * 60 + 59), px_at(14 * 60 + 29), px_at(15 * 60 + 20)
    o1429 = bars.get(14 * 60 + 29, (None,))[0]; o1520 = bars.get(15 * 60 + 20, (None,))[0]
    late = [m for m in bars if m >= 955]
    p1600 = bars[max(late)][1] if late else None
    if None in (p1359, p1429, p1520, o1429, o1520, p1600):
        log(f"E1 {target_day}: missing bars ({len(bars)} RTH bars)"); return
    stmt_ret = p1429 / p1359 - 1.0
    sgn = -1 if stmt_ret > 0 else (1 if stmt_ret < 0 else 0)
    ret_bp = sgn * (p1520 / p1429 - 1.0) * 1e4
    exec_bp = sgn * (o1520 / o1429 - 1.0) * 1e4
    close_bp = sgn * (p1600 / p1429 - 1.0) * 1e4
    ep = BASE / f"e1_fomc{SFX}.csv"
    if ep.exists() and any(rw.get("day") == target_day for rw in csv.DictReader(open(ep))):
        log(f"E1 {target_day}: already logged"); return
    row = dict(day=target_day, n_rth_bars=len(bars), p_1359=round(p1359, 4), p_1429=round(p1429, 4),
               o_1429=round(o1429, 4), p_1520=round(p1520, 4), o_1520=round(o1520, 4), p_1600=round(p1600, 4),
               stmt_bp=round(stmt_ret * 1e4, 2), dir=sgn, ret_bp=round(ret_bp, 2), exec_bp=round(exec_bp, 2),
               close_bp=round(close_bp, 2), usd_2000=round(2000.0 * ret_bp / 1e4, 2),
               mes_net_usd=round((ret_bp / 1e4 * p1429 * 10.0 * 5.0) - 3.74, 2))
    append(ep, row)
    log(f"E1 {target_day}: stmt {stmt_ret * 1e4:+.1f}bp -> dir {sgn:+d} | 14:29->15:20 {ret_bp:+.1f}bp (open {exec_bp:+.1f}bp) | close {close_bp:+.1f}bp | $2k {row['usd_2000']:+.2f}")


if __name__ == "__main__":
    try:
        if "--test-e1" in sys.argv:
            record_e1_fomc(datetime.now(ET).date().isoformat(), test_only=True)
        else:
            main()
    except Exception as ex:  # noqa: BLE001
        log(f"ERROR {type(ex).__name__}: {ex}"); raise
