#!/usr/bin/env python3
"""PREREG_2026-12-09_dix-two-session-call_v1.md. HIGH-DIX day as a two-session SPY call: buy 09:35 day D, sell 15:55 day D+1.
  estimate : FREE (symbology + metadata.get_cost only, no data bought): writes the day plan and the cost figure for the owner
  pull     : PAID Databento requests, only after the owner's yes to a dollar figure; hard cap CAP; own ledger; cost reserved before each call
  price    : ONE run; refuses if dxn_result_v1.json exists; result read-only
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore dxn_train2_v1.py <mode>"""
import fcntl, json, math, os, sys, time
MODE = sys.argv[1] if len(sys.argv) > 1 else None                     # read before imports: sft_train2_v1 rewrites sys.argv on import
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
for p in ("~/fwdQ", "~/fwdV"): sys.path.insert(0, os.path.expanduser(p))
import holdout_2021 as HO
import dix2_train2_v1 as D2
import sfo_train2_v1 as O                                                  # reviewed: valid(), level()
import sfc_train2_v1 as C                                                  # reviewed: COMM
import hss_train2_v1 as S                                                  # EARLY (half days)
import fwd_realquotes_v1 as base                                           # DATASET, SCHEMA, load_key
import fwd_v20_tracker_v1 as trk                                           # yahoo_close (unadjusted for dividends)
H = os.path.expanduser("~"); NY = "America/New_York"; QD = os.path.join(H, "mm", "in", "dxn_spy"); PLAN = os.path.join(QD, "plan.json"); SFP = os.path.join(QD, "server_failed.json")
RES = os.path.join(HERE, "dxn_result_v1.json"); CAP = 0.60; PER_REQ = 0.002; WIDTH = 8; T0 = 575; ENTRY = (576, 577, 578); EXIT = (955, 956, 957, 958)
SPAN = {"2016-18": ("2016-01-04", "2018-12-31"), "2019-20": ("2019-01-02", "2020-12-31"), "2022-23": ("2022-01-03", "2023-12-29"), "2024-25": ("2024-01-02", "2025-11-28")}
ts = lambda day, hm: pd.Timestamp(f"{day} {hm}", tz=NY).tz_convert("UTC").isoformat()
sym = lambda exp, r, K: f"{'SPY':<6s}{exp[2:4]}{exp[5:7]}{exp[8:10]}{r}{int(round(K * 1000)):08d}"
di = lambda d: int(d.replace("-", ""))


def free_cost(cl, kw):
    """free get_cost with retries: a gateway timeout or server error is not a reason to stop (nothing is paid by this call)."""
    for i in range(5):
        try:
            return float(cl.metadata.get_cost(**kw))
        except Exception:
            if i == 4: raise
            time.sleep(20 * (i + 1))


def friend2_key():
    """owner 9 Dec 2026: paid pulls on the friend2 account only (\"as long as it dont exceed what we have left on friend 2\"); never the owner's own key."""
    sys.path.append(os.path.expanduser("~/mm/gex")); import friend2_db_key_v1 as FK
    return FK.load_key()


def days():
    """Every D in the spans with D+1 <= 2025-11-28: D-1, D, D+1 consecutive sessions, all kept; D+1 not a half day; yesterday's DIX rank exists."""
    Y = trk.yahoo_close("SPY", start="2015-12-01"); ses = list(Y.date)                   # dates only as a calendar; closes kept only on kept days
    CL = {d: c for d, c, k in zip(Y.date, Y.close, HO.keep(np.array([di(x) for x in Y.date]))) if k}
    rk = D2.ranks(250); prev_kept = dict(zip(rk.index.to_numpy()[1:], rk.index.to_numpy()[:-1])); yrank = dict(zip(rk.index.to_numpy()[1:], rk.to_numpy()[:-1]))
    out = []
    for i in range(1, len(ses) - 1):
        p, d, n = ses[i - 1], ses[i], ses[i + 1]
        if not any(lo <= d and n <= hi for lo, hi in SPAN.values()): continue
        if not HO.keep(np.array([di(p), di(d), di(n)])).all(): continue
        if di(n) in S.EARLY: continue
        if prev_kept.get(di(d)) != di(p): continue                                  # yesterday's DIX must be the previous session's (no gap row)
        r = yrank.get(di(d), np.nan)
        if not np.isfinite(r): continue
        out.append(dict(d=d, n=n, prev_close=float(CL[p]), rank=float(r)))
    HO.refuse(np.array([di(x["d"]) for x in out] + [di(x["n"]) for x in out]), "dxn days")
    return out


def reqs(t):
    K0 = round(t["prev_close"]); ks = range(K0 - WIDTH, K0 + WIDTH + 1); X = t["expiry"]
    return (("entry", [sym(X, r, k) for k in ks for r in "CP"], t["d"], "09:33", "09:40"), ("exit", [sym(X, "C", k) for k in ks], t["n"], "15:53", "16:00"))


def estimate():
    import databento as db
    os.makedirs(QD, exist_ok=True); cl = db.Historical(friend2_key()); plan = json.load(open(PLAN)) if os.path.exists(PLAN) else {}
    for t in days():
        if t["d"] in plan: continue
        K0 = round(t["prev_close"]); d0 = pd.Timestamp(t["d"])
        cands = [(d0 + pd.Timedelta(days=k)).strftime("%Y-%m-%d") for k in range(1, 8)]; cands = [x for x in cands if x >= t["n"]]
        res = cl.symbology.resolve(dataset=base.DATASET, symbols=[sym(x, "C", K0) for x in cands], stype_in="raw_symbol", stype_out="instrument_id",
                                   start_date=t["d"], end_date=(d0 + pd.Timedelta(days=1)).strftime("%Y-%m-%d"))
        found = [x for x in cands if (res.get("result") or {}).get(sym(x, "C", K0)) and sym(x, "C", K0) not in (res.get("not_found") or [])]   # review 3: a non-empty mapping
        plan[t["d"]] = dict(t, expiry=found[0] if found else None)
        if len(plan) % 50 == 0: json.dump(plan, open(PLAN + ".tmp", "w")); os.replace(PLAN + ".tmp", PLAN)
    json.dump(plan, open(PLAN + ".tmp", "w")); os.replace(PLAN + ".tmp", PLAN)
    ok = [t for t in plan.values() if t["expiry"]]; smp = ok[::10]; c = 0.0
    for t in smp:
        for tag, syms, day, a, b in reqs(t):
            c += float(cl.metadata.get_cost(dataset=base.DATASET, schema=base.SCHEMA, symbols=syms, stype_in="raw_symbol", start=ts(day, a), end=ts(day, b)))
    est = dict(days=len(plan), with_expiry=len(ok), no_expiry=len(plan) - len(ok), high=sum(t["rank"] >= 2 / 3 for t in ok),
               later_expiry=sum(t["expiry"] > t["n"] for t in ok), sampled=len(smp), sample_usd=round(c, 6), est_total_usd=round(c * len(ok) / max(len(smp), 1), 4), cap_usd=CAP)
    json.dump(est, open(os.path.join(HERE, "dxn_estimate_v1.json"), "w"), indent=1); print(json.dumps(est))


def pull():
    import databento as db
    lk = open(os.path.join(QD, ".lock"), "w"); fcntl.flock(lk, fcntl.LOCK_EX | fcntl.LOCK_NB)        # one pull at a time
    lp = os.path.join(QD, "spend.json"); L = json.load(open(lp)) if os.path.exists(lp) else dict(total_usd=0.0, requests=[])
    plan = json.load(open(PLAN)); cl = db.Historical(friend2_key())
    for t in sorted(plan.values(), key=lambda x: x["d"]):
        if not t["expiry"]: continue
        for tag, syms, day, a, b in reqs(t):
            fp = os.path.join(QD, f"{t['d']}_{tag}.parquet"); raw = fp + ".dbn"

            def save():                                                         # convert from the paid file on disk; atomic write
                q = db.DBNStore.from_file(raw).to_df().reset_index()[["ts_recv", "symbol", "bid_px_00", "ask_px_00"]]; q.to_parquet(fp + ".tmp"); os.replace(fp + ".tmp", fp)
            if os.path.exists(fp): continue
            if os.path.exists(SFP) and any(x["d"] == t["d"] for x in json.load(open(SFP))): continue   # review of amendment 2, point 2: a logged skip is never re-requested
            if os.path.exists(raw + ".part"): raise SystemExit(f"STOP {raw}.part: a paid download broke off; a person decides (review 5)")
            if os.path.exists(raw): save(); continue                            # paid on an earlier run: never paid twice
            kw = dict(dataset=base.DATASET, schema=base.SCHEMA, symbols=syms, stype_in="raw_symbol", start=ts(day, a), end=ts(day, b))
            cost = free_cost(cl, kw)
            if not (math.isfinite(cost) and 0 <= cost <= PER_REQ): raise SystemExit(f"STOP {t['d']} {tag}: cost {cost} outside the per-request limit; nothing sent")
            if L["total_usd"] + cost > CAP: raise SystemExit(f"STOP: cap ${CAP} would be passed (spent ${L['total_usd']:.6f}); nothing sent")
            L["total_usd"] += cost; L["requests"].append(dict(at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), usd=cost, what=f"{t['d']} {tag}"))
            json.dump(L, open(lp + ".tmp", "w")); os.replace(lp + ".tmp", lp)  # reserved BEFORE the paid call; never refunded
            for k in range(3):                                                  # amendment 2: a server error (5xx) is retried twice, then the request is skipped and logged
                if k > 0:                                                       # review of amendment 2, point 1: every retry is a paid call, reserved again first
                    if L["total_usd"] + cost > CAP: raise SystemExit(f"STOP: cap ${CAP} would be passed on a retry (spent ${L['total_usd']:.6f}); nothing sent")
                    L["total_usd"] += cost; L["requests"].append(dict(at=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), usd=cost, what=f"{t['d']} {tag} retry {k}"))
                    json.dump(L, open(lp + ".tmp", "w")); os.replace(lp + ".tmp", lp)
                try:
                    cl.timeseries.get_range(**kw, path=raw + ".part"); break
                except db.BentoServerError as ex:
                    if os.path.exists(raw + ".part"): os.remove(raw + ".part")    # nothing was delivered
                    if k == 2:
                        SF = json.load(open(SFP)) if os.path.exists(SFP) else []; SF.append(dict(d=t["d"], tag=tag, err=repr(ex)[:80])); json.dump(SF, open(SFP + ".tmp", "w")); os.replace(SFP + ".tmp", SFP); break
                    time.sleep(20 if k == 0 else 60)
            if not os.path.exists(raw + ".part"): continue
            os.replace(raw + ".part", raw); save()   # review 5: only a complete file is converted
    print(json.dumps(dict(spent_usd=round(L["total_usd"], 6), requests=len(L["requests"]))))


def load(fp):
    Q = pd.read_parquet(fp).rename(columns={"bid_px_00": "bid", "ask_px_00": "ask"}); s = Q.symbol.astype(str); t = pd.to_datetime(Q.ts_recv, utc=True).dt.tz_convert(NY)
    Q["qm"] = (t.dt.hour * 60 + t.dt.minute).astype(int); Q["cp"] = s.str[12]; Q["K"] = s.str[13:21].astype(int) / 1000
    Q["bid"] = np.nan_to_num(Q.bid.to_numpy(float), nan=0.0); Q["ask"] = Q.ask.astype(float)
    return Q.drop_duplicates(["cp", "K", "qm"])


def one(t):
    r = dict(d=t["d"], rank=t["rank"], later=t["expiry"] > t["n"])
    fe, fx = (os.path.join(QD, f"{t['d']}_{g}.parquet") for g in ("entry", "exit"))
    if not (os.path.exists(fe) and os.path.exists(fx)): return dict(r, drop="file")
    Qe, Qx = load(fe), load(fx); lv = O.level(Qe, T0)
    if lv is None: return dict(r, drop="no level")
    ks = np.array(sorted(O.valid(Qe[(Qe.qm == T0) & (Qe.cp == "C")]).K.unique()))
    if not len(ks): return dict(r, drop="no calls")
    K = float(ks[int(np.argmin(np.abs(ks - lv)))])
    if abs(K - lv) >= 1.0: return dict(r, drop="level outside strikes")
    for sn, kk in (("ATM", K), ("ITM2", K - 2.0)):
        g = Qe[(Qe.cp == "C") & (Qe.K == kk)]; e = O.valid(g[g.qm.isin(ENTRY)]).sort_values("qm", kind="stable")
        if not len(e): r[sn + "|miss"] = "no strike" if not len(g) else "no valid ask"; continue   # review 4: counted
        a = float(e.ask.iloc[0]); x = Qx[(Qx.cp == "C") & (Qx.K == kk) & Qx.qm.isin(EXIT)].sort_values("qm", kind="stable")
        b = max(float(x.bid.iloc[0]), 0.0) if len(x) else 0.0; r[sn] = (b - a - C.COMM) / a * 100; r[sn + "|usd"] = (b - a - C.COMM) * 100; r[sn + "|noexit"] = not len(x)
    return r


def cell(x):
    x = x[np.isfinite(x)]
    if len(x) < 20: return dict(n=int(len(x)), mean=round(float(x.mean()), 2) if len(x) else None)
    se = float(x.std(ddof=1) / np.sqrt(len(x))); return dict(n=int(len(x)), mean=round(float(x.mean()), 2), median=round(float(np.median(x)), 1), win=round(float((x > 0).mean() * 100)), t=round(float(x.mean() / se), 2), se=round(se, 4))


def price():
    assert not os.path.exists(RES), "run already"
    plan = json.load(open(PLAN)); P = [t for t in plan.values() if t["expiry"]]
    HO.refuse(np.array([di(t["d"]) for t in P] + [di(t["n"]) for t in P]), "dxn price")
    SF = {x["d"] for x in json.load(open(SFP))} if os.path.exists(SFP) else set(); P = [t for t in P if t["d"] not in SF]   # amendment 2
    gone = [t["d"] for t in P if not all(os.path.exists(os.path.join(QD, f"{t['d']}_{g}.parquet")) for g in ("entry", "exit"))]
    assert not gone, f"pull not complete: {len(gone)} plan days without files (review 1); nothing priced"
    R = pd.DataFrame([one(t) for t in sorted(P, key=lambda x: x["d"])]); R["high"] = R["rank"] >= 2 / 3; R["y"] = R.d.str[:4]
    R["span"] = [next(k for k, (lo, hi) in SPAN.items() if lo <= d <= hi) for d in R.d]; out = {}
    for sn in ("ITM2", "ATM"):
        Hh, Ot = R[R.high], R[~R.high]; h, o = cell(Hh[sn].to_numpy(float)), cell(Ot[sn].to_numpy(float))
        per = {k: cell(Hh[Hh.span == k][sn].to_numpy(float)) for k in SPAN}; pos = [(v.get("mean") or -1) > 0 for v in per.values()]
        if "se" not in h or "se" not in o: out[sn] = dict(WORD="FAIL (fewer than 20 trades in a group)", high=h, other=o); continue   # review 2
        z = (h["mean"] - o["mean"]) / np.hypot(h["se"], o["se"])
        word = "PASS" if h["n"] >= 60 and all(pos) and h["t"] >= 2.5 and z >= 2 else "LEAN" if h["mean"] > 0 and sum(pos) >= 2 and h["t"] >= 1.5 and z > 0 else "FAIL"
        out[sn] = dict(WORD=word, high=h, other=o, z_high_minus_other=round(float(z), 2), spans=per, years={y: cell(g[sn].to_numpy(float)) for y, g in Hh.groupby("y")},
                       high_expiry_d1=cell(Hh[~Hh.later.astype(bool)][sn].to_numpy(float)), high_expiry_later=cell(Hh[Hh.later.astype(bool)][sn].to_numpy(float)),
                       usd_per_contract_high=round(float(np.nanmean(Hh[sn + "|usd"])), 1), usd_per_contract_other=round(float(np.nanmean(Ot[sn + "|usd"])), 1),
                       no_exit_row=int(np.nansum(R[sn + "|noexit"].astype(float))), entry_miss=R[sn + "|miss"].value_counts().to_dict() if sn + "|miss" in R else {})
    res = dict(main="ITM2", days_in_plan=len(plan), priced_days=int(R[["ATM", "ITM2"]].notna().any(axis=1).sum()), high_days=int(R.high.sum()),
               drops=R["drop"].value_counts().to_dict() if "drop" in R else {}, no_expiry_in_plan=len(plan) - len(P) - len(SF), server_failed_days=sorted(SF), cells=out)
    json.dump(res, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444); print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    {"estimate": estimate, "pull": pull, "price": price}[MODE]()
