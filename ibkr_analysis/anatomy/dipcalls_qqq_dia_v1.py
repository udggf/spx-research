"""Dip-buy calls v2.0 on QQQ / DIA (and SPY as reference) with REAL OPRA quotes. PREREG_2026-11-26_dipcalls-qqq-dia_v1.md.
train2 ~/dipq, venv ~/mm/venv.  Steps (key from DATABENTO_API_KEY or ~/.databento_key, never printed):
  python -I dipcalls_qqq_dia_v1.py plan       free symbol checks -> plan.json (contract for every signal day, days it may be held)
  python -I dipcalls_qqq_dia_v1.py cost       free cost check of every request -> cost.json (nothing bought)
  python -I dipcalls_qqq_dia_v1.py pull       paid, hard cap MAX_USD for the whole pull (ledger spend.json, reserved before each request)
  python -I dipcalls_qqq_dia_v1.py sim        no key: books and per-fund results -> out/
"""
import json
import os
import sys

import numpy as np
import pandas as pd

HOME = os.path.expanduser("~"); HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "out"); QD = os.path.join(HERE, "quotes")
sys.path.insert(0, f"{HOME}/fwdV")
from fwd_v20_tracker_v1 import signals, expiry_for, TRIG  # noqa: E402

DATASET, SCHEMA = "OPRA.PILLAR", "cbbo-1m"
FUNDS = ["SPY", "QQQ", "DIA"]; T0, T1 = "2016-01-04", "2026-11-20"; MAX_USD = 0.50; HOLD_A, HOLD_BC = 5, 10
KEYFILE = os.path.join(HOME, ".databento_key")


def osi(root, exp, k):
    return f"{root:<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}C{int(round(k * 1000)):08d}"


def load_key():
    key = os.environ.get("DATABENTO_API_KEY", "").strip()
    if key:
        return key
    if not os.path.exists(KEYFILE) or os.stat(KEYFILE).st_mode & 0o077:
        sys.exit("no private key file")
    return open(KEYFILE).read().strip()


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
            exps = [e.strftime("%Y-%m-%d") for e in pd.date_range(ex, ex + pd.Timedelta(days=35)) if e.weekday() < 5]
            ks = [K + j for j in range(-3, 4)]
            cand = [osi(f, e, k) for e in exps for k in ks]
            res = cl.symbology.resolve(dataset=DATASET, symbols=cand, stype_in="raw_symbol", stype_out="instrument_id", start_date=d[t],
                                       end_date=(pd.Timestamp(d[t]) + pd.Timedelta(days=1)).strftime("%Y-%m-%d")).get("result", {})
            live = [s for s in cand if s in res]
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
    cl = db.Historical(load_key()); R = requests(); C = {}
    for i, (dd, syms) in enumerate(R.items()):
        s, e = window(dd, False)
        C[dd] = float(cl.metadata.get_cost(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=s, end=e))
        if i % 200 == 0:
            print(f"{i}/{len(R)} days costed, running ${sum(C.values()):.4f}", flush=True)
    json.dump(C, open(os.path.join(HERE, "cost.json"), "w"), indent=0)
    print(f"cost: {len(R)} day requests, {sum(len(v) for v in R.values())} contract-days, total ${sum(C.values()):.4f} (cap ${MAX_USD}); nothing bought", flush=True)


def pull():
    import databento as db
    cl = db.Historical(load_key()); R = requests(); os.makedirs(QD, exist_ok=True)
    LP = os.path.join(HERE, "spend.json"); L = json.load(open(LP)) if os.path.exists(LP) else dict(total_usd=0.0, n=0)
    for dd, syms in R.items():
        fn = os.path.join(QD, f"{dd}.parquet")
        if os.path.exists(fn):
            continue
        df = None
        for early in (False, True):
            s, e = window(dd, early); kw = dict(dataset=DATASET, symbols=syms, schema=SCHEMA, stype_in="raw_symbol", start=s, end=e)
            c = float(cl.metadata.get_cost(**kw))
            if L["total_usd"] + c > MAX_USD:
                print(f"STOP at {dd}: ${c:.5f} would cross the cap (${L['total_usd']:.4f} spent)", flush=True); json.dump(L, open(LP, "w")); return
            L["total_usd"] += c; L["n"] += 1; json.dump(L, open(LP, "w"))          # reserved before the paid call, never refunded
            df = cl.timeseries.get_range(**kw).to_df()
            if len(df):
                break
        df = df.reset_index() if df is not None else pd.DataFrame()
        df.to_parquet(fn + ".tmp"); os.replace(fn + ".tmp", fn)
        if L["n"] % 100 == 0:
            print(f"{dd}: total ${L['total_usd']:.4f} ({L['n']} requests)", flush=True)
    print(f"pull done: ${L['total_usd']:.4f} spent, {L['n']} requests", flush=True)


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
            Q[(fn[:10], s)] = (float(b), float(a))
    return Q


def sim():
    os.makedirs(OUT, exist_ok=True); P = json.load(open(os.path.join(HERE, "plan.json"))); Q = quotes()
    SG = {f: fund_signals(f) for f in FUNDS}; dates = sorted({x for f in FUNDS for x in SG[f]["d"] if T0 <= x <= "2026-11-25"})
    ix = {f: {x: i for i, x in enumerate(SG[f]["d"])} for f in FUNDS}; res = {}; notes = dict(no_contract=0, wide=0, no_quote_entry=0, exit_fallback=0, exit_zero=0)

    def run(funds, mode):
        cash = 5000.0; pos = {}; tr = []; eq = []; last_exit = {f: "" for f in funds}; mark = {}
        for k, x in enumerate(dates):
            for f in list(pos):
                p = pos[f]; G = SG[f]; t = ix[f][x]; held = t - ix[f][p["date"]]
                q = Q.get((x, p["sym"]))
                if q:
                    mark[f] = (q[0] + q[1]) / 2 if mode == "mid" else q[0]
                out = held >= 5 if p["tg"] == "A" else (bool(G["ex5"][t]) or held >= 10)
                if out or x >= p["exp"] or k == len(dates) - 1:
                    p1 = None
                    if q:
                        p1 = mark[f]
                    else:
                        for y in dates[k + 1:k + 4]:
                            q2 = Q.get((y, p["sym"]))
                            if q2:
                                p1 = (q2[0] + q2[1]) / 2 if mode == "mid" else q2[0]; notes["exit_fallback"] += 1; break
                    if p1 is None:
                        p1 = 0.0; notes["exit_zero"] += 1
                    cash += p["n"] * 100 * p1
                    tr.append(dict(fund=f, entry=p["date"], exit=x, trigger=p["tg"], symbol=p["sym"].replace(" ", ""), prem_in=p["p0"], prem_out=round(p1, 3),
                                   ret_pct=round((p1 / p["p0"] - 1) * 100, 2), stake=round(p["n"] * 100 * p["p0"], 2), days=held))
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
                if not q or not (q[0] > 0 and q[1] > 0):
                    notes["no_quote_entry"] += 1; continue
                mid = (q[0] + q[1]) / 2
                if q[1] - q[0] > 0.10 * mid:
                    notes["wide"] += 1; continue
                p0 = mid if mode == "mid" else q[1]; stake = min(equity * TRIG[p["tg"]]["frac"], cash)
                if stake <= 0:
                    continue
                cash -= stake; pos[f] = dict(p, p0=p0, n=stake / (p0 * 100)); mark[f] = p0
            eq.append((x, cash + sum(pos[f]["n"] * 100 * mark.get(f, pos[f]["p0"]) for f in pos)))
        return pd.DataFrame(tr), pd.Series(dict(eq))

    def stats(E, a, b):
        e = E[(E.index >= a) & (E.index <= b)]; yrs = (pd.Timestamp(e.index[-1]) - pd.Timestamp(e.index[0])).days / 365.25
        return round(((e.iloc[-1] / e.iloc[0]) ** (1 / yrs) - 1) * 100, 2)

    PER = [("2016-19", "2016-01-01", "2019-12-31"), ("2020-23", "2020-01-01", "2023-12-31"), ("2024-26", "2024-01-01", "2026-12-31")]
    for mode in ("mid", "ask_bid"):
        for name, funds in (("SPY alone", ["SPY"]), ("QQQ alone", ["QQQ"]), ("DIA alone", ["DIA"]), ("SPY+QQQ+DIA", FUNDS)):
            T, E = run(funds, mode); key = f"{name} | {mode}"; T.to_csv(os.path.join(OUT, f"trades_{name.replace('+', '_').replace(' ', '_')}_{mode}.csv"), index=False)
            dd = float((1 - E / E.cummax()).max() * 100); yrs = (pd.Timestamp(E.index[-1]) - pd.Timestamp(E.index[0])).days / 365.25
            r = dict(end=round(float(E.iloc[-1]), 2), cagr_all=stats(E, T0, "2026-12-31"), worst_drop_pct=round(dd, 1), trades=len(T), trades_a_year=round(len(T) / yrs, 1),
                     **{f"cagr_{p}": stats(E, a, b) for p, a, b in PER})
            if len(T):
                T["per"] = np.where(T.entry < "2020", "2016-19", np.where(T.entry < "2024", "2020-23", "2024-26"))
                r["per_trade"] = {f"{f} {p}": dict(n=len(g), win_pct=round((g.ret_pct > 0).mean() * 100), mean_pct=round(g.ret_pct.mean(), 1))
                                  for (f, p), g in T.groupby(["fund", "per"])}
                r["per_trigger"] = {f"{f} {tg}": dict(n=len(g), mean_pct=round(g.ret_pct.mean(), 1)) for (f, tg), g in T.groupby(["fund", "trigger"])}
            res[key] = r; E.to_csv(os.path.join(OUT, f"equity_{name.replace('+', '_').replace(' ', '_')}_{mode}.csv"))
            print(key, {k: v for k, v in r.items() if k not in ("per_trade", "per_trigger")}, flush=True)
            for k2, v in r.get("per_trade", {}).items():
                print("   ", k2, v)
    res["notes_counts_all_runs"] = notes
    json.dump(res, open(os.path.join(OUT, "result.json"), "w"), indent=1); print("notes (summed over all runs):", notes)


if __name__ == "__main__":
    dict(plan=plan, cost=cost, pull=pull, sim=sim)[sys.argv[1]]()
