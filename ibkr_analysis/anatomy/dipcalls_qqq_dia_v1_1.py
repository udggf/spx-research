"""Dip-buy calls v2.0 on QQQ / DIA (and SPY as reference) with REAL OPRA quotes. PREREG_2026-11-26_dipcalls-qqq-dia_v1.md
(amendment of 1 Dec 2026). v1.1 of dipcalls_qqq_dia_v1.py, which is kept unchanged as the record.
train2 ~/dipq, venv ~/mm/venv.  Steps (key ONLY from DATABENTO_API_KEY = the second friend's key, never printed, no file fallback):
  python -I dipcalls_qqq_dia_v1_1.py plan       free symbol checks -> plan.json (a LISTED contract for every signal day, or none)
  python -I dipcalls_qqq_dia_v1_1.py cost       free cost check of every request pull may make -> cost.json (nothing bought)
  python -I dipcalls_qqq_dia_v1_1.py pull       paid, hard cap MAX_USD for the whole pull (ledgers spend.json and
                                                ~/mm/gex/friend2_spend.json, reserved before each request)
  python -I dipcalls_qqq_dia_v1_1.py sim        no key: books and per-fund results -> out/
Changes from v1 (1 Dec 2026):
  - plan: a candidate counts as listed only if symbology.resolve maps it to an instrument (v1 tested `s in res`, but resolve
    lists not-found symbols in "result" with an empty mapping, so v1 chose 192 of 479 contracts that do not exist);
    expiry candidates are the weekdays from the target to target + 14 days, as the prereg says (v1 used + 35).
  - load_key: DATABENTO_API_KEY is required; no fallback to ~/.databento_key.
  - cost: where the 15:45-15:56 window has no data ($0, e.g. an early close) it also prices the 12:45-12:56 window, which
    is what pull then requests (those days are listed in cost_early_days.json); a day that cannot be priced is logged in
    cost_missing.json instead of stopping the run.
  - pull: requests the 12:45 window exactly when cost prices it; a failing day is logged in pull_failed.json and skipped
    (no file is written, so a rerun retries it); each paid request is also added to ~/mm/gex/friend2_spend.json, and the
    pull refuses to start if that ledger cannot be read.
  - sim: also writes out/contract_rule_check.csv (the one contract rule, per fund and trigger).
Amendment 1b (1 Dec 2026, from the pre-result audit; before any quote was requested):
  - plan: strike candidates are the $1 grid +/- 5 (was +/- 3), so a $5 or $10 strike grid is always reached.
  - sim: a quote counts only when bid > 0 and ask > 0 (a NaN bid used to turn the whole account into NaN); a missing exit
    quote is $0.00 on the exit day (the old code borrowed a price from up to 3 days later: look-ahead), as dipcalls_oos_v1.py;
    lines with $1.40 a contract round trip, whole contracts and a one-third-size three-fund book are reported beside the
    pre-registered line; the drop counts are per run (they were summed over all runs).
"""
import fcntl
import json
import os
import sys
import time

import numpy as np
import pandas as pd

HOME = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); QD = os.path.join(HERE, "quotes")
sys.path.insert(0, f"{HOME}/fwdV")
from fwd_v20_tracker_v1 import signals, expiry_for, TRIG  # noqa: E402

DATASET, SCHEMA = "OPRA.PILLAR", "cbbo-1m"
FUNDS = ["SPY", "QQQ", "DIA"]; T0, T1 = "2016-01-04", "2026-11-20"; MAX_USD = 0.50; HOLD_A, HOLD_BC = 5, 10
EXP_SEARCH_DAYS = 14                                                    # prereg: every weekday from the target to target + 14 days
F2LEDGER = os.path.join(HOME, "mm", "gex", "friend2_spend.json")        # the second friend's Databento spend ledger


def osi(root, exp, k):
    return f"{root:<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}C{int(round(k * 1000)):08d}"


def load_key():
    key = os.environ.get("DATABENTO_API_KEY", "").strip()
    if not key:
        sys.exit("DATABENTO_API_KEY is not set: v1.1 takes only the second friend's key from the environment (no file fallback)")
    return key


def fund_signals(f):
    S = pd.read_csv(f"{HOME}/fwdD/data/{f}_daily_current.csv"); S["date"] = S.date.astype(str).str[:10]
    dv = pd.read_csv(f"{HOME}/fwdD/data/{f}_div_current.csv")
    VX = pd.read_csv(f"{HOME}/mm/oos/VIX_History_ext.csv"); VX["date"] = pd.to_datetime(VX.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    vm = VX.set_index("date").CLOSE
    return signals(S, dv, np.array([vm.get(x, np.nan) for x in S.date.values]))


def first_trigger(G, t):
    for tg in ("A", "B", "C"):
        if G[tg][t]:
            return tg
    return None


def window(day, early):
    h = 12 if early else 15
    s = pd.Timestamp(f"{day} {h}:45", tz="America/New_York").tz_convert("UTC"); e = pd.Timestamp(f"{day} {h}:56", tz="America/New_York").tz_convert("UTC")
    return s.isoformat(), e.isoformat()


def plan():
    import databento as db
    cl = db.Historical(load_key()); P = {}; nsig = 0; nok = 0
    for f in FUNDS:
        G = fund_signals(f); d, c, n = G["d"], G["c"], G["n"]
        for t in range(n):
            if not (T0 <= d[t] <= T1):
                continue
            tg = first_trigger(G, t)
            if tg is None:
                continue
            nsig += 1; R = TRIG[tg]; K = float(round(R["mult"] * c[t])); ex = expiry_for(d[t], R["mind"], friday=(tg == "A"))
            exps = [e.strftime("%Y-%m-%d") for e in pd.date_range(ex, ex + pd.Timedelta(days=EXP_SEARCH_DAYS)) if e.weekday() < 5]
            ks = [K + j for j in range(-5, 6)]           # $1 grid +/- 5 (amendment 1b): always reaches a $5 or $10 strike grid
            cand = [osi(f, e, k) for e in exps for k in ks]
            res = cl.symbology.resolve(dataset=DATASET, symbols=cand, stype_in="raw_symbol", stype_out="instrument_id", start_date=d[t],
                                       end_date=(pd.Timestamp(d[t]) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")).get("result", {})
            live = [s for s in cand if res.get(s)]       # mapped to an instrument that day (not-found symbols come back with [])
            if not live:
                P[f"{f}|{d[t]}"] = dict(fund=f, date=d[t], tg=tg, sym=None); continue
            e1 = min(s[6:12] for s in live); same = [s for s in live if s[6:12] == e1]
            sym = min(same, key=lambda s: abs(int(s[13:]) / 1000 - K)); exp = "20" + e1[:2] + "-" + e1[2:4] + "-" + e1[4:6]
            hold = HOLD_A if tg == "A" else HOLD_BC
            days = [d[j] for j in range(t, min(t + hold, n - 1) + 1) if d[j] <= exp]
            P[f"{f}|{d[t]}"] = dict(fund=f, date=d[t], tg=tg, sym=sym, exp=exp, K=int(sym[13:]) / 1000, days=days); nok += 1
            if nsig % 50 == 0:
                print(f"{nsig} signal days checked ({nok} with a listed contract)", flush=True)
    json.dump(P, open(os.path.join(HERE, "plan.json"), "w"), indent=0)
    print(f"plan: {nsig} signal days, {nok} with a listed contract, {nsig - nok} without -> plan.json (free; nothing bought)", flush=True)


def requests():
    P = json.load(open(os.path.join(HERE, "plan.json"))); R = {}
    for p in P.values():
        if p["sym"]:
            for dd in p["days"]:
                R.setdefault(dd, set()).add(p["sym"])
    return {k: sorted(v) for k, v in sorted(R.items())}


def cost():
    import databento as db
    cl = db.Historical(load_key()); R = requests(); C = {}; miss = {}; early_days = []
    for i, (dd, syms) in enumerate(R.items()):
        kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol")
        try:
            s, e = window(dd, False); c = float(cl.metadata.get_cost(start=s, end=e, **kw))
            if c == 0:                   # no data at 15:45-15:56 (early close): pull then requests 12:45-12:56, so price it too
                s, e = window(dd, True); c += float(cl.metadata.get_cost(start=s, end=e, **kw)); early_days.append(dd)
            C[dd] = c
        except Exception as exc:         # e.g. a day not published yet: logged, and pull would skip it the same way
            miss[dd] = dict(n_contracts=len(syms), error=f"{type(exc).__name__}: {str(exc)[:200]}")
            print(f"NOT PRICED {dd}: {miss[dd]['error']}", flush=True)
        if i % 200 == 0:
            print(f"{i}/{len(R)} days costed, running ${sum(C.values()):.6f}", flush=True)
    json.dump(C, open(os.path.join(HERE, "cost.json"), "w"), indent=0)
    json.dump(miss, open(os.path.join(HERE, "cost_missing.json"), "w"), indent=1)
    json.dump(early_days, open(os.path.join(HERE, "cost_early_days.json"), "w"), indent=0)      # should be early-close days only
    print(f"cost: {len(R)} day requests, {sum(len(v) for v in R.values())} contract-days, {len(early_days)} priced at 12:45-12:56, "
          f"{len(miss)} not priced; total ${sum(C.values()):.6f} (cap ${MAX_USD}); nothing bought", flush=True)


def f2_add(entry):
    """Add one request to the second friend's shared ledger: locked read-modify-write, then an atomic replace."""
    with open(F2LEDGER + ".lock", "a") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        L = json.load(open(F2LEDGER)) if os.path.exists(F2LEDGER) else dict(total_usd=0.0, requests=[])
        L.setdefault("requests", []).append(entry); L["total_usd"] = float(L.get("total_usd", 0.0)) + entry["usd"]
        with open(F2LEDGER + ".tmp", "w") as fh:
            json.dump(L, fh, indent=1)
        os.replace(F2LEDGER + ".tmp", F2LEDGER)


def pull():
    import databento as db
    cl = db.Historical(load_key()); R = requests(); os.makedirs(QD, exist_ok=True); failed = {}
    try:                                         # the shared ledger must be readable before anything is reserved or bought
        assert isinstance(json.load(open(F2LEDGER))["requests"], list)
    except Exception as exc:
        sys.exit(f"friend2 ledger {F2LEDGER} unreadable ({type(exc).__name__}): fix it before pulling; nothing reserved or bought")
    LP = os.path.join(HERE, "spend.json"); L = json.load(open(LP)) if os.path.exists(LP) else dict(total_usd=0.0, n=0)
    FP = os.path.join(HERE, "pull_failed.json")
    for dd, syms in R.items():
        fn = os.path.join(QD, f"{dd}.parquet")
        if os.path.exists(fn):
            continue
        try:
            df = None
            for early in (False, True):
                s, e = window(dd, early); kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=s, end=e)
                c = float(cl.metadata.get_cost(**kw))
                if c == 0 and not early:
                    continue                     # no data at 15:45-15:56 (early close): request 12:45-12:56, as cost() prices it
                if L["total_usd"] + c > MAX_USD:
                    print(f"STOP at {dd}: ${c:.6f} would cross the cap (${L['total_usd']:.6f} spent)", flush=True)
                    json.dump(L, open(LP, "w")); json.dump(failed, open(FP, "w"), indent=1); return
                L["total_usd"] += c; L["n"] += 1; json.dump(L, open(LP, "w"))          # reserved before the paid call, never refunded
                f2_add(dict(day=f"{dd} dipq {SCHEMA} {'12:45' if early else '15:45'}", usd=c, n=len(syms), note="dipcalls_qqq_dia_v1_1",
                            at=time.strftime("%Y-%m-%dT%H:%M:%S")))
                df = cl.timeseries.get_range(**kw).to_df()
                if len(df):
                    break
            df = df.reset_index() if df is not None else pd.DataFrame()
            df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
        except Exception as exc:                 # log the day and go on; no file is written, so a rerun retries it
            failed[dd] = f"{type(exc).__name__}: {str(exc)[:200]}"
            print(f"FAILED {dd}: {failed[dd]}", flush=True)
            continue
        if L["n"] % 100 == 0:
            print(f"{dd}: total ${L['total_usd']:.4f} ({L['n']} requests)", flush=True)
    json.dump(failed, open(FP, "w"), indent=1)
    print(f"pull done: ${L['total_usd']:.4f} spent, {L['n']} requests, {len(failed)} days failed (rerun to retry them)", flush=True)


def quotes():
    Q = {}
    for fn in sorted(os.listdir(QD)):
        if not fn.endswith(".parquet"):
            continue
        t = pd.read_parquet(os.path.join(QD, fn))
        if not len(t):
            continue
        ts = pd.to_datetime(t.ts_recv, utc=True).dt.tz_convert("America/New_York"); m = ts.dt.hour * 60 + ts.dt.minute
        ok = ((m >= 15 * 60 + 45) & (m <= 15 * 60 + 55)) | ((m >= 12 * 60 + 45) & (m <= 12 * 60 + 55))
        t = t[ok].assign(m=m[ok]).sort_values("m").groupby("symbol").tail(1)
        for s, b, a in zip(t.symbol, t.bid_px_00, t.ask_px_00):
            if b > 0 and a > 0:                     # as dipcalls_oos_v1.quote(): a NaN or <= 0 bid or ask is no quote at all
                Q[(fn[:10], s)] = (float(b), float(a))
    return Q


def sim():
    os.makedirs(OUT, exist_ok=True); P = json.load(open(os.path.join(HERE, "plan.json"))); Q = quotes()
    SG = {f: fund_signals(f) for f in FUNDS}; dates = sorted({x for f in FUNDS for x in SG[f]["d"] if T0 <= x <= "2026-11-25"})
    ix = {f: {x: i for i, x in enumerate(SG[f]["d"])} for f in FUNDS}; res = {}

    # The one contract rule (TRIG mult / expiry target / +14-day listed search), applied unchanged to every fund: no re-choosing per market.
    rows = []
    for p in P.values():
        f, x, tg = p["fund"], p["date"], p["tg"]; R = TRIG[tg]; close = float(SG[f]["c"][ix[f][x]]); K0 = float(round(R["mult"] * close))
        r = dict(fund=f, trigger=tg, mult=R["mult"], mind=R["mind"], listed=1.0 if p["sym"] else 0.0)
        if p["sym"]:
            tgt = expiry_for(x, R["mind"], friday=(tg == "A")); ex = pd.Timestamp(p["exp"])
            r.update(k_over_close=p["K"] / close, k_minus_target=p["K"] - K0, days_to_exp=(ex - pd.Timestamp(x)).days,
                     days_after_target=(ex - pd.Timestamp(tgt)).days, friday=1.0 if ex.weekday() == 4 else 0.0)
        rows.append(r)
    RC = pd.DataFrame(rows).groupby(["fund", "trigger"]).agg(
        signals=("listed", "size"), listed=("listed", "sum"), mult=("mult", "first"), mind=("mind", "first"),
        k_over_close_median=("k_over_close", "median"), k_minus_target_max_abs=("k_minus_target", lambda v: v.abs().max()),
        days_to_exp_median=("days_to_exp", "median"), days_after_target_max=("days_after_target", "max"), friday_share=("friday", "mean"))
    RC.to_csv(os.path.join(OUT, "contract_rule_check.csv")); print("contract rule check:\n" + RC.round(3).to_string(), flush=True)

    def run(funds, mode, size=1.0, whole=False, fee=0.0):
        """size scales every trigger's account fraction (1/3 = 5% / 3.33% / 1.67%); whole = whole contracts only; fee = $ per
        contract per side, paid at entry, and at exit when the call is sold above $0 (a worthless call expires unsold)."""
        notes = dict(no_contract=0, wide=0, no_quote_entry=0, below_one_contract=0, exit_no_quote_zero=0)     # per run
        cash = 5000.0; pos = {}; tr = []; eq = []; last_exit = {f: "" for f in funds}; mark = {}; fees = 0.0
        for k, x in enumerate(dates):
            for f in list(pos):
                p = pos[f]; G = SG[f]; t = ix[f][x]; held = t - ix[f][p["date"]]
                q = Q.get((x, p["sym"]))                    # valid quotes only (bid > 0 and ask > 0), so every mark is finite
                if q:
                    mark[f] = (q[0] + q[1]) / 2 if mode == "mid" else q[0]
                out = held >= 5 if p["tg"] == "A" else (bool(G["ex5"][t]) or held >= 10)
                if out or x >= p["exp"] or k == len(dates) - 1:
                    if q:
                        p1 = mark[f]
                    else:                                    # no valid quote on the exit day: $0.00 that day, never a later price
                        p1 = 0.0; notes["exit_no_quote_zero"] += 1
                    fee_out = fee * p["n"] if p1 > 0 else 0.0; fees += fee_out
                    cash += p["n"] * 100 * p1 - fee_out
                    tr.append(dict(fund=f, entry=p["date"], exit=x, trigger=p["tg"], symbol=p["sym"].replace(" ", ""), prem_in=p["p0"], prem_out=round(p1, 3),
                                   ret_pct=round((p1 / p["p0"] - 1) * 100, 2), contracts=round(p["n"], 3), stake=round(p["n"] * 100 * p["p0"], 2),
                                   pnl_usd=round(p["n"] * 100 * (p1 - p["p0"]) - p["fee_in"] - fee_out, 2), days=held))
                    del pos[f]; mark.pop(f, None); last_exit[f] = x
            equity = cash + sum(pos[f]["n"] * 100 * mark.get(f, pos[f]["p0"]) for f in pos)
            for f in funds:
                if f in pos or x <= last_exit[f] or x > T1:
                    continue
                p = P.get(f"{f}|{x}")
                if not p:
                    continue
                if not p["sym"]:
                    notes["no_contract"] += 1; continue
                q = Q.get((x, p["sym"]))
                if not q:
                    notes["no_quote_entry"] += 1; continue
                mid = (q[0] + q[1]) / 2
                if q[1] - q[0] > 0.10 * mid:
                    notes["wide"] += 1; continue
                p0 = mid if mode == "mid" else q[1]; stake = min(equity * TRIG[p["tg"]]["frac"] * size, cash)
                if stake <= 0:
                    continue
                n = stake / (p0 * 100 + fee)
                if whole:
                    n = float(int(n))
                    if n < 1:
                        notes["below_one_contract"] += 1; continue
                fee_in = fee * n; fees += fee_in; cash -= n * p0 * 100 + fee_in; pos[f] = dict(p, p0=p0, n=n, fee_in=fee_in); mark[f] = p0
            eq.append((x, cash + sum(pos[f]["n"] * 100 * mark.get(f, pos[f]["p0"]) for f in pos)))
        return pd.DataFrame(tr), pd.Series(dict(eq)), notes, fees

    def stats(E, a, b):
        e = E[(E.index >= a) & (E.index <= b)]; yrs = (pd.Timestamp(e.index[-1]) - pd.Timestamp(e.index[0])).days / 365.25
        return round(((e.iloc[-1] / e.iloc[0]) ** (1 / yrs) - 1) * 100, 2)

    PER = [("2016-19", "2016-01-01", "2019-12-31"), ("2020-23", "2020-01-01", "2023-12-31"), ("2024-26", "2024-01-01", "2026-12-31")]
    BOOKS = (("SPY alone", "SPY", ["SPY"], 1.0), ("QQQ alone", "QQQ", ["QQQ"], 1.0), ("DIA alone", "DIA", ["DIA"], 1.0),
             ("SPY+QQQ+DIA", "3fund", FUNDS, 1.0), ("SPY+QQQ+DIA one-third size", "3fund_third", FUNDS, 1 / 3))
    COSTS = (("fractional", "frac", False, 0.0),                                  # the pre-registered line
             ("fractional, $1.40 a contract round trip", "frac_fee", False, 0.70),
             ("whole contracts, $1.40 a contract round trip", "whole_fee", True, 0.70))
    for mode in ("mid", "ask_bid"):
        for name, btag, funds, size in BOOKS:
            for cname, ctag, whole, fee in COSTS:
                T, E, notes, fees = run(funds, mode, size, whole, fee); key = f"{name} | {mode} | {cname}"; tag = f"{btag}_{mode}_{ctag}"
                T.to_csv(os.path.join(OUT, f"trades_{tag}.csv"), index=False); E.to_csv(os.path.join(OUT, f"equity_{tag}.csv"))
                dd = float((1 - E / E.cummax()).max() * 100); yrs = (pd.Timestamp(E.index[-1]) - pd.Timestamp(E.index[0])).days / 365.25
                r = dict(end=round(float(E.iloc[-1]), 2), cagr_all=stats(E, T0, "2026-12-31"), worst_drop_pct=round(dd, 1), trades=len(T),
                         trades_a_year=round(len(T) / yrs, 1), fees_usd=round(fees, 2), **{f"cagr_{p}": stats(E, a, b) for p, a, b in PER}, notes=notes)
                if len(T):
                    T["per"] = np.where(T.entry < "2020", "2016-19", np.where(T.entry < "2024", "2020-23", "2024-26"))
                    r["per_trade"] = {f"{f} {p}": dict(n=len(g), win_pct=round((g.ret_pct > 0).mean() * 100), mean_pct=round(g.ret_pct.mean(), 1))
                                      for (f, p), g in T.groupby(["fund", "per"])}
                    r["per_trigger"] = {f"{f} {tg}": dict(n=len(g), mean_pct=round(g.ret_pct.mean(), 1)) for (f, tg), g in T.groupby(["fund", "trigger"])}
                res[key] = r
                print(key, {k: v for k, v in r.items() if k not in ("per_trade", "per_trigger", "notes")}, notes, flush=True)
                if ctag == "frac":
                    for k2, v in r.get("per_trade", {}).items():
                        print("   ", k2, v)
    res["setup"] = dict(headline="fractional contracts, no commission (as pre-registered); the other lines are reported beside it",
                        commission="$0.70 a contract per side ($1.40 round trip); no exit commission when the call is worth $0",
                        exit_without_quote="no valid quote (bid > 0 and ask > 0) on the exit day = $0.00 that day, as dipcalls_oos_v1.py",
                        one_third_size="each trigger's account fraction / 3: 5% / 3.33% / 1.67%", notes="counted per run")
    json.dump(res, open(os.path.join(OUT, "result.json"), "w"), indent=1)


if __name__ == "__main__":
    dict(plan=plan, cost=cost, pull=pull, sim=sim)[sys.argv[1]]()
