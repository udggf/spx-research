"""Setup 1 priced as QQQ / DIA / IWM calls (PREREG_2026-12-06_setup1-qqq-dia-iwm-calls_v1.md, committed before any quote).
Built from the reviewed pull pattern of f1qd_v1.py. Changes: three funds, setup-1 signal days, two windows per trade (the close of D for the entry,
10:29-10:36 of the next session X for the exit), a seeded control of 60 other sessions, and the prereg's reserved windows.
Rule (frozen in the prereg): on signal day D buy the fund's call of the first listed expiry after D, at the money by put-call parity, at the 16:01 ask
(first of 16:01-16:03 with a valid call and put at one strike); sell at the bid of the first row 10:30-10:33 on X. Missing / NaN / <= 0 bid = $0.
$1.40 a contract round trip. P1 = expiry is X; P2 = all (PRIMARY).
Steps (train2, ~/mm/conf_v1/s1qdi/<FUND>; the key is the second friend's, read by ~/mm/gex/friend2_db_key_v1.py, never printed):
  signals  no key: each fund's own setup-1 days (the S5 & C7 code of ~/mm/ag_work/setup1_newdays_train2_v1.py), checked against rss/setup1_newdays_v1.json
  plan     free: which contracts were listed each day (symbology only)            -> plan.json
  cost     free: the exact price of every request                                 -> cost.json  (nothing bought)
  pull --approved USD   PAID: only after the owner's yes to the exact amount; every request reserved in spend.json and the friend2 ledger first
  score    no key: the result                                                     -> s1qdi_<FUND>_results_v1.json, s1qdi_<FUND>_sessions_v1.csv"""
import fcntl, glob, json, os, sys, time
import numpy as np, pandas as pd

HOME = os.path.expanduser("~"); ROOT = os.environ["S1QDI_ROOT"]; assert ROOT in ("QQQ", "DIA", "IWM")
BASE = os.path.join(HOME, "mm", "conf_v1", "s1qdi"); HERE = os.path.join(BASE, ROOT); os.makedirs(HERE, exist_ok=True); QD = os.path.join(HERE, "quotes")
sys.path.insert(0, os.path.join(HOME, "mm", "gex"))
DATASET, SCHEMA, NY = "OPRA.PILLAR", "cbbo-1m", "America/New_York"
T0, T1 = "2018-01-01", "2025-11-19"                                               # rss_train2_v1.C_LO / C_HI
MAX_USD, MAX_ALL = 0.10, 0.30; COMM = 0.014; SEED = 20261206; NCTRL = 60
EARLY = {"2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
F2LEDGER = os.path.join(HOME, "mm", "gex", "friend2_spend.json")
J = lambda n: os.path.join(HERE, n)                                             # noqa: E731


def RESERVED(x):                                                                # prereg: never requested
    return "2020-12-23" <= x <= "2022-01-07" or x >= "2025-11-20"


def calendar():
    def dates(f):
        d = pd.read_parquet(f"{HOME}/mm/in/moomoo/daily/{f}_none.parquet"); return d.time_key.astype(str).str[:10], d.close.astype(float)
    d, c = dates(ROOT); s, _ = dates("SPY"); d = d.tolist()
    assert len(d) == len(set(d)) and d == sorted(d), "daily dates not unique and in order"
    assert [x for x in d if T0 <= x <= "2025-11-20"] == [x for x in s if T0 <= x <= "2025-11-20"], "fund calendar differs from SPY's"
    return d, dict(zip(d, c))                                                   # raw (unadjusted) close


def signals():
    """each fund's own setup-1 days, the code of setup1_newdays_train2_v1.py days(f) and near(); checked against its saved json"""
    os.chdir(os.path.join(HOME, "mm", "ag_work")); sys.path.insert(0, "."); import rss_train2_v1 as R
    data, VIX = R.load(); ix = {k: i for i, k in enumerate(R.NAMES)}
    P = json.load(open(os.path.join(HOME, "dipq", "plan.json"))); F1 = {pd.Timestamp(v["date"]) for v in P.values() if v["fund"] == "SPY"}

    def days(f):
        parts = R.build(data[f][data[f]["d"] >= 20130701].reset_index(drop=True), VIX); dd, MM, uu, _, _ = (np.concatenate([p[i] for p in parts]) for i in range(5))
        w = (dd >= 20180101) & (dd <= R.C_HI); a = MM[w][:, ix["S5"]] & MM[w][:, ix["C7"]]; return dd[w], a, uu[w]
    sd, sa, _ = days("SPY"); V1 = {pd.Timestamp(str(d)) for d in sd[sa]} | F1
    SES = sorted({pd.Timestamp(str(d)) for d in data["SPY"]["d"]}); POS = {t: i for i, t in enumerate(SES)}; V1i = {POS[v] for v in V1 if v in POS}
    near = lambda t: t in POS and any(POS[t] + k in V1i for k in (-1, 0, 1))  # noqa: E731
    dd, a, uu = days(ROOT); S = {pd.Timestamp(str(d)).strftime("%Y-%m-%d"): dict(new=not near(pd.Timestamp(str(d))), bounce=bool(y)) for d, y in zip(dd[a], uu[a])}
    ref = json.load(open("rss/setup1_newdays_v1.json"))[ROOT]
    assert len(S) == ref["signal_days"] and sorted(k for k, v in S.items() if v["new"]) == sorted(ref["new_dates"]), "signal days differ from the saved list"
    json.dump(S, open(J("signals.json"), "w"), indent=1); print(f"{ROOT}: {len(S)} signal days, {sum(v['new'] for v in S.values())} new; saved", flush=True)


def days():
    d, c = calendar(); nx = {x: d[d.index(x) + 1] for x in d[:-1]}
    D = [x for x in d if T0 <= x <= T1 and x in nx and not RESERVED(x) and not RESERVED(nx[x])]          # neither the day nor its next session reserved
    return D, {x: nx[x] for x in D}, c


def sample():
    """signal days to price, and the seeded control of 60 other sessions (2018 - 2025, not reserved, not a 13:00 close)"""
    D, NX, C = days(); SG = json.load(open(J("signals.json"))); Dset = set(D)
    sig = [x for x in sorted(SG) if x in Dset]
    pool = [x for x in D if x not in SG and x not in EARLY]
    ctrl = sorted(np.random.default_rng(SEED).choice(pool, NCTRL, replace=False).tolist())
    return sig, ctrl, NX, C, SG


def client():
    import databento as db
    from friend2_db_key_v1 import load_key
    return db.Historical(load_key())


def plan():
    cl = client(); sig, ctrl, NX, C, SG = sample(); P = json.load(open(J("plan.json"))) if os.path.exists(J("plan.json")) else {}
    print(f"signal days {len(SG)}, priced (D and X outside the reserved windows) {len(sig)}: dropped {sorted(set(SG) - set(sig))}; control {len(ctrl)}", flush=True)
    D = sorted(set(sig) | set(ctrl)); P = {k: v for k, v in P.items() if k in set(D)}
    for d in D:
        assert not RESERVED(d) and not RESERVED(NX[d])
        if d in P: continue
        exps = [e.strftime("%y%m%d") for e in pd.date_range(pd.Timestamp(d) + pd.Timedelta(days=1), pd.Timestamp(d) + pd.Timedelta(days=7)) if e.weekday() < 5]
        ks = [round(C[d] * 2) / 2 + 0.5 * j for j in range(-8, 9)]              # the $0.50 grid within $4 of the close
        cand = [f"{ROOT:<6s}{e}{r}{int(round(k * 1000)):08d}" for e in exps for k in ks for r in "CP"]
        res = cl.symbology.resolve(dataset=DATASET, symbols=cand, stype_in="raw_symbol", stype_out="instrument_id", start_date=d,
                                   end_date=(pd.Timestamp(d) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")).get("result", {})
        live = [s for s in cand if res.get(s)]
        e1 = min((s[6:12] for s in live), default=None)
        P[d] = dict(x=NX[d], exp=e1, syms=[s for s in live if s[6:12] == e1], signal=d in SG)
    json.dump(P, open(J("plan.json"), "w"))
    print(f"plan: {len(P)} days, {sum(1 for v in P.values() if v['exp'])} with a listed expiry, "
          f"{sum(1 for v in P.values() if v['exp'] and '20' + v['exp'][:2] + '-' + v['exp'][2:4] + '-' + v['exp'][4:] == v['x'])} where it is the next session (free)", flush=True)


def window(day, kind):
    if kind == "close":
        h = 12 if day in EARLY else 15
        s, e = f"{day} {h}:54", f"{day} {h + 1}:05"
    else:
        s, e = f"{day} 10:29", f"{day} 10:36"
    return pd.Timestamp(s, tz=NY).tz_convert("UTC").isoformat(), pd.Timestamp(e, tz=NY).tz_convert("UTC").isoformat()


def requests():
    """one request per (day, window): calls and puts at the close of D, calls of the same expiry at 10:29-10:36 of X"""
    P = json.load(open(J("plan.json"))); R = {}
    for d, v in P.items():
        if not v["syms"]: continue
        R.setdefault(f"{d}_close", set()).update(v["syms"]); R.setdefault(f"{v['x']}_am", set()).update(s for s in v["syms"] if s[12] == "C")
    for k in R: assert not RESERVED(k[:10]), f"reserved day in the request list: {k}"
    return {k: sorted(v) for k, v in sorted(R.items()) if v}


def cost():
    cl = client(); R = requests(); C = {}; miss = {}
    for k, syms in R.items():
        kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol")
        try:
            s, e = window(k[:10], k[11:]); C[k] = float(cl.metadata.get_cost(start=s, end=e, **kw))
        except Exception as exc:
            miss[k] = f"{type(exc).__name__}: {str(exc)[:160]}"; print("NOT PRICED", k, miss[k], flush=True)
    json.dump(C, open(J("cost.json"), "w"), indent=1); json.dump(miss, open(J("cost_missing.json"), "w"), indent=1)
    print(f"cost: {len(R)} requests, {len(miss)} not priced; total ${sum(C.values()):.6f} (fund cap ${MAX_USD}); nothing bought", flush=True)


def f2_add(entry):
    with open(F2LEDGER + ".lock", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); L = json.load(open(F2LEDGER))
        L["requests"].append(entry); L["total_usd"] = float(L["total_usd"]) + entry["usd"]
        with open(F2LEDGER + ".tmp", "w") as fh: json.dump(L, fh, indent=1)
        os.replace(F2LEDGER + ".tmp", F2LEDGER)


def spent_all():
    return sum(float(json.load(open(f))["total_usd"]) for f in glob.glob(os.path.join(BASE, "*", "spend.json")))


def pull(approved):
    with open(os.path.join(BASE, "pull.lock"), "a") as lk:                     # review: one pull at a time over all three funds, so no cap is double-spent
        fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB); _pull(approved)


def _pull(approved):
    cap = min(MAX_USD, approved); R = requests(); os.makedirs(QD, exist_ok=True); failed = {}
    CC = json.load(open(J("cost.json"))); MS = json.load(open(J("cost_missing.json")))                     # nothing is bought unless the whole set fits
    assert set(CC) == set(R) and not MS and sum(CC.values()) <= cap, f"cost step incomplete or over the cap (${sum(CC.values()):.6f} vs ${cap}): nothing bought"
    cl = client()
    assert isinstance(json.load(open(F2LEDGER))["requests"], list)               # the shared ledger must be readable before anything is bought
    L = json.load(open(J("spend.json"))) if os.path.exists(J("spend.json")) else dict(total_usd=0.0, n=0)
    for k, syms in R.items():
        assert not RESERVED(k[:10])
        fn = os.path.join(QD, f"{k}.parquet")
        if os.path.exists(fn): continue
        try:
            s, e = window(k[:10], k[11:]); kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=s, end=e)
            c = float(cl.metadata.get_cost(**kw))
            if L["total_usd"] + c > cap or spent_all() + c > MAX_ALL:
                print(f"STOP at {k}: ${c:.6f} would cross a cap (fund ${L['total_usd']:.6f} of ${cap}, all ${spent_all():.6f} of ${MAX_ALL})", flush=True)
                json.dump(failed, open(J("pull_failed.json"), "w"), indent=1); return
            L["total_usd"] += c; L["n"] += 1; json.dump(L, open(J("spend.json"), "w"))   # reserved before the paid call, never refunded
            f2_add(dict(day=f"{k} s1qdi {ROOT} {SCHEMA}", usd=c, n=len(syms), note=f"s1qdi_v1 {ROOT}", at=time.strftime("%Y-%m-%dT%H:%M:%S")))
            df = cl.timeseries.get_range(**kw).to_df().reset_index()
            df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
        except Exception as exc:                                                  # no file is written, so a rerun retries the request
            failed[k] = f"{type(exc).__name__}: {str(exc)[:160]}"; print("FAILED", k, failed[k], flush=True)
    json.dump(failed, open(J("pull_failed.json"), "w"), indent=1)
    print(f"pull done: ${L['total_usd']:.6f} spent, {L['n']} requests, {len(failed)} failed (rerun to retry them)", flush=True)


def load(key):
    fn = os.path.join(QD, f"{key}.parquet")
    if not os.path.exists(fn): return None
    q = pd.read_parquet(fn)
    if not len(q): return pd.DataFrame(columns=["exp", "cp", "K", "qm", "bid", "ask", "em"])
    t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert(NY); s = q.symbol.astype(str)
    ev = pd.to_datetime(q.ts_event, utc=True).dt.tz_convert(NY) if "ts_event" in q else t
    return pd.DataFrame(dict(exp=s.str[6:12], cp=s.str[12], K=s.str[13:21].astype(int) / 1000, qm=(t.dt.hour * 60 + t.dt.minute).astype(int),
                             bid=q.bid_px_00.astype(float), ask=q.ask_px_00.astype(float), em=(ev.dt.hour * 60 + ev.dt.minute).fillna(-1).astype(int))).drop_duplicates(["exp", "cp", "K", "qm"])


def atm(q, exp, minute):
    """(strike, call ask, call bid, forward, strike at the range edge, last update minute) by put-call parity at the first of minute .. minute + 2 with a valid pair"""
    for m in (minute, minute + 1, minute + 2):
        g = q[(q.exp == exp) & (q.qm == m) & (q.ask > 0) & (q.bid >= 0) & (q.bid <= q.ask)]
        c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
        if len(ks):
            cm, pm_ = (c.bid + c.ask).reindex(ks) / 2, (p.bid + p.ask).reindex(ks) / 2; K = (cm - pm_).abs().idxmin()
            return float(K), float(c.ask[K]), float(c.bid[K]), float(K + cm[K] - pm_[K]), bool(K <= c.index.min() + 1e-9 or K >= c.index.max() - 1e-9), int(c.em[K])
    return None


def tstat(a):
    a = np.asarray(a, float); return float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))) if len(a) > 2 else float("nan")


def stats(a):
    a = a.sort_values()
    return dict(n=int(len(a)), mean_pct=round(float(a.mean()), 1) if len(a) else None, win=round(float((a > 0).mean()), 2) if len(a) else None,
                median_pct=round(float(a.median()), 1) if len(a) else None, t=round(tstat(a), 2) if len(a) > 2 else None,
                without_best_3=round(float(a.iloc[:-3].mean()), 1) if len(a) > 3 else None,
                raw_mean=float(a.mean()) if len(a) else None, raw_without_best_3=float(a.iloc[:-3].mean()) if len(a) > 3 else None, each={k: round(float(v), 1) for k, v in a.sort_index().items()})


def score():
    P = json.load(open(J("plan.json"))); SG = json.load(open(J("signals.json"))); rows = []
    drop = dict(no_expiry=0, expiry_before_next_session=0, no_file=0, no_entry=0, exit_day_has_no_quotes=0)
    assert not any(RESERVED(x) or RESERVED(v["x"]) for x, v in P.items()); CLOSE = calendar()[1]
    for d, v in sorted(P.items()):
        r = dict(date=d, x=v["x"], signal=d in SG, new=SG.get(d, {}).get("new"), exp=v["exp"])
        if not v["exp"]: drop["no_expiry"] += 1; r["drop"] = "no_expiry"; rows.append(r); continue
        ex = "20" + v["exp"][:2] + "-" + v["exp"][2:4] + "-" + v["exp"][4:]
        if ex < v["x"]: drop["expiry_before_next_session"] += 1; r["drop"] = "expiry_before_next_session"; rows.append(r); continue
        qd, qx = load(f"{d}_close"), load(f"{v['x']}_am")
        if qd is None or qx is None: drop["no_file"] += 1; r["drop"] = "no_file"; rows.append(r); continue
        r["next_day"] = ex == v["x"]
        e = atm(qd, v["exp"], (781 if d in EARLY else 961))
        if e is None: drop["no_entry"] += 1; r["drop"] = "no_entry"; rows.append(r); continue
        w = qx[(qx.exp == v["exp"]) & (qx.cp == "C") & (qx.qm >= 630) & (qx.qm <= 633)]
        if not len(w): drop["exit_day_has_no_quotes"] += 1; r["drop"] = "exit_day_has_no_quotes"; rows.append(r); continue   # a data gap, dropped and counted
        g = w[w.K == e[0]].sort_values("qm")                                      # other calls have rows but this one has none: $0 as designed
        bid = float(g.bid.iloc[0]) if len(g) else np.nan; bid = bid if np.isfinite(bid) and bid > 0 else 0.0
        r.update(ret=(bid - e[1] - COMM) / e[1] * 100, K=e[0], prem=e[1], entry_bid=e[2], exit_bid=bid, exit_row=bool(len(g)), exit_minute=int(g.qm.iloc[0]) if len(g) else None,
                 fwd_gap=e[3] - CLOSE[d], edge=e[4], stale=e[5] < (780 if d in EARLY else 960))
        rows.append(r)
    R = pd.DataFrame(rows).set_index("date"); R.to_csv(J(f"s1qdi_{ROOT}_sessions_v1.csv"))
    res = dict(fund=ROOT, drops=drop, signal_days_listed=len(SG), signal_days_planned=int(R.signal.sum()), control_days=int((~R.signal).sum()),
               dropped_signal_days={k: R.loc[k, "drop"] for k in R.index if R.loc[k, "signal"] and isinstance(R.loc[k].get("drop"), str)},
               checks=dict(forward_more_than_1_from_close=int((R.get("fwd_gap", pd.Series(dtype=float)).abs() > 1).sum()), edge=int(R.get("edge", pd.Series(dtype=bool)).fillna(False).astype(bool).sum()), stale=int(R.get("stale", pd.Series(dtype=bool)).fillna(False).astype(bool).sum()),
                           exits_with_no_row=R.index[R["exit_row"].eq(False)].tolist() if "exit_row" in R else []))   # review: eq, not `is`
    ok = R[R.get("ret").notna()] if "ret" in R else R.iloc[:0]
    for lab, m in (("P1", ok.next_day == True), ("P2", ok.next_day.notna())):           # noqa: E712
        X = ok[m]; s, c, nw = X[X.signal == True].ret, X[X.signal == False].ret, X[(X.signal == True) & (X.new == True)].ret   # noqa: E712
        S, Cc, N = stats(s), stats(c), stats(nw)
        passes = bool(S["n"] and S["raw_mean"] > 0 and Cc["n"] and S["raw_mean"] > Cc["raw_mean"] and (S["n"] < 8 or (S["raw_without_best_3"] or 0) > 0))   # review: unrounded
        res[lab] = dict(signal=S, control={k: v for k, v in Cc.items() if k != "each"}, new_days=N, passes=passes, median_premium=round(float(X[X.signal == True].prem.median()), 2) if S["n"] else None)   # noqa: E712
        print(lab, json.dumps({k: (v if k not in ("signal", "new_days") else {kk: vv for kk, vv in v.items() if kk != "each"}) for k, v in res[lab].items()}), flush=True)
    res["reading_PRIMARY_P2"] = dict(passes=res["P2"]["passes"], new_days_positive=bool(res["P2"]["new_days"]["n"] and res["P2"]["new_days"]["raw_mean"] > 0))
    res["reading_PRIMARY_P2"]["joins_model_v1_if_owner_says"] = res["reading_PRIMARY_P2"]["passes"] and res["reading_PRIMARY_P2"]["new_days_positive"]
    print({k: v for k, v in res.items() if k not in ("P1", "P2")}, flush=True); json.dump(res, open(J(f"s1qdi_{ROOT}_results_v1.json"), "w"), indent=1)


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "pull":
        if len(sys.argv) != 4 or sys.argv[2] != "--approved": sys.exit("pull needs --approved USD (the amount the owner said yes to)")
        pull(float(sys.argv[3]))
    elif step in ("signals", "plan", "cost", "score"): globals()[step]()
    else: sys.exit(__doc__)
