#!/usr/bin/env python3
"""PREREG_2026-12-07_carbon-ideas-1-and-3-share-stage_v1.md. Modes: fetch (auction dates, free public API), A (vol-target echo), B (13:00 auction shock).
Writes cid/cid_A_result_v1.json, cid/cid_B_result_v1.json, cid/auctions.json."""
import os, sys, json, hashlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
H = os.path.expanduser("~"); OUT = os.path.join(HERE, "cid"); os.makedirs(OUT, exist_ok=True)
LO, HI = 20160104, 20251119
CAL = json.load(open(os.path.join(HERE, "official_calendar_2016_2025.json"))); FOMC = {int(x.replace("-", "")) for x in CAL["fomc"]}
MAC = json.load(open(os.path.join(H, "mm", "gex", "cal", "macro_2021_2026.json"))); MACRO = {int(e["date"].replace("-", "")) for e in MAC if e["kind"] in ("CPI", "NFP", "FOMC")}
VETO = FOMC | MACRO


def st(a):
    a = np.asarray(a, float); a = a[np.isfinite(a)]
    if len(a) < 3: return dict(n=int(len(a)))
    sd = a.std(ddof=1); return dict(n=int(len(a)), mean=round(float(a.mean()), 2), t=round(float(a.mean() / (sd / np.sqrt(len(a)))), 2), win=round(float((a > 0).mean()), 3),
                                    median=round(float(np.median(a)), 2), without_best_3=round(float(np.sort(a)[:-3].mean()), 2) if len(a) > 5 else None)


def welch(a, b):
    from scipy import stats
    a = np.asarray(a, float); b = np.asarray(b, float); a = a[np.isfinite(a)]; b = b[np.isfinite(b)]
    if len(a) < 3 or len(b) < 3: return dict(diff=None, t=None, p=None)
    r = stats.ttest_ind(a, b, equal_var=False); return dict(diff=round(float(a.mean() - b.mean()), 2), t=round(float(r.statistic), 2), p=round(float(r.pvalue), 4))


def seg_of(d):
    return np.r_[0, np.cumsum(np.diff(pd.to_datetime(pd.Series(d).astype(str)).to_numpy()).astype("timedelta64[D]").astype(int) > 10)]


def spy_daily():
    a = pd.read_csv(f"{H}/mm/in/long_hist/spy_daily_1993_2014_yahoo.csv"); b = pd.read_csv(f"{H}/fwdD/data/SPY_daily_current.csv")
    for x in (a, b): x["date"] = x.date.astype(str).str[:10]
    D = pd.concat([a[a.date < "2015-01-01"], b[b.date >= "2015-01-01"]], ignore_index=True).drop_duplicates("date").sort_values("date").reset_index(drop=True)
    D["d"] = D.date.str.replace("-", "").astype(np.int64); D = D[HO.keep(D.d.to_numpy()) & (D.d >= 19940103) & (D.d <= HI)].reset_index(drop=True)
    dv = pd.concat([pd.read_csv(f"{H}/mm/in/long_hist/spy_dividends_1993_2014_yahoo.csv"), pd.read_csv(f"{H}/fwdD/data/SPY_div_current.csv")]).drop_duplicates("ex_date")
    D["div"] = D.date.map(dict(zip(dv.ex_date.astype(str).str[:10], dv.amount.astype(float)))).fillna(0.0); assert (D["div"] > 0).sum() >= 100, int((D["div"] > 0).sum())   # amendment 1.2
    return D


def part_a():
    D = spy_daily(); d = D.d.to_numpy(); seg = pd.Series(seg_of(d)); c = D.close.astype(float); g = lambda s: s.groupby(seg)   # noqa: E731
    r = (c + D["div"]) / g(c).shift(1) - 1; nxt = g(r).shift(-1) * 1e4; dnext = g(pd.Series(d)).shift(-1)
    veto = dnext.isin(VETO).to_numpy(); ok_out = np.isfinite(nxt.to_numpy())
    roll = {}
    for N in (10, 20):
        vol = np.sqrt(g(r ** 2).transform(lambda s, N=N: s.rolling(N).mean())); leave = g(r).shift(N)
        roll[N] = ((leave.abs() >= 0.02) & (vol <= 0.85 * g(vol).shift(1))).to_numpy()
    valid = np.isfinite(g(r).shift(24).to_numpy()) & ok_out & ~veto                                   # every lag used (up to 23, plus its own return) lies inside the segment
    calm = (r.abs() <= 0.0065).to_numpy()
    sig = valid & calm & (roll[10] | roll[20])
    big = lambda k: (g(r).shift(k).abs() >= 0.02).to_numpy()                                           # noqa: E731
    plc = valid & calm & (big(16) | big(23)) & ~(big(10) | big(20)) & ~sig
    oth = valid & calm & ~sig & ~plc
    y = nxt.to_numpy(); yrs = (np.isfinite(g(r).shift(24).to_numpy()) & ok_out).sum() / 252.0                # amendment 1.3: vetoed sessions stay in the denominator
    ma200 = g(c).transform(lambda s: s.rolling(200).mean()).to_numpy(); above = c.to_numpy() > ma200
    vx = pd.read_csv(os.path.join(H, "mm", "oos", "VIX_History_ext.csv")); vx["d"] = pd.to_datetime(vx.DATE, format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(np.int64)
    vprev = g(pd.Series(d).map(dict(zip(vx.d, vx.CLOSE.astype(float))))).shift(1).to_numpy()
    out = dict(signal=st(y[sig]), per_year=round(float(sig.sum() / yrs), 1), years=round(float(yrs), 1), placebo=st(y[plc]), other_calm=st(y[oth]), all_valid_days=st(y[valid]),
               signal_minus_placebo=welch(y[sig], y[plc]), signal_minus_other_calm=welch(y[sig], y[oth]),
               y2020_2025=st(y[sig & (d >= 20200101)]),
               by_decade={k: st(y[sig & (d >= lo) & (d <= hi)]) for k, lo, hi in (("1994-1999", 19940101, 19991231), ("2000-2009", 20000101, 20091231), ("2010-2019", 20100101, 20191231), ("2020-2025", 20200101, HI))},
               above_200d=st(y[sig & above & np.isfinite(ma200)]), below_200d=st(y[sig & ~above & np.isfinite(ma200)]),
               vix_under_20=st(y[sig & (vprev < 20)]), vix_20_28=st(y[sig & (vprev >= 20) & (vprev <= 28)]), vix_over_28=st(y[sig & (vprev > 28)]),
               roll10_only=st(y[sig & roll[10] & ~roll[20]]), roll20_only=st(y[sig & roll[20] & ~roll[10]]), both=st(y[sig & roll[10] & roll[20]]))
    from scipy import stats
    a_, b_ = y[sig][np.isfinite(y[sig])], y[plc][np.isfinite(y[plc])]; n_ok = len(a_) >= 3 and len(b_) >= 3                # amendment 1.4: bars on unrounded values
    core = bool(n_ok and a_.mean() >= 30 and a_.mean() / (a_.std(ddof=1) / np.sqrt(len(a_))) >= 2.6 and np.nanmean(y[sig & (d >= 20200101)]) > 0
                and a_.mean() - b_.mean() >= 20 and stats.ttest_ind(a_, b_, equal_var=False).pvalue < 0.05)
    out["PASS"] = bool(core and sig.sum() / yrs >= 18); out["REAL_BUT_TOO_RARE"] = bool(core and not out["PASS"])
    json.dump(out, open(os.path.join(OUT, "cid_A_result_v1.json"), "w"), indent=1, default=float)   # core first
    # secondary, minute-true 2016 on: conditions with the 15:50 price as today's close; buy the 15:58 close, sell the next session's 15:55 close
    import hss_train2_v1 as S
    days, _, _, _, C = S.load_min("SPY"); pos = {int(x): i for i, x in enumerate(d)}; rr = r.to_numpy(); cc = c.to_numpy(); dvv = D["div"].to_numpy(); sg = seg.to_numpy(); T = []
    chk = np.array([abs(C[k, -1] / cc[pos[int(days[k])]] - 1) for k in range(len(days)) if int(days[k]) in pos]); out["minute_vs_daily_close_median_abs_diff"] = float(np.median(chk))
    assert np.median(chk) < 0.002, float(np.median(chk))                                              # amendment 1.5: minute closes on the daily file's scale
    for k in range(len(days) - 1):
        x = int(days[k]); i = pos.get(x)
        if i is None or not (LO <= x <= HI) or i < 25 or sg[i - 24] != sg[i] or S.NEXT_SES.get(x) != int(days[k + 1]) or int(days[k + 1]) in VETO: continue
        r0 = (C[k, 950 - 571] + dvv[i]) / cc[i - 1] - 1
        if abs(r0) > 0.0065: continue
        hit = False
        for N in (10, 20):
            past = rr[i - N + 1:i]; v_now = np.sqrt((np.sum(past ** 2) + r0 ** 2) / N); v_prev = np.sqrt(np.mean(rr[i - N:i] ** 2))
            hit |= bool(abs(rr[i - N]) >= 0.02 and v_now <= 0.85 * v_prev)
        if hit: T.append(dict(d=x, ret=((C[k + 1, 955 - 571] + dvv[pos[int(days[k + 1])]] if int(days[k + 1]) in pos else np.nan) / C[k, 958 - 571] - 1) * 1e4))
    Tm = pd.DataFrame(T); out["minute_true_2016_on"] = st(Tm.ret) if len(Tm) else {}; out["minute_true_by_year"] = {str(yv): [int(len(q)), round(float(q.ret.mean()), 1)] for yv, q in Tm.groupby(Tm.d // 10000)} if len(Tm) else {}
    assert HO.keep(d).all() and (len(Tm) == 0 or HO.keep(Tm.d.to_numpy()).all())
    json.dump(out, open(os.path.join(OUT, "cid_A_result_v1.json"), "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))


def fetch():
    import urllib.request
    u = ("https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query?fields=auction_date,security_type,security_term,"
         "original_security_term,closing_time_comp,reopening,inflation_index_security,floating_rate&filter=auction_date:gte:2015-12-01,security_type:in:(Note,Bond)"
         "&sort=auction_date&page%5Bsize%5D=10000")
    raw = urllib.request.urlopen(u, timeout=60).read(); j = json.loads(raw); assert j["meta"]["total-pages"] == 1, j["meta"]
    open(os.path.join(OUT, "auctions.json"), "wb").write(raw); print("rows", len(j["data"]), "sha256", hashlib.sha256(raw).hexdigest()[:16])


def auction_days():
    j = json.load(open(os.path.join(OUT, "auctions.json")))["data"]; out = {}
    for e in j:
        if e["original_security_term"] in ("10-Year", "20-Year", "30-Year") and e["inflation_index_security"] == "No" and e["floating_rate"] == "No" and e["closing_time_comp"] == "01:00 PM":
            out.setdefault(int(e["auction_date"].replace("-", "")), set()).add(e["original_security_term"][:2])
    return out


def daily_ret(f):
    m = pd.read_parquet(os.path.join(H, "mm", "in", "moomoo", "daily", f"{f}_qfq.parquet")); m["d"] = pd.to_datetime(m["time_key"]).dt.strftime("%Y%m%d").astype(np.int64)
    m = m[HO.keep(m["d"].to_numpy()) & (m.d <= HI)].drop_duplicates("d").sort_values("d").reset_index(drop=True); sg = pd.Series(seg_of(m.d.to_numpy()))
    return pd.Series((m.close.astype(float) / m.close.astype(float).groupby(sg).shift(1) - 1).to_numpy(), index=m.d.to_numpy()), pd.Series(sg.to_numpy(), index=m.d.to_numpy())


def part_b():
    import hss_train2_v1 as S
    ds, _, _, _, Cs = S.load_min("SPY"); dt, _, _, _, Ct = S.load_min("TLT")
    com = np.intersect1d(ds, dt); Cs = Cs[np.isin(ds, com)]; Ct = Ct[np.isin(dt, com)]; d = com.astype(np.int64); assert HO.keep(d).all()
    i59, i02, i03, i55 = 779 - 571, 782 - 571, 783 - 571, 955 - 571
    dT = Ct[:, i02] / Ct[:, i59] - 1; dS = Cs[:, i02] / Cs[:, i59] - 1; seg = pd.Series(seg_of(d))
    sd = pd.Series(dT).groupby(seg).transform(lambda s: s.shift(1).rolling(20).std()).to_numpy()
    rs, sgs = daily_ret("SPY"); rt, _ = daily_ret("TLT"); J = pd.concat([rs.rename("s"), rt.rename("t"), sgs.rename("g")], axis=1).dropna(subset=["g"]).sort_index()
    rho = J.groupby("g", group_keys=False).apply(lambda q: q.s.rolling(60).corr(q.t).shift(1)); rho = pd.Series(d).map(rho).to_numpy()   # 60 sessions ending t-1, inside the segment
    A = auction_days(); auc = np.array([int(x) in A for x in d]); win = (d >= LO) & (d <= HI)
    base = win & np.isfinite(sd) & np.isfinite(rho) & (np.abs(rho) > 0.15) & (np.abs(dS) <= 0.0035)
    shock = np.abs(dT) >= 1.5 * sd; side = np.sign(dT) * np.sign(rho)
    y = side * (Cs[:, i55] / Cs[:, i03] - 1) * 1e4; y02 = side * (Cs[:, i55] / Cs[:, i02] - 1) * 1e4
    sig = base & auc & shock & (side != 0); ca = base & ~auc & shock & (side != 0); cb = base & auc & ~shock & (side != 0)
    yrs = (win & np.isfinite(sd) & np.isfinite(rho)).sum() / 252.0
    term = lambda k: np.array([k in A.get(int(x), ()) for x in d])                                     # noqa: E731
    okd = win & np.isfinite(sd) & np.isfinite(rho)
    out = dict(first_day=int(d[okd][0]), last_day=int(d[okd][-1]), n_days=int(okd.sum()), auctions_sha256=hashlib.sha256(open(os.path.join(OUT, "auctions.json"), "rb").read()).hexdigest(),
               auction_days_in_window=int((auc & okd).sum()), auction_days_passing_rho_and_spy_gate=int((base & auc).sum()), signal=st(y[sig]), per_year=round(float(sig.sum() / yrs), 1),
               years=round(float(yrs), 1), control_A_non_auction=st(y[ca]), control_B_auction_no_shock=st(y[cb]), signal_minus_A=welch(y[sig], y[ca]), signal_minus_B=welch(y[sig], y[cb]),
               y2022_2025=st(y[sig & (d >= 20220101)]), entry_1302_info=st(y02[sig]), tlt_up=st(y[sig & (dT > 0)]), tlt_down=st(y[sig & (dT < 0)]),
               rho_pos=st(y[sig & (rho > 0)]), rho_neg=st(y[sig & (rho < 0)]), by_term={k: st(y[sig & term(k)]) for k in ("10", "20", "30")},
               by_year={str(v): [int(q.sum()), round(float(np.nanmean(y[q])), 1)] for v in range(2016, 2026) for q in [sig & (d // 10000 == v)] if q.sum()},
               raw_spy_move_signed_by_tlt_only=st((np.sign(dT) * (Cs[:, i55] / Cs[:, i03] - 1) * 1e4)[sig]))
    from scipy import stats
    a_, b_ = y[sig][np.isfinite(y[sig])], y[ca][np.isfinite(y[ca])]; n_ok = len(a_) >= 3 and len(b_) >= 3                  # amendment 1.4: bars on unrounded values
    core = bool(n_ok and a_.mean() >= 22 and a_.mean() / (a_.std(ddof=1) / np.sqrt(len(a_))) >= 2.3 and np.nanmean(y[sig & (d >= 20220101)]) > 0
                and stats.ttest_ind(a_, b_, equal_var=False).statistic >= 2)
    out["PASS"] = bool(core and sig.sum() / yrs >= 18); out["REAL_BUT_TOO_RARE"] = bool(core and not out["PASS"])
    out["trade_list"] = [dict(d=int(a), dT_bp=round(float(b) * 1e4, 1), rho=round(float(c_), 2), ret=round(float(e), 1)) for a, b, c_, e in zip(d[sig], dT[sig], rho[sig], y[sig])]
    json.dump(out, open(os.path.join(OUT, "cid_B_result_v1.json"), "w"), indent=1, default=float); print(json.dumps({k: v for k, v in out.items() if k != "trade_list"}, indent=1, default=float))


if __name__ == "__main__":
    {"fetch": fetch, "A": part_a, "B": part_b}[sys.argv[1]]()
