#!/usr/bin/env python3
"""Option book of the hourly card forward PAPER record (PREREG_2026-12-07_hourly-card-forward-paper_v1.md). Reads quotes after the fact; never places an order.
Each stored trade of hc_fwd/hc_trades.csv is priced as in addition 8 (svs9_train2_v1.day): SPY same-day call, the strike nearest the put-call-parity level at
the decision stamp t (ATM) and the strike 2 below it (ITM, the main figure); bought at the first valid ask in stamps t+1..t+3; sold at the bid of the first
quote in t+61..t+64 (zero or less = $0; no quote = left out of the main figure, costed at $0 beside it); $1.30 a contract round trip.
Spend rules (owner 7 Dec 2026: US$0.10 for the life of the record, the second friend's Databento account only): own ledger hc_fwd/spend.json, US$0.05 a run,
US$0.001 a request; every request is cost-checked free first and its cost is written to the ledger BEFORE it is sent, never refunded; a missing or damaged
ledger stops the run; one copy at a time (file lock), so two copies can never both spend against the same total. The key is read by ~/mm/gex/friend2_db_key_v1.py and is never printed, logged or written.
Modes: init (create the ledger at $0, once) | check (three filed 2023 trades through this script's own request path against svs9_trades_build_v1.csv; paid,
a fraction of a cent) | dry (free cost checks only, nothing bought or stored) | run (price stored trades not yet priced).
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore hc_fwd_options_train2_v1.py <mode>"""
import fcntl, json, math, os, sys, time
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.append(os.path.join(os.path.expanduser("~"), "mm", "gex"))
import sfo_train2_v1 as O                                                       # reviewed: valid(), level()
FWD = os.path.join(HERE, "hc_fwd")
DATASET, SCHEMA, NY = "OPRA.PILLAR", "cbbo-1m", "America/New_York"; CAP_TOTAL, CAP_RUN, MAX_REQ = 0.10, 0.05, 0.001; COMM = 0.013; WIDTH = 6; LOW = 2; MAX_TRADES_RUN = 12; GIVE_UP = 5; HOLD = 60


class Stop(Exception): pass


def log(*a): print(time.strftime("%FT%TZ", time.gmtime()), *a, flush=True)
def iso(d): d = str(int(d)); return "%s-%s-%s" % (d[:4], d[4:6], d[6:8])
def ts(day, minute): return pd.Timestamp("%s %02d:%02d" % (day, minute // 60, minute % 60), tz=NY).tz_convert("UTC")
def sym(day, right, K): return "%-6s%s%s%s%s%08d" % ("SPY", day[2:4], day[5:7], day[8:10], right, int(round(float(K) * 1000)))


def save(path, obj):
    with open(path + ".tmp", "w") as f: json.dump(obj, f, indent=1); f.flush(); os.fsync(f.fileno())
    os.replace(path + ".tmp", path)


class Budget:
    def __init__(self, path):
        self.path = path; self.run = 0.0
        if not os.path.exists(path): raise SystemExit("spend ledger missing: nothing sent (first install only: mode init)")
        self.d = json.load(open(path)); t = self.d.get("total_usd") if isinstance(self.d, dict) else None
        if not (isinstance(t, (int, float)) and not isinstance(t, bool) and math.isfinite(t) and t >= 0 and isinstance(self.d.get("requests"), list)): raise SystemExit("spend ledger is damaged: nothing sent")

    def can(self, c): return self.d["total_usd"] + c <= CAP_TOTAL and self.run + c <= CAP_RUN

    def add(self, c, what):
        self.d["total_usd"] += c; self.run += c; self.d["requests"].append(dict(at=time.strftime("%FT%TZ", time.gmtime()), usd=c, what=what)); save(self.path, self.d)


def frame(df):
    """quotes in the layout of the reviewed loader (sfi_train2_v1.load): stamp = New York minute of ts_recv, a missing bid = 0"""
    if df is None or not len(df): return pd.DataFrame(columns=["qm", "cp", "K", "bid", "ask"])
    x = df.reset_index(); s = x["symbol"].astype(str); x = x[(s.str.len() == 21) & s.str.startswith("SPY ")]   # as the reviewed loader: SPY option symbols only
    if not len(x): return pd.DataFrame(columns=["qm", "cp", "K", "bid", "ask"])
    t = pd.to_datetime(x["ts_recv"], utc=True).dt.tz_convert(NY); s = x["symbol"].astype(str)
    Q = pd.DataFrame(dict(qm=(t.dt.hour * 60 + t.dt.minute).astype(int), cp=s.str[12], K=s.str[13:21].astype(int) / 1000, bid=np.nan_to_num(x["bid_px_00"].to_numpy(float), nan=0.0), ask=x["ask_px_00"].to_numpy(float)))
    return Q.drop_duplicates(["cp", "K", "qm"])


def paid(client, B, kw, what, dry):
    cost = float(client.metadata.get_cost(**kw))                                # free check of exactly this request
    if not (math.isfinite(cost) and 0 <= cost <= MAX_REQ): raise RuntimeError("cost check $%s is outside the per-request limit: not sent" % cost)
    if not B.can(cost): raise Stop("request $%.6f not sent (total $%.6f of $%s, this run $%.6f of $%s)" % (cost, B.d["total_usd"], CAP_TOTAL, B.run, CAP_RUN))
    if dry: log("dry:", what, "would cost $%.8f" % cost); return None
    B.add(cost, what)                                                          # reserved BEFORE the paid call
    return frame(client.timeseries.get_range(**kw).to_df())


def price(client, B, day, t0, spot, dry):
    """one trade; returns a row (dict). Requests one minute wider than the stamps used on each side; only the stamps of the rule are read."""
    r = dict(d=int(day.replace("-", "")), t=int(t0), why="", priced_at=time.strftime("%FT%TZ", time.gmtime())); K0 = round(float(spot))
    kw = dict(dataset=DATASET, schema=SCHEMA, stype_in="raw_symbol", symbols=[sym(day, c, K0 + j) for j in range(-WIDTH - LOW, WIDTH + 1) for c in "CP"], start=ts(day, t0 - 1).isoformat(), end=ts(day, t0 + 5).isoformat())
    Q = paid(client, B, kw, "%s %d entry chain" % (day, t0), dry)
    if Q is None: return None
    lv = O.level(Q, t0)
    if lv is None: r["why"] = "no_level"; return r
    g = O.valid(Q[(Q.qm == t0) & (Q.cp == "C")])
    if not len(g): r["why"] = "no_atm_quote"; return r
    ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
    if abs(K - lv) >= 1.0: r["why"] = "atm_strike_not_next_to_level"; return r
    if K - 2.0 < K0 - WIDTH - LOW: raise RuntimeError("outside_request: the strike 2 below %s was not in the requested chain around %s" % (K, K0))   # paid, counted as a failed day, never stored as a miss
    r.update(level=lv, K=K, K_in=K - 2.0); ent = {}
    for nm, k in (("ATM", K), ("ITM", K - 2.0)):
        e = O.valid(Q[(Q.cp == "C") & (Q.K == k) & Q.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")
        if not len(e): r[nm + "_miss"] = "entry"; continue
        ent[nm] = float(e.ask.iloc[0]); r[nm + "_ask"] = ent[nm]; r[nm + "_spread_pct"] = float((e.ask.iloc[0] - e.bid.iloc[0]) / e.ask.iloc[0] * 100)
    if not ent: return r
    kw = dict(dataset=DATASET, schema=SCHEMA, stype_in="raw_symbol", symbols=[sym(day, "C", K), sym(day, "C", K - 2.0)], start=ts(day, t0 + HOLD).isoformat(), end=ts(day, t0 + HOLD + 6).isoformat())
    X = paid(client, B, kw, "%s %d exit" % (day, t0), False)
    for nm, k in (("ATM", K), ("ITM", K - 2.0)):
        if nm not in ent: continue
        a = ent[nm]; x = X[(X.cp == "C") & (X.K == k) & (X.qm >= t0 + HOLD + 1) & (X.qm <= t0 + HOLD + 4)].sort_values("qm", kind="stable")
        if not len(x): r[nm + "_miss"] = "exit"; r[nm + "_at0"] = (0.0 - a - COMM) / a * 100; continue
        b = float(x.bid.iloc[0]); b = b if b > 0 else 0.0
        r[nm + "_bid"] = b; r[nm] = (b - a - COMM) / a * 100; r[nm + "_at0"] = r[nm]; r[nm + "_usd"] = (b - a - COMM) * 100
    return r


COLS = ["d", "t", "why", "level", "K", "K_in", "ITM", "ITM_at0", "ITM_usd", "ITM_ask", "ITM_bid", "ITM_spread_pct", "ITM_miss", "ATM", "ATM_at0", "ATM_usd", "ATM_ask", "ATM_bid", "ATM_spread_pct", "ATM_miss", "priced_at"]


def main(mode, fwd=FWD, client=None):
    L = lambda nm: os.path.join(fwd, nm); LEDGER, OPT, TRIES = L("spend.json"), L("hc_options.csv"), L("hc_options_tries.json")   # noqa: E731
    if mode not in ("init", "check", "dry", "run"): sys.exit("mode: init | check | dry | run")
    os.makedirs(fwd, exist_ok=True); lk = open(L(".options.lock"), "w")
    try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)                         # one copy at a time, every mode: the caps are tested against one ledger
    except OSError: log("another copy is running: nothing sent"); return 2
    if mode == "init":
        assert not any(os.path.exists(q) for q in (LEDGER, OPT, TRIES)), "the ledger or option records exist: not created"
        save(LEDGER, dict(total_usd=0.0, requests=[])); log("spend ledger created at $0"); return 0
    B = Budget(LEDGER)
    if client is None:
        import databento as db
        import friend2_db_key_v1 as FK
        client = db.Historical(FK.load_key())
    if mode == "check":
        C = pd.read_csv(os.path.join(HERE, "svs9_trades_build_v1.csv")); C = C[(C.net >= 3 - 1e-9) & (C.d >= 20231002) & (C.d <= 20231229) & C.ITM.notna() & C.ATM.notna()].sort_values(["d", "t"]).head(3)
        moo = pd.concat([pd.read_parquet(os.path.join(os.path.expanduser("~"), "mm", "in", "moomoo", "1m", "SPY", "2023-%s.parquet" % m), columns=["time_key", "close"]) for m in ("10", "11", "12")], ignore_index=True)
        tk = pd.to_datetime(moo.time_key.astype(str)); px = dict(zip(zip((tk.dt.year * 10000 + tk.dt.month * 100 + tk.dt.day).astype(int), (tk.dt.hour * 60 + tk.dt.minute).astype(int)), moo.close.astype(float))); out = []
        for c in C.itertuples():
            r = price(client, B, iso(c.d), int(c.t), px[(int(c.d), int(c.t))], False)
            out.append(dict(d=int(c.d), t=int(c.t), why=r["why"], ITM=r.get("ITM"), ITM_filed=float(c.ITM), ATM=r.get("ATM"), ATM_filed=float(c.ATM), ask=r.get("ITM_ask"), ask_filed=float(c.ITM_ask)))
        ok = all(o["why"] == "" and o["ITM"] is not None and abs(o["ITM"] - o["ITM_filed"]) < 1e-6 and abs(o["ATM"] - o["ATM_filed"]) < 1e-6 and abs(o["ask"] - o["ask_filed"]) < 1e-9 for o in out)
        print(json.dumps(dict(trades=out, spent_this_run_usd=B.run, ledger_total_usd=B.d["total_usd"], PARITY=bool(ok and len(out) == 3)), indent=1)); return 0
    tp = L("hc_trades.csv")
    if not os.path.exists(tp): log("no stored trades yet"); return 0
    T = pd.read_csv(tp).sort_values(["d", "t"]); P = pd.read_csv(OPT) if os.path.exists(OPT) else pd.DataFrame(columns=COLS); done = set(zip(P.d.astype(int), P.t.astype(int)))
    tries = json.load(open(TRIES)) if os.path.exists(TRIES) else {}; today = time.strftime("%F", time.gmtime()); err = None; n = 0; avail = None
    cnt = lambda k: int(tries.get(k, {}).get("n", 0))                           # noqa: E731  days on which a PAID step of this trade failed
    try:
        rng = client.metadata.get_dataset_range(dataset=DATASET); avail = pd.Timestamp(((rng.get("schema") or {}).get(SCHEMA) or {}).get("end") or rng["end"]); avail = avail.tz_localize("UTC") if avail.tzinfo is None else avail.tz_convert("UTC")
    except Exception as e: err = "dataset range failed: " + repr(e)[:160]; log(err); avail = None
    for c in (T.itertuples() if avail is not None else ()):
        key = "%d|%d" % (c.d, c.t)
        if (int(c.d), int(c.t)) in done: continue
        if cnt(key) >= GIVE_UP: log(key, "GIVEN UP after %d failed days: not priced (listed in the summary)" % GIVE_UP); continue
        if ts(iso(c.d), int(c.t) + HOLD + 6) > avail: log(key, "quotes not published yet"); break
        if n >= MAX_TRADES_RUN: log("limit of %d trades a run reached" % MAX_TRADES_RUN); break
        n0 = len(B.d["requests"])
        try:
            r = price(client, B, iso(c.d), int(c.t), float(c.entry), mode == "dry")
            if r is not None:
                P = pd.concat([P, pd.DataFrame([r]).reindex(columns=COLS)], ignore_index=True); P.to_csv(OPT + ".tmp", index=False); os.replace(OPT + ".tmp", OPT); done.add((int(c.d), int(c.t))); log(key, "priced", r["why"] or ("ITM %s" % r.get("ITM")))
        except Stop as e: err = "STOP: %s" % e; log(err); break
        except Exception as e:                                                  # nothing more is sent in this run. Counted only if money was reserved for this trade, once a UTC day:
            err = "%s failed: %s" % (key, repr(e)[:160])                        # a network / account / free-cost-check failure never drops a trade
            if mode == "run" and len(B.d["requests"]) > n0 and tries.get(key, {}).get("day") != today: tries[key] = dict(n=cnt(key) + 1, day=today); save(TRIES, tries)
            log(err, "| failed days counted: %d of %d" % (cnt(key), GIVE_UP)); break
        n += 1
    if mode == "run":
        num = lambda col: pd.to_numeric(P[col], errors="coerce") if len(P) else pd.Series(dtype=float)   # noqa: E731
        txt = lambda col: P[col].fillna("").astype(str) if len(P) else pd.Series(dtype=str)             # noqa: E731
        keys = [("%d|%d" % (d, t), (int(d), int(t))) for d, t in zip(T.d, T.t)]; ok = np.isfinite(num("ITM")); x = P[ok.to_numpy()] if len(P) else P
        s = dict(trades_stored=int(len(T)), rows=int(len(P)), priced=int(len(x)), miss_entry=int((txt("ITM_miss") == "entry").sum()), miss_exit=int((txt("ITM_miss") == "exit").sum()), no_strike=int((txt("why") != "").sum()),
                 given_up=[k for k, dt in keys if dt not in done and cnt(k) >= GIVE_UP], pending=int(sum(dt not in done and cnt(k) < GIVE_UP for k, dt in keys)), last_error=err,
                 ledger_total_usd=B.d["total_usd"], cap_usd=CAP_TOTAL, updated=time.strftime("%FT%TZ", time.gmtime()))
        if len(P): s.update(ITM_exit_missing_at_zero=round(float(num("ITM_at0").mean()), 2) if np.isfinite(num("ITM_at0")).any() else None)
        if len(x): s.update(ITM_pct=round(float(x.ITM.astype(float).mean()), 2), win_pct=round(float((x.ITM.astype(float) > 0).mean() * 100)), usd=round(float(x.ITM_usd.astype(float).mean()), 1), ATM_pct=round(float(num("ATM").mean()), 2) if np.isfinite(num("ATM")).any() else None)
        save(L("hc_options_summary.json"), s); log("rows", s["rows"], "priced", s["priced"], "pending", s["pending"], "given up", len(s["given_up"]), "| spent in all $%.6f of $%s" % (B.d["total_usd"], CAP_TOTAL))
    return 1 if err else 0


if __name__ == "__main__": sys.exit(main(MODE))
