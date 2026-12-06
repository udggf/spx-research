#!/usr/bin/env python3
"""PREREG_2026-12-06_quiet-morning-straddle_v1.md (+ Amendment 1): ATM straddle with a 5x sell order, and call / put alone with 5x, bought at the T+1 books on states
known at T, real OPRA same-day books (cbbo-1m: the book at the END of each minute = ts_recv). Exits use the last uncrossed book up to 15 minutes old (as modules 1-3).
SPY bars END-labelled. Build 2016 - 22 Dec 2020, check 10 Jan 2022 - 29 Dec 2023. Writes qms/qms_trades_v2.csv, qms/qms_result_v2.json."""
import os, sys, json, glob, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import n6_inputs_lib as L
OUT = os.path.join(HERE, "qms"); os.makedirs(OUT, exist_ok=True); P = lambda *a: print(*a, flush=True); T00 = time.time()  # noqa: E731
QDIR = os.path.join(L.MM, "in", "opra_0dte"); TIMES, MULT, COMM, MAXAGE = (660, 750), 5.0, 0.65, 15
HALF = {20161125, 20170703, 20171124, 20180703, 20181123, 20181224, 20190703, 20191129, 20191224, 20201127, 20201224, 20221125, 20230703, 20231124}
old = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(os.path.join(HERE, "v33_old", "old", "SPY", "*.parquet")))], ignore_index=True)
ts = pd.to_datetime(old["time_key"]); old["di"] = (ts.dt.year * 10000 + ts.dt.month * 100 + ts.dt.day).astype(np.int64); old["m"] = (ts.dt.hour * 60 + ts.dt.minute).astype(int)
old = old[(old["di"] < 20181120) & (old["m"] >= 571) & (old["m"] <= 960)][["di", "m", "close"]]
mo = pd.concat([L.load_rth("SPY", cols=("close",), first=a, last=b) for a, b in (("2018-11", "2020-12"), ("2022-01", "2023-12"))], ignore_index=True)
mo["di"] = L.date_int(mo["date"]); mo = mo[HO.keep(mo["di"].to_numpy()) & (mo["di"] >= 20181120)][["di", "m", "close"]]
SP = pd.concat([old, mo], ignore_index=True).drop_duplicates(["di", "m"]); SP = SP[~(SP["di"].isin(HALF) & (SP["m"] > 780))]; HO.refuse(SP["di"].to_numpy(), "qms bars")
DAYS = sorted(int(x) for x in SP["di"].unique()); DIX = {d: i for i, d in enumerate(DAYS)}
RAW = SP.pivot(index="di", columns="m", values="close").reindex(index=DAYS, columns=range(571, 961)).to_numpy(float)


def build_rvm(raw):
    piv = pd.DataFrame(raw).ffill(axis=1).to_numpy(); lr2 = np.nan_to_num(np.diff(np.log(piv), axis=1) ** 2)
    return piv, np.concatenate([np.full((len(raw), 1), np.nan), np.sqrt(np.cumsum(lr2, axis=1))], axis=1)


PIV, RVM = build_rvm(RAW)
CAL = json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json")))
FOMC = {int(x.replace("-", "")) for x in CAL["fomc"]} - {20191011, 20200323, 20200331, 20200827, 20250822}            # review 2: scheduled 14:00 decisions only
for y, n in ((2016, 8), (2017, 8), (2018, 8), (2019, 8), (2020, 7), (2022, 8), (2023, 8)): assert sum(1 for x in FOMC if x // 10000 == y) == n, f"FOMC count {y}"
GAPS = {}


def gap(k): GAPS[k] = GAPS.get(k, 0) + 1


def state(d, T, piv=None, rvm=None):
    piv = PIV if piv is None else piv; rvm = RVM if rvm is None else rvm; i = DIX[d]; j = T - 571
    if i < 20 or (pd.Timestamp(str(d)) - pd.Timestamp(str(DAYS[i - 20]))).days > 40: return None                     # review 3: no reference across the reserved gap
    if not (np.isfinite(RAW[i, 0]) and np.isfinite(piv[i, j])): return None                                          # review 5: bars at the open and at T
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
    q["ok"] = (q["ask"] > 0) & ~(q["bid"] > q["ask"]); return q.sort_values(["right", "K", "qm"], kind="stable")


def pick(q, T, spot):
    a = q[(q["qm"] == T) & q["ok"]]; ks = sorted(set(a[a["right"] == "C"]["K"]) & set(a[a["right"] == "P"]["K"]))
    return None if not ks else float(ks[int(np.argmin(np.abs(np.array(ks) - spot)))])


class Leg:
    def __init__(self, b):
        self.qm = b["qm"].to_numpy(); self.bid = b["bid"].to_numpy(float); self.ask = b["ask"].to_numpy(float); self.ok = b["ok"].to_numpy()

    def at(self, mm):
        """The last book at or before mm, at most 15 minutes old and not crossed: (bid with NaN = 0, age) or None (review 1)."""
        i = np.searchsorted(self.qm, mm, side="right") - 1
        if i < 0 or mm - self.qm[i] > MAXAGE or (np.isfinite(self.bid[i]) and np.isfinite(self.ask[i]) and self.bid[i] > self.ask[i]): return None
        return float(np.nan_to_num(self.bid[i], nan=0.0)), int(mm - self.qm[i])


rows, la_bad, rng = [], 0, np.random.default_rng(7)
for d in DAYS:
    if not (20160101 <= d <= 20201222 or 20220110 <= d <= 20231229): continue
    q = quotes(d)
    if q is None: continue
    last = 779 if d in HALF else 959; i = DIX[d]; fomc = d in FOMC
    for T in TIMES:
        if T + 2 >= last: continue
        st = state(d, T)
        if st is None:
            gap("no_state")
            if not fomc: continue
            st = "NA"                                                                                                 # review 6: FOMC rows keep their day
        spot = PIV[i, T - 571]
        if not np.isfinite(spot): gap("no_spot"); continue
        # review 4: state rebuilt from raw prices with everything after T (that day and all later days) randomised; strike with fake nearer strikes after T
        raw2 = RAW.copy(); raw2[i, T - 571 + 1:] = rng.uniform(1, 999, 390 - (T - 571 + 1)); raw2[i + 1:] = rng.uniform(1, 999, raw2[i + 1:].shape)
        p2, r2 = build_rvm(raw2); s2 = state(d, T, p2, r2); la_bad += int((s2 if s2 is not None else "NA") != st or p2[i, T - 571] != spot)
        K = pick(q, T, spot)
        fake = pd.DataFrame({"right": ["C", "P"] * 3, "K": [spot + 0.01] * 6, "qm": [T + 1, T + 1, T + 2, T + 2, T + 30, T + 30], "bid": 1.0, "ask": 1.1, "ok": True})
        la_bad += int(pick(pd.concat([q, fake], ignore_index=True), T, spot) != K)
        if K is None: gap("no_strike"); continue
        LG = {R: Leg(q[(q["right"] == R) & (q["K"] == K)]) for R in ("C", "P")}
        e = {}
        for R in ("C", "P"):
            lg = LG[R]; j = np.searchsorted(lg.qm, T + 1); e[R] = (j < len(lg.qm) and lg.qm[j] == T + 1 and lg.ok[j]) and float(lg.ask[j])   # entry: the book stamped T+1
        if not (e["C"] and e["P"]): gap("no_entry_book"); continue
        aC, aP = e["C"], e["P"]
        bT = {R: LG[R].at(T) for R in ("C", "P")}
        mid_T = sum((b_[0] + float(LG[R].ask[np.searchsorted(LG[R].qm, T, side="right") - 1])) / 2 for R, b_ in bT.items() if b_ is not None) if all(bT.values()) else np.nan
        for name, legs, asks in (("STRADDLE", ("C", "P"), (aC, aP)), ("CALL", ("C",), (aC,)), ("PUT", ("P",), (aP,))):
            target, sale, hit, skipped, late_book = MULT * sum(asks), None, False, 0, False
            for mm in range(T + 2, last):                                                                         # decided at the close of mm, sold at the mm + 1 books
                bs = [LG[R].at(mm) for R in legs]
                if any(b_ is None for b_ in bs): skipped += 1; continue
                if sum(b_[0] for b_ in bs) >= target:
                    s = [LG[R].at(mm + 1) for R in legs]; sale = s if all(x is not None for x in s) else "gap"; hit = True; break
            if sale is None:
                s = [LG[R].at(last) for R in legs]; sale = s if all(x is not None for x in s) else "gap"
            cost = 100.0 * sum(asks) + COMM * len(legs)
            if sale == "gap":
                gap(name + "_exit_gap" + ("_hit" if hit else "")); rows.append(dict(date=d, T=T, trade=name, state=st, fomc=fomc, cost=cost, usd=-cost, hit=hit, dropped=True,
                                                                                  skipped=skipped, late_book=False, realised_move=np.nan, straddle_mid_T=mid_T)); continue
            vals = [x[0] for x in sale]; late_book = any(x[1] > 3 for x in sale)
            usd = 100.0 * (sum(vals) - sum(asks)) - COMM * len(legs) - COMM * sum(1 for v in vals if v > 0)
            rows.append(dict(date=d, T=T, trade=name, state=st, fomc=fomc, cost=cost, usd=usd, hit=hit, dropped=False, skipped=skipped, late_book=late_book,
                             realised_move=abs(PIV[i, (last + 1) - 571] - spot), straddle_mid_T=mid_T))
assert la_bad == 0, f"look-ahead test failed {la_bad}"
X = pd.DataFrame(rows); X.to_csv(os.path.join(OUT, "qms_trades_v2.csv"), index=False)
P(f"[qms v2] trades {int((~X['dropped']).sum())} (+{int(X['dropped'].sum())} dropped) on {X['date'].nunique()} days; gaps {GAPS}; look-ahead 0 [{time.time() - T00:.0f}s]")


def cellstats(x0, n=4000, seed=91):
    x = x0[~x0["dropped"]]
    if not len(x): return {"days": 0}
    g = x.groupby("date"); u = g["usd"].sum(); c = g["cost"].sum(); days = u.index.to_numpy()
    i = np.random.default_rng(seed).integers(0, len(days), (n, len(days))); bb = u.to_numpy()[i].sum(1) / c.to_numpy()[i].sum(1)
    return {"days": int(len(days)), "ret_per_dollar": float(u.sum() / c.sum()), "lo95": float(np.percentile(bb, 2.5)), "hi95": float(np.percentile(bb, 97.5)),
            "hits_5x": int(x["hit"].sum()), "total_usd": float(u.sum()), "best_day_usd": float(u.max()), "dropped": int(x0["dropped"].sum()),
            "dropped_hits": int((x0["dropped"] & x0["hit"]).sum()), "exits_on_late_book": int(x["late_book"].sum()), "skipped_decision_minutes": int(x["skipped"].sum()),
            "ret_if_dropped_were_0": float(x0["usd"].sum() / x0["cost"].sum()), "median_realised_over_price": float((x["realised_move"] / x["straddle_mid_T"]).median())}


def sel(x, s):
    return x[x["fomc"]] if s == "FOMC" else (x[(x["state"] == "QUIET") & x["fomc"]] if s == "QUIET_FOMC" else x[x["state"] == s])


Bd = X[X["date"] <= 20201222]; Ck = X[X["date"] >= 20220110]; out = {"build": {}, "check": {}, "gaps": GAPS}
for T in TIMES:
    for s in ("QUIET", "NORMAL", "FAST", "FOMC", "QUIET_FOMC"):
        for tr in ("STRADDLE", "CALL", "PUT"):
            out["build"][f"T{T}_{s}_{tr}"] = cellstats(sel(Bd[(Bd["T"] == T) & (Bd["trade"] == tr)], s))
ok = [k for k, v in out["build"].items() if v.get("days", 0) >= 30]
best = max(ok, key=lambda k: out["build"][k]["ret_per_dollar"]); out["chosen"] = best
T_, s_, tr_ = int(best.split("_")[0][1:]), "_".join(best.split("_")[1:-1]), best.split("_")[-1]
cc = sel(Ck[(Ck["T"] == T_) & (Ck["trade"] == tr_)], s_); out["check"][best] = cellstats(cc)
out["check"]["by_year"] = {str(y): cellstats(g) for y, g in cc.groupby(cc["date"] // 10000)}
# the owner's case, reported (cannot be chosen: too few days); read on check too, as a description only
out["owner_case_QUIET_FOMC"] = {f"T{T}_{tr}": {"build": cellstats(sel(Bd[(Bd["T"] == T) & (Bd["trade"] == tr)], "QUIET_FOMC")),
                                              "check": cellstats(sel(Ck[(Ck["T"] == T) & (Ck["trade"] == tr)], "QUIET_FOMC"))} for T in TIMES for tr in ("STRADDLE", "CALL", "PUT")}
c = out["check"][best]; out["PASS"] = bool(c.get("ret_per_dollar", -1) > 0 and c.get("lo95", -1) > 0)
json.dump(out, open(os.path.join(OUT, "qms_result_v2.json"), "w"), indent=1, default=float); P(json.dumps({k: out[k] for k in ("chosen", "PASS")}, default=float))
