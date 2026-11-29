"""Real closing quotes for the forward paper call trades (PREREG_2026-11-25_forward-paper-realquotes_v1.md; owner 25 Nov 2026 "Approved pull").
Reads the paper trackers' output (never writes to it), pulls Databento OPRA cbbo-1m closing quotes of each trade's own contract, and writes a
real-quote record beside the formula estimates.

Spend rules
- Every paid request is one symbol, ten minutes, preceded by the free symbol check and the free cost check of the SAME request.
- The cost is written to the ledger (out/spend.json) BEFORE the request is sent and is never refunded.
- Hard cap US$1.00 for the life of the record, US$0.05 a run, US$0.01 a request. A missing or unreadable ledger stops the run.
- After a paid request fails, no further paid request is sent in that run; a (day, contract) that fails on 5 different days is left alone.
- One copy at a time (lock file). A dry run sends only free calls and writes nothing but the log.
train2:  cd ~/fwdQ && ~/mm/venv/bin/python -I fwd_realquotes_v1.py [--dry-run] [--init-ledger]      (first install: once with --init-ledger)
Exit code 0 = clean run; 1 = something failed (see out/real.log and "errors" in out/real_summary.json); 2 = refused to start.
The key comes from DATABENTO_API_KEY or ~/.databento_key (mode 600) and is never printed, logged or written anywhere.
Written 25 Nov 2026; rewritten twice after two multi-reviewer checks (21 + 23 confirmed findings), before its first run."""
import argparse, json, math, os, sys, time
import numpy as np, pandas as pd

HOME = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out")
KEYFILE = os.path.join(HOME, ".databento_key")
DATASET, SCHEMA = "OPRA.PILLAR", "cbbo-1m"
CAP_TOTAL, CAP_RUN, MAX_REQ_USD = 1.00, 0.05, 0.01          # dollars: life of the record / one run / one request
COMM, GO = 0.007, "2026-11-20"                              # commission a share each way; nothing before this date
GIVE_UP, FAIL_GIVE_UP = 3, 5                                # different days with no quote before it is final / with a failed paid request before it is left alone
HALF_DAYS = {"2026-11-27", "2026-12-24", "2027-11-26"}      # 13:00 New York closes (exchange calendar); extend once a year
FEAR_CSV = os.path.join(HOME, "fwdF", "out", "fear_trades.csv"); FEAR_JSON = os.path.join(HOME, "fwdF", "out", "fear_summary.json")
DIP_CSV = os.path.join(HOME, "fwdD", "out", "paper_calls.csv"); DIP_BOOKS = ("SPY v1.1", "SPY v1.2"); DIP_STAKE = 1000.0
V20_CSV = os.path.join(HOME, "fwdV", "out", "v20_trades.csv"); V20_JSON = os.path.join(HOME, "fwdV", "out", "v20_summary.json")      # all-triggers book (26 Nov 2026)
V20_BOOK = {"A": "v2.0 A fear", "B": "v2.0 B deep", "C": "v2.0 C ordinary"}
STATE_FILES = ("contracts.json", "quotes.csv", "no_quote.json", "real_record.csv", "real_summary.json")
NY = "America/New_York"


class SourceBusy(Exception):
    """a tracker file could not be read cleanly (missing, empty or half written): skip this run, change nothing."""


def utc_day():
    return time.strftime("%Y-%m-%d", time.gmtime())


def log(*a):
    s = time.strftime("%Y-%m-%d %H:%M:%S") + " " + " ".join(str(x) for x in a)
    print(s, flush=True)
    with open(os.path.join(OUT, "real.log"), "a") as f:
        f.write(s + "\n")


def refuse(msg):
    log("REFUSED TO START:", msg); sys.exit(2)


def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, default=str); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)


def load_json(path, default):
    if not os.path.exists(path):
        return default
    try:
        return json.load(open(path))
    except Exception as e:
        refuse(f"{os.path.basename(path)} is unreadable ({repr(e)[:80]}): nothing sent; restore or remove it by hand")


def load_key():
    """the key, from the environment or the owner's file. Error messages never contain any part of the value."""
    key = os.environ.get("DATABENTO_API_KEY", "").strip()
    if not key:
        if not os.path.exists(KEYFILE):
            raise RuntimeError("no key file")
        if os.stat(KEYFILE).st_mode & 0o077:
            raise RuntimeError("key file is readable by others; chmod 600")
        try:
            key = open(KEYFILE, "rb").read().decode("ascii").strip()
        except UnicodeError:
            raise RuntimeError("key file is not plain ASCII text (UTF-16 or a byte-order mark?): rewrite it") from None
        if not key:
            raise RuntimeError("key file is empty")
    if not (key.isascii() and key.isprintable() and " " not in key):
        raise RuntimeError("key contains characters that are not plain printable ASCII: rewrite it")
    return key


def occ(K, ex):
    return f"{'SPY':<6s}{ex[2:4]}{ex[5:7]}{ex[8:10]}C{int(round(float(K) * 1000)):08d}"


def _date(v, allow_none=False):
    if v is None or (isinstance(v, float) and math.isnan(v)) or str(v).strip() in ("", "nan", "NaN", "None", "NaT"):
        if allow_none:
            return None
        raise SourceBusy(f"missing date {v!r}")
    ts = pd.to_datetime(str(v), errors="coerce")
    if pd.isna(ts):
        raise SourceBusy(f"bad date {v!r}")
    return ts.strftime("%Y-%m-%d")


def _num(v, allow_none=False):
    try:
        x = float(v)
    except (TypeError, ValueError):
        x = float("nan")
    if not math.isfinite(x):
        if allow_none:
            return None
        raise SourceBusy(f"bad number {v!r}")
    return x


def _csv(path):
    """a tracker csv: missing or 0 bytes = being written (busy); a lone newline = no trades."""
    if not os.path.exists(path):
        raise SourceBusy(f"{path} is missing")
    txt = open(path).read()
    if txt == "":
        raise SourceBusy(f"{path} is empty (being written)")
    if txt.strip() == "":
        return pd.DataFrame()
    import io
    return pd.read_csv(io.StringIO(txt))


def read_trades():
    """paper call trades keyed by (book, entry); a closed row wins over an open one. Raises SourceBusy on anything missing or half written."""
    T = {}
    def put(t):
        k = (t["book"], t["entry"])
        if t["entry"] >= GO and (k not in T or (t["exit"] and not T[k]["exit"])):
            T[k] = t
    try:
        for _, r in _csv(FEAR_CSV).iterrows():
            put(dict(book="fear", entry=_date(r["entry"]), exit=_date(r["exit"]), strike=_num(r["strike"]), expiry=_date(r["expiry"]), est_in=_num(r["prem_in_est"], True),
                     est_out=_num(r["prem_out_est"], True), est_ret=_num(r["call_ret_pct"], True), stake=_num(r["stake"])))
        if not os.path.exists(FEAR_JSON):
            raise SourceBusy(f"{FEAR_JSON} is missing")
        o = (json.load(open(FEAR_JSON)) or {}).get("open")
        if o:
            put(dict(book="fear", entry=_date(o["entry"]), exit=None, strike=_num(o["strike"]), expiry=_date(o["expiry"]), est_in=_num(o.get("prem_in_est"), True), est_out=None,
                     est_ret=None, stake=_num(o["stake"])))
        for _, r in _csv(DIP_CSV).iterrows():
            if str(r["book"]) not in DIP_BOOKS:
                continue
            put(dict(book=str(r["book"]), entry=_date(r["entry"]), exit=_date(r.get("exit"), True), strike=_num(r["strike"]), expiry=_date(r["expiry"]),
                     est_in=_num(r.get("premium_estimate"), True), est_out=None, est_ret=None, stake=DIP_STAKE))
        for _, r in _csv(V20_CSV).iterrows():
            put(dict(book=V20_BOOK[str(r["trigger"])], entry=_date(r["entry"]), exit=_date(r["exit"]), strike=_num(r["strike"]), expiry=_date(r["expiry"]),
                     est_in=_num(r["prem_in_est"], True), est_out=_num(r["prem_out_est"], True), est_ret=_num(r["call_ret_pct"], True), stake=_num(r["stake"])))
        if not os.path.exists(V20_JSON):
            raise SourceBusy(f"{V20_JSON} is missing")
        o = (json.load(open(V20_JSON)) or {}).get("open")
        if o:
            put(dict(book=V20_BOOK[str(o["trigger"])], entry=_date(o["entry"]), exit=None, strike=_num(o["strike"]), expiry=_date(o["expiry"]), est_in=_num(o.get("prem_in_est"), True),
                     est_out=None, est_ret=None, stake=_num(o["stake"])))
    except SourceBusy:
        raise
    except Exception as e:                                                   # truncated csv / json, missing column
        raise SourceBusy(repr(e)[:120])
    return [T[k] for k in sorted(T, key=lambda k: (k[1], k[0]))]


class Budget:
    def __init__(self, path, memory_only=False):
        self.path = None if memory_only else path; self.run = 0.0
        self.d = dict(total_usd=0.0, requests=[]) if memory_only else load_json(path, None)
        if not (isinstance(self.d, dict) and isinstance(self.d.get("requests"), list) and isinstance(self.d.get("total_usd"), (int, float))
                and not isinstance(self.d.get("total_usd"), bool) and math.isfinite(self.d["total_usd"]) and self.d["total_usd"] >= 0):
            refuse("spend ledger is damaged: nothing sent")

    def can(self, c):
        return self.d["total_usd"] + c <= CAP_TOTAL and self.run + c <= CAP_RUN

    def add(self, c, what):
        self.d["total_usd"] = self.d["total_usd"] + c; self.run += c         # full floats: no rounding, so tiny costs still add up
        self.d["requests"].append(dict(at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), usd=c, what=what))
        if self.path:
            save_json(self.path, self.d)


def listed(client, sym, date):
    res = client.symbology.resolve(dataset=DATASET, symbols=[sym], stype_in="raw_symbol", stype_out="instrument_id", start_date=date,
                                   end_date=(pd.Timestamp(date) + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
    return sym in (res.get("result") or {})


def resolve_contract(client, t):
    """fixed search order, listings only (no prices): same strike at later expiries (<= 7 days), then strikes 1..5 away (lower first)."""
    e0 = pd.Timestamp(t["expiry"]); exps = [(e0 + pd.Timedelta(days=k)).strftime("%Y-%m-%d") for k in range(0, 8) if (e0 + pd.Timedelta(days=k)).weekday() < 5]
    for dk in [0] + [s * k for k in range(1, 6) for s in (-1, 1)]:
        for ex in exps:
            sym = occ(t["strike"] + dk, ex)
            if listed(client, sym, t["entry"]):
                return dict(symbol=sym, strike=t["strike"] + dk, expiry=ex, exact=bool(dk == 0 and ex == t["expiry"]))
    return None


def window(day):
    half = day in HALF_DAYS; a, b, c = ("12:55", "13:05", "13:00") if half else ("15:55", "16:05", "16:00")
    f = lambda hm: pd.Timestamp(f"{day} {hm}", tz=NY).tz_convert("UTC")
    return f(a), f(b), f(c), half


def closing_quote(df, close_utc):
    """first valid quote stamped at or after the close, else the last valid one before it."""
    if df is None or not len(df):
        return None
    x = df.reset_index(); ts = pd.to_datetime(x["ts_recv"], utc=True); b, a = x["bid_px_00"].astype(float), x["ask_px_00"].astype(float)
    ok = b.notna() & a.notna() & (a > 0) & (b >= 0) & (b <= a)
    x = x[ok].assign(ts=ts[ok]).sort_values("ts")
    if not len(x):
        return None
    aft = x[x.ts >= close_utc]; r = aft.iloc[0] if len(aft) else x.iloc[-1]
    return dict(stamp=r.ts.tz_convert(NY).strftime("%H:%M"), bid=float(r.bid_px_00), ask=float(r.ask_px_00))


def cnt(d, k):
    return int((d.get(k) or {}).get("n", 0))


def bump(d, k, final=False):
    """count at most one per UTC day; final=True jumps straight to the limit."""
    e = d.get(k) or dict(n=0, last=None); today = utc_day()
    if final:
        e = dict(n=max(GIVE_UP, e["n"]), last=today)
    elif e["last"] != today:
        e = dict(n=e["n"] + 1, last=today)
    d[k] = e; return e["n"]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--dry-run", action="store_true"); ap.add_argument("--init-ledger", action="store_true"); a = ap.parse_args()
    dry = a.dry_run
    os.makedirs(OUT, exist_ok=True)
    import fcntl
    lk = open(os.path.join(OUT, ".lock"), "w")
    try:
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("another copy is running"); sys.exit(2)
    cpath, qpath, npath, spath = (os.path.join(OUT, n) for n in ("contracts.json", "quotes.csv", "no_quote.json", "spend.json"))
    # ---- the ledger comes first: without it nothing is sent
    if os.path.exists(spath):
        B = Budget(spath)
    elif dry:
        log("dry run: no ledger yet (a real first run needs --init-ledger); counting from $0 in memory"); B = Budget(None, memory_only=True)
    else:
        prior = [n for n in STATE_FILES if os.path.exists(os.path.join(OUT, n))]
        if not a.init_ledger or prior:
            refuse("spend ledger missing" + (f" although {prior} exist: restore spend.json by hand" if prior else " (first install only: run once with --init-ledger)"))
        save_json(spath, dict(total_usd=0.0, requests=[])); log("spend ledger created at $0"); B = Budget(spath)
    try:
        trades = read_trades()
    except SourceBusy as e:
        log("tracker files not readable right now (", e, "): run skipped, record left as it was"); sys.exit(1)
    CON = load_json(cpath, {}); ST = load_json(npath, dict(miss={}, fail={})); ST.setdefault("miss", {}); ST.setdefault("fail", {})
    try:
        Q = pd.read_csv(qpath, dtype={"date": str, "symbol": str, "stamp": str}) if os.path.exists(qpath) else pd.DataFrame(columns=["date", "symbol", "stamp", "bid", "ask", "half_day"])
    except Exception as e:
        refuse(f"quotes.csv is unreadable ({repr(e)[:80]}): nothing sent; restore it by hand")
    have = {(r.date, r.symbol) for r in Q.itertuples()}
    missing = sorted(set(CON) - {f"{t['book']}|{t['entry']}" for t in trades})
    errors = []
    if missing:
        log("WARNING: trades already on record are no longer in the tracker files:", ", ".join(missing[:6]))
    if not trades:
        log("no forward call trades in the tracker files; nothing to pull")
        if not dry:
            write_record(trades, CON, Q, B, ST, False, errors, missing)
        return
    try:
        import databento as db
        client = db.Historical(load_key())
        rng = client.metadata.get_dataset_range(dataset=DATASET)
        end_s = ((rng.get("schema") or {}).get(SCHEMA) or {}).get("end") or rng["end"]      # the schema's own end if the reply gives one
        avail_end = pd.Timestamp(end_s)
        if avail_end.tzinfo is None:
            avail_end = avail_end.tz_localize("UTC")
    except Exception as ex_:
        errors.append("start-up: " + repr(ex_)[:160]); log("start-up failed (network, key or data-range call):", repr(ex_)[:160])
        if not dry:
            write_record(trades, CON, Q, B, ST, False, errors, missing)
        sys.exit(1)
    today = pd.Timestamp.now(tz=NY).tz_localize(None).normalize()
    tried = set(); stop = False; paid_down = False

    def add_quote(row):
        nonlocal Q
        Q = pd.concat([Q, pd.DataFrame([row])], ignore_index=True).drop_duplicates(["date", "symbol"], keep="last").sort_values(["symbol", "date"]).reset_index(drop=True)
        with open(qpath + ".tmp", "w", newline="") as f:
            Q.to_csv(f, index=False); f.flush(); os.fsync(f.fileno())
        os.replace(qpath + ".tmp", qpath); have.add((row["date"], row["symbol"]))

    def miss(pair, why, final=False):                                        # no quote for a published day: free cases retry on later days, up to GIVE_UP
        if dry:
            log("dry run: no quote", pair, why, "(not counted)"); return
        n = bump(ST["miss"], pair, final); save_json(npath, ST); log("no quote", pair, why, f"(miss {n} of {GIVE_UP})")

    def fail(pair, why):                                                     # a request that went wrong: counted apart, never turns a trade into 'estimate only'
        if dry:
            log("dry run: failure", pair, why, "(not counted)"); return
        n = bump(ST["fail"], pair); save_json(npath, ST); log("FAILED", pair, why, f"(failure {n} of {FAIL_GIVE_UP})")

    for t in trades:
        key = f"{t['book']}|{t['entry']}"
        if stop or paid_down:
            break
        try:
            c = CON.get(key)
            if c is None or (c.get("symbol") is None and c.get("misses", 0) < GIVE_UP):
                if window(t["entry"])[1] > avail_end:                        # entry day not published yet: choose the contract on a later run
                    log(key, "entry day not published yet; contract chosen on a later run"); continue
                r = resolve_contract(client, t)
                if r is None:
                    if dry:
                        log(key, "dry run: contract not listed within the search (not counted, not saved)"); continue
                    m0, lm = (c or {}).get("misses", 0), (c or {}).get("last_miss"); m = m0 if lm == utc_day() else m0 + 1     # at most one miss per UTC day
                    CON[key] = dict(symbol=None, misses=m, last_miss=utc_day(), requested=dict(strike=t["strike"], expiry=t["expiry"]))
                    log(key, f"contract not listed within the search (miss {m} of {GIVE_UP})" + ("; final: estimate only" if m >= GIVE_UP else ""))
                else:
                    CON[key] = dict(r, requested=dict(strike=t["strike"], expiry=t["expiry"]))
                    log(key, "contract", r["symbol"], "exact" if r["exact"] else "nearest listed", "(dry run: not saved)" if dry else "")
                if not dry:
                    save_json(cpath, CON)
            sym = CON[key].get("symbol")
            if not sym:
                continue
            last = min(pd.Timestamp(t["exit"]) if t["exit"] else today, pd.Timestamp(CON[key]["expiry"]))
            for day in [x.strftime("%Y-%m-%d") for x in pd.bdate_range(t["entry"], last)]:
                pair = f"{day}|{sym}"
                if stop or paid_down:
                    break
                if (day, sym) in have or (day, sym) in tried or cnt(ST["miss"], pair) >= GIVE_UP or cnt(ST["fail"], pair) >= FAIL_GIVE_UP:
                    continue
                s, e, close_utc, half = window(day)
                if e > avail_end:                                            # not published yet (later days are not either)
                    break
                tried.add((day, sym))
                try:                                                         # free calls: a failure here costs nothing and is tried again on a later run
                    if not listed(client, sym, day):
                        miss(pair, "symbol not listed that day (holiday?)"); continue
                    kw = dict(dataset=DATASET, symbols=[sym], schema=SCHEMA, stype_in="raw_symbol", start=s.isoformat(), end=e.isoformat())
                    cost = float(client.metadata.get_cost(**kw))             # free cost check of exactly this request
                except Exception as ex_:
                    errors.append(f"{pair} free check: {repr(ex_)[:120]}"); log(pair, "free symbol / cost check failed:", repr(ex_)[:160]); continue
                if not (math.isfinite(cost) and 0 <= cost <= MAX_REQ_USD):   # a property of this one request: it is not sent, the others go on
                    errors.append(f"{pair} cost {cost}"); fail(pair, f"cost check ${cost} is outside the per-request limit ${MAX_REQ_USD}: not sent"); continue
                if not B.can(cost):
                    log(f"STOP: request ${cost:.6f} not sent (total ${B.d['total_usd']:.6f} of ${CAP_TOTAL}, this run ${B.run:.6f} of ${CAP_RUN})"); stop = True; break
                if dry:
                    log("dry run:", day, sym, "13:00 close" if half else "16:00 close", f"would cost ${cost:.8f}"); continue
                B.add(cost, f"{day} {sym} {'13:00' if half else '16:00'}")      # reserve BEFORE the paid call; never refunded
                paid_down = True                                             # cleared only when this paid step ends cleanly (set first, so no later error can skip it)
                try:
                    df = client.timeseries.get_range(**kw).to_df()
                    q = closing_quote(df, close_utc); nrows = len(df)
                    if q:
                        add_quote(dict(date=day, symbol=sym, stamp=q["stamp"], bid=q["bid"], ask=q["ask"], half_day=half))
                except Exception as ex_:                                     # paid step failed: count it, send nothing more that is paid in this run
                    errors.append(f"{pair} paid step: {repr(ex_)[:120]}"); fail(pair, "download or parse failed (cost already counted) " + repr(ex_)[:120]); break
                if q:
                    log("quote", day, sym, q["stamp"], "bid", q["bid"], "ask", q["ask"])
                elif nrows:
                    miss(pair, f"{nrows} rows, none valid", final=True)        # published rows of a past session do not change: do not buy them again
                else:
                    miss(pair, "no rows in the window" + (" (if this was a half day, add it to HALF_DAYS)" if not half else ""))
                paid_down = False                                            # this paid step and its bookkeeping are complete
        except Exception as ex_:                                             # one trade's error must not lose the others
            errors.append(f"{key}: {repr(ex_)[:160]}"); log(key, "error, trade skipped this run:", repr(ex_)[:200])
    if dry:
        log("dry run finished: nothing paid, nothing saved" + (f"; {len(errors)} errors" if errors else "")); sys.exit(1 if errors else 0)
    write_record(trades, CON, Q, B, ST, stop, errors, missing)
    sys.exit(1 if errors else 0)


def write_record(trades, CON, Q, B, ST, capped, errors, missing):
    qd = {(r.date, r.symbol): r for r in Q.itertuples()}; rows = []
    gone = lambda day, sym: cnt(ST["miss"], f"{day}|{sym}") >= GIVE_UP
    stuck = lambda day, sym: cnt(ST["fail"], f"{day}|{sym}") >= FAIL_GIVE_UP
    blank = dict(entry_bid=None, entry_ask=None, entry_stamp=None, est_vs_real_entry_pct=None, whole_contracts_real=None, exit_day_used=None, exit_bid=None, exit_ask=None,
                 exit_stamp=None, real_ret_pct=None, mark_date=None, mark_bid=None, mark_ret_pct=None, review_ret_pct=None, review_basis=None, status=None)
    for t in trades:
        c = CON.get(f"{t['book']}|{t['entry']}") or {}; sym = c.get("symbol"); rq = c.get("requested") or {}
        changed = bool(rq) and (abs(float(rq["strike"]) - t["strike"]) > 1e-6 or rq["expiry"] != t["expiry"])
        r = dict(book=t["book"], entry=t["entry"], exit=t["exit"], strike_requested=rq.get("strike", t["strike"]), expiry_requested=rq.get("expiry", t["expiry"]),
                 request_changed=changed, symbol=sym, exact_contract=c.get("exact"), stake=t["stake"], est_in=t["est_in"], est_out=t["est_out"], est_ret_pct=t["est_ret"], **blank)
        qi = qd.get((t["entry"], sym)) if sym else None
        if not sym:
            r["status"] = "estimate only (contract not listed)" if c.get("misses", 0) >= GIVE_UP else "pending (contract not chosen yet)"
        elif qi is None:
            r["status"] = ("estimate only (no entry quote)" if gone(t["entry"], sym) else "pending (entry download failing: needs a look)" if stuck(t["entry"], sym)
                           else "pending (entry quote not pulled yet)")
        else:
            r.update(entry_bid=qi.bid, entry_ask=qi.ask, entry_stamp=qi.stamp, whole_contracts_real=int(t["stake"] // (qi.ask * 100)) if qi.ask > 0 else None,
                     est_vs_real_entry_pct=round(100 * (t["est_in"] / qi.ask - 1), 1) if (t["est_in"] and qi.ask > 0 and c.get("exact") is True and not changed) else None)
            if t["exit"]:
                xd = min(t["exit"], c["expiry"])                             # a call that expires before the exit day is sold on its last day
                qx = qd.get((xd, sym))
                if qx is not None:
                    r.update(exit_day_used=xd, exit_bid=qx.bid, exit_ask=qx.ask, exit_stamp=qx.stamp, real_ret_pct=round(100 * (qx.bid - qi.ask - 2 * COMM) / qi.ask, 1), status="real, closed")
                else:
                    r["status"] = ("estimate only (no exit quote)" if gone(xd, sym) else "pending (exit download failing: needs a look)" if stuck(xd, sym)
                                   else "pending (exit quote not pulled yet)")
            else:
                ds = sorted(d for (d, s) in qd if s == sym and d > t["entry"])
                if ds:
                    qm = qd[(ds[-1], sym)]; r.update(mark_date=ds[-1], mark_bid=qm.bid, mark_ret_pct=round(100 * (qm.bid - qi.ask - 2 * COMM) / qi.ask, 1))
                r["status"] = "real, open"
        if t["exit"]:                                                        # what the review reads: real where both quotes exist, else the estimate
            if r["status"] == "real, closed":
                r.update(review_ret_pct=r["real_ret_pct"], review_basis="real")
            elif r["status"].startswith("estimate only"):
                r.update(review_ret_pct=t["est_ret"], review_basis="estimate" if t["est_ret"] is not None else "estimate missing")
        rows.append(r)
    for k in missing:                                                        # keep them visible; nothing is pulled for them
        bk, en = k.split("|", 1); c = CON.get(k) or {}
        rows.append(dict(book=bk, entry=en, exit=None, strike_requested=(c.get("requested") or {}).get("strike"), expiry_requested=(c.get("requested") or {}).get("expiry"),
                         request_changed=None, symbol=c.get("symbol"), exact_contract=c.get("exact"), stake=None, est_in=None, est_out=None, est_ret_pct=None,
                         **dict(blank, status="missing from the tracker files")))
    R = pd.DataFrame(rows); rp = os.path.join(OUT, "real_record.csv")
    with open(rp + ".tmp", "w", newline="") as f:
        R.to_csv(f, index=False); f.flush(); os.fsync(f.fileno())
    os.replace(rp + ".tmp", rp)

    def mean(x):
        x = [v for v in x if v is not None and not (isinstance(v, float) and math.isnan(v))]
        return (round(float(np.mean(x)), 1), round(100 * float(np.mean([v > 0 for v in x])), 1), len(x)) if x else (None, None, 0)

    books = {}
    for bk in sorted({r["book"] for r in rows}):
        g = [r for r in rows if r["book"] == bk]; real = mean([r["real_ret_pct"] for r in g if r["status"] == "real, closed"]); rev = mean([r["review_ret_pct"] for r in g])
        books[bk] = dict(trades=len(g), closed=sum(1 for r in g if r["exit"]), real_closed=real[2], estimate_only=sum(1 for r in g if r["status"].startswith("estimate only")),
                         pending=sum(1 for r in g if r["status"].startswith("pending")), mean_real_ret_pct=real[0], win_pct_real=real[1],
                         review_trades=rev[2], mean_review_ret_pct=rev[0], win_pct_review=rev[1],
                         review_missing=sum(1 for r in g if r["review_basis"] == "estimate missing"))
    clean = lambda r: {k: (None if isinstance(v, float) and math.isnan(v) else v) for k, v in r.items()}
    S = dict(as_of=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()), spent_usd=round(B.d["total_usd"], 8), cap_usd=CAP_TOTAL, stopped_by_cap=bool(capped), errors=errors,
             missing_from_tracker=missing, needs_attention=sorted(k for k in ST["fail"] if cnt(ST["fail"], k) >= FAIL_GIVE_UP), books=books,
             open=[clean(r) for r in rows if r["status"] == "real, open"],
             note="books can hold the same contract (SPY v1.1 with SPY v1.2; fear with v2.0 A fear): never add books together; review_missing = closed trades with neither a real nor an estimated result")
    save_json(os.path.join(OUT, "real_summary.json"), S)
    log("record: " + ("; ".join(f"{k}: {v['trades']} trades, {v['real_closed']} closed on real quotes, {v['estimate_only']} estimate only, {v['pending']} pending, {v['review_missing']} without a result"
                                  for k, v in books.items()) or "no trades") + f"; spent ${S['spent_usd']:.8f} of ${CAP_TOTAL}" + (f"; {len(errors)} ERRORS" if errors else ""))


if __name__ == "__main__":
    main()
