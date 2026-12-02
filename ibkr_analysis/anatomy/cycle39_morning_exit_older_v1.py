"""Cycle 39 (design: CYCLE_LOG_0dte_v1.md, "Cycle 39 design"; committed to git BEFORE any quote is requested).
Cycle 38 (SPX, 2022-2026): the overnight call after a dip-buy signal is better sold the next morning (10:30) than at 15:55. This is the same
question on the out-of-period trades of cycle 30: the SPY calls of the 84 signal days of January 2016 - April 2022.
The contract is cycle 30's own (bought at the 16:01 ask on the signal day; strike and premium read from ~/mm/conf_v1/c30/cycle30_sessions_v1.csv,
expiry from c30/plan.json). New data: that one contract's quotes on the next session X from 09:35 to 12:06 New York.
Exit = the bid at 09:36, 10:30 or 12:00 (first row within 3 minutes after the stamp); missing / NaN / <= 0 bid = $0; $1.40 a contract round trip.
Compared on the same days with cycle 30's 15:55 exit. P1 = the 43 trades whose expiry is the next session; P2 = all 84.
Steps (train2, ~/mm/conf_v1/c39; the key is the second friend's, read by ~/mm/gex/friend2_db_key_v1.py, never printed):
  cost   free: the exact price of every request -> cost.json     pull --approved USD   PAID, only after the owner's yes     score   no key"""
import fcntl, json, os, sys, time
import numpy as np, pandas as pd

HOME = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); QD = os.path.join(HERE, "quotes"); C30 = os.path.join(HOME, "mm", "conf_v1", "c30")
sys.path.insert(0, os.path.join(HOME, "mm", "gex")); DATASET, SCHEMA, NY = "OPRA.PILLAR", "cbbo-1m", "America/New_York"; MAX_USD = 0.10; COMM = 0.014
F2LEDGER = os.path.join(HOME, "mm", "gex", "friend2_spend.json"); EXITS = dict(X0936=576, X1030=630, X1200=720)
J = lambda n: os.path.join(HERE, n)                                             # noqa: E731


def trades():
    R = pd.read_csv(os.path.join(C30, "cycle30_sessions_v1.csv")); R = R[R.tg.notna() & R.r1601_K.notna()].copy(); P = json.load(open(os.path.join(C30, "plan.json")))
    R["sym"] = [f"{'SPY':<6s}{P[d]['exp']}C{int(round(k * 1000)):08d}" for d, k in zip(R.date, R.r1601_K)]; return R.reset_index(drop=True)


def client():
    import databento as db
    from friend2_db_key_v1 import load_key
    return db.Historical(load_key())


def kw(r):
    return dict(dataset=DATASET, symbols=[r.sym], schema=SCHEMA, stype_in="raw_symbol", start=pd.Timestamp(f"{r.x} 09:35", tz=NY).tz_convert("UTC").isoformat(),
                end=pd.Timestamp(f"{r.x} 12:06", tz=NY).tz_convert("UTC").isoformat())


def cost():
    cl = client(); C = {}
    for r in trades().itertuples(): C[r.date] = float(cl.metadata.get_cost(**kw(r)))
    json.dump(C, open(J("cost.json"), "w"), indent=0); print(f"cost: {len(C)} requests, {sum(1 for v in C.values() if v == 0)} priced at zero; total ${sum(C.values()):.6f} (script cap ${MAX_USD}); nothing bought", flush=True)


def f2_add(entry):
    with open(F2LEDGER + ".lock", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX); L = json.load(open(F2LEDGER)); L["requests"].append(entry); L["total_usd"] = float(L["total_usd"]) + entry["usd"]
        with open(F2LEDGER + ".tmp", "w") as fh: json.dump(L, fh, indent=1)
        os.replace(F2LEDGER + ".tmp", F2LEDGER)


def pull(approved):
    cap = min(MAX_USD, approved); cl = client(); os.makedirs(QD, exist_ok=True); failed = {}
    assert isinstance(json.load(open(F2LEDGER))["requests"], list)
    L = json.load(open(J("spend.json"))) if os.path.exists(J("spend.json")) else dict(total_usd=0.0, n=0)
    for r in trades().itertuples():
        fn = os.path.join(QD, f"{r.date}.parquet")
        if os.path.exists(fn): continue
        try:
            k = kw(r); c = float(cl.metadata.get_cost(**k))
            if L["total_usd"] + c > cap: print(f"STOP at {r.date}: ${c:.6f} would cross ${cap}", flush=True); break
            L["total_usd"] += c; L["n"] += 1; json.dump(L, open(J("spend.json"), "w"))          # reserved before the paid call, never refunded
            f2_add(dict(day=f"{r.x} c39 {SCHEMA} 09:35", usd=c, n=1, note="cycle39_morning_exit_older_v1", at=time.strftime("%Y-%m-%dT%H:%M:%S")))
            df = cl.timeseries.get_range(**k).to_df().reset_index(); df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
        except Exception as exc:
            failed[r.date] = f"{type(exc).__name__}: {str(exc)[:160]}"; print("FAILED", r.date, failed[r.date], flush=True)
    json.dump(failed, open(J("pull_failed.json"), "w"), indent=1); print(f"pull done: ${L['total_usd']:.6f} spent, {L['n']} requests, {len(failed)} failed (rerun to retry them)", flush=True)


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    sd = a.std(ddof=1); return dict(n=int(len(a)), mean=round(float(a.mean()), 1), t=round(float(a.mean() / (sd / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean()), 2),
                                    median=round(float(np.median(a)), 1), without_best_3=round(float(np.sort(a)[:-3].mean()), 1), strength=round(float(a.mean() / sd), 3), raw_strength=float(a.mean() / sd), raw_mean=float(a.mean()))


def score():
    R = trades(); drop = dict(no_file=0)
    for xn in EXITS: R[xn] = np.nan
    for i, r in R.iterrows():
        fn = os.path.join(QD, f"{r.date}.parquet")
        if not os.path.exists(fn): drop["no_file"] += 1; continue
        q = pd.read_parquet(fn)
        if len(q):
            t = pd.to_datetime(q.ts_recv, utc=True).dt.tz_convert(NY); q = q.assign(qm=(t.dt.hour * 60 + t.dt.minute).astype(int)).sort_values("qm")
        for xn, m in EXITS.items():
            g = q[(q.qm >= m) & (q.qm <= m + 3)] if len(q) else q
            if not len(g): drop[xn + "_no_row"] = drop.get(xn + "_no_row", 0) + 1; continue
            b = float(g.bid_px_00.iloc[0]); b = b if np.isfinite(b) and b > 0 else 0.0; R.loc[i, xn] = (b - r.r1601_prem - COMM) / r.r1601_prem * 100
    R.to_csv(J("cycle39_sessions_v1.csv"), index=False); res = dict(drops=drop)
    for lab, X in (("P1 next-day expiry", R[R.next_day == True]), ("P2 all expiries", R)):       # noqa: E712
        res[lab] = {}
        for xn in list(EXITS) + ["r1601"]:
            both = X[[xn, "r1601"]].dropna(); a = st(X[xn]); a["same_days_1555_exit"] = st(both.r1601) if xn != "r1601" else None; res[lab]["X1555 (cycle 30)" if xn == "r1601" else xn] = a
        print(lab); [print("   ", k_, {q: v for q, v in a.items() if not q.startswith("raw")}) for k_, a in res[lab].items()]
    a = res["P1 next-day expiry"]["X1030"]; b = a["same_days_1555_exit"]
    res["verdict"] = ("CONFIRMS" if a["raw_mean"] > 0 and a["raw_strength"] >= 1.25 * b["raw_strength"] and a["raw_strength"] > 0 else "SUPPORTS" if a["raw_mean"] > 0 and a["raw_strength"] > b["raw_strength"] else "CONTRADICTS")
    print("verdict (P1, 10:30 exit against the 15:55 exit on the same days):", res["verdict"]); json.dump(res, open(J("cycle39_results_v1.json"), "w"), indent=1)


if __name__ == "__main__":
    step = sys.argv[1] if len(sys.argv) > 1 else ""
    if step == "pull":
        if len(sys.argv) != 4 or sys.argv[2] != "--approved": sys.exit("pull needs --approved USD (the amount the owner said yes to)")
        pull(float(sys.argv[3]))
    elif step in ("cost", "score"): globals()[step]()
    else: sys.exit(__doc__)
