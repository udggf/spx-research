#!/usr/bin/env python3
"""NOTE_2026-12-10_sc6-long-rows-mes-and-shares-look_v1.md (committed 67deeb2). A LOOK on already-seen years, not a test.
sc6 form A and form B, H = 60, all days: the long rows on the judged years, from sc6's own build / prep / fit / scores / classify (train
years only, exactly as its `run`; `run` itself is not called and sc6_result_v1.json is only read). Counts must be A 7,796 and B 7,423,
else stop before any price is read. Rows and one-at-a-time schedule copied from sc6_optlook_v1.py, without its same-day-expiry filter.
Priced two ways:
  SPY shares: sc6's clock close Pc at T and T + 60 (the prices of its R_60); cost $0.02 per share round trip, as bp of the entry price.
  MES: ES 1-minute closes via fs2_train2_v1.load_es (captured from sc6's own build, holdout guard inside) at the same NY clock minutes,
       its close_at (last bar within 10 minutes, else missing); cost 0.498 index points; $ = (points - 0.498) x $5 on 1 contract.
       A scheduled trade with no ES price at either time is dropped and counted.
Baseline "always long" = the same one-at-a-time rule on every judged decision row. Writes sc6_futlook_v1.json (read-only).
[fill] the trade schedule is fixed by the rows alone (before any price); a missing price drops that trade, it is not re-scheduled.
[fill] trades per year = trades / number of judged years of the form; $ per year = total $ / number of judged years.
[fill] worst 20-trade run = lowest sum over 20 consecutive trades in time order; worst day = lowest sum of a day's trades.
[fill] diagnostic only (changes no number): trades whose ES entry and exit bars carry different contract symbols (a roll inside the hour).
train2: cd ~/mm/ag_work && nohup nice -n 10 ~/mm/venv/bin/python -I -B -W ignore sc6_futlook_v1.py > sc6_futlook_v1.log 2>&1 &"""
import hashlib, json, os, sys, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import fs2_train2_v1 as F2
import sc6_train2_v1 as S6

RULES = "NOTE_2026-12-10_sc6-long-rows-mes-and-shares-look_v1.md (67deeb2)"
OUT = os.path.join(HERE, "sc6_futlook_v1.json"); LOG = F2.LOG
H = 60; STEP = H // 5; WANT = {"A": 7796, "B": 7423}; KD = S6.KD
SPY_COST = 0.02; ES_COST = 0.25 + 1.24 / 5; MES_USD = 5.0                       # $ per share round trip; index points round trip; $ per point
INSTR = ("SPY", "MES")


def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()


def build_with_prices():
    """sc6's build6 exactly as `run` called it (F2.YEARS); its fs2 day table S and captured inputs (ES) are taken by wrapping capture_build."""
    orig = S6.capture_build; cap = {}
    def cb(years):
        S, CAP = orig(years); cap["S"] = S; cap["CAP"] = CAP; return S, CAP
    S6.capture_build = cb
    try: T = S6.build6(F2.YEARS)
    finally: S6.capture_build = orig
    S = cap["S"]; Pc = F2.clock(S["C"], S["O"][:, 0]); dd = np.flatnonzero(~S["half"])
    if not np.array_equal(S["days"][dd], T["gdate"]): raise SystemExit("futlook: day alignment differs from sc6's rows")
    g = (Pc[np.ix_(dd, KD + H)] / Pc[np.ix_(dd, KD)] - 1) * 1e4
    if not np.allclose(g, T["grid60"], equal_nan=True): raise SystemExit("futlook: clock prices do not reproduce sc6's R_60")
    return T, Pc[dd], dd, S, cap["CAP"]["ES"]


def one_at_a_time(day, slot):
    """first row of the day enters; exit 60 minutes later; the next row at or after the exit may enter."""
    out, cur, free = [], None, -1
    for d, s in sorted(zip(day.tolist(), slot.tolist())):
        if d != cur: cur, free = d, -1
        if s >= free: out.append((d, s)); free = s + STEP
    return out


def es_symbols(S):
    """diagnostic: the ES file's symbol per bar, loaded with load_es's own year and holdout guards, in load_es's sorted order."""
    years = F2.YEARS
    e = pd.read_parquet(os.path.join(F2.IN, "es", "es_futures_1m_pre20251103.parquet"), columns=["ts", "symbol"])
    t = e.ts.dt.tz_convert(F2.NY); di = (t.dt.year * 10000 + t.dt.month * 100 + t.dt.day).to_numpy()
    m = F2.allowed(di, years + [str(int(min(years)) - 1)]) & HO.keep(di); m &= di < (int(max(years)) + 1) * 10000
    e = e[m].reset_index(drop=True); t = t[m].reset_index(drop=True); HO.refuse(di[m], "futlook es symbols")
    ns = t.dt.tz_localize(None).values.astype("datetime64[m]").astype(np.int64); o = np.argsort(ns, kind="stable")
    ns = ns[o]; sym = e.symbol.astype(str).to_numpy()[o]; day0 = S["dt"].values.astype("datetime64[m]").astype(np.int64)
    def sym_at(j, clk):
        a = np.searchsorted(ns, day0[j] + clk - 1, side="right") - 1
        return sym[a] if a >= 0 and day0[j] + clk - 1 - ns[a] <= 10 else None
    return sym_at


def clstat(X, col):
    """n, days, day-clustered mean / se / t / 95% range, median, win % of column col."""
    if len(X) == 0: return dict(n=0)
    g = X.groupby("date")[col].agg(["sum", "size"]); m = g["sum"].sum() / g["size"].sum(); Dn = len(g)
    se = np.sqrt(Dn / (Dn - 1) * ((g["sum"] - m * g["size"]) ** 2).sum()) / g["size"].sum() if Dn > 1 else np.nan
    return dict(n=int(len(X)), days=int(Dn), mean=round(float(m), 3), se=round(float(se), 3), t=round(float(m / se), 2) if se and se > 0 else None,
                range95=[round(float(m - 1.96 * se), 3), round(float(m + 1.96 * se), 3)], median=round(float(X[col].median()), 3),
                win_pct=round(float((X[col] > 0).mean()) * 100, 1), mean_raw=float(m), lo_raw=float(m - 1.96 * se), hi_raw=float(m + 1.96 * se))


def worst(X, col):
    if len(X) == 0: return dict(worst_day=None, worst_20_run=None)
    X = X.sort_values(["date", "slot"]); g = X.groupby("date")[col].sum(); wd = g.idxmin()
    r = X[col].rolling(20).sum(); w20 = None
    if len(X) >= 20:
        i = int(np.nanargmin(r.to_numpy())); w20 = dict(sum=round(float(r.iloc[i]), 2), first=X.date.iloc[i - 19], last=X.date.iloc[i])
    return dict(worst_day=dict(date=wd, sum=round(float(g[wd]), 2), trades=int((X.date == wd).sum())), worst_20_run=w20)


def diff(A, B, col):
    """mean(A) - mean(B) with a day-clustered se (influence of both means over the union of days)."""
    if len(A) < 2 or len(B) < 2: return None
    ma, mb = A[col].mean(), B[col].mean(); days = np.union1d(A.date.unique(), B.date.unique()); D = len(days)
    ua = pd.Series(A[col].to_numpy() - ma).groupby(A.date.to_numpy()).sum().reindex(days, fill_value=0.0).to_numpy() / len(A)
    ub = pd.Series(B[col].to_numpy() - mb).groupby(B.date.to_numpy()).sum().reindex(days, fill_value=0.0).to_numpy() / len(B)
    se = float(np.sqrt(D / (D - 1) * ((ua - ub) ** 2).sum()))
    return dict(difference_bp=round(float(ma - mb), 3), se_bp=round(se, 3), t=round(float((ma - mb) / se), 2) if se > 0 else None, days=int(D))


def word(c):
    if not c.get("n"): return "NO TRADES"
    return "POSITIVE" if c["lo_raw"] > 0 else "NEGATIVE" if c["hi_raw"] < 0 else "UNCLEAR"


def money(X, nyears):
    """MES $ on 1 contract."""
    if len(X) == 0: return dict(n=0)
    c = clstat(X, "usd"); tot = float(X.usd.sum())
    return dict(mean_usd_per_trade=c["mean"], se_usd=c["se"], range95_usd=c["range95"], total_usd=round(tot, 2), trades_per_year=round(len(X) / nyears, 1),
                usd_per_year=round(tot / nyears, 2), by_year_usd={y: round(float(v), 2) for y, v in X.groupby("y").usd.sum().items()}, **worst(X, "usd"))


def main():
    if os.path.exists(OUT): raise SystemExit("futlook already written")
    t0 = time.time(); T, P, dd, S, ES = build_with_prices(); LOG("sc6 table", T["X"].shape, "rows", len(T["day"]), round(time.time() - t0))
    HO.refuse(F2.di_of(T["gdate"]), "futlook rows")
    run = json.load(open(S6.RES))                                                   # read only
    out = dict(rules=RULES, script_md5=md5(__file__), sc6_md5=md5(S6.__file__), factors_md5=md5(S6.X6.__file__), fs2_md5=md5(F2.__file__), holdout_md5=md5(HO.__file__),
               sc6_result_md5=md5(S6.RES), started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), H=H,
               costs=dict(spy_usd_per_share_round_trip=SPY_COST, es_points_round_trip=ES_COST, mes_usd_per_point=MES_USD), forms={})
    plan = {}
    for fm in ("A", "B"):
        pre = S6.prep(T, fm); y = S6.yof(pre, T["grid60"]); w, used, *_ = S6.fit(pre, y); sc, _ = S6.scores(pre, w, used); lg, sh, thr = S6.classify(pre, sc)
        jd = pre["jd"]; nl = int(lg[jd].sum()); rc = run["cells"][f"{fm}|H60|all"]
        LOG("form", fm, "judged long rows", nl, "want", WANT[fm], "thresholds", thr, "run thresholds", rc["thresholds_p80_p20"])
        if nl != WANT[fm] or nl != rc["n_long"]: raise SystemExit(f"futlook: form {fm} long rows {nl} != {WANT[fm]}; stop before any price")
        li = jd[lg[jd]]; dj, sj = pre["day"][jd], pre["slot"][jd]; dl, sl = pre["day"][li], pre["slot"][li]
        plan[fm] = dict(long=one_at_a_time(dl, sl), long_all=list(zip(dl.tolist(), sl.tolist())), base=one_at_a_time(dj, sj))
        out["forms"][fm] = dict(judged_years=S6.FORMS[fm]["judged"], thresholds_p80_p20=thr, run_thresholds_p80_p20=rc["thresholds_p80_p20"], judged_long_rows=nl,
                                long_days=int(len(np.unique(dl))), judged_rows=int(len(jd)), judged_days=int(len(np.unique(dj))),
                                scheduled=dict(long=len(plan[fm]["long"]), long_all=len(plan[fm]["long_all"]), base=len(plan[fm]["base"])))
        LOG("form", fm, out["forms"][fm])
        del pre, y, sc
    gd = T["gdate"]; yrs = sorted({gd[d][:4] for fm in plan for k in plan[fm] for d, _ in plan[fm][k]})
    if not set(yrs) <= {"2017", "2019", "2022"}: raise SystemExit(f"futlook: a non-judged year reached pricing: {yrs}")
    need = sorted({(d, s) for fm in plan for k in plan[fm] for d, s in plan[fm][k]})
    di = F2.di_of(np.array([gd[d] for d, _ in need])); HO.refuse(di, "futlook prices")
    if not HO.keep(di).all(): raise SystemExit("futlook: a held-out day reached pricing")
    sym_at = es_symbols(S); LOG("es symbols loaded", round(time.time() - t0))
    price = {}
    for d, s in need:
        k0 = int(KD[s]); clk = 570 + k0; j = int(dd[d]); r = dict(clock=f"{clk // 60:02d}:{clk % 60:02d}")
        c0, c1 = float(P[d, k0]), float(P[d, k0 + H])
        if np.isfinite(c0) and np.isfinite(c1) and c0 > 0:
            g = (c1 / c0 - 1) * 1e4; r.update(spy_in=c0, spy_out=c1, spy_gross_bp=g, spy_cost_bp=SPY_COST / c0 * 1e4, spy_net_bp=g - SPY_COST / c0 * 1e4)
        else: r["spy_miss"] = "no_spy_close"
        e0, e1 = float(ES["close_at"](j, clk)), float(ES["close_at"](j, clk + H))
        if np.isfinite(e0) and np.isfinite(e1) and e0 > 0:
            g = (e1 / e0 - 1) * 1e4; r.update(es_in=e0, es_out=e1, es_gross_bp=g, es_cost_bp=ES_COST / e0 * 1e4, es_net_bp=g - ES_COST / e0 * 1e4,
                                              usd=(e1 - e0 - ES_COST) * MES_USD, roll_inside=bool(sym_at(j, clk) != sym_at(j, clk + H)))
        else: r["es_miss"] = "no_es_within_10min"
        price[(d, s)] = r
    LOG("priced", len(need), "times", round(time.time() - t0))
    words = {}
    for fm in ("A", "B"):
        F = out["forms"][fm]; F["cells"] = {}; jy = S6.FORMS[fm]["judged"]
        for ins in INSTR:
            col, miss_key = ("spy_net_bp", "spy_miss") if ins == "SPY" else ("es_net_bp", "es_miss")
            fr, miss, roll = {}, {}, {}
            for kind in ("long", "long_all", "base"):
                rows, m = [], 0
                for d, s in plan[fm][kind]:
                    r = price[(d, s)]
                    if miss_key in r: m += 1; continue
                    rows.append(dict(date=gd[d], y=gd[d][:4], slot=int(s), **{k: v for k, v in r.items() if not k.endswith("_miss")}))
                X = pd.DataFrame(rows); fr[kind] = X; miss[kind] = m
                if ins == "MES": roll[kind] = int(X.roll_inside.sum()) if len(X) else 0
            L, A_, B_ = fr["long"], fr["long_all"], fr["base"]; cl, cb = clstat(L, col), clstat(B_, col)
            cell = dict(WORD=word(cl), trades_bp=cl, by_year_bp={yy: clstat(L[L.y == yy], col) for yy in jy}, worst_bp=worst(L, col),
                        median_cost_bp=round(float(L[col.replace("net", "cost")].median()), 3) if len(L) else None,
                        mean_gross_bp=round(float(L[col.replace("net", "gross")].mean()), 3) if len(L) else None,
                        baseline_bp=cb, baseline_WORD=word(cb), baseline_by_year_bp={yy: clstat(B_[B_.y == yy], col) for yy in jy}, baseline_worst_bp=worst(B_, col),
                        long_minus_baseline=diff(L, B_, col),
                        overlapping_all_long_rows=dict(n=int(len(A_)), mean_net_bp=round(float(A_[col].mean()), 3) if len(A_) else None,
                                                       by_year_mean_net_bp={yy: round(float(v), 3) for yy, v in A_.groupby("y")[col].mean().items()} if len(A_) else {}),
                        missing=miss)
            if ins == "MES":
                cell.update(money=money(L, len(jy)), baseline_money=money(B_, len(jy)), roll_inside_trades=roll,
                            overlapping_all_long_rows_mean_usd=round(float(A_.usd.mean()), 2) if len(A_) else None)
            cell["trade_list"] = L.round(6).to_dict("records")
            F["cells"][ins] = cell; words[f"{ins}|{fm}"] = cell["WORD"]
            LOG(fm, ins, cell["WORD"], {k: v for k, v in cl.items() if not k.endswith("_raw")}, "base", cb.get("mean"), cb.get("range95"), "diff", cell["long_minus_baseline"],
                "years", {k: v.get("mean") for k, v in cell["by_year_bp"].items()}, "overlap", {k: v for k, v in cell["overlapping_all_long_rows"].items()},
                "missing", miss, "worst", cell["worst_bp"])
            if ins == "MES": LOG(fm, "MES $", cell["money"], "baseline $", {k: v for k, v in cell["baseline_money"].items() if k in ("mean_usd_per_trade", "usd_per_year")}, "roll inside", roll)
    out["words"] = words
    out["DECISION"] = ("form A on MES is POSITIVE: the next step is a pre-registered forward paper record of this rule on MES, written and rehearsed before any "
                       "live day, and the 2021 read offered to the owner" if words["MES|A"] == "POSITIVE"
                       else "form A on MES is not POSITIVE: the sc6 lean is too small to trade even at futures costs")
    out["sc6_result_md5_after"] = md5(S6.RES); out["seconds"] = round(time.time() - t0)
    json.dump(out, open(OUT, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); os.chmod(OUT, 0o444)
    LOG("WORDS", words); LOG("DECISION", out["DECISION"])


if __name__ == "__main__":
    main()
