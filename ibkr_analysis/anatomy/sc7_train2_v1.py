#!/usr/bin/env python3
"""PREREG_2026-12-10_weighted-scorecard-60min_v1.md (sc7, committed ca0c149). sc6's rows, factor numbers, cut points, forms and holdout
guard unchanged: sc6_train2_v1.py and sc6_factors_v1.py are imported and reused, not recoded (build6, prep, yof, pseudo, noise_grid,
plant_draw, calibrate, split, side_vs_all, only_train). What changes: sc6's equal votes are replaced by a ridge regression of R_60 (bp)
on the -1 / 0 / +1 features of every factor number (sc6's cut points, prep's V), with an intercept and equal weight per row; lambda from
13 values 10^0 .. 10^6 (half-decade steps) x n_train / 1,000, chosen by leave-one-train-year-out (mean left-out long-minus-short gap,
ties to the larger lambda); thresholds = 80th / 20th percentiles of the out-of-fold predictions at the chosen lambda; final model refit
on all train rows. Two primary cells: form A and form B, H = 60, all days. PASS: one-sided p <= 0.005 AND the 95% range reaches 3.4 bp
AND the point gap is above sc6's (A 2.26, B 3.34). The option look (sc6_optlook_v1.py's rules) is shown, not gated.
The ridge is solved on the normal equations: per train year, X'X of the -1 / 0 / +1 features (exact in float32) is formed once; each fit
(leave-one-year-out folds and the full fit) centres it and takes one eigendecomposition, so every lambda and every outcome vector costs
two small matrix products. Nothing in that precomputation reads an outcome.
Modes:
  rehearse  dry run on 2016 / 2018 / 2020 / 2023 only (sc6's pseudo-years, outcomes shuffled by whole days before any use): power line
            (300 fixed calibration draws so the median judged gap of this method's fit = 3.4 bp, power = PASS share of 500 fresh draws,
            the 'above sc6' clause left out), rehearsal (a), (b), (c), smoke tests of the luck branch and the option-look pricing on
            train-year days. Writes sc7_rehearsal_v1.json.
  run       ONE run. Start marker (a second start refuses), sc7_result_v1.json read-only with md5s; then the option look,
            sc7_optlook_v1.json read-only.
train2: cd ~/mm/ag_work && nohup nice -n 10 ~/mm/venv/bin/python -I -B -W ignore sc7_train2_v1.py rehearse > sc7_rehearse_v1.log 2>&1 &"""
import hashlib, json, os, sys, time
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import fs2_train2_v1 as F2
import sc6_train2_v1 as S6
import sc6_optlook_v1 as OP
GM = OP.GM; KD = S6.KD; LOG = F2.LOG; FORMS = S6.FORMS

RULES = "PREREG_2026-12-10_weighted-scorecard-60min_v1.md (ca0c149)"
RES = os.path.join(HERE, "sc7_result_v1.json"); REH = os.path.join(HERE, "sc7_rehearsal_v1.json"); OPT = os.path.join(HERE, "sc7_optlook_v1.json")
H, EDGE, ALPHA = 60, 3.4, 0.005
SC6_GAP = {"A": 2.26, "B": 3.34}                  # [fill] the PREREG's written values (sc6's exact gaps 2.2572 / 3.3433 are recorded alongside)
LAMS = 10.0 ** (np.arange(13) / 2.0)              # x n_train / 1,000; [fill] n_train = all train rows of the form; the same 13 values in every fold and the final fit
NSH, SEED, NPOW, NNOISE, NA_DRAWS = 200, 1212, 500, 20, 20
MIN_SIDE = 2                                      # [fill] a left-out year's gap needs 2+ rows a side (F2.gapread's floor), else that lambda is not eligible
for _k in ("ridge", "lambda"): S6.GUARD.setdefault(_k, 0)


def md5(p): return hashlib.md5(open(p, "rb").read()).hexdigest()


def guard(pre, rows, step):
    """sc6's guard (explicit raise): every row a fitting step reads must be a train year of the form, none judged or held out."""
    S6.only_train(pre["year"][rows], pre["fm"], step)


# ----------------------------------------------------------------------------------------------------------- ridge on the normal equations
def blocks(pre, years):
    """(year, slice or index array, rows) per year; a slice when the year's rows are contiguous (they are: rows are in date order)."""
    out = []
    for y in years:
        r = pre["rows_all"][pre["year"] == y]
        if not len(r): raise SystemExit(f"sc7: no rows for {y}")
        out.append((y, slice(int(r[0]), int(r[-1]) + 1) if (np.diff(r) == 1).all() else r, r))
    return out


def gram(pre, sl, rows):
    guard(pre, rows, "ridge"); X = pre["V"][sl]
    return (X.T @ X).astype(np.float64), X.sum(0, dtype=np.float64), len(rows)   # -1 / 0 / +1, < 2^24 rows: exact in float32


def precompute(pre):
    """outcome-free: per train year X'X and column sums; per fit (each leave-one-year-out fold, then all train years) the centred X'X's
    eigendecomposition. Judged years are cut into blocks for the predictions only."""
    pre["rows_all"] = np.arange(len(pre["year"]))
    B = blocks(pre, FORMS[pre["fm"]]["train"]); Gs = [gram(pre, sl, r) for _, sl, r in B]; n_train = sum(g[2] for g in Gs)
    if n_train != len(pre["tr"]): raise SystemExit("sc7: train blocks do not cover the train rows")
    lam = LAMS * n_train / 1000.0

    def fitset(idx):
        G = sum(Gs[i][0] for i in idx); s = sum(Gs[i][1] for i in idx); n = sum(Gs[i][2] for i in idx)
        e, Q = np.linalg.eigh(G - np.outer(s, s) / n); return dict(idx=list(idx), e=e, Q=Q, s=s, n=n)
    k = len(B); J = blocks(pre, sorted(FORMS[pre["fm"]]["judged"]))
    if not np.array_equal(np.concatenate([r for _, _, r in J]), pre["jd"]): raise SystemExit("sc7: judged blocks out of order")
    for key in ("NM", "VT", "NMT", "Mt", "Mb"): pre.pop(key, None)                 # sc6 vote machinery, not used here
    pre["R7"] = dict(B=B, J=J, lam=lam, n_train=n_train, folds=[fitset([i for i in range(k) if i != j]) for j in range(k)], full=fitset(range(k)))
    return pre["R7"]


def xty_block(pre, sl, rows, y):
    guard(pre, rows, "ridge"); ys = y[sl]
    return (pre["V"][sl].T @ ys.astype(np.float32)).astype(np.float64), float(np.sum(ys, dtype=np.float64))


def solve(P, XY, lam):
    """ridge with an unpenalised intercept on the years P["idx"]: w = (Xc'Xc + lam I)^-1 Xc'yc, b0 = ybar - mean(x)'w; one column per lambda."""
    b = sum(XY[i][0] for i in P["idx"]); ybar = sum(XY[i][1] for i in P["idx"]) / P["n"]
    c = P["Q"].T @ (b - P["s"] * ybar); W = P["Q"] @ (c[:, None] / (P["e"][:, None] + np.asarray(lam)[None, :]))
    return W, ybar - (P["s"] / P["n"]) @ W


def predict(pre, sl, rows, W, b0, step):
    guard(pre, rows, step) if step else None
    return (pre["V"][sl] @ W.astype(np.float32)).astype(np.float64) + b0


def side_gap(y, p):
    """per column of p: mean y where p >= its 80th percentile and > 0 minus mean y where p <= its 20th percentile and < 0."""
    hi, lo = np.quantile(p, [0.8, 0.2], axis=0); L = (p >= hi) & (p > 0); S = (p <= lo) & (p < 0); nl, ns = L.sum(0), S.sum(0)
    with np.errstate(all="ignore"): g = (y @ L) / nl - (y @ S) / ns
    g[(nl < MIN_SIDE) | (ns < MIN_SIDE)] = np.nan
    return g


def choose_lambda(pre, y, XY):
    """leave one train year out: fit on the others at every lambda, predict the left-out year, its gap; highest mean gap, ties larger."""
    R = pre["R7"]; G = np.full((len(R["B"]), len(LAMS)), np.nan); oof = []
    for j, P in enumerate(R["folds"]):
        _, sl, rows = R["B"][j]; W, b0 = solve(P, XY, R["lam"]); pr = predict(pre, sl, rows, W, b0, "lambda")
        G[j] = side_gap(y[sl].astype(np.float64), pr); oof.append(pr)
    ok = np.isfinite(G).all(0); mg = np.where(ok, np.nanmean(np.where(np.isfinite(G), G, 0.0), 0), np.nan)   # [fill] eligible only with a gap in every left-out year
    if not ok.any(): return None, G, mg, None
    li = int(np.flatnonzero(ok & (mg == np.nanmax(mg))).max())
    return li, G, mg, np.concatenate([p[:, li] for p in oof])


def thresholds(pre, rows, oof):
    guard(pre, rows, "threshold")
    if len(oof) != len(rows): raise SystemExit("sc7: out-of-fold predictions do not match the train rows")
    hi, lo = np.quantile(oof, [0.8, 0.2]); return float(hi), float(lo)


def fit7(pre, y):
    """the whole fit on train rows: X'y per train year, lambda by leave-one-year-out, thresholds from the out-of-fold predictions,
    final refit on all train rows; predictions on the judged rows."""
    R = pre["R7"]; XY = [xty_block(pre, sl, r, y) for _, sl, r in R["B"]]
    li, G, mg, oof = choose_lambda(pre, y, XY)
    if li is None: return dict(li=None, cv=G, cvmean=mg)
    hi, lo = thresholds(pre, np.concatenate([r for _, _, r in R["B"]]), oof)
    W, b0 = solve(R["full"], XY, R["lam"][[li]])
    pj = np.concatenate([predict(pre, sl, r, W, b0, None)[:, 0] for _, sl, r in R["J"]])   # judged rows: prediction only
    return dict(li=li, lam=float(R["lam"][li]), cv=G, cvmean=mg, thr=(hi, lo), w=W[:, 0], b0=float(b0[0]), oof=oof, pj=pj,
                long=(pj >= hi) & (pj > 0), short=(pj <= lo) & (pj < 0))


def judged7(pre, y, f):
    """gap on the judged rows; WORD = the run's rule (with 'above sc6'), WORD_power = the power line's rule (without it)."""
    if f["li"] is None: return dict(WORD="NOT RESOLVED", WORD_power="NOT RESOLVED", note="no eligible lambda")
    jd = pre["jd"]; r = F2.gapread(y[jd], pre["day"][jd], f["long"], f["short"])
    if r is None: return dict(WORD="NOT RESOLVED", WORD_power="NOT RESOLVED", note="too few judged rows", lambda_index=f["li"])
    g, se, nl, ns = r; wp, p, rng = F2.word(g, se, EDGE, ALPHA); above = bool(g > SC6_GAP[pre["fm"]])
    return dict(WORD="NOT RESOLVED" if wp == "PASS" and not above else wp, WORD_power=wp, gap_bp=round(g, 4), gap_raw=float(g), se=round(se, 4),
                p_one_sided=p, range95=rng, n_long=nl, n_short=ns, edge_bp=EDGE, alpha=ALPHA, sc6_gap_bp=SC6_GAP[pre["fm"]], above_sc6=above,
                lambda_index=f["li"])


def evaluate7(pre, y):
    """the power-line path: the whole fit, then the judged gap."""
    return judged7(pre, y, fit7(pre, y))


def cell_report7(pre, G, gyear, nsh, seed):
    """the run path: the cell and its shown items. Returns (report, the fit)."""
    y = S6.yof(pre, G); f = fit7(pre, y); res = judged7(pre, y, f); R = pre["R7"]; fm = pre["fm"]
    res["cv"] = dict(lambda_grid=[round(float(v), 4) for v in R["lam"]], n_train=R["n_train"], left_out_years=[b[0] for b in R["B"]],
                     year_gaps=[[None if not np.isfinite(v) else round(float(v), 4) for v in row] for row in f["cv"]],
                     mean_gap=[None if not np.isfinite(v) else round(float(v), 4) for v in f["cvmean"]])
    if f["li"] is None: return res, f
    res.update(lambda_chosen=f["lam"], lambda_grid_value=float(LAMS[f["li"]]), intercept=round(f["b0"], 6), thresholds_p80_p20=list(f["thr"]),
               n_features=int(len(pre["cols"])), n_ids=int(len(np.unique(pre["gid"]))))
    jd = pre["jd"]; yj, dj, yr, lj, sj = y[jd], pre["day"][jd], pre["year"][jd], f["long"], f["short"]
    res["years"] = {v: S6.split(yj[yr == v], dj[yr == v], lj[yr == v], sj[yr == v]) for v in FORMS[fm]["judged"]}
    gm = pre["gam"][jd]; res["gamma"] = {nm: S6.split(yj[gm == g], dj[gm == g], lj[gm == g], sj[gm == g]) for nm, g in (("LOW", 1), ("HIGH", 0), ("unknown", -1))}
    res["long_vs_always_up"] = S6.side_vs_all(yj, dj, lj, 1.0)
    o = np.argsort(-np.abs(f["w"]), kind="stable")[:20]
    res["top20_weights"] = [dict(number=pre["cols"][j], id=S6.cid(pre["cols"][j]), weight_bp=round(float(f["w"][j]), 5)) for j in o]
    if nsh:
        P = F2.perms(gyear, nsh, seed); shv = np.full(nsh, np.nan)
        for s in range(1, nsh + 1): shv[s - 1] = evaluate7(pre, S6.yof(pre, G, P[s])).get("gap_bp", np.nan)
        ok = np.isfinite(shv); g0 = res.get("gap_bp")
        res["luck"] = dict(shuffles=nsh, seed=seed, usable=int(ok.sum()), p95=float(np.percentile(shv[ok], 95)) if ok.any() else None,
                           median=float(np.median(shv[ok])) if ok.any() else None,
                           share_ge_observed=None if g0 is None or not ok.any() else round(float(np.mean(shv[ok] >= g0)), 4),
                           above_p95=None if g0 is None or not ok.any() else bool(g0 > np.percentile(shv[ok], 95)))
    return res, f


# ----------------------------------------------------------------------------------------------------------- build (sc6's, once) and the option look
def build_once(years):
    """sc6's build6 once; the fs2 day table is captured by wrapping capture_build (as sc6_optlook_v1.build_with_prices, with the years
    as an argument), so the clock prices for the option look come from the same build."""
    orig = S6.capture_build; cap = {}
    def cb(yrs):
        S, CAP = orig(yrs); cap["S"] = S; return S, CAP
    S6.capture_build = cb
    try: T = S6.build6(years)
    finally: S6.capture_build = orig
    S = cap["S"]; Pc = F2.clock(S["C"], S["O"][:, 0]); dd = np.flatnonzero(~S["half"])
    if not np.array_equal(S["days"][dd], T["gdate"]): raise SystemExit("sc7: day alignment differs from sc6's rows")
    g = (Pc[np.ix_(dd, KD + H)] / Pc[np.ix_(dd, KD)] - 1) * 1e4
    if not np.allclose(g, T["grid60"], equal_nan=True): raise SystemExit("sc7: clock prices do not reproduce sc6's R_60")
    return T, Pc[dd]


def price(need, gd, P, t0):
    """sc6_optlook_v1.main's pricing loop, unchanged (same-day calls, GM.quote 3-minute lookback, ATM / ITM1, ask in, bid out)."""
    OQ, COMM, STRIKES = OP.OQ, OP.COMM, OP.STRIKES
    price = {}; cur = None; nday = 0
    for d, s in need:
        ds = gd[d]
        if cur != d:
            q = pd.read_parquet(os.path.join(OQ, f"{ds}.parquet"), columns=["symbol", "bid_px_00", "ask_px_00"]); q.index = pd.to_datetime(q.index); q = q.sort_index()
            yymmdd = ds[2:4] + ds[5:7] + ds[8:10]; sy = q.symbol.astype(str)
            q = q[(sy.str[6:12] == yymmdd) & (sy.str[12] == "C")]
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
    return price, nday


def tables(plan, price, gd):
    """sc6_optlook_v1.main's cell tables: per strike form, long / long_all / base trade lists and their stats."""
    cells = {}
    for form in OP.STRIKES:
        fr, miss = {}, {}
        for kind in ("long", "long_all", "base"):
            rows, m = [], {"no_close": 0, "no_strike": 0, "no_entry": 0, "no_exit": 0}
            for d, s in plan[kind]:
                r = price[(d, s, form)]
                if isinstance(r, str): m[r] += 1
                else: rows.append(dict(date=gd[d], y=gd[d][:4], slot=int(s), **r))
            fr[kind] = pd.DataFrame(rows, columns=["date", "y", "slot", "strike", "close", "ask", "bid_out", "pnl"]); miss[kind] = m
        cells[form] = (fr, miss)
    return cells


def option_look(T, P, fits, t0):
    """sc6's option look on sc7's judged long rows (H60, all days), one trade at a time, against always-call on the same expiry days."""
    files = {f[:10] for f in os.listdir(OP.OQ) if f.endswith(".parquet") and f[:4].isdigit()}; gd = T["gdate"]; plan = {}
    out = dict(rules=RULES + " / option look as sc6_optlook_v1.py (49d300b)", script_md5=md5(__file__), optlook_md5=md5(OP.__file__), gmt_md5=md5(GM.__file__),
               H=H, commission=OP.COMM, forms={})
    for fm, (pre, f) in fits.items():
        jd = pre["jd"]; li = jd[f["long"]]; dj, sj = pre["day"][jd], pre["slot"][jd]; dl, sl = pre["day"][li], pre["slot"][li]
        ex = np.array([gd[d] in files for d in dj]); exl = np.array([gd[d] in files for d in dl])
        plan[fm] = dict(long=OP.one_at_a_time(dl[exl], sl[exl]), long_all=list(zip(dl[exl].tolist(), sl[exl].tolist())), base=OP.one_at_a_time(dj[ex], sj[ex]))
        out["forms"][fm] = dict(judged_years=FORMS[fm]["judged"], judged_long_rows=int(f["long"].sum()), long_rows_on_expiry_days=int(exl.sum()),
                                long_days_on_expiry_days=int(len(np.unique(dl[exl]))), judged_expiry_days=int(len(np.unique(dj[ex]))),
                                scheduled={k: len(v) for k, v in plan[fm].items()})
    need = sorted({(d, s) for fm in plan for k in plan[fm] for d, s in plan[fm][k]})
    yrs = sorted({gd[d][:4] for d, _ in need})
    if not set(yrs) <= {"2017", "2019", "2022"}: raise SystemExit(f"sc7 option look: a non-judged year reached pricing: {yrs}")
    dis = F2.di_of(np.array([gd[d] for d, _ in need])); HO.refuse(dis, "sc7 opra")
    if not HO.keep(dis).all(): raise SystemExit("sc7 option look: a held-out day reached pricing")
    pr, nday = price(need, gd, P, t0); LOG("priced", nday, "days", len(need), "times", round(time.time() - t0)); words = {}
    for fm in plan:
        F = out["forms"][fm]; F["cells"] = {}
        for form, (fr, miss) in tables(plan[fm], pr, gd).items():
            L, A_, B_ = fr["long"], fr["long_all"], fr["base"]; cl, cb = OP.clstat(L), OP.clstat(B_)
            F["cells"][form] = dict(WORD=OP.word(cl), trades=cl, by_year={yy: OP.clstat(L[L.y == yy]) for yy in FORMS[fm]["judged"]}, baseline=cb,
                                    baseline_by_year={yy: OP.clstat(B_[B_.y == yy]) for yy in FORMS[fm]["judged"]}, long_minus_baseline=OP.diff(L, B_),
                                    overlapping_all_long_rows=dict(n=int(len(A_)), mean_pct=round(float(A_.pnl.mean()) * 100, 2) if len(A_) else None),
                                    missing=miss, median_ask=round(float(L.ask.median()), 3) if len(L) else None, trade_list=L.round(6).to_dict("records"))
            words[f"{fm}|{form}"] = F["cells"][form]["WORD"]
            LOG("option look", fm, form, words[f"{fm}|{form}"], {k: v for k, v in cl.items() if k != "mean_raw"}, "base", cb.get("mean_pct"), "diff", F["cells"][form]["long_minus_baseline"])
    out["words"] = words; return out


# ----------------------------------------------------------------------------------------------------------- rehearsal
def cseed(fm): return SEED * 100 + (0 if fm == "A" else 50) + 20        # sc6's cseed with seed 1212, H60, all days


def calibrate7(pre, T, src, seed):
    """sc6's calibrate (300 fixed draws, geometric bisection to 1% of the edge) with this method's own fit as the evaluator."""
    orig = S6.evaluate; S6.evaluate = lambda p, y, e, s: evaluate7(p, y)
    try: return S6.calibrate(pre, T, H, src, EDGE, seed, "all")
    finally: S6.evaluate = orig


def guard_tests(pre):
    """(c): every fitting step refuses a judged row put into the rows it reads, and the guard refuses a held-out (2021) row at each step."""
    jr = pre["jd"][:5]; bad = np.r_[pre["tr"][:5], jr]; R = pre["R7"]; y = np.zeros(len(pre["year"])); out = {}
    def refused(fn):
        try: fn(); return False
        except RuntimeError: return True
    out["cut"] = refused(lambda: S6.only_train(pre["year"][bad], pre["fm"], "cut"))               # prep's call, on a judged row
    out["ridge_gram"] = refused(lambda: gram(pre, bad, bad))
    out["ridge_xty"] = refused(lambda: xty_block(pre, bad, bad, y))
    out["lambda"] = refused(lambda: predict(pre, bad, bad, np.zeros((len(pre["cols"]), 1)), np.zeros(1), "lambda"))
    out["threshold"] = refused(lambda: thresholds(pre, bad, np.zeros(len(bad))))
    tr_y = FORMS[pre["fm"]]["train"][0]
    for step in ("cut", "ridge", "lambda", "threshold"):
        out[f"held_out_{step}"] = refused(lambda: S6.only_train(np.array([tr_y, "2021"]), pre["fm"], step))
    return out


def wild_test(pre, T, src):
    """(c): judged outcomes replaced by wild values move no fitted quantity (cuts take no outcome at all)."""
    y = S6.yof(pre, S6.noise_grid(T, H, src, np.random.default_rng(SEED + 9))); y2 = y.copy(); y2[pre["jd"]] = np.random.default_rng(1).normal(0, 1e4, len(pre["jd"]))
    f1, f2 = fit7(pre, y), fit7(pre, y2)
    chk = dict(lambda_index=f1["li"] == f2["li"], cv=bool(np.array_equal(f1["cv"], f2["cv"], equal_nan=True)), weights=bool(np.array_equal(f1["w"], f2["w"])),
               intercept=f1["b0"] == f2["b0"], thresholds=f1["thr"] == f2["thr"], out_of_fold=bool(np.array_equal(f1["oof"], f2["oof"])),
               judged_predictions=bool(np.array_equal(f1["pj"], f2["pj"])))
    return dict(checks=chk, all_equal=bool(all(chk.values())), lambda_index=f1["li"])


def option_smoke(T, P, t0):
    """not a result: sc6's pricing loop and tables on the first 5 train-year (2023) expiry days of the dry build, one call at a time from
    09:35, to see the run's option-look code execute. Records counts only."""
    files = {f[:10] for f in os.listdir(OP.OQ) if f.endswith(".parquet") and f[:4].isdigit()}; gd = T["gdate"]
    days = [j for j in range(len(gd)) if gd[j][:4] == "2023" and gd[j] in files][:5]
    if not days: return dict(note="no 2023 expiry days found")
    plan = OP.one_at_a_time(np.repeat(days, 65), np.tile(np.arange(65), len(days)))
    if not {gd[d][:4] for d, _ in plan} <= set(S6.DRY): raise SystemExit("sc7 smoke: a non-train day")
    pr, nday = price(plan, gd, P, t0); cells = tables(dict(long=plan, long_all=plan, base=plan), pr, gd)
    return dict(days=[gd[d] for d in days], trades=len(plan), priced={f: int(len(fr["long"])) for f, (fr, m) in cells.items()},
                missing={f: m["long"] for f, (fr, m) in cells.items()}, clstat_n={f: OP.clstat(fr["long"]).get("n") for f, (fr, m) in cells.items()})


def rehearse():
    from scipy.stats import binom
    t0 = time.time(); rep = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), rules=RULES, H=H, edge=EDGE, alpha=ALPHA, lambda_grid_base=LAMS.tolist(),
                                 ncal=S6.NCAL, npow=NPOW, na_draws=NA_DRAWS, nnoise=NNOISE,
                                 md5=dict(sc7=md5(__file__), sc6=md5(S6.__file__), factors=md5(S6.X6.__file__), fs2=md5(F2.__file__), holdout=md5(HO.__file__),
                                          optlook=md5(OP.__file__), gmt=md5(GM.__file__)))
    info = F2.year_info(); rep["year_info"] = info
    T, P = build_once(S6.DRY); tb = time.time() - t0
    if not set(np.unique(T["year"])) <= set(S6.DRY): raise SystemExit("sc7: a non-train year in the dry run")
    HO.refuse(F2.di_of(T["gdate"]), "sc7 dry rows")
    rep["dry_rows"] = dict(rows=int(len(T["day"])), days=int(len(T["gdate"])), columns=len(T["fn"]), build_seconds=round(tb))
    POW, A_, B_, C_, SM = {}, {}, {}, {}, {}
    for fm in FORMS:
        PT, src = S6.pseudo(T, fm, info); pre = S6.prep(PT, fm); t1 = time.time(); R = precompute(pre)
        cell = f"{fm}|H60|all"; cs = cseed(fm)
        rep[f"prep_{fm}"] = dict(numbers_with_cut=len(pre["cols"]), numbers=len(pre["allcols"]), ids_with_cut=int(len(np.unique(pre["gid"]))), rows=int(len(pre["year"])),
                                 train_rows=R["n_train"], judged_rows=int(len(pre["jd"])), lambda_grid=R["lam"].tolist(), precompute_seconds=round(time.time() - t1, 1))
        LOG("prep", fm, rep[f"prep_{fm}"])
        # (b) noise only
        t1 = time.time(); B_[cell] = [evaluate7(pre, S6.yof(pre, S6.noise_grid(T, H, src, np.random.default_rng(SEED + k)))) for k in range(NNOISE)]
        LOG("rehearsal b", cell, "PASS (power rule)", sum(r["WORD_power"] == "PASS" for r in B_[cell]), "PASS (run rule)", sum(r["WORD"] == "PASS" for r in B_[cell]),
            "of", NNOISE, "s/eval", round((time.time() - t1) / NNOISE, 3))
        # (c)
        C_[fm] = dict(guard_refuses=guard_tests(pre), wild=wild_test(pre, T, src)); LOG("rehearsal c", fm, C_[fm])
        # power line
        t1 = time.time(); d, path = calibrate7(pre, T, src, cs + 777); LOG("calibrated", cell, "strength bp/vote", round(d, 5), "path", path, round(time.time() - t1))
        rng = np.random.default_rng(cs + 333); pas, gaps, ses, lis = 0, [], [], []; t1 = time.time()
        for k in range(NPOW):
            Z, pf = S6.plant_draw(pre, rng); r = evaluate7(pre, S6.yof(pre, S6.noise_grid(T, H, src, rng)) + d * Z)
            pas += r["WORD_power"] == "PASS"; gaps.append(r.get("gap_raw", np.nan)); ses.append(r.get("se", np.nan)); lis.append(r.get("lambda_index", -1))
        es = (time.time() - t1) / NPOW
        POW[cell] = dict(power=round(pas / NPOW, 3), draws=NPOW, edge_bp=EDGE, alpha=ALPHA, strength_bp_per_vote=round(d, 5), calibration_path=path,
                         median_judged_gap=round(float(np.nanmedian(gaps)), 3), median_se=round(float(np.nanmedian(ses)), 3),
                         lambda_index_counts={int(a): int(b) for a, b in zip(*np.unique(lis, return_counts=True))}, seconds_per_fit=round(es, 3))
        LOG("power", cell, {k_: v for k_, v in POW[cell].items() if k_ != "calibration_path"})
        # (a) through the run path, path check on every draw
        if POW[cell]["power"] >= 0.5:
            ws = []
            for k in range(NA_DRAWS):
                ra = np.random.default_rng([cs, k]); Z, pf = S6.plant_draw(pre, ra); Gn = S6.noise_grid(T, H, src, ra); G = Gn.copy(); G[pre["day"], pre["slot"]] += d * Z
                r, _ = cell_report7(pre, G, PT["gyear"], 0, SEED); r2 = evaluate7(pre, S6.yof(pre, Gn) + d * Z)
                ws.append([r["WORD_power"], r.get("gap_bp"), r.get("range95"), r2["WORD_power"], float(abs(r.get("gap_raw", np.nan) - r2.get("gap_raw", np.nan))), r["WORD"]])
            A_[cell] = dict(words=ws, PASS=sum(w[0] == "PASS" for w in ws), PASS_run_rule=sum(w[5] == "PASS" for w in ws), power=POW[cell]["power"],
                            path_equal=bool(all(w[4] <= 1e-6 and w[0] == w[3] for w in ws)), max_path_difference=max(w[4] for w in ws),
                            median_gap=float(np.median([w[1] for w in ws if w[1] is not None])))
            LOG("rehearsal a", cell, A_[cell]["PASS"], "of", NA_DRAWS, "path equal", A_[cell]["path_equal"], "median gap", A_[cell]["median_gap"])
        if fm == "A":                                                               # smoke: the luck branch (5 shuffles), not gated
            t1 = time.time(); r, _ = cell_report7(pre, S6.noise_grid(T, H, src, np.random.default_rng(SEED + 5)), PT["gyear"], 5, SEED)
            SM["luck_branch"] = dict(cell=cell, word=r["WORD"], luck=r.get("luck"), keys=sorted(r), seconds=round(time.time() - t1, 1)); LOG("smoke luck", SM["luck_branch"])
        del pre, PT
    t1 = time.time(); SM["option_look"] = option_smoke(T, P, t0); SM["option_look"]["seconds"] = round(time.time() - t1, 1); LOG("smoke option look", SM["option_look"])
    n = NA_DRAWS * len(A_); pbar = float(np.mean([v["power"] for v in A_.values()])) if A_ else None
    thr = int(binom.ppf(0.025, n, pbar)) if A_ else None; tot = sum(v["PASS"] for v in A_.values())
    bp = sum(r["WORD_power"] == "PASS" for v in B_.values() for r in v); br = sum(r["WORD"] == "PASS" for v in B_.values() for r in v)
    est = dict(build_seconds=round(tb * 1749 / 1000), fits=2 * (1 + NSH), seconds_per_fit={c: v["seconds_per_fit"] for c, v in POW.items()}, option_look_seconds=240)
    est["total_seconds"] = round(est["build_seconds"] + sum((1 + NSH) * v for v in est["seconds_per_fit"].values()) + est["option_look_seconds"])
    rep.update(power=POW, rehearsal_a=A_, rehearsal_b=B_, rehearsal_c=C_, guard_rows_checked=dict(S6.GUARD), smoke=SM, run_time_estimate=est)
    rep["REHEARSAL"] = dict(
        power={c: v["power"] for c, v in POW.items()}, under_50=[c for c, v in POW.items() if v["power"] < 0.5],
        a_cells=list(A_), a_draws=n, a_mean_power=pbar, a_binomial_2_5pct_quantile=thr, a_PASS=tot,
        a_no_cell_zero=bool(all(v["PASS"] > 0 for v in A_.values())), a_path_exact=bool(all(v["path_equal"] for v in A_.values())),
        a_met=bool(A_ and tot >= thr and all(v["PASS"] > 0 for v in A_.values()) and all(v["path_equal"] for v in A_.values())),
        b_PASS_power_rule=bp, b_PASS_run_rule=br, b_met=bool(bp <= 1),
        c_met=bool(all(all(v["guard_refuses"].values()) and v["wild"]["all_equal"] for v in C_.values())))
    rep["seconds"] = round(time.time() - t0)
    json.dump(rep, open(REH, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); LOG("REHEARSAL", rep["REHEARSAL"]); LOG("run estimate", est)


# ----------------------------------------------------------------------------------------------------------- run
def run():
    if os.path.exists(RES): raise SystemExit("run already")
    try: os.close(os.open(RES + ".started", os.O_CREAT | os.O_EXCL | os.O_WRONLY))
    except FileExistsError: raise SystemExit("run already started once (" + RES + ".started exists)")
    t0 = time.time(); T, P = build_once(F2.YEARS)
    HO.refuse(F2.di_of(T["gdate"]), "sc7 rows")
    sc6 = json.load(open(S6.RES))                                                   # read only: sc6's exact gaps, shown beside the written 2.26 / 3.34
    out = dict(rules=RULES, script_md5=md5(__file__), sc6_md5=md5(S6.__file__), factors_md5=md5(S6.X6.__file__), fs2_md5=md5(F2.__file__), holdout_md5=md5(HO.__file__),
               started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), H=H, edge_bp=EDGE, alpha=ALPHA, sc6_gap_rule=SC6_GAP,
               sc6_gap_exact={fm: sc6["cells"][f"{fm}|H60|all"]["gap_bp"] for fm in FORMS}, rows=int(len(T["day"])), columns=len(T["fn"]), cells={})
    fits = {}
    for fm in FORMS:
        pre = S6.prep(T, fm); precompute(pre); cell = f"{fm}|H60|all"
        out["cells"][cell], f = cell_report7(pre, T["grid60"], T["gyear"], NSH, SEED); fits[fm] = (pre, f)
        LOG(cell, out["cells"][cell]["WORD"], out["cells"][cell].get("gap_bp"), out["cells"][cell].get("range95"), out["cells"][cell].get("p_one_sided"))
    out["summary"] = {w: sum(v["WORD"] == w for v in out["cells"].values()) for w in ("PASS", "FAIL", "NOT RESOLVED")}
    out["guard_rows_checked"] = dict(S6.GUARD); out["seconds"] = round(time.time() - t0)
    json.dump(out, open(RES, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); os.chmod(RES, 0o444)
    LOG("summary", out["summary"])
    # shown, not gated: the option look, its own read-only file (a stop here leaves the result above untouched)
    if os.path.exists(OPT): raise SystemExit("option look already written")
    ol = option_look(T, P, fits, t0); ol["started_utc"] = out["started_utc"]; ol["seconds"] = round(time.time() - t0)
    json.dump(ol, open(OPT, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); os.chmod(OPT, 0o444)
    LOG("option look words", ol["words"])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "rehearse": rehearse()
    elif mode == "run": run()
    else: raise SystemExit("mode: rehearse | run")
