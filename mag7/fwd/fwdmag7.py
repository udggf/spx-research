"""Mag 7 forward PAPER record (PREREG_2026-11-19_forward-mag7.md). Runs on train2 from cron; acts only 16:00-16:20 ET on
a US trading day (or with --force, writing *_test files). Paper only: no broker, no orders, no keys. Standard library.
Lines: R = pre-earnings run-up straddle (judged), O = ordinary-day straddle (information)."""
import csv
import gzip
import json
import sys
import time
import urllib.request
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

ET = ZoneInfo("America/New_York")
BASE = Path.home() / "fwdmag7"
FORCE = "--force" in sys.argv
SFX = "_test" if FORCE else ""
SYMS = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA"]
FEE = 0.65
HOLIDAYS = {
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07",
    "2026-11-26", "2026-12-25", "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18",
    "2027-07-05", "2027-09-06", "2027-11-25", "2027-12-24"}
UA = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
COLS = ["line", "symbol", "entry_day", "event_day", "expiry", "K", "entry_S", "c_bid", "c_ask", "c_last", "p_bid", "p_ask", "p_last",
        "status", "exit_day", "exit_S", "x_c_bid", "x_p_bid", "x_c_last", "x_p_last", "usd_quote", "ret_quote", "usd_last", "ret_last",
        "exp_status", "exp_close", "usd_exp", "ret_exp", "event_before_expiry", "note"]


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


def td(d):
    return d.weekday() < 5 and d.isoformat() not in HOLIDAYS


def add_td(d, n):
    x, k = date.fromisoformat(d), 0
    step = 1 if n >= 0 else -1
    while k < abs(n):
        x += timedelta(days=step); k += td(x)
    return x.isoformat()


def calendar(today):
    """Upcoming Mag 7 release dates from the Nasdaq public calendar (next 21 calendar days)."""
    out = {}
    t = date.fromisoformat(today)
    for k in range(0, 22):
        d = (t + timedelta(days=k)).isoformat()
        try:
            rows = (json.loads(get(f"https://api.nasdaq.com/api/calendar/earnings?date={d}")).get("data") or {}).get("rows") or []
        except Exception as e:  # noqa: BLE001
            log(f"calendar {d} failed: {e}"); continue
        for r in rows:
            s = r.get("symbol")
            if s in SYMS and s not in out:
                when = r.get("time", "")
                event_day = add_td(d, -1) if when == "time-pre-market" else d
                out[s] = dict(release=d, when=when, event_day=event_day)
        time.sleep(0.3)
    return out


def parse(opt):
    return opt[:-15], f"20{opt[-15:-13]}-{opt[-13:-11]}-{opt[-11:-9]}", opt[-9], int(opt[-8:]) / 1000


def yahoo_close(sym, d):
    p1 = int(datetime.fromisoformat(d).replace(tzinfo=ET).timestamp()) - 86400 * 5; p2 = p1 + 86400 * 10
    r = json.loads(get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?period1={p1}&period2={p2}&interval=1d"))["chart"]["result"][0]
    for t_, c in zip(r["timestamp"], r["indicators"]["quote"][0]["close"]):
        if datetime.fromtimestamp(t_, ET).date().isoformat() == d and c is not None:
            return float(c)
    return None


def usd(entry_ask_c, entry_ask_p, x_c, x_p):
    proceeds = sum((x * 100 - FEE) if x >= 0.05 else 0.0 for x in (x_c, x_p))
    cost = (entry_ask_c + entry_ask_p) * 100 + 2 * FEE
    return proceeds - cost, (proceeds - cost) / cost


def main():
    now = datetime.now(ET); today = now.date().isoformat()
    if not FORCE and not (td(now.date()) and 16 * 60 <= now.hour * 60 + now.minute <= 16 * 60 + 20):
        return
    if (BASE / f"done_{today}{SFX}").exists():
        return
    (BASE / "raw").mkdir(parents=True, exist_ok=True)
    chains, S = {}, {}
    for s in SYMS:
        b = get(f"https://cdn.cboe.com/api/global/delayed_quotes/options/{s}.json")
        (BASE / "raw" / f"{today}_{s}{SFX}.json.gz").write_bytes(gzip.compress(b))
        j = json.loads(b)["data"]
        if not str(j.get("last_trade_time", "")).startswith(today):
            log(f"{s} feed not from today ({j.get('last_trade_time')})"); continue
        chains[s] = {o["option"]: o for o in j["options"]}; S[s] = float(j["current_price"])
    cal = calendar(today)
    (BASE / f"calendar{SFX}.jsonl").open("a").write(json.dumps({"fetched": today, "cal": cal}) + "\n")

    pp = BASE / f"positions{SFX}.csv"
    rows = list(csv.DictReader(open(pp))) if pp.exists() else []
    # --- exits
    for r in rows:
        s = r["symbol"]
        if r["status"] == "open" and s in chains and r["entry_day"] < today:
            due = r["line"] == "O" or (r["line"] == "R" and (s not in cal or today >= cal[s]["event_day"]))
            if r["line"] == "R" and s in cal and cal[s]["event_day"] != r["event_day"]:
                r["note"] = (r["note"] + f"; event moved to {cal[s]['event_day']}").strip("; ")
                r["event_day"] = cal[s]["event_day"]; due = today >= r["event_day"]
            if due:
                K = float(r["K"]); q = chains[s]; xs = {}
                for leg in ("C", "P"):
                    sym_ = f"{s}{r['expiry'][2:4]}{r['expiry'][5:7]}{r['expiry'][8:10]}{leg}{int(round(K * 1000)):08d}"
                    iv = max(S[s] - K, 0.0) if leg == "C" else max(K - S[s], 0.0); o = q.get(sym_)
                    xs[f"x_{leg.lower()}_bid"] = max(float(o["bid"]), iv) if o and o.get("bid") is not None else iv
                    xs[f"x_{leg.lower()}_last"] = max(float(o["last_trade_price"]), iv) if o and o.get("last_trade_price") else iv
                u, rt = usd(float(r["c_ask"]), float(r["p_ask"]), xs["x_c_bid"], xs["x_p_bid"])
                ul, rl = usd(float(r["c_last"]) + 0.01, float(r["p_last"]) + 0.01, xs["x_c_last"] - 0.01, xs["x_p_last"] - 0.01)
                r.update({k: str(round(v, 4)) for k, v in xs.items()}); r.update(status="closed", exit_day=today, exit_S=str(S[s]),
                                                                                   usd_quote=str(round(u, 2)), ret_quote=str(round(rt, 4)),
                                                                                   usd_last=str(round(ul, 2)), ret_last=str(round(rl, 4)))
        if r["line"] == "O" and r["exp_status"] == "pending" and today > r["expiry"]:
            c = yahoo_close(s, r["expiry"])
            if c is not None:
                K = float(r["K"]); u, rt = usd(float(r["c_ask"]), float(r["p_ask"]), max(c - K, 0.0), max(K - c, 0.0))
                r.update(exp_status="done", exp_close=str(c), usd_exp=str(round(u, 2)), ret_exp=str(round(rt, 4)))
    # --- entries
    held_R = {r["symbol"] for r in rows if r["line"] == "R" and r["status"] == "open"}
    for s in SYMS:
        if s not in chains:
            continue
        q = chains[s]; ev = cal.get(s); exps = sorted({parse(k)[1] for k in q if parse(k)[0] == s and parse(k)[1] > today})
        lines = []
        if ev and add_td(today, 3) == ev["event_day"] and s not in held_R:
            e_r = next((x for x in exps if x > ev["event_day"]), None)
            if e_r:
                lines.append(("R", e_r, ev["event_day"]))
        if not (ev and ev["event_day"] == today):
            e_o = next((x for x in exps if add_td(today, 1) <= x), None)
            if e_o:
                lines.append(("O", e_o, ""))
        for line, e, evd in lines:
            strikes = sorted({parse(k)[3] for k in q if parse(k)[1] == e})
            K = min(strikes, key=lambda k: abs(k - S[s])); yy = f"{e[2:4]}{e[5:7]}{e[8:10]}"
            c, p = q.get(f"{s}{yy}C{int(round(K * 1000)):08d}"), q.get(f"{s}{yy}P{int(round(K * 1000)):08d}")
            if not (c and p and c.get("ask") and p.get("ask")):
                log(f"{s} {line}: no quotes for K {K} {e}"); continue
            row = {k: "" for k in COLS}
            row.update(line=line, symbol=s, entry_day=today, event_day=evd, expiry=e, K=str(K), entry_S=str(S[s]),
                       c_bid=str(c["bid"]), c_ask=str(c["ask"]), c_last=str(c.get("last_trade_price") or c["ask"]),
                       p_bid=str(p["bid"]), p_ask=str(p["ask"]), p_last=str(p.get("last_trade_price") or p["ask"]), status="open",
                       exp_status="pending" if line == "O" else "",
                       event_before_expiry=str(int(bool(ev and today <= ev["event_day"] < e))) if line == "O" else "")
            rows.append(row)
    with open(pp, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
    (BASE / f"done_{today}{SFX}").write_text("ok")
    log(f"ok symbols {len(chains)}, calendar {cal}, open positions {sum(r['status'] == 'open' for r in rows)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:  # noqa: BLE001
        log(f"ERROR {type(ex).__name__}: {ex}"); raise
