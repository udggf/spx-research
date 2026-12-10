#!/usr/bin/env python3
"""PREREG_2026-12-06_quiet-morning-straddle_v1.md: ATM straddle (call + put) with a 5x sell order, and call / put alone with 5x, bought at T+1 (11:00 / 12:30 + 1 min)
on QUIET / NORMAL / FAST / FOMC / QUIET_FOMC states known at T, real OPRA same-day books (cbbo-1m: the book at the END of each minute = ts_recv, whole minutes).
SPY bars END-labelled. Build 2016 - 22 Dec 2020, check 10 Jan 2022 - 29 Dec 2023. Writes qms/qms_trades_v1.csv, qms/qms_result_v1.json."""
import os, sys, json, glob, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
OUT = os.path.join(HERE, "qms"); os.makedirs(OUT, exist_ok=True); P = lambda *a: print(*a, flush=True); T00 = time.time()  # noqa: E731
QDIR = os.path.join(L.MM, "in", "opra_0dte"); TIMES, MULT, COMM = (660, 750), 5.0, 0.65
HALF = {20161125, 20170703, 20171124, 20180703, 20181123, 20181224, 20190703, 20191129, 20191224, 20201127, 20201224, 20221125, 20230703, 20231124}
# SPY closes: panel (converted, END-labelled) to 19 Nov 2018; moomoo 2018-11..2020-12 and 2022-01..2023-12 (no 2021 file opened)
old = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(HERE, "v33_old", "old", "SPY", "*.parquet")))], ignore_index=True)
ts = pd.to_datetime(old["time_key"]); old["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); old["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
old = old[(old["di"] < 20181120) & (old["m"] >= 571) & (old["m"] <= 960)][["di", "m", "close"]]
mo = pd.concat([L.load_rth("SPY", cols=("close",), first=a, last=b) for a, b in (("2018-11", "2020-12"), ("2022-01", "2023-12"))], ignore_index=True)
mo["di"] = L.date_int(mo["date"]); mo = mo[HO.keep(mo["di"].to_numpy()) & (mo["di"] >= 20181120)][["di", "m", "close"]]
SP = pd.concat([old, mo], ignore_index=True).drop_duplicates(["di", "m"]); SP = SP[~(SP["di"].isin(HALF) & (SP["m"] > 780))]; HO.refuse(SP["di"].to_numpy(), "qms bars")
DAYS = sorted(int(x) for x in SP["di"].unique()); DIX = {d: i for i, d in enumerate(DAYS)}
PIV = SP.pivot(index="di", columns="m", values="close").reindex(index=DAYS, columns=range(571, 961)).ffill(axis=1).to_numpy(float)
LR2 = np.nan_to_num(np.diff(np.log(PIV), axis=1) ** 2); RVM = np.concatenate([np.full((len(DAYS), 1), np.nan), np.sqrt(np.cumsum(LR2, axis=1))], axis=1)
CAL = json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json"))); FOMC = {int(x.replace("-", "")) for x in CAL["fomc"]} - {20250822}


def state(d, T, rvm=None):
    rvm = RVM if rvm is None else rvm; i = DIX[d]; j = T - 571
    if i < 20: return None
    ref = np.nanmedian(rvm[i - 20:i, j]); x = rvm[i, j]
    if not (np.isfinite(ref) and ref > 0 and np.isfinite(x)): return None
    return "QUIET" if x <= 0.7 * ref else ("FAST" if x >= 1.5 * ref else "NORMAL")


def quotes(d):
    s = "%d-%02d-%02d" % (d // 10000, d // 100 % 100, d % 100); f = os.path.join(QDIR, s + ".parquet")
    if not os.path.exists(f): return None
    HO.refuse(np.array([d]), "qms quote file")
    q = pd.read_parquet(f, columns=["bid_px_00", "ask_px_00", "symbol"]).reset_index(); body = q["symbol"].str.strip().str[-15:]
    q = q[body.str[:6] == s[2:4] + s[5:7] + s[8:10]].copy(); body = body[q.index]
    ny = q["ts_recv"].dt.tz_convert("America/New_York"); assert ((ny.dt.second == 0) & (ny.dt.microsecond == 0)).all()
    q["right"] = body.str[6].to_numpy(); q["K"] = body.str[7:].astype(float).to_numpy() / 1000.0; q["qm"] = (ny.dt.hour * 60 + ny.dt.minute).astype(int).to_numpy()
    q = q.rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"})[["right", "K", "qm", "bid", "ask"]]; assert not q.duplicated(["right", "K", "qm"]).any()
    q["ok"] = (q["ask"] > 0) & ~(q["bid"] > q["ask"]); return q


def pick(q, T, spot):
    a = q[(q["qm"] == T) & q["ok"]]; ks = sorted(set(a[a["right"] == "C"]["K"]) & set(a[a["right"] == "P"]["K"]))
    return None if not ks else float(ks[int(np.argmin(np.abs(np.array(ks) - spot)))])


rows, gaps, la_bad = [], {}, 0
for d in DAYS:
    if not (20160101 <= d <= 20201222 or 20220110 <= d <= 20231229): continue
    q = quotes(d)
    if q is None: continue
    last = 779 if d in HALF else 959; i = DIX[d]
    for T in TIMES:
        st = state(d, T)
        if st is None or T + 1 >= last: continue
        rv2 = RVM.copy(); rv2[i, T - 571 + 1:] = 99.0; la_bad += int(state(d, T, rv2) != st)                        # look-ahead: movement after T spoiled
        spot = PIV[i, T - 571]; K = pick(q, T, spot)
        if K is None or pick(q[q["qm"] <= T], T, spot) != K: gaps["no_strike"] = gaps.get("no_strike", 0) + 1; la_bad += int(K is not None); continue
        B = {R: q[(q["right"] == R) & (q["K"] == K)].set_index("qm") for R in ("C", "P")}
        e = {R: B[R].loc[T + 1] if (T + 1) in B[R].index else None for R in ("C", "P")}
        if any(v is None or not bool(v["ok"]) for v in e.values()): gaps["no_entry_book"] = gaps.get("no_entry_book", 0) + 1; continue
        aC, aP = float(e["C"]["ask"]), float(e["P"]["ask"])
        mid_T = sum((float(B[R].loc[T]["bid"]) + float(B[R].loc[T]["ask"])) / 2 for R in ("C", "P"))
        def bid_at(R, mm):
            if mm not in B[R].index: return None
            r = B[R].loc[mm]; return None if bool(r["bid"] > r["ask"]) else float(np.nan_to_num(r["bid"], nan=0.0))
        def run(legs, cost_share):
            target = MULT * cost_share
            for mm in range(T + 2, last):                                                     # decided at the close of mm, sold at mm + 1
                bs = [bid_at(R, mm) for R in legs]
                if any(b is None for b in bs): continue
                if sum(bs) >= target:
                    s = [bid_at(R, mm + 1) for R in legs]; return (s, True) if all(x is not None for x in s) else (None, True)
            s = [bid_at(R, last) for R in legs]; return (s, False) if all(x is not None for x in s) else (None, False)
        for name, legs, asks in (("STRADDLE", ("C", "P"), (aC, aP)), ("CALL", ("C",), (aC,)), ("PUT", ("P",), (aP,))):
            s, hit = run(legs, sum(asks))
            if s is None: gaps[name + "_exit_gap"] = gaps.get(name + "_exit_gap", 0) + 1; continue
            comm = COMM * len(legs) + COMM * sum(1 for x in s if x > 0)
            usd = 100.0 * (sum(s) - sum(asks)) - comm; cost = 100.0 * sum(asks) + COMM * len(legs)
            rows.append(dict(date=d, T=T, trade=name, state=st, fomc=d in FOMC, K=K, spot=spot, cost=cost, usd=usd, hit=hit,
                             realised_move=abs(PIV[i, last - 571 + 1 if last < 959 else 389] - spot), straddle_mid_T=mid_T))
assert la_bad == 0, f"look-ahead test failed {la_bad}"
X = pd.DataFrame(rows); X.to_csv(os.path.join(OUT, "qms_trades_v1.csv"), index=False)
P(f"[qms] trades {len(X)} on {X['date'].nunique()} days; gaps {gaps}; look-ahead 0 [{time.time() - T00:.0f}s]")


def cellstats(x, n=4000, seed=91):
    if not len(x): return {"days": 0}
    g = x.groupby("date"); u = g["usd"].sum(); c = g["cost"].sum(); days = u.index.to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); bb = u.to_numpy()[i].sum(1) / c.to_numpy()[i].sum(1)
    return {"days": int(len(days)), "ret_per_dollar": float(u.sum() / c.sum()), "lo95": float(np.percentile(bb, 2.5)), "hi95": float(np.percentile(bb, 97.5)),
            "hits_5x": int(x["hit"].sum()), "total_usd": float(u.sum()), "best_day_usd": float(u.max()),
            "median_realised_over_price": float((x["realised_move"] / x["straddle_mid_T"]).median())}


def sel(x, s):
    return x[x["fomc"]] if s == "FOMC" else (x[(x["state"] == "QUIET") & x["fomc"]] if s == "QUIET_FOMC" else x[x["state"] == s])


Bd = X[X["date"] <= 20201222]; Ck = X[X["date"] >= 20220110]; out = {"build": {}, "check": {}, "gaps": gaps}
for T in TIMES:
    for s in ("QUIET", "NORMAL", "FAST", "FOMC", "QUIET_FOMC"):
        for tr in ("STRADDLE", "CALL", "PUT"):
            out["build"][f"T{T}_{s}_{tr}"] = cellstats(sel(Bd[(Bd["T"] == T) & (Bd["trade"] == tr)], s))
ok = [k for k, v in out["build"].items() if v.get("days", 0) >= 30]
best = max(ok, key=lambda k: out["build"][k]["ret_per_dollar"]); out["chosen"] = best
T_, s_, tr_ = int(best.split("_")[0][1:]), "_".join(best.split("_")[1:-1]), best.split("_")[-1]
cc = sel(Ck[(Ck["T"] == T_) & (Ck["trade"] == tr_)], s_); out["check"][best] = cellstats(cc)
out["check"]["by_year"] = {str(y): cellstats(g) for y, g in cc.groupby(cc["date"] // 10000)}
c = out["check"][best]; out["PASS"] = bool(c.get("ret_per_dollar", -1) > 0 and c.get("lo95", -1) > 0)
json.dump(out, open(os.path.join(OUT, "qms_result_v1.json"), "w"), indent=1, default=float); P(json.dumps({k: out[k] for k in ("chosen", "PASS")}, default=float))
