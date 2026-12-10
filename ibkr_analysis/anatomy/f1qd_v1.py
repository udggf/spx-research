"""F1 on QQQ / DIA (PREREG_2026-12-06_f1-qqq-dia-overnight-calls_v1.md + Amendment 1): cycle 30's script with the fund, dates, early closes, a sampled control
(a seeded quarter of the other sessions, not every session), file names f1qd_<FUND>_*, reserved windows excluded, and the review fixes of 6 Dec.
Original header follows. Cycle 30 (design: CYCLE_LOG_0dte_v1.md, "Cycle 30 design"; committed to git BEFORE any quote is requested).
The one out-of-period test of cycle 29's F1 (the overnight call after a dip-buy signal): SPY options, signal days 4 Jan 2016 - 28 Apr 2022
(cycle 29 used SPX quotes from 2 May 2022; no session is shared).
Rule (frozen): on day D buy the SPY call of the first listed expiry after D, at-the-money by put-call parity, at the 16:01 New York ask
(one minute after the close that makes the signal; SPY options trade to 16:15); sell at the 15:55 bid of the next session X.
Missing / NaN / <= 0 exit bid = $0. $1.40 a contract round trip. Early-close days: 13:01 and 12:55.
  P1 (primary)  = trades whose expiry IS the next session (the form cycle 29 tested).      P2 = all trades (expiry may be 2-5 days away).
  Secondary entry: the 15:55 ask on D (cycle 29's own entry: five minutes before the signal is final; for comparison only).
Control: the same trade on every other session. Signal days: SPY rows of ~/dipq/plan.json (dip-buy v2.0 triggers A / B / C), unchanged.
Steps (train2, ~/mm/conf_v1/c30; the key is the second friend's, read by ~/mm/gex/friend2_db_key_v1.py, never printed):
  plan    free: which contracts were listed each day (symbology only)        -> plan.json
  cost    free: the exact price of every request                             -> cost.json     (nothing bought)
  pull --approved USD   PAID: only after the owner's yes to the exact amount; every request reserved in spend.json and the friend2 ledger first
  score   no key: the result                                                 -> cycle30_results_v1.json, cycle30_sessions_v1.csv"""
import fcntl, json, os, sys, time
import numpy as np, pandas as pd

HOME = os.path.expanduser("~"); ROOT = os.environ["F1QD_ROOT"]; assert ROOT in ("QQQ", "DIA")
HERE = os.path.join(HOME, "mm", "conf_v1", "f1qd", ROOT); os.makedirs(HERE, exist_ok=True); QD = os.path.join(HERE, "quotes")
sys.path.insert(0, os.path.join(HOME, "mm", "gex"))
DATASET, SCHEMA, NY = "OPRA.PILLAR", "cbbo-1m", "America/New_York"
T0, T1 = "2016-01-04", "2026-11-20"; MAX_USD = 0.25; COMM = 0.014; SEED = 20261206
# review fix 1 (before any result): 13:00 closes are named, because one-minute rows can be carried forward after the close
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24", "2021-11-26",
         "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}


def RESERVED(x):                                                                    # review 5: calendar 2021 and 2 Dec 2025 - 2 Dec 2026 stay untouched
    return "2021-01-01" <= x <= "2021-12-31" or "2025-12-02" <= x <= "2026-12-02"


def calendar():
    S = pd.read_csv(f"{HOME}/fwdD/data/{ROOT}_daily_current.csv"); d = S.date.astype(str).str[:10].tolist()
    assert len(d) == len(set(d)) and d == sorted(d), "daily dates not unique and in order"
    s = pd.read_csv(f"{HOME}/fwdD/data/SPY_daily_current.csv").date.astype(str).str[:10]
    assert [x for x in d if T0 <= x <= T1] == [x for x in s if T0 <= x <= T1], "fund calendar differs from SPY's"
    return d, dict(zip(S.date.astype(str).str[:10], S.close))
F2LEDGER = os.path.join(HOME, "mm", "gex", "friend2_spend.json")
J = lambda n: os.path.join(HERE, n)                                             # noqa: E731


def days():
    d, c = calendar(); nx = {x: d[d.index(x) + 1] for x in d[:-1]}
    D = [x for x in d if T0 <= x <= T1 and x in nx and not RESERVED(x) and not RESERVED(nx[x])]          # neither the day nor its next session reserved
    return D, {x: nx[x] for x in D}, c


def signal_days():
    P = json.load(open(f"{HOME}/dipq/plan.json")); return {v["date"]: v["tg"] for v in P.values() if v["fund"] == ROOT and T0 <= v["date"] <= T1}


def client():
    import databento as db
    from friend2_db_key_v1 import load_key
    return db.Historical(load_key())


def plan():
    cl = client(); D, NX, C = days(); P = json.load(open(J("plan.json"))) if os.path.exists(J("plan.json")) else {}
    SG = signal_days(); assert SG, "no signal day found"; Dset = set(D)
    print(f"signal days {len(SG)}, of which outside the reserved windows {sum(1 for x in SG if x in Dset)}", flush=True)
    rng = np.random.default_rng(SEED); D = [d for d in D if d in SG or rng.random() < 0.25]   # control: a seeded quarter of other sessions
    P = {k: v for k, v in P.items() if k in set(D)}                                 # review 5: drop any entry planned before the reserved windows were excluded
    for i, d in enumerate(D):
        if d in P: continue
        exps = [e.strftime("%y%m%d") for e in pd.date_range(pd.Timestamp(d) + pd.Timedelta(days=1), pd.Timestamp(d) + pd.Timedelta(days=7)) if e.weekday() < 5]
        ks = [round(C[d] * 2) / 2 + 0.5 * j for j in range(-8, 9)]              # the $0.50 grid within $4 of the close
        cand = [f"{ROOT:<6s}{e}{r}{int(round(k * 1000)):08d}" for e in exps for k in ks for r in "CP"]
        res = cl.symbology.resolve(dataset=DATASET, symbols=cand, stype_in="raw_symbol", stype_out="instrument_id", start_date=d,
                                   end_date=(pd.Timestamp(d) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")).get("result", {})
        live = [s for s in cand if res.get(s)]
        e1 = min((s[6:12] for s in live), default=None)
        P[d] = dict(x=NX[d], exp=e1, syms=[s for s in live if s[6:12] == e1])
        if i % 100 == 0:
            json.dump(P, open(J("plan.json"), "w")); print(f"{i}/{len(D)} days planned", flush=True)
    json.dump(P, open(J("plan.json"), "w"))
    print(f"plan: {len(P)} days, {sum(1 for v in P.values() if v['exp'])} with a listed expiry, "
          f"{sum(1 for v in P.values() if v['exp'] and '20' + v['exp'][:2] + '-' + v['exp'][2:4] + '-' + v['exp'][4:] == v['x'])} where it is the next session (free)", flush=True)


def requests():
    P = json.load(open(J("plan.json"))); R = {}
    for d, v in P.items():
        R.setdefault(d, set()).update(v["syms"]); R.setdefault(v["x"], set()).update(s for s in v["syms"] if s[12] == "C")
    return {k: sorted(v) for k, v in sorted(R.items()) if v}


def window(day, early):
    h = 12 if early else 15
    return (pd.Timestamp(f"{day} {h}:54", tz=NY).tz_convert("UTC").isoformat(), pd.Timestamp(f"{day} {h + 1}:05", tz=NY).tz_convert("UTC").isoformat())


def cost():
    cl = client(); R = requests(); C = json.load(open(J("cost.json"))) if os.path.exists(J("cost.json")) else {}; miss = {}
    for i, (dd, syms) in enumerate(R.items()):
        if dd in C: continue
        kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol")
        try:
            s, e = window(dd, dd in EARLY); c = float(cl.metadata.get_cost(start=s, end=e, **kw))   # review 6: no 13:00 fallback on a normal day
            C[dd] = c
        except Exception as exc:
            miss[dd] = f"{type(exc).__name__}: {str(exc)[:160]}"; print("NOT PRICED", dd, miss[dd], flush=True)
        if i % 100 == 0:
            json.dump(C, open(J("cost.json"), "w")); print(f"{i}/{len(R)} days costed, running ${sum(C.values()):.6f}", flush=True)
    json.dump(C, open(J("cost.json"), "w")); json.dump(miss, open(J("cost_missing.json"), "w"), indent=1)
    print(f"cost: {len(R)} day requests, {len(miss)} not priced; total ${sum(C.values()):.6f} (script cap ${MAX_USD}); nothing bought", flush=True)


def f2_add(entry):
    with open(F2LEDGER + ".lock", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); L = json.load(open(F2LEDGER))
        L["requests"].append(entry); L["total_usd"] = float(L["total_usd"]) + entry["usd"]
        with open(F2LEDGER + ".tmp", "w") as fh: json.dump(L, fh, indent=1)
        os.replace(F2LEDGER + ".tmp", F2LEDGER)


def pull(approved):
    cap = min(MAX_USD, approved); R = requests(); os.makedirs(QD, exist_ok=True); failed = {}
    CC = json.load(open(J("cost.json"))); MS = json.load(open(J("cost_missing.json")))                     # review 4: nothing is bought unless the whole set fits
    assert set(CC) == set(R) and not MS and sum(CC.values()) <= cap, f"cost step incomplete or over the cap (${sum(CC.values()):.6f} vs ${cap}): nothing bought"
    cl = client()
    assert isinstance(json.load(open(F2LEDGER))["requests"], list)               # the shared ledger must be readable before anything is bought
    L = json.load(open(J("spend.json"))) if os.path.exists(J("spend.json")) else dict(total_usd=0.0, n=0)
    for dd, syms in R.items():
        fn = os.path.join(QD, f"{dd}.parquet")
        if os.path.exists(fn): continue
        try:
            df = None
            for early in ((True,) if dd in EARLY else (False,)):                       # review 6
                s, e = window(dd, early); kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=s, end=e)
                c = float(cl.metadata.get_cost(**kw))
                if c == 0 and not early: continue
                if L["total_usd"] + c > cap:
                    print(f"STOP at {dd}: ${c:.6f} would cross ${cap} (${L['total_usd']:.6f} spent)", flush=True)
                    json.dump(L, open(J("spend.json"), "w")); json.dump(failed, open(J("pull_failed.json"), "w"), indent=1); return
                L["total_usd"] += c; L["n"] += 1; json.dump(L, open(J("spend.json"), "w"))   # reserved before the paid call, never refunded
                f2_add(dict(day=f"{dd} f1qd {ROOT} {SCHEMA} {'12:54' if early else '15:54'}", usd=c, n=len(syms), note=f"f1qd_v1 {ROOT}", at=time.strftime("%Y-%m-%dT%H:%M:%S")))
                df = cl.timeseries.get_range(**kw).to_df()
                if len(df): break
            df = df.reset_index() if df is not None else pd.DataFrame()
            df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
        except Exception as exc:                                                  # no file is written, so a rerun retries the day
            failed[dd] = f"{type(exc).__name__}: {str(exc)[:160]}"; print("FAILED", dd, failed[dd], flush=True)
        if L["n"] % 200 == 0: print(f"{dd}: ${L['total_usd']:.6f} ({L['n']} requests)", flush=True)
    json.dump(failed, open(J("pull_failed.json"), "w"), indent=1)
    print(f"pull done: ${L['total_usd']:.6f} spent, {L['n']} requests, {len(failed)} days failed (rerun to retry them)", flush=True)


def load(day):
    fn = os.path.join(QD, f"{day}.parquet")
    if not os.path.exists(fn): return None
    q = pd.read_parquet(fn)
    if not len(q): return pd.DataFrame(columns=["exp", "cp", "K", "qm", "bid", "ask"]), 0
    t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert(NY); s = q.symbol.astype(str)
    ev = pd.to_datetime(q.ts_event, utc=True).dt.tz_convert(NY) if "ts_event" in q else t
    q = pd.DataFrame(dict(exp=s.str[6:12], cp=s.str[12], K=s.str[13:21].astype(int) / 1000, qm=(t.dt.hour * 60 + t.dt.minute).astype(int),
                          bid=q.bid_px_00.astype(float), ask=q.ask_px_00.astype(float), em=(ev.dt.hour * 60 + ev.dt.minute).astype(int))).drop_duplicates(["exp", "cp", "K", "qm"])
    return q, (-180 if day in EARLY else 0)                                                       # review 6: a 13:00 close only on the named days


def atm(q, exp, minute, off=0.0):
    """(strike, call ask, call bid) by put-call parity at the first of minute .. minute + 2 that has a valid pair, or None"""
    for m in (minute, minute + 1, minute + 2):
        g = q[(q.exp == exp) & (q.qm == m) & (q.ask > 0) & (q.bid >= 0) & (q.bid <= q.ask)]
        c = g[g.cp == "C"].set_index("K"); p = g[g.cp == "P"].set_index("K"); ks = c.index.intersection(p.index)
        if len(ks):
            cm, pm_ = (c.bid + c.ask).reindex(ks) / 2, (p.bid + p.ask).reindex(ks) / 2; K = (cm - pm_).abs().idxmin()
            fwd = float(K + cm[K] - pm_[K])
            if off:                                                             # cycle 33 line: the listed call strike nearest to `off` below the forward (in the money)
                K = c.index[np.argmin(np.abs(c.index.to_numpy() - fwd * (1 - off)))]
            return float(K), float(c.ask[K]), float(c.bid[K]), fwd, bool(K <= c.index.min() + 1e-9), int(c.em[K])   # forward, strike at the range edge, last update minute
    return None


def tstat(a):
    a = np.asarray(a, float); return float(a.mean() / (a.std(ddof=1) / np.sqrt(len(a)))) if len(a) > 2 else float("nan")


def welch(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    return float((a.mean() - b.mean()) / np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))) if len(a) > 2 and len(b) > 2 else float("nan")


def score():
    P = json.load(open(J("plan.json"))); SG = signal_days(); rows = []; drop = dict(no_expiry=0, expiry_before_next_session=0, no_file=0, no_entry=0, exit_day_has_no_quotes=0)
    CAL, CLOSE = calendar(); IX = {x: k for k, x in enumerate(CAL)}; assert not any(RESERVED(x) or RESERVED(v["x"]) for x, v in P.items())
    for d, v in sorted(P.items()):
        r = dict(date=d, x=v["x"], tg=SG.get(d), i=IX[d])                       # review 3: session number in the full calendar
        if not v["exp"]: drop["no_expiry"] += 1; rows.append(r); continue
        if "20" + v["exp"][:2] + "-" + v["exp"][2:4] + "-" + v["exp"][4:] < v["x"]:                # review fix 4: the expiry fell on a closed day
            drop["expiry_before_next_session"] += 1; rows.append(r); continue
        a = load(d); b = load(v["x"])
        if a is None or b is None: drop["no_file"] += 1; rows.append(r); continue
        (qd, od), (qx, ox) = a, b; r["next_day"] = ("20" + v["exp"][:2] + "-" + v["exp"][2:4] + "-" + v["exp"][4:]) == v["x"]
        for nm, minute, off in (("r1601", 961, 0.0), ("r1555", 955, 0.0), ("ritm", 961, 0.01)):
            e = atm(qd, v["exp"], minute + od, off)
            if e is None:
                if nm == "r1601": drop["no_entry"] += 1
                continue
            w = qx[(qx.exp == v["exp"]) & (qx.cp == "C") & (qx.qm >= 955 + ox) & (qx.qm <= 958 + ox)]
            if not len(w):                                                         # review fix 3: no call of this expiry has an exit row = a data gap, dropped and counted
                drop["exit_day_has_no_quotes"] += nm == "r1601"; continue
            g = w[w.K == e[0]].sort_values("qm")                                  # other calls have rows but this one has none: $0 as designed, listed below
            bid = float(g.bid.iloc[0]) if len(g) else np.nan; bid = bid if np.isfinite(bid) and bid > 0 else 0.0
            r[nm] = (bid - e[1] - COMM) / e[1] * 100; r[nm + "_prem"] = e[1]; r[nm + "_exit_row"] = bool(len(g)); r[nm + "_K"] = e[0]; r[nm + "_entry_bid"] = e[2]; r[nm + "_exit_bid"] = bid
            r[nm + "_fwd_gap"] = e[3] - float(CLOSE[d]); r[nm + "_edge"] = e[4]; r[nm + "_stale"] = e[5] < 960 + od  # free checks: forward vs close, range edge, book not updated after the close
        rows.append(r)
    R = pd.DataFrame(rows).set_index("date"); R.to_csv(J(f"f1qd_{ROOT}_sessions_v1.csv")); res = dict(drops=drop, sessions=int(len(R)), signal_days=int(R.tg.notna().sum()))
    sig = R[R.tg.notna()].copy(); sig["first"] = sig.i.diff().fillna(99) > 5      # a new episode: more than 5 sessions since the last signal (as cycle 29's addendum)
    R0 = pd.DataFrame(rows); res["checks"] = {c: int(R0[c].fillna(False).astype(bool).sum()) for c in ("r1601_edge", "r1601_stale", "ritm_edge", "ritm_stale") if c in R0}
    if "r1601_fwd_gap" in R0: res["checks"]["r1601_forward_more_than_1_from_close"] = int((R0["r1601_fwd_gap"].abs() > 1).sum())
    for lab, col, mask in (("P1 next-day expiry, 16:01 entry", "r1601", True), ("P2 all expiries, 16:01 entry (PRIMARY here)", "r1601", False),
                           ("P1 next-day expiry, 15:55 entry (comparison only)", "r1555", True),
                           ("P1 next-day expiry, 16:01 entry, call about 1% in the money (cycle 33 line; the pulled strikes reach $4 below the close)", "ritm", True)):
        f = (lambda X: X[(X.next_day == True) if mask else X.next_day.notna()][col].dropna())   # noqa: E712
        a, b = f(sig), f(R[R.tg.isna()]); fi = sig["first"].reindex(a.index)
        res[lab] = dict(signal_n=int(len(a)), signal_mean_pct=round(float(a.mean()), 1), signal_t=round(tstat(a), 2), win=round(float((a > 0).mean()), 2),
                        median_pct=round(float(a.median()), 1), without_best_3=round(float(a.sort_values().iloc[:-3].mean()), 1), median_premium=round(float(sig[col + "_prem"].reindex(a.index).median()), 2),
                        exits_with_no_row=[x for x in a.index if not bool(sig.loc[x, col + "_exit_row"])],
                        raw=[float(a.mean()), welch(a, b), welch(a[~fi], a[fi])],
                        control_n=int(len(b)), control_mean_pct=round(float(b.mean()), 1), signal_minus_control_welch_t=round(welch(a, b), 2),
                        first_of_episode=[int(fi.sum()), round(float(a[fi].mean()), 1)], follow_on=[int((~fi).sum()), round(float(a[~fi].mean()), 1)],
                        follow_on_minus_first_welch_t=round(welch(a[~fi], a[fi]), 2),
                        by_year={y: [int(len(g)), round(float(g.mean()), 1)] for y, g in a.groupby(a.index.str[:4])},
                        by_trigger={k: [int(len(g)), round(float(g.mean()), 1)] for k, g in a.groupby(sig.tg.reindex(a.index))})
        print(lab); [print("   ", k, x) for k, x in res[lab].items()]
    p2 = res["P2 all expiries, 16:01 entry (PRIMARY here)"]                     # review 7: P2 decides here; the pooled step gives the verdict
    res["fund_reading_P2"] = ("SUPPORTS" if p2["raw"][0] > 0 and p2["raw"][1] >= 1 else "CONTRADICTS" if p2["raw"][0] <= 0 or p2["raw"][1] <= 0 else "UNCLEAR")
    res["verdict_H2_split"] = "SUPPORTED" if p2["raw"][2] >= 1 else "NOT SUPPORTED"
    c29 = ""                                                                    # pooling with SPY is done in the pooled step
    if False:
        o = pd.read_csv(c29); o = o[o.tg.notna()].f1.dropna(); a = sig[sig.next_day == True].r1601.dropna(); al = np.concatenate([a.values, o.values])   # noqa: E712
        res["pooled_2016_2026"] = dict(n=int(len(al)), mean_pct=round(float(al.mean()), 1), t=round(tstat(al), 2), bar="candidate leg only if t >= 2.5")
    print({k: v for k, v in res.items() if not k.startswith("P")}); json.dump(res, open(J(f"f1qd_{ROOT}_results_v1.json"), "w"), indent=1)


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "pull":
        if len(sys.argv) != 4 or sys.argv[2] != "--approved": sys.exit("pull needs --approved USD (the amount the owner said yes to)")
        pull(float(sys.argv[3]))
    elif step in ("plan", "cost", "score"): globals()[step]()
    else: sys.exit(__doc__)
