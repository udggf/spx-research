#!/usr/bin/env python3
"""NOTE_2026-12-10_sc6-long-rows-option-price-look_v1.md (committed 49d300b). A LOOK on already-seen years, not a test.
sc6 form A and form B, H = 60, all days: the long rows on the judged years, from sc6's own build / prep / fit / scores / classify (train
years only, exactly as its `run`; `run` itself is not called and sc6_result_v1.json is only read). Counts must be A 7,796 and B 7,423,
else stop before any option price is read. Priced as same-day-expiry SPY calls (gmt_train2_v1.py: same-day symbols, quote() 3-minute
lookback, ATM / ITM1, cellstat), ask in, bid out, return = (bid_out - 0.013) / ask_in - 1. One trade at a time per cell; baseline
"always call" = the same rule on every decision row (09:35, then each exit). Writes sc6_optlook_v1.json (read-only).
[fill] the trade schedule is fixed by the rows alone (before quotes); a scheduled trade with a missing quote is counted as missing and dropped.
[fill] "the close at T" = sc6's own clock price Pc[T] (the price its outcome R_60 uses).
[fill] baseline "same days" = every judged same-day-expiry day of the form (all its decision rows), not only days with a long trade.
train2: cd ~/mm/ag_work && nohup nice -n 10 ~/mm/venv/bin/python -I -B -W ignore sc6_optlook_v1.py > sc6_optlook_v1.log 2>&1 &"""
import hashlib, json, os, sys, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import fs2_train2_v1 as F2
import sc6_train2_v1 as S6
import gmt_train2_v1 as GM

RULES = "NOTE_2026-12-10_sc6-long-rows-option-price-look_v1.md (49d300b)"
OUT = os.path.join(HERE, "sc6_optlook_v1.json"); OQ = GM.OQ; LOG = F2.LOG
H = 60; STEP = H // 5; COMM = 0.013; WANT = {"A": 7796, "B": 7423}; KD = S6.KD; STRIKES = ("ATM", "ITM1")


def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()


def build_with_prices():
    """sc6's build6 exactly as `run` called it (F2.YEARS); its fs2 day table S is captured by wrapping capture_build (no change to it)."""
    orig = S6.capture_build; cap = {}
    def cb(years):
        S, CAP = orig(years); cap["S"] = S; return S, CAP
    S6.capture_build = cb
    try: T = S6.build6(F2.YEARS)
    finally: S6.capture_build = orig
    S = cap["S"]; Pc = F2.clock(S["C"], S["O"][:, 0]); dd = np.flatnonzero(~S["half"])
    if not np.array_equal(S["days"][dd], T["gdate"]): raise SystemExit("optlook: day alignment differs from sc6's rows")
    g = (Pc[np.ix_(dd, KD + H)] / Pc[np.ix_(dd, KD)] - 1) * 1e4
    if not np.allclose(g, T["grid60"], equal_nan=True): raise SystemExit("optlook: clock prices do not reproduce sc6's R_60")
    return T, Pc[dd]


def one_at_a_time(day, slot):
    """first row of the day enters; exit 60 minutes later; the next row at or after the exit may enter."""
    out, cur, free = [], None, -1
    for d, s in sorted(zip(day.tolist(), slot.tolist())):
        if d != cur: cur, free = d, -1
        if s >= free: out.append((d, s)); free = s + STEP
    return out


def clstat(X):
    """GM.cellstat plus the unrounded mean, its day-clustered se and 95% range (the same formula)."""
    c = GM.cellstat(X)
    if c["n"] == 0: return c
    g = X.groupby("date").pnl.agg(["sum", "size"]); m = g["sum"].sum() / g["size"].sum(); Dn = len(g)
    se = np.sqrt(Dn / (Dn - 1) * ((g["sum"] - m * g["size"]) ** 2).sum()) / g["size"].sum() if Dn > 1 else np.nan
    c.update(mean_raw=float(m), se_pct=round(float(se) * 100, 3), range95_pct=[round(float(m - 1.96 * se) * 100, 2), round(float(m + 1.96 * se) * 100, 2)])
    return c


def diff(A, B):
    """mean(A) - mean(B) with a day-clustered se (influence of both means over the union of days)."""
    if len(A) < 2 or len(B) < 2: return None
    ma, mb = A.pnl.mean(), B.pnl.mean(); days = np.union1d(A.date.unique(), B.date.unique()); D = len(days)
    ua = pd.Series(A.pnl.to_numpy() - ma).groupby(A.date.to_numpy()).sum().reindex(days, fill_value=0.0).to_numpy() / len(A)
    ub = pd.Series(B.pnl.to_numpy() - mb).groupby(B.date.to_numpy()).sum().reindex(days, fill_value=0.0).to_numpy() / len(B)
    se = float(np.sqrt(D / (D - 1) * ((ua - ub) ** 2).sum()))
    return dict(difference_pct=round(float(ma - mb) * 100, 2), se_pct=round(se * 100, 3), t=round(float((ma - mb) / se), 2) if se > 0 else None, days=int(D))


def word(c):
    if not c.get("n"): return "NO TRADES"
    hi = c["range95_pct"][1]
    return "CLEAR LOSS" if hi < 0 else "BREAK-EVEN OR BETTER" if c["mean_raw"] >= 0 else "UNCLEAR"


def main():
    if os.path.exists(OUT): raise SystemExit("optlook already written")
    t0 = time.time(); T, P = build_with_prices(); LOG("sc6 table", T["X"].shape, "rows", len(T["day"]), round(time.time() - t0))
    HO.refuse(F2.di_of(T["gdate"]), "optlook rows")
    run = json.load(open(S6.RES))                                                   # read only
    files = {f[:10] for f in os.listdir(OQ) if f.endswith(".parquet") and f[:4].isdigit()}
    out = dict(rules=RULES, script_md5=md5(__file__), sc6_md5=md5(S6.__file__), factors_md5=md5(S6.X6.__file__), fs2_md5=md5(F2.__file__), gmt_md5=md5(GM.__file__),
               started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), H=H, commission=COMM, forms={})
    plan = {}                                                                         # fm -> {"long": [...], "long_all": [...], "base": [...]} of (day, slot)
    for fm in ("A", "B"):
        pre = S6.prep(T, fm); y = S6.yof(pre, T["grid60"]); w, used, *_ = S6.fit(pre, y); sc, _ = S6.scores(pre, w, used); lg, sh, thr = S6.classify(pre, sc)
        jd = pre["jd"]; nl = int(lg[jd].sum()); rc = run["cells"][f"{fm}|H60|all"]
        LOG("form", fm, "judged long rows", nl, "want", WANT[fm], "thresholds", thr, "run thresholds", rc["thresholds_p80_p20"])
        if nl != WANT[fm] or nl != rc["n_long"]: raise SystemExit(f"optlook: form {fm} long rows {nl} != {WANT[fm]}; stop before any price")
        li = jd[lg[jd]]; dj, sj = pre["day"][jd], pre["slot"][jd]; dl, sl = pre["day"][li], pre["slot"][li]
        ex = np.array([T["gdate"][d] in files for d in dj]); exl = np.array([T["gdate"][d] in files for d in dl])
        plan[fm] = dict(long=one_at_a_time(dl[exl], sl[exl]), long_all=list(zip(dl[exl].tolist(), sl[exl].tolist())), base=one_at_a_time(dj[ex], sj[ex]))
        out["forms"][fm] = dict(judged_years=S6.FORMS[fm]["judged"], thresholds_p80_p20=thr, run_thresholds_p80_p20=rc["thresholds_p80_p20"], judged_long_rows=nl,
                                long_rows_on_expiry_days=int(exl.sum()), long_days_on_expiry_days=int(len(np.unique(dl[exl]))),
                                judged_rows=int(len(jd)), judged_days=int(len(np.unique(dj))), judged_expiry_days=int(len(np.unique(dj[ex]))),
                                scheduled=dict(long=len(plan[fm]["long"]), long_all=len(plan[fm]["long_all"]), base=len(plan[fm]["base"])))
        LOG("form", fm, out["forms"][fm])
        del pre, y, sc
    gd = T["gdate"]; yrs = sorted({gd[d][:4] for fm in plan for k in plan[fm] for d, _ in plan[fm][k]})
    if not set(yrs) <= {"2017", "2019", "2022"}: raise SystemExit(f"optlook: a non-judged year reached pricing: {yrs}")
    need = sorted({(d, s) for fm in plan for k in plan[fm] for d, s in plan[fm][k]})
    HO.refuse(F2.di_of(np.array([gd[d] for d, _ in need])), "optlook opra")
    if not HO.keep(F2.di_of(np.array([gd[d] for d, _ in need]))).all(): raise SystemExit("optlook: a held-out day reached pricing")
    del T
    price = {}; cur = None; nday = 0                                                  # (day, slot, strike form) -> dict or miss reason
    for d, s in need:
        ds = gd[d]
        if cur != d:
            q = pd.read_parquet(os.path.join(OQ, f"{ds}.parquet"), columns=["symbol", "bid_px_00", "ask_px_00"]); q.index = pd.to_datetime(q.index); q = q.sort_index()
            yymmdd = ds[2:4] + ds[5:7] + ds[8:10]; sy = q.symbol.astype(str)
            q = q[(sy.str[6:12] == yymmdd) & (sy.str[12] == "C")]                     # same-day expiry calls only
            Q = {k: g for k, g in q.groupby("symbol")}; ks = sorted((int(k[13:21]) / 1000, k) for k in Q); cur = d; nday += 1
            tz = pd.Timestamp(ds + " 00:00", tz="America/New_York")
            if nday % 50 == 0: LOG("priced days", nday, round(time.time() - t0))
        c = float(P[d, KD[s]]); Tm = 570 + int(KD[s])
        t_in = (tz + pd.Timedelta(minutes=Tm)).tz_convert("UTC"); t_out = (tz + pd.Timedelta(minutes=Tm + H)).tz_convert("UTC")
        for form in STRIKES:
            key = (d, s, form)
            if not np.isfinite(c): price[key] = "no_close"; continue
            if not ks: price[key] = "no_strike"; continue
            if form == "ATM": k, sym = min(ks, key=lambda x: abs(x[0] - c))
            else:
                cand = [x for x in ks if x[0] <= c - 1]
                if not cand: price[key] = "no_strike"; continue
                k, sym = max(cand)
            e = GM.quote(Q, sym, t_in); x = GM.quote(Q, sym, t_out)
            if e is None or not (e.ask_px_00 > 0): price[key] = "no_entry"; continue
            if x is None or not np.isfinite(x.bid_px_00): price[key] = "no_exit"; continue
            price[key] = dict(strike=k, close=c, ask=float(e.ask_px_00), bid_out=float(x.bid_px_00), pnl=(float(x.bid_px_00) - COMM) / float(e.ask_px_00) - 1)
    LOG("priced", nday, "days", len(need), "times", round(time.time() - t0))
    table = {}
    for fm in ("A", "B"):
        F = out["forms"][fm]; F["cells"] = {}
        for form in STRIKES:
            fr, miss = {}, {}
            for kind in ("long", "long_all", "base"):
                rows, m = [], {"no_close": 0, "no_strike": 0, "no_entry": 0, "no_exit": 0}
                for d, s in plan[fm][kind]:
                    r = price[(d, s, form)]
                    if isinstance(r, str): m[r] += 1
                    else: rows.append(dict(date=gd[d], y=gd[d][:4], slot=int(s), **r))
                fr[kind] = pd.DataFrame(rows, columns=["date", "y", "slot", "strike", "close", "ask", "bid_out", "pnl"]); miss[kind] = m
            L, A_, B_ = fr["long"], fr["long_all"], fr["base"]; cl, cb = clstat(L), clstat(B_)
            cell = dict(WORD=word(cl), trades=cl, by_year={yy: clstat(L[L.y == yy]) for yy in S6.FORMS[fm]["judged"]}, baseline=cb,
                        baseline_by_year={yy: clstat(B_[B_.y == yy]) for yy in S6.FORMS[fm]["judged"]}, long_minus_baseline=diff(L, B_),
                        overlapping_all_long_rows=dict(n=int(len(A_)), mean_pct=round(float(A_.pnl.mean()) * 100, 2) if len(A_) else None),
                        missing=miss, median_ask=round(float(L.ask.median()), 3) if len(L) else None, median_ask_baseline=round(float(B_.ask.median()), 3) if len(B_) else None,
                        trade_list=L.round(6).to_dict("records"))
            F["cells"][form] = cell; table[f"{fm}|{form}"] = cell["WORD"]
            LOG(fm, form, cell["WORD"], {k: v for k, v in cl.items() if k != "mean_raw"}, "base", cb.get("mean_pct"), "diff", cell["long_minus_baseline"],
                "years", {k: v.get("mean_pct") for k, v in cell["by_year"].items()}, "overlap", cell["overlapping_all_long_rows"], "missing", miss)
    a_loss = table["A|ATM"] == "CLEAR LOSS" and table["A|ITM1"] == "CLEAR LOSS"
    out["words"] = table
    out["DECISION"] = ("form A is CLEAR LOSS at both ATM and ITM1: the live build is not started; the next step is a stronger scorecard" if a_loss
                       else "form A is not CLEAR LOSS at both strikes: the live build goes to the owner with these numbers")
    out["seconds"] = round(time.time() - t0)
    json.dump(out, open(OUT, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); os.chmod(OUT, 0o444)
    LOG("WORDS", table); LOG("DECISION", out["DECISION"])


if __name__ == "__main__":
    main()
