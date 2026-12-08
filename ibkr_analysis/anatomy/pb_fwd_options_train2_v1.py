#!/usr/bin/env python3
"""Forward put book for the busy-hour RSI-down signal, SPY same-day puts (PREREG_2026-12-08_rsi-down-forward-put-book_v1.md).
Reads quotes after the fact; never places an order. The cost check before every request, the ledger, the lock and the run loop are the reviewed
hc_fwd_options_train2_v1 (imported, not edited). This file only: the put pricing (the reviewed call pricing with "P" and the strike 2 ABOVE, as the
filed hbp_train2_v1.day), the hour list (busy + RSI vote down, from the stored forward decisions), this book's caps (US$1.00 for its life inside the
owner's "1 yes" to US$5 of 8 Dec 2026; US$0.05 a run), its own folder pb_fwd/, and keeping figures out of logs and the summary until mode look
says a group has reached its count. Independent read 8 Dec 2026 (no blocking finding; findings 1 and 2 fixed, see the rule file).
Modes: init | check (three filed 2023 puts through this request path; paid, a fraction of a cent) | dry | run | look.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore pb_fwd_options_train2_v1.py <mode>"""
import fcntl, json, os, sys, time
MODE = sys.argv[1] if (__name__ == "__main__" and len(sys.argv) > 1) else ""
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hc_fwd_options_train2_v1 as M
M.CAP_TOTAL, M.CAP_RUN = 1.00, 0.05
O = M.O; PB = os.path.join(HERE, "pb_fwd"); HOURS = os.path.join(PB, "pb_hours.csv"); FIRST_DAY = 20261208; N2 = "N2 RSI 1-hour turns low"
UP4 = ("G2 contraction-day breakout", "F4 short stretch, daily far side", "N1 NEW0 1-hour turns high", "F3 solid candle through mid")
FIG = ("ITM_pct", "win_pct", "usd", "ATM_pct", "ITM_exit_missing_at_zero"); _log = M.log; _save = M.save
M.log = lambda *a: _log(*[("ok" if isinstance(x, str) and x.startswith("ITM ") else x) for x in a])     # no result in the cron log
M.save = lambda path, obj: _save(path, {k: v for k, v in obj.items() if k not in FIG} if os.path.basename(path) == "hc_options_summary.json" else obj)   # figures never reach the summary file


def price_put(client, B, day, t0, spot, dry):
    """one put trade; the reviewed M.price with cp "P", the in-the-money strike 2 above the at-the-money one, and the request window moved up to hold it"""
    r = dict(d=int(day.replace("-", "")), t=int(t0), why="", priced_at=time.strftime("%FT%TZ", time.gmtime())); K0 = round(float(spot))
    kw = dict(dataset=M.DATASET, schema=M.SCHEMA, stype_in="raw_symbol", symbols=[M.sym(day, c, K0 + j) for j in range(-M.WIDTH, M.WIDTH + M.LOW + 1) for c in "CP"], start=M.ts(day, t0 - 1).isoformat(), end=M.ts(day, t0 + 5).isoformat())
    Q = M.paid(client, B, kw, "%s %d put entry chain" % (day, t0), dry)
    if Q is None: return None
    lv = O.level(Q, t0)
    if lv is None: r["why"] = "no_level"; return r
    g = O.valid(Q[(Q.qm == t0) & (Q.cp == "P")])
    if not len(g): r["why"] = "no_atm_quote"; return r
    ks = np.array(sorted(g.K.unique())); K = float(ks[int(np.argmin(np.abs(ks - lv)))])
    if abs(K - lv) >= 1.0: r["why"] = "atm_strike_not_next_to_level"; return r
    if K + 2.0 > K0 + M.WIDTH + M.LOW: raise RuntimeError("outside_request: the strike 2 above %s was not in the requested chain around %s" % (K, K0))
    r.update(level=lv, K=K, K_in=K + 2.0); ent = {}
    for nm, k in (("ATM", K), ("ITM", K + 2.0)):
        e = O.valid(Q[(Q.cp == "P") & (Q.K == k) & Q.qm.isin([t0 + 1, t0 + 2, t0 + 3])]).sort_values("qm", kind="stable")
        if not len(e): r[nm + "_miss"] = "entry"; continue
        ent[nm] = float(e.ask.iloc[0]); r[nm + "_ask"] = ent[nm]; r[nm + "_spread_pct"] = float((e.ask.iloc[0] - e.bid.iloc[0]) / e.ask.iloc[0] * 100)
    if not ent: return r
    kw = dict(dataset=M.DATASET, schema=M.SCHEMA, stype_in="raw_symbol", symbols=[M.sym(day, "P", K), M.sym(day, "P", K + 2.0)], start=M.ts(day, t0 + M.HOLD).isoformat(), end=M.ts(day, t0 + M.HOLD + 6).isoformat())
    X = M.paid(client, B, kw, "%s %d put exit" % (day, t0), False)
    for nm, k in (("ATM", K), ("ITM", K + 2.0)):
        if nm not in ent: continue
        a = ent[nm]; x = X[(X.cp == "P") & (X.K == k) & (X.qm >= t0 + M.HOLD + 1) & (X.qm <= t0 + M.HOLD + 4)].sort_values("qm", kind="stable")
        if not len(x): r[nm + "_miss"] = "exit"; r[nm + "_at0"] = (0.0 - a - M.COMM) / a * 100; continue
        b = float(x.bid.iloc[0]); b = b if b > 0 else 0.0
        r[nm + "_bid"] = b; r[nm] = (b - a - M.COMM) / a * 100; r[nm + "_at0"] = r[nm]; r[nm + "_usd"] = (b - a - M.COMM) * 100
    return r


M.price = price_put                                                            # in memory only: the reviewed file is not edited


def hours():
    """every stored forward hour that is busy with the RSI vote down, one row per (day, minute). An hour once listed keeps its row (entry price and flag) for good."""
    os.makedirs(PB, exist_ok=True); cols = ["d", "t", "noup", "entry"]; hc, hb = os.path.join(HERE, "hc_fwd", "hc_decisions.csv"), os.path.join(HERE, "hb_fwd", "hb_decisions.csv")
    old = pd.read_csv(HOURS) if os.path.exists(HOURS) else pd.DataFrame(columns=cols)
    if os.path.exists(hc) and os.path.exists(hb):
        A = pd.read_csv(hc).merge(pd.read_csv(hb)[["d", "t", "busy"]], on=["d", "t"], how="inner", validate="1:1")
        A = A[(A.d >= FIRST_DAY) & (A.busy == 1) & np.isfinite(A.move_c) & (A[N2] == -1) & np.isfinite(A.entry)]; A = A[~((A.early_close == 1) & (A.t + 61 > 780))].copy()
        A["noup"] = (sum((A[k] == 1).astype(int) for k in UP4) == 0).astype(int); have = set(zip(old.d.astype(int), old.t.astype(int)))
        new = A[np.array([(int(d), int(t)) not in have for d, t in zip(A.d, A.t)], bool)][cols]                      # a boolean array: an empty list would select no columns (review 8 Dec, finding 1)
        if len(new): old = pd.concat([old, new], ignore_index=True).astype(dict(d=int, t=int, noup=int, entry=float)).sort_values(["d", "t"]).reset_index(drop=True); old.to_csv(HOURS + ".tmp", index=False); os.replace(HOURS + ".tmp", HOURS)
    if len(old): old[["d", "t", "entry"]].to_csv(os.path.join(PB, "hc_trades.csv.tmp"), index=False); os.replace(os.path.join(PB, "hc_trades.csv.tmp"), os.path.join(PB, "hc_trades.csv"))
    return old


def score(x, d):
    x = np.asarray(x, float); m = x.mean(); s = pd.Series(x - m).groupby(np.asarray(d)).sum(); return float(m / (np.sqrt((s ** 2).sum()) / len(x)))


GROUPS = (("RSI-down busy puts (main)", lambda A: A.d > 0, 15, 45), ("hours with no card up vote (card v3 SELL)", lambda A: A.noup == 1, 30, None))


def read():
    """figures per group, only from its count on; a missing exit counts at zero; a group is read only up to its first hour still waiting for quotes; the puts read are fixed at the first look that reaches the count"""
    op = os.path.join(PB, "hc_options.csv"); tp = os.path.join(PB, "hc_options_tries.json")
    if not (os.path.exists(HOURS) and os.path.exists(op)): return None
    H = pd.read_csv(HOURS).drop_duplicates(["d", "t"]).sort_values(["d", "t"]); P = pd.read_csv(op).drop_duplicates(["d", "t"]); tries = json.load(open(tp)) if os.path.exists(tp) else {}
    A = H.merge(P, on=["d", "t"], how="left", indicator=True).reset_index(drop=True); num = lambda c: pd.to_numeric(A[c], errors="coerce")   # noqa: E731
    A["x"] = num("ITM").where(np.isfinite(num("ITM")), num("ITM_at0")); A["usd_x"] = num("ITM_usd").where(np.isfinite(num("ITM_usd")), -(num("ITM_ask") + M.COMM) * 100)
    A["resolved"] = (A["_merge"] == "both").to_numpy() | np.array([int(tries.get("%d|%d" % (d, t), {}).get("n", 0)) >= M.GIVE_UP for d, t in zip(A.d, A.t)], bool); out = dict(label="independent read 8 Dec 2026, two fixes applied after it")
    for gi, (nm, f, first, verdict) in enumerate(GROUPS):
        G = A[f(A)]; r = G.resolved.to_numpy(); k = int(np.argmin(r)) if (len(r) and not r.all()) else len(r); S = G.iloc[:k]; X = S[np.isfinite(S.x)]; n = len(X); o = dict(listed=int(len(G)), settled=int(k), priced=int(n))
        if n < first: o["figures_at"] = first; out[nm] = o; continue
        N = verdict if (verdict and n >= verdict) else first; kp = os.path.join(PB, "look_keys_group%d_first%d.json" % (gi, N))
        if not os.path.exists(kp): json.dump([[int(d), int(t)] for d, t in zip(X.d.head(N), X.t.head(N))], open(kp, "w")); os.chmod(kp, 0o444)
        keys = set(map(tuple, json.load(open(kp)))); X = A[[(int(d), int(t)) in keys for d, t in zip(A.d, A.t)]]; X = X[np.isfinite(X.x)]; x = X.x.astype(float)
        o.update(read_on_first=int(len(X)), ITM_pct=round(float(x.mean()), 2), win_pct=round(float((x > 0).mean() * 100)), usd=round(float(X.usd_x.astype(float).mean()), 1), exits_missing=int((~np.isfinite(pd.to_numeric(X.ITM, errors="coerce"))).sum()))
        if len(X) >= 20: o["score"] = round(score(x, X.d), 2)
        if verdict and len(X) >= verdict: o["WORD"] = "HOLDS" if (x.mean() > 0 and o["score"] >= 1.0) else "FAILS"
        out[nm] = o
    return out


def check():
    """three filed SPY puts of Oct-Dec 2023 through this script's own request path, against rdp_trades_v1.csv"""
    os.makedirs(PB, exist_ok=True); lk = open(os.path.join(PB, ".options.lock"), "w")
    try: fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError: _log("another copy is running: nothing sent"); return 2
    B = M.Budget(os.path.join(PB, "spend.json"))
    import databento as db
    import friend2_db_key_v1 as FK
    client = db.Historical(FK.load_key())
    C = pd.read_csv(os.path.join(HERE, "rdp_trades_v1.csv")); C = C[(C.inst == "SPY") & (C.d >= 20231002) & (C.d <= 20231229) & C.ITM.notna() & C.ATM.notna()].sort_values(["d", "t"]).head(3)
    moo = pd.concat([pd.read_parquet(os.path.join(os.path.expanduser("~"), "mm", "in", "moomoo", "1m", "SPY", "2023-%s.parquet" % m), columns=["time_key", "close"]) for m in ("10", "11", "12")], ignore_index=True)
    tk = pd.to_datetime(moo.time_key.astype(str)); px = dict(zip(zip((tk.dt.year * 10000 + tk.dt.month * 100 + tk.dt.day).astype(int), (tk.dt.hour * 60 + tk.dt.minute).astype(int)), moo.close.astype(float))); out = []
    for c in C.itertuples():
        r = price_put(client, B, M.iso(c.d), int(c.t), px[(int(c.d), int(c.t))], False)
        out.append(dict(d=int(c.d), t=int(c.t), why=r["why"], ITM=r.get("ITM"), ITM_filed=float(c.ITM), ATM=r.get("ATM"), ATM_filed=float(c.ATM), ask=r.get("ITM_ask"), ask_filed=float(c.ITM_ask)))
    ok = all(o["why"] == "" and o["ITM"] is not None and o["ATM"] is not None and abs(o["ITM"] - o["ITM_filed"]) < 1e-6 and abs(o["ATM"] - o["ATM_filed"]) < 1e-6 and abs(o["ask"] - o["ask_filed"]) < 1e-9 for o in out)
    res = dict(trades=out, spent_this_run_usd=B.run, ledger_total_usd=B.d["total_usd"], PARITY=bool(ok and len(out) == 3)); print(json.dumps(res, indent=1)); json.dump(res, open(os.path.join(PB, "pb_check_v1.json"), "w"), indent=1); return 0 if res["PARITY"] else 1


if __name__ == "__main__":
    if MODE == "look": o = read(); print("nothing priced yet" if o is None else json.dumps(o, indent=1)); sys.exit(0)
    if MODE == "check": sys.exit(check())
    if MODE in ("dry", "run"):
        os.makedirs(PB, exist_ok=True); hl = open(os.path.join(PB, ".hours.lock"), "w")                                     # the hour list is written by one copy at a time (review 8 Dec, finding 2)
        try: fcntl.flock(hl, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError: _log("another copy is listing hours: nothing done"); sys.exit(2)
        hours(); fcntl.flock(hl, fcntl.LOCK_UN); hl.close()
    rc = M.main(MODE, fwd=PB); sp = os.path.join(PB, "hc_options_summary.json")
    if MODE == "run" and os.path.exists(sp):
        s = json.load(open(sp)); H = pd.read_csv(HOURS) if os.path.exists(HOURS) else pd.DataFrame(columns=["noup"])
        s.update(hours=dict(listed=int(len(H)), no_card_up_vote=int((H.noup == 1).sum())), cap_usd=M.CAP_TOTAL, label="independent read 8 Dec 2026, two fixes applied after it"); M.save(sp, s)
    sys.exit(rc)
