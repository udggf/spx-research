"""Selling strength, Stage 2: option forms V1-V4 on the Stage-1 candidates at exit E2, SPY end-of-day quotes 2014-2025, with Black-Scholes
estimates for 1994-2013 shown (PREREG_2026-11-26_sell-strength_v1.md). Laptop.
py -3.14 -I -X utf8 sell_strength_stage2_v1.py <anatomy dir> <spy option parquet>"""
import json, math, os, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds

A, OPT = sys.argv[1:3]; OUT = os.path.join(A, "optB_out_v1", "sell_strength"); CO = 0.007
LOG = open(os.path.join(OUT, "stage2.log"), "w", encoding="utf-8")


def P(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); LOG.write(s + "\n"); LOG.flush()


src = open(os.path.join(A, "optB_gemini_dip_filter_v1.py"), encoding="utf-8").read().split("LINES = (")[0]
argv0 = sys.argv; sys.argv = ["x", A]; G = {}; exec(compile(src, "gemini_prep", "exec"), G); sys.argv = argv0
d, c, ac, B0, cum, sma5, sma200, shift = (G[k] for k in ("d", "c", "ac", "B0", "cum", "sma5", "sma200", "shift"))
n = len(d); dt_ = pd.to_datetime(pd.Series(d))
V = pd.read_csv(r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"); V["date"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vix = pd.Series(V.CLOSE.values, index=V.date).reindex(d).values
below = B0(np.isfinite(sma200) & (ac < sma200)); r5 = ac / shift(ac, 5) - 1; exb5 = B0(ac < sma5)
SIG = {"S1 rally fade below 200d": B0(below & (cum > 165)), "S6 five-day +5%": B0(r5 >= 0.05)}


def bg_trades(mask, lo, hi):
    pos, T = None, []
    for t in range(n):
        done = False
        if pos is not None and t > pos and exb5[t]:
            T.append((pos, t)); pos = None; done = True
        if pos is None and not done and mask[t] and lo <= d[t] <= hi:
            pos = t
        if pos is None and d[t] > hi:
            break
    return T


# (right, strike multiple of the close, sign: +1 bought / -1 sold), min days to expiry
FORMS = {"V1 ATM put 7d": ([("put", 1.00, 1)], 7), "V2 1% ITM put 21d": ([("put", 1.01, 1)], 21),
         "V3 put debit spread 100/97 14d": ([("put", 1.00, 1), ("put", 0.97, -1)], 14), "V4 bear call spread 101/103 14d": ([("call", 1.01, -1), ("call", 1.03, 1)], 14)}
TR = {nm: dict(real=bg_trades(m, "2014-01-02", "2025-12-23"), est=bg_trades(m, "1994-01-03", "2013-12-31")) for nm, m in SIG.items()}
need = set()
for v in TR.values():
    for i, k in v["real"]:
        need |= set(d[i:k + 1])
Q = ds.dataset(OPT, format="parquet").to_table(columns=["date", "expiry", "strike", "right", "bid", "ask"], filter=ds.field("date").isin(sorted(need))).to_pandas()
Q["date"] = Q.date.astype(str).str[:10]; Q["expiry"] = Q.expiry.astype(str).str[:10]
Q = Q[(Q.ask > 0) & (Q.bid >= 0) & (Q.ask >= Q.bid)].set_index(["date", "right", "expiry", "strike"]).sort_index(); qd = set(Q.index.get_level_values(0))
P(f"quotes loaded: {len(Q):,} rows on {len(qd)} days")


def real(form, i, k):
    legs, mind = FORMS[form]
    if d[i] not in qd:
        return None, "no quotes on entry day"
    day = Q.loc[d[i]]; exps = sorted(e for e in day.loc[legs[0][0]].index.get_level_values(0).unique() if (pd.Timestamp(e) - pd.Timestamp(d[i])).days >= mind)
    if not exps:
        return None, "no expiry"
    ex = exps[0]; ks = []
    for right, mult, sg in legs:
        ch = day.loc[(right, ex)]; tgt = mult * c[i]; K = float(ch.index.values[np.argmin(np.abs(ch.index.values - tgt))])
        if abs(K - tgt) > 2.0:
            return None, "strike off target"
        ks.append(K)
    if len(set(ks)) < len(ks):
        return None, "legs on one strike"
    kk = k if d[k] <= ex else max(j for j in range(i + 1, k + 1) if d[j] <= ex)
    open_cf = close_cf = 0.0
    try:
        for (right, mult, sg), K in zip(legs, ks):
            e0 = Q.loc[(d[i], right, ex, K)]; e1 = Q.loc[(d[kk], right, ex, K)]
            b0, a0 = float(np.atleast_1d(e0.bid)[0]), float(np.atleast_1d(e0.ask)[0]); b1, a1 = float(np.atleast_1d(e1.bid)[0]), float(np.atleast_1d(e1.ask)[0])
            open_cf += -a0 if sg > 0 else b0; close_cf += b1 if sg > 0 else -a1
    except KeyError:
        return None, "no exit quote"
    fees = 2 * len(legs) * CO
    if len(legs) == 1 or legs[0][2] > 0:                                       # debit: risk = what was paid
        risk = -open_cf
    else:                                                                     # credit spread: risk = width - credit
        risk = abs(ks[1] - ks[0]) - open_cf
    if risk <= 0:
        return None, "no risk (bad quotes)"
    return (open_cf + close_cf - fees) / risk, "ok"


def Nc(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def bs(right, S, K, T, sig, r=0.02):
    if T <= 0:
        return max(K - S, 0.0) if right == "put" else max(S - K, 0.0)
    v = sig * math.sqrt(T); d1 = (math.log(S / K) + (r + 0.5 * sig * sig) * T) / v; d2 = d1 - v
    return K * math.exp(-r * T) * Nc(-d2) - S * Nc(-d1) if right == "put" else S * Nc(d1) - K * math.exp(-r * T) * Nc(d2)


def est(form, i, k):
    legs, mind = FORMS[form]; el = (dt_[k] - dt_[i]).days
    kk = k if el <= mind else max(j for j in range(i + 1, k + 1) if (dt_[j] - dt_[i]).days <= mind); rem = max(mind - (dt_[kk] - dt_[i]).days, 0)
    open_cf = close_cf = 0.0; Ks = []
    for right, mult, sg in legs:
        K = round(mult * c[i]); Ks.append(K); p0 = bs(right, c[i], K, mind / 365, vix[i] / 100); p1 = bs(right, c[kk], K, rem / 365, vix[kk] / 100)
        open_cf += -p0 * 1.03 if sg > 0 else p0 * 0.97; close_cf += p1 * 0.97 if sg > 0 else -p1 * 1.03
    risk = -open_cf if (len(legs) == 1 or legs[0][2] > 0) else abs(Ks[1] - Ks[0]) - open_cf
    return (open_cf + close_cf) / risk if risk > 0 else np.nan


ncell = len(SIG) * len(FORMS); q = 100 * 0.05 / ncell; rng = np.random.default_rng(26); RES = {}; PASS = []
P(f"Stage-2 cells: {ncell}; one-sided bound at {100 - q:.3f}%")
for nm, v in TR.items():
    P(f"\n######## {nm}: real-quote trades 2014-2025 {len(v['real'])}; estimate trades 1994-2013 {len(v['est'])}")
    sh = np.array([-(ac[k] / ac[i] - 1) for i, k in v["real"]]); P(f"   short shares on the same 2014-25 trades: {1e2 * sh.mean():+.2f}% a trade, {1e2 * (sh > 0).mean():.0f}% winners")
    for form in FORMS:
        rows, skip = [], {}
        for i, k in v["real"]:
            r, why = real(form, i, k)
            if r is None:
                skip[why] = skip.get(why, 0) + 1
            else:
                rows.append(dict(day=d[i], exit=d[k], r=r))
        X = pd.DataFrame(rows); x = X.r.values if len(X) else np.array([])
        e = np.array([est(form, i, k) for i, k in v["est"]]); e = e[np.isfinite(e)]
        if len(x) >= 5:
            lb = float(np.percentile(x[rng.integers(0, len(x), (20000, len(x)))].mean(1), q)); h1 = X[X.day <= "2019-12-31"].r.values; h2 = X[X.day >= "2020-01-01"].r.values
            wo2 = float(np.sort(x)[:-2].mean()); ok = bool(len(x) >= 20 and x.mean() > 0 and lb > 0 and len(h1) and len(h2) and h1.mean() > 0 and h2.mean() > 0 and wo2 > 0)
            RES[f"{nm}|{form}"] = dict(n=int(len(x)), skipped=skip, mean=round(1e2 * float(x.mean()), 1), win=round(1e2 * float((x > 0).mean()), 0), bound=round(1e2 * lb, 1),
                                       h1=round(1e2 * float(h1.mean()), 1) if len(h1) else None, h2=round(1e2 * float(h2.mean()), 1) if len(h2) else None, wo2=round(1e2 * wo2, 1),
                                       est_n=int(len(e)), est_mean=round(1e2 * float(e.mean()), 1) if len(e) else None, est_wo2=round(1e2 * float(np.sort(e)[:-2].mean()), 1) if len(e) > 2 else None, passes=ok)
            s = RES[f"{nm}|{form}"]
            P(f"   {form:32s} real n {s['n']:3d} mean {s['mean']:+6.1f}% win {s['win']:3.0f}% bound {s['bound']:+6.1f} | 2014-19 {s['h1']} / 2020-25 {s['h2']} | wo2 {s['wo2']:+6.1f} "
              f"| skipped {skip} | estimate 1994-2013 n {s['est_n']} {s['est_mean']:+.1f}% (wo2 {s['est_wo2']})" + ("  <== FORWARD-PAPER CANDIDATE" if ok else ""))
            if ok:
                PASS.append(f"{nm}|{form}")
            X.to_csv(os.path.join(OUT, f"stage2_{nm.split()[0]}_{form.split()[0]}.csv"), index=False)
        else:
            P(f"   {form:32s} real n {len(x)} (skipped {skip})")
P(f"\nFORWARD-PAPER CANDIDATES: {PASS if PASS else 'none'}")
json.dump(dict(cells=RES, passes=PASS), open(os.path.join(OUT, "stage2_result.json"), "w"), indent=1, default=str); P("done")
