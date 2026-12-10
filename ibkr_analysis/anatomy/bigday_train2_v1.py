#!/usr/bin/env python3
"""PREREG_2026-12-10_big-day-ahead-flag_v1.md (committed 9e29277). Morning flag R = IV0 / IV30 at 10:30 New York against the rest-of-day range.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore bigday_train2_v1.py check   (IV inversion, timing on 5 train days, power line)
        cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore bigday_train2_v1.py run     (the ONE judged run; refuses a second start)
check reads train years only for quotes and outcomes; judged-year quote files are only counted by name (for the power line's row counts)."""
import datetime as dtm, json, math, os, sys
import numpy as np, pandas as pd
from scipy.optimize import brentq
from scipy.stats import norm, rankdata
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import rb1_train2_v1 as R1                                       # load(), close_at(): start-labelled SPY minutes 09:30..15:59
P = lambda *a: print(*a, flush=True)  # noqa: E731
BD = os.path.expanduser("~/mm/in/lockbox_build"); OQ = os.path.expanduser("~/mm/in/opra_0dte")
CHK = os.path.join(HERE, "bigday_check_v1.json"); RES = os.path.join(HERE, "bigday_result_v1.json"); MARK = os.path.join(HERE, "bigday_run_started_v1.marker")
TRAIN = ["2016", "2018", "2020", "2023"]; JUDGED = ["2017", "2019", "2022"]
assert sorted(TRAIN + JUDGED) == R1.YEARS
T_MIN = 330; T_YR = T_MIN / (365 * 1440)                         # 10:30 -> 16:00
NSHUF, NPOW, PLANT = 2000, 1000, 0.15
SEED_POW, SEED_RUN = 20261210, 20261211
HAND = [  # made-up quotes; IV worked independently (Wolfram FindRoot, 30 digits, same Black-Scholes, r = q = 0, T = 330 / (365 x 1440))
    dict(right="C", S=400.00, K=400.0, mid=0.80, iv=0.2000742018137479),
    dict(right="P", S=271.35, K=271.0, mid=0.42, iv=0.2133077016623072),
    dict(right="C", S=452.10, K=450.0, mid=2.55, iv=0.2714618325372181)]


# ---------------------------------------------------------------- Black-Scholes, r = q = 0
def bs(S, K, T, v, right):
    sq = v * math.sqrt(T); d1 = (math.log(S / K) + 0.5 * v * v * T) / sq; d2 = d1 - sq
    return S * norm.cdf(d1) - K * norm.cdf(d2) if right == "C" else K * norm.cdf(-d2) - S * norm.cdf(-d1)


def iv(price, S, K, T, right):
    intr = max(S - K, 0.0) if right == "C" else max(K - S, 0.0)
    if not (np.isfinite(price) and price > intr): return np.nan
    f = lambda v: bs(S, K, T, v, right) - price  # noqa: E731
    lo, hi = 1e-4, 20.0
    if f(lo) > 0 or f(hi) < 0: return np.nan
    return brentq(f, lo, hi, xtol=1e-12, rtol=1e-12, maxiter=500)


# ---------------------------------------------------------------- data
def files():
    return {f[:10] for f in os.listdir(OQ) if f.endswith(".parquet") and f[:4].isdigit()}


def vix_prev():
    vix = {}
    for y in R1.YEARS:
        b = pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date"]); v = pd.read_parquet(os.path.join(BD, "L4", f"{y}.parquet"), columns=["L4_vix_prev"])
        b["date"] = b.date.astype(str).str[:10]; b["v"] = v.L4_vix_prev.values; di = b.date.str.replace("-", "").astype(np.int64).to_numpy()
        b = b[HO.keep(di)]; HO.refuse(b.date.str.replace("-", "").astype(np.int64).to_numpy(), "bigday vix")
        vix.update(b.dropna().groupby("date").v.first().to_dict())
    return vix


def quotes(d):
    """Same-day-expiry quotes of day d: DataFrame with right, strike, m (New York minute of ts_recv), bid, ask; whole minutes asserted."""
    HO.refuse(np.array([int(d.replace("-", ""))]), "bigday quotes")
    assert HO.keep(np.array([int(d.replace("-", ""))])).all() and d[:4] in R1.YEARS
    q = pd.read_parquet(os.path.join(OQ, f"{d}.parquet"), columns=["symbol", "bid_px_00", "ask_px_00"])
    ix = pd.to_datetime(q.index); assert ix.tz is not None and (ix.second == 0).all() and (ix.nanosecond == 0).all(), d
    ny = ix.tz_convert("America/New_York"); s = q.symbol.astype(str).to_numpy(); yymmdd = d[2:4] + d[5:7] + d[8:10]
    Q = pd.DataFrame(dict(exp=[x[6:12] for x in s], right=[x[12] for x in s], strike=[int(x[13:21]) / 1000 for x in s],
                          m=(ny.hour * 60 + ny.minute).to_numpy(), bid=q.bid_px_00.to_numpy(float), ask=q.ask_px_00.to_numpy(float)))
    Q = Q[Q.exp == yymmdd].drop(columns="exp").reset_index(drop=True)
    return Q


def valid(Q):
    return Q[(Q.bid > 0) & (Q.ask > 0) & (Q.ask >= Q.bid)]


def iv0_of(Q, S):
    """ATM strike nearest S among the day's listed same-day strikes (lower strike on a tie); call and put from the mid of the last valid quote
    with New York minute label in 10:27..10:30 (the 10:30 book and up to 3 minutes older)."""
    ks = np.unique(Q.strike.to_numpy())
    if not len(ks) or not np.isfinite(S): return dict(K=None, iv_c=np.nan, iv_p=np.nan, iv0=np.nan)
    K = float(ks[np.argmin(np.abs(ks - S))]); V = valid(Q); out = dict(K=K)
    for r in ("C", "P"):
        w = V[(V.right == r) & (np.abs(V.strike - K) < 1e-9) & (V.m <= 630) & (V.m >= 627)].sort_values("m", kind="stable")
        out["mid_" + r.lower()] = float((w.bid.iloc[-1] + w.ask.iloc[-1]) / 2) if len(w) else np.nan
        out["age_" + r.lower()] = int(630 - w.m.iloc[-1]) if len(w) else None
        out["iv_" + r.lower()] = iv(out["mid_" + r.lower()], S, K, T_YR, r) if len(w) else np.nan
    ivs = [x for x in (out["iv_c"], out["iv_p"]) if np.isfinite(x)]
    out["iv0"] = float(np.mean(ivs)) if ivs else np.nan
    return out


def build_rows(D, VX, years, F):
    rows = []
    for day in D:
        d = day["date"]
        if day["y"] not in years or day["half"] or d not in F: continue
        a = day["a"]; c = R1.close_at(a, 630); o = a[0, 0]
        hi, lo = np.nanmax(a[1, 60:390]), np.nanmin(a[2, 60:390])                 # bars starting 10:30 .. 15:59
        fh = (np.nanmax(a[1, 0:60]) - np.nanmin(a[2, 0:60])) / o * 1e4 if np.isfinite(o) else np.nan   # bars starting 09:30 .. 10:29
        rng = (hi - lo) / c * 1e4 if np.isfinite(c) else np.nan
        v = VX.get(d, np.nan); x = iv0_of(quotes(d), c)
        R = x["iv0"] / (v / 100) if np.isfinite(x["iv0"]) and np.isfinite(v) and v > 0 else np.nan
        rows.append(dict(date=d, y=day["y"], spy_1030=float(c), K=x["K"], mid_c=x.get("mid_c"), mid_p=x.get("mid_p"), age_c=x.get("age_c"), age_p=x.get("age_p"),
                         iv_c=x["iv_c"], iv_p=x["iv_p"], iv0=x["iv0"], vix_prev=float(v), R=float(R), fh_bp=float(fh), rng_bp=float(rng),
                         bars_after=int(np.isfinite(a[3, 60:390]).sum())))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- statistics
def okrows(Z):
    return Z[np.isfinite(Z.R) & np.isfinite(Z.rng_bp) & np.isfinite(Z.vix_prev) & (Z.vix_prev > 0) & np.isfinite(Z.fh_bp)].reset_index(drop=True)


def resid_parts(x, y, c1, c2):
    """Ranks of all four; returns rank x, residual of rank y on [1, rank c1, rank c2], and Q of that basis."""
    rx, ry = rankdata(x), rankdata(y); B = np.column_stack([np.ones(len(x)), rankdata(c1), rankdata(c2)]); Q, _ = np.linalg.qr(B)
    return rx, ry - Q @ (Q.T @ ry), Q


def pcorr_mat(X, ey, Q):
    """Partial correlation of each column of X (ranks of the flag) with ey, both net of Q's span."""
    num = ey @ X; nx = np.sqrt(np.maximum((X * X).sum(0) - ((Q.T @ X) ** 2).sum(0), 1e-300))
    return num / (nx * np.sqrt(ey @ ey))


def partial(x, y, c1, c2):
    rx, ey, Q = resid_parts(x, y, c1, c2); return float(pcorr_mat(rx[:, None], ey, Q)[0])


def within_perm(groups, n_perm, rng):
    """Index matrix n x n_perm: each column a permutation of rows within each group."""
    g = np.asarray(groups); I = np.empty((len(g), n_perm), dtype=np.int64)
    for u in np.unique(g):
        w = np.flatnonzero(g == u); I[w, :] = w[np.argsort(rng.random((len(w), n_perm)), axis=0)]
    return I


def judge(x, y, c1, c2, yrs, rng):
    """The primary measure and the word on one set of rows (pooled ranks); p one-sided from within-year shuffles of the flag."""
    rx, ey, Q = resid_parts(x, y, c1, c2); pc = float(pcorr_mat(rx[:, None], ey, Q)[0])
    I = within_perm(yrs, NSHUF, rng); ps = pcorr_mat(rx[I], ey, Q); p = float((1 + (ps >= pc - 1e-12).sum()) / (1 + NSHUF))
    by = {u: (partial(x[yrs == u], y[yrs == u], c1[yrs == u], c2[yrs == u]) if (yrs == u).sum() > 4 else np.nan) for u in sorted(set(yrs))}
    word = ("PASS" if pc >= 0.10 and p <= 0.01 and all(np.isfinite(v) and v > 0 for v in by.values())
            else "FAIL" if pc <= 0.03 else "NOT RESOLVED")
    return dict(partial=round(pc, 4), p=round(p, 4), n=int(len(x)), by_year_partial={k: round(v, 4) for k, v in by.items()}, WORD=word)


def spear(a, b):
    return round(float(np.corrcoef(rankdata(a), rankdata(b))[0, 1]), 4) if len(a) > 2 else None


def fifths(v, y, lo, hi):
    t, b = y[v >= hi], y[v <= lo]
    return dict(top_n=int(len(t)), top_mean_rng_bp=round(float(t.mean()), 1) if len(t) else None,
                bottom_n=int(len(b)), bottom_mean_rng_bp=round(float(b.mean()), 1) if len(b) else None, all_mean_rng_bp=round(float(y.mean()), 1) if len(y) else None)


def shown(Z, cuts):
    y = Z.rng_bp.to_numpy(); out = {}
    for nm, col in (("R", "R"), ("VIX_alone", "vix_prev"), ("first_hour_range_alone", "fh_bp")):
        v = Z[col].to_numpy(); out[nm] = dict(rank_corr_with_range=spear(v, y), **fifths(v, y, *cuts[nm]))
    return out


# ---------------------------------------------------------------- checks
def check_iv():
    res = []
    for h in HAND:
        got = iv(h["mid"], h["S"], h["K"], T_YR, h["right"]); res.append(dict(h, got=got, diff=abs(got - h["iv"])))
        P("[check iv] %s S %.2f K %.1f mid %.2f: hand %.10f  script %.10f  diff %.2e" % (h["right"], h["S"], h["K"], h["mid"], h["iv"], got, abs(got - h["iv"])))
    return dict(cases=res, passed=bool(all(r["diff"] < 1e-6 for r in res)))


def check_timing(D, F):
    """Minute changes of the ATM call mid (strike nearest SPY at 10:00), quote minute label m, against SPY close of the bar ENDING at m + shift.
    Expected shift 0: the quote labelled m is the book at m:00, which lines up with the SPY bar ending at m (rb1 start minute m - 1), so the
    10:30 quote goes with close_at(a, 630) as the rules use it. 5 train days evenly spaced through the train days."""
    td = [d for d in D if d["y"] in TRAIN and not d["half"] and d["date"] in F]
    pick = [td[i] for i in np.linspace(0, len(td) - 1, 5).round().astype(int)]
    cc = {0: [], 1: [], 2: [], -1: []}; per = {}
    for day in pick:
        a = day["a"]; s10 = R1.close_at(a, 600); V = valid(quotes(day["date"])); c = V[V.right == "C"]
        ks = np.unique(c.strike.to_numpy()); K = ks[np.argmin(np.abs(ks - s10))]; o = c[np.abs(c.strike - K) < 1e-9].sort_values("m", kind="stable").groupby("m").last()
        opt = np.full(400, np.nan); mm = o.index.to_numpy(int); ok = (mm >= 571) & (mm <= 960); opt[mm[ok] - 571] = ((o.bid + o.ask) / 2).to_numpy()[ok]
        spy_end = np.full(400, np.nan); spy_end[0:390] = a[3]                      # index m - 571: SPY close of the bar ending at m
        per[day["date"]] = {}
        for sh in cc:
            sp = np.full(400, np.nan)
            if sh >= 0: sp[:400 - sh] = spy_end[sh:]
            else: sp[-sh:] = spy_end[:400 + sh]
            do, ds = np.diff(opt), np.diff(sp); w = np.isfinite(do) & np.isfinite(ds)
            r = float(np.corrcoef(do[w], ds[w])[0, 1]) if w.sum() > 50 else np.nan; cc[sh].append(r); per[day["date"]][sh] = round(r, 3)
        P("[check timing] %s K %.1f: corr at shift -1/0/1/2 = %s" % (day["date"], K, per[day["date"]]))
    cal = {sh: round(float(np.nanmean(v)), 3) for sh, v in cc.items()}; best = max(cal, key=cal.get)
    P("[check timing] mean over 5 days %s -> best shift %d (expected 0)" % (cal, best))
    return dict(days=[d["date"] for d in pick], per_day=per, mean=cal, best=int(best), expected=0, passed=bool(best == 0))


def check_power(D, VX, F):
    """Train rows (shown years); per draw: rows resampled with replacement into 3 pseudo-years sized like the judged years (full-day quote files
    x train IV0 share), outcome shuffled across days within pseudo-year, then a partial rank correlation of 0.15 planted in the latent outcome;
    the full PASS rule (2,000 within-year shuffles, each year positive) applied. 1,000 draws."""
    Z = build_rows(D, VX, TRAIN, F); Zo = okrows(Z); share = len(Zo) / len(Z)
    nj = {y: sum(1 for d in D if d["y"] == y and not d["half"] and d["date"] in F) for y in JUDGED}; ny = {y: int(round(nj[y] * share)) for y in JUDGED}
    P("[check power] train eligible days %d, usable rows %d (share %.3f); judged full-day quote files %s -> pseudo-year rows %s" % (len(Z), len(Zo), share, nj, ny))
    rng = np.random.default_rng(SEED_POW); x0, v0, f0, y0 = (Zo[c].to_numpy() for c in ("R", "vix_prev", "fh_bp", "rng_bp"))
    yrs = np.concatenate([[y] * ny[y] for y in JUDGED]); words = []; pcs = []
    for k in range(NPOW):
        j = rng.integers(0, len(Zo), len(yrs)); x, c1, c2, y = x0[j], np.log(v0[j]), f0[j], y0[j].copy()
        for u in JUDGED: w = np.flatnonzero(yrs == u); y[w] = y[w][rng.permutation(len(w))]
        rx, ey, Q = resid_parts(x, y, c1, c2); ex = rx - Q @ (Q.T @ rx)
        lat = PLANT * ex / ex.std() + math.sqrt(1 - PLANT ** 2) * ey / ey.std()
        r = judge(x, lat, c1, c2, yrs, rng); words.append(r["WORD"]); pcs.append(r["partial"])
        if (k + 1) % 200 == 0: P("[check power] %d draws: PASS share so far %.3f" % (k + 1, words.count("PASS") / len(words)))
    out = dict(draws=NPOW, planted=PLANT, rows_per_pseudo_year=ny, pass_share=round(words.count("PASS") / NPOW, 3),
               not_resolved_share=round(words.count("NOT RESOLVED") / NPOW, 3), fail_share=round(words.count("FAIL") / NPOW, 3),
               realised_partial_mean=round(float(np.mean(pcs)), 4), realised_partial_p05_p95=[round(float(np.percentile(pcs, 5)), 4), round(float(np.percentile(pcs, 95)), 4)])
    P("[check power] %s" % out); return out


# ---------------------------------------------------------------- main
if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    assert mode in ("check", "run"), "mode: check | run"
    F = files()
    if mode == "check":
        assert not os.path.exists(CHK), "check already written"
        out = dict(iv=check_iv())
        D = R1.load(); VX = vix_prev()
        out["timing"] = check_timing(D, F)
        out["power"] = check_power(D, VX, F) if out["iv"]["passed"] and out["timing"]["passed"] else None
        out["passed"] = bool(out["iv"]["passed"] and out["timing"]["passed"])
        json.dump(out, open(CHK, "w"), indent=1, default=float); os.chmod(CHK, 0o444); P("[check] passed: %s" % out["passed"])
        sys.exit(0 if out["passed"] else 1)
    # ---- the one judged run
    C = json.load(open(CHK)); assert C["passed"], "checks did not pass: no run"
    assert not os.path.exists(RES), "run already"
    fd = os.open(MARK, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o444); os.write(fd, ("started %s UTC\n" % dtm.datetime.utcnow().isoformat()).encode()); os.close(fd)
    D = R1.load(); VX = vix_prev(); Z = build_rows(D, VX, R1.YEARS, F)
    HO.refuse(Z.date.str.replace("-", "").astype(np.int64).to_numpy(), "bigday rows")
    Zt, Zj = okrows(Z[Z.y.isin(TRAIN)]), okrows(Z[Z.y.isin(JUDGED)])
    cuts = {nm: (float(np.percentile(Zt[col], 20)), float(np.percentile(Zt[col], 80))) for nm, col in (("R", "R"), ("VIX_alone", "vix_prev"), ("first_hour_range_alone", "fh_bp"))}
    rng = np.random.default_rng(SEED_RUN)
    J = judge(Zj.R.to_numpy(), Zj.rng_bp.to_numpy(), np.log(Zj.vix_prev.to_numpy()), Zj.fh_bp.to_numpy(), Zj.y.to_numpy(), rng)
    T_ = judge(Zt.R.to_numpy(), Zt.rng_bp.to_numpy(), np.log(Zt.vix_prev.to_numpy()), Zt.fh_bp.to_numpy(), Zt.y.to_numpy(), rng)
    T_["WORD"] = "(shown, train) " + T_["WORD"]
    avail = {y: dict(eligible_days=int((Z.y == y).sum()), iv0_available=int(np.isfinite(Z[Z.y == y].iv0).sum()),
                     iv0_share=round(float(np.isfinite(Z[Z.y == y].iv0).mean()), 3) if (Z.y == y).any() else None,
                     both_call_and_put=int((np.isfinite(Z[Z.y == y].iv_c) & np.isfinite(Z[Z.y == y].iv_p)).sum()),
                     usable_rows=int(len(okrows(Z[Z.y == y])))) for y in R1.YEARS}
    out = dict(prereg="PREREG_2026-12-10_big-day-ahead-flag_v1.md", rules_commit="9e29277", script="bigday_train2_v1.py", checks=C,
               judged=J, train_shown=T_, cut_points_from_train=cuts, availability=avail,
               shown_judged_pooled=shown(Zj, cuts), shown_train_pooled=shown(Zt, cuts),
               shown_by_year={y: dict(shown(okrows(Z[Z.y == y]), cuts), partial=J["by_year_partial"].get(y, T_["by_year_partial"].get(y)),
                                      median_R=round(float(okrows(Z[Z.y == y]).R.median()), 3), median_iv0=round(float(okrows(Z[Z.y == y]).iv0.median()), 4))
                              for y in R1.YEARS},
               rows=Z.to_dict(orient="records"))
    json.dump(out, open(RES, "w"), indent=1, default=float); os.chmod(RES, 0o444)
    out.pop("rows"); out.pop("checks"); P(json.dumps(out, indent=1, default=float))
