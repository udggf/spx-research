#!/usr/bin/env python3
"""PREREG_2026-12-10_all-factor-scorecard_v1.md (sc5), with its AMENDMENT v2. Every free factor of fs2 votes with its train sign (no
size screen). v2: one vote per checklist factor ID (P01 ... N10): its sub-numbers (P15a/b/c) are averaged, the IDs are summed.
(v1, kept for reproduction only: one vote per CHECKLIST section heading.) One scorecard per bar length x horizon (1m, 5m, 15m, 30m,
60m x H1, H4), contexts pooled. Form A: no (M) factor, train 2016/2018/2020/2023, judged 2017/2019/2022. Form B: all factors, train
2020/2023, judged 2019/2022. Rows, contexts, outcomes, factors and smallest edges are fs2's (`fs2_train2_v1.build`, `EDGE`).
Modes:
  rehearse     v3 (amendment v3): path and tail check of the v2 failed draw; dry run on the four train years only (outcomes shuffled
               by whole days before any use); planted strength calibrated on 300 fixed draws so the method's own median judged gap
               equals the edge; power line (500 fresh draws per cell and form); rehearsal (a) 20 planted draws per 80%+ cell through the
               run path (luck check off for these draws), (b) noise over 20 seeds, (c) judged rows refused. Writes sc5_rehearsal_v3.json.
  pathcheck    the path and tail check alone (sc5_pathcheck_v3.json).
  rehearse_v2  the v2 rehearsal as committed in 422dd3f (100 calibration draws, one planted draw per cell); sc5_rehearsal_v2.json.
  rehearse_v1  the v1 rehearsal (heading families, ideal-scorecard planting) as committed in 8f7ca6e; writes sc5_rehearsal_v1.json.
  run          ONE run (v2 scorecard) on 2016-2020, 2022, 2023. Refuses if sc5_result_v2.json exists; the result is made read-only.
train2: cd ~/mm/ag_work && nice -n 10 ~/mm/venv/bin/python -I -B -W ignore sc5_train2_v1.py rehearse|run"""
import json, os, sys, time
import numpy as np
from scipy import sparse
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import holdout_2021 as HO
import fs2_train2_v1 as F2

RES = os.path.join(HERE, "sc5_result_v2.json"); REH = os.path.join(HERE, "sc5_rehearsal_v3.json"); REH2 = os.path.join(HERE, "sc5_rehearsal_v2.json"); REH1 = os.path.join(HERE, "sc5_rehearsal_v1.json")
PCK = os.path.join(HERE, "sc5_pathcheck_v3.json")
BARS = ["1m", "5m", "15m", "30m", "60m"]; HS = (1, 4); ALPHA = 0.05 / 10          # ten primary cells
NSH, SEED, NPOW, NNOISE = 200, 1210, 500, 20
MIN_YEAR, SGN, LOG = F2.MIN_YEAR, F2.SGN, F2.LOG
FORMS = {"A": dict(train=["2016", "2018", "2020", "2023"], judged=["2017", "2019", "2022"], need=3, moo=False),
         "B": dict(train=["2020", "2023"], judged=["2019", "2022"], need=2, moo=True)}
DRY = ["2016", "2018", "2020", "2023"]                                      # rehearsal reads train years only
# [fill] rehearsal pseudo-years: a judged year is played by a train year's factor rows with freshly day-shuffled outcomes, scaled by
# the ratio of the two years' mean prior-day VIX (fs2 power-line scaling). Form B plays from 2020 / 2023 (the (M) bars exist there).
PLAY = {"A": {"2016": "2016", "2018": "2018", "2020": "2020", "2023": "2023", "2017": "2016", "2019": "2018", "2022": "2020"},
        "B": {"2020": "2020", "2023": "2023", "2019": "2023", "2022": "2020"}}


def family(col):
    """factor column -> the CHECKLIST heading its ID line sits under (sections 2-4)."""
    k, n = col[0], int(col[1:3])
    if k == "P" and 1 <= n <= 16: return "Pullbacks and bar structure (free)"
    if k == "P" and 17 <= n <= 24: return "Time, volatility and option-market (free)"
    if k == "P" and 25 <= n <= 31: return "Cross-market (moomoo, from Nov 2018)"
    if k == "S" and 1 <= n <= 4: return "3. IN-SCREEN-ONLY"
    if k == "N" and 1 <= n <= 11: return "4. NOT-TESTED, Free"
    raise SystemExit("sc5: no family for " + col)


GROUP = "id"                                                                 # amendment v2; "heading" = v1


def group(col):
    """the unit that gets one vote: v2 the checklist factor ID (P15a -> P15); v1 the checklist heading."""
    fam = family(col)
    return col[:3] if GROUP == "id" else fam


# ----------------------------------------------------------------------------------------------------------- guard (rule c)
GUARD = {"cut": 0, "vote": 0, "percentile": 0}


def only_train(years, fm, step):
    """every row used in a fitting step must be a train year of the form and none a judged year (not an `assert`: survives -O)."""
    y = np.asarray(years)
    if not (np.isin(y, FORMS[fm]["train"]).all() and not np.isin(y, FORMS[fm]["judged"]).any()):
        raise AssertionError(f"sc5: a non-train row reached the {step} step (form {fm})")
    GUARD[step] += len(y)


# ----------------------------------------------------------------------------------------------------------- votes, scores
def prep(T, fm):
    """everything that depends only on factor values and the form's train years: cuts, vote matrix, families, train-year indicators."""
    f = FORMS[fm]; sub = np.flatnonzero(np.isin(T["year"], f["train"] + f["judged"])); yr = T["year"][sub]
    fi = [i for i, c in enumerate(T["fn"]) if f["moo"] or not T["moo"][i]]; cols = [T["fn"][i] for i in fi]
    fams = sorted({group(c) for c in cols}); F, K = len(fi), len(fams)
    trm = np.isin(yr, f["train"]); trn = np.flatnonzero(trm); jdn = np.flatnonzero(np.isin(yr, f["judged"]))
    V = np.zeros((len(sub), F), np.float32); NM = np.zeros((len(sub), F), np.float32); hascut = np.zeros(F, bool); cuts = []
    for j, i in enumerate(fi):
        v = T["X"][sub, i].astype(float); fin = np.isfinite(v); NM[:, j] = fin    # [fill] inf / NaN = missing (vote 0, not counted)
        only_train(yr[trm], fm, "cut"); cu = F2.cutmask(v, trm); cuts.append(cu)
        if cu is None: continue
        top, bot = F2.apply_cut(v, cu); V[:, j] = (top & fin).astype(np.float32) - (bot & fin).astype(np.float32); hascut[j] = True
    W = np.zeros((F, K), np.float32)
    for j, c in enumerate(cols): W[j, fams.index(group(c))] = 1
    nY = len(f["train"]); ty = np.array([f["train"].index(v) for v in yr[trn]]); Vt = V[trn]; M = {}
    for side, m in (("t", Vt > 0), ("b", Vt < 0)):
        r_, c_ = np.nonzero(m); M[side] = sparse.csr_matrix((np.ones(len(r_)), (c_ * nY + ty[r_], r_)), shape=(F * nY, len(trn)))
    nt = np.asarray(M["t"].sum(1)).reshape(F, nY); nb = np.asarray(M["b"].sum(1)).reshape(F, nY)
    return dict(fm=fm, name=T["name"], cols=cols, fams=fams, W=W, V=V, NM=NM, hascut=hascut, cuts=cuts, tr=trn, jd=jdn, year=yr,
                day=T["day"][sub], slot=T["slot"][sub], ctx=T["ctx"][sub], gam=T["gam"][sub], Mt=M["t"], Mb=M["b"], nt=nt, nb=nb, need=f["need"])


def yof(pre, G, perm=None):
    """signed outcome of the form's rows from a (days x slots) grid of raw outcomes; perm = a whole-day shuffle of the grid days."""
    d = pre["day"] if perm is None else perm[pre["day"]]
    return np.nan_to_num(G[d, pre["slot"]] * SGN[pre["ctx"]])


def fit(pre, y):
    """sign s = sign of the pooled train gap; a vote is used if 3 of 4 train years (form B 2 of 2) with 5+ rows a side have sign s."""
    only_train(pre["year"][pre["tr"]], pre["fm"], "vote")
    yt = y[pre["tr"]].astype(float); F, nY = pre["nt"].shape; nt, nb = pre["nt"], pre["nb"]
    St = (pre["Mt"] @ yt).reshape(F, nY); Sb = (pre["Mb"] @ yt).reshape(F, nY)
    with np.errstate(all="ignore"):
        pooled = St.sum(1) / nt.sum(1) - Sb.sum(1) / nb.sum(1); gy = St / nt - Sb / nb
    s = np.where(np.isfinite(pooled), np.sign(pooled), 0.0)
    agree = ((nt >= MIN_YEAR) & (nb >= MIN_YEAR) & (np.sign(gy) == s[:, None]) & (s[:, None] != 0)).sum(1)
    used = pre["hascut"] & (s != 0) & (agree >= pre["need"])
    return s * used, used, pooled, gy, agree


def scores(pre, w, used):
    """family score = mean of the used, non-missing votes of the family at the row (0 if none); score = sum. Also equal points per factor."""
    num = pre["V"] @ (pre["W"] * w[:, None]).astype(np.float32); den = pre["NM"] @ (pre["W"] * used[:, None]).astype(np.float32)
    fam = np.divide(num, den, out=np.zeros_like(num), where=den > 0)
    return np.round(fam.sum(1).astype(float), 6), np.round((pre["V"] @ w.astype(np.float32)).astype(float), 6)


def classify(pre, sc):
    """with: score >= its train 80th percentile and > 0; against: <= its train 20th percentile and < 0."""
    only_train(pre["year"][pre["tr"]], pre["fm"], "percentile")
    hi, lo = np.quantile(sc[pre["tr"]], [0.8, 0.2])
    return (sc >= hi) & (sc > 0), (sc <= lo) & (sc < 0), [float(hi), float(lo)]


def judged(pre, y, wi, ag, edge):
    jd = pre["jd"]; r = F2.gapread(y[jd], pre["day"][jd], wi[jd], ag[jd])
    if r is None: return dict(WORD="NOT RESOLVED", note="too few judged rows")
    g, se, nw, na = r; w, p, rng = F2.word(g, se, edge, ALPHA)
    return dict(WORD=w, gap_bp=round(g, 4), gap_raw=float(g), se=round(se, 4), p_one_sided=p, range95=rng, n_with=nw, n_against=na, edge_bp=edge)


def evaluate(pre, y, edge):
    w, used, *_ = fit(pre, y); sc, _ = scores(pre, w, used); wi, ag, _ = classify(pre, sc)
    return judged(pre, y, wi, ag, edge)


def split(y, day, wi, ag):
    q = F2.gapread(y, day, wi, ag)
    return None if q is None else [round(q[0], 4), round(q[1], 4), q[2], q[3]]


def cmean(d, day):
    """mean with a day-clustered standard error."""
    if len(d) < 2: return None
    _, inv = np.unique(day, return_inverse=True); m = float(d.mean()); u = np.bincount(inv, d - m) / len(d); D = len(u)
    return [round(m, 4), round(float(np.sqrt(D / max(D - 1, 1) * (u ** 2).sum())), 4), int(len(d))]


def cell_report(pre, G, gyear, edge, nsh, seed):
    """the judged reading of one cell and everything shown with it; the luck check redoes the whole build on shuffled outcomes."""
    y = yof(pre, G); w, used, pooled, gy, agree = fit(pre, y); sc, flat = scores(pre, w, used); wi, ag, thr = classify(pre, sc)
    res = judged(pre, y, wi, ag, edge); res["thresholds_p80_p20"] = thr; fm = pre["fm"]
    tr, jd, day, yr = pre["tr"], pre["jd"], pre["day"], pre["year"]
    res["train"] = split(y[tr], day[tr], wi[tr], ag[tr])
    res["years"] = {v: split(y[jd][yr[jd] == v], day[jd][yr[jd] == v], wi[jd][yr[jd] == v], ag[jd][yr[jd] == v]) for v in FORMS[fm]["judged"]}
    cx, gm = pre["ctx"][jd], pre["gam"][jd]; yj, dj, wj, aj = y[jd], day[jd], wi[jd], ag[jd]
    res["contexts"] = {F2.CTX[c]: split(yj[cx == c], dj[cx == c], wj[cx == c], aj[cx == c]) for c in range(3)}
    res["gamma"] = {nm: split(yj[gm == g], dj[gm == g], wj[gm == g], aj[gm == g]) for nm, g in (("LOW", 1), ("HIGH", 0), ("unknown", -1))}
    res["hit"] = dict(with_share_up=round(float((yj[wj] > 0).mean()), 4) if wj.any() else None,
                      against_share_up=round(float((yj[aj] > 0).mean()), 4) if aj.any() else None)
    res["votes_per_family"] = {fam: [int((used & (pre["W"][:, k] > 0)).sum()), int((pre["W"][:, k] > 0).sum())] for k, fam in enumerate(pre["fams"])}
    res["factors"] = {c: dict(family=family(c), vote=group(c), cut=pre["cuts"][j], sign=float(np.sign(pooled[j])) if np.isfinite(pooled[j]) else 0.0,
                              used=bool(used[j]), train_gap=None if not np.isfinite(pooled[j]) else round(float(pooled[j]), 4),
                              train_year_gaps=[None if not np.isfinite(x) else round(float(x), 4) for x in gy[j]], agree=int(agree[j]))
                      for j, c in enumerate(pre["cols"])}
    wf, af, thf = classify(pre, flat); res["equal_points_per_factor"] = judged(pre, y, wf, af, edge); res["equal_points_per_factor"]["thresholds_p80_p20"] = thf
    raw = np.nan_to_num(G[day, pre["slot"]])
    res["with_vs_always_up"] = dict(with_mean=cmean(yj[wj], dj[wj]), always_up_mean=cmean(raw[jd][wj], dj[wj]), difference=cmean(yj[wj] - raw[jd][wj], dj[wj]))
    P = F2.perms(gyear, nsh, seed); sh = np.full(nsh, np.nan)
    for s in range(1, nsh + 1):
        r = evaluate(pre, yof(pre, G, P[s]), edge); sh[s - 1] = r.get("gap_bp", np.nan)
    ok = np.isfinite(sh); g0 = res.get("gap_bp")
    res["luck"] = dict(shuffles=nsh, seed=seed, usable=int(ok.sum()), p95=float(np.percentile(sh[ok], 95)) if ok.any() else None,
                       median=float(np.median(sh[ok])) if ok.any() else None,
                       share_ge_observed=None if g0 is None or not ok.any() else round(float(np.mean(sh[ok] >= g0)), 4),
                       above_p95=None if g0 is None or not ok.any() else bool(g0 > np.percentile(sh[ok], 95)))
    return res


# ----------------------------------------------------------------------------------------------------------- rehearsal machinery
def pseudo(T, fm, info):
    """the dry-run rows laid out as the form's seven (or four) years: judged years played by train years (PLAY)."""
    rows, days, yrs, pgy, srcday, vr = [], [], [], [], [], []; off = 0
    for p in sorted(PLAY[fm]):
        s = PLAY[fm][p]; gd = np.flatnonzero(T["gyear"] == s); r = np.flatnonzero(T["year"] == s)
        if not (len(gd) and (np.diff(gd) == 1).all()): raise SystemExit("sc5: grid days of a year are not contiguous")
        rows.append(r); days.append(T["day"][r] - gd[0] + off); yrs.append(np.full(len(r), p)); pgy.append(np.full(len(gd), p))
        srcday.append(gd); vr.append(np.full(len(gd), info[p]["vix"] / info[s]["vix"])); off += len(gd)
    r = np.concatenate(rows)
    PT = dict(name=T["name"], fn=T["fn"], moo=T["moo"], X=T["X"][r], year=np.concatenate(yrs), day=np.concatenate(days), slot=T["slot"][r],
              ctx=T["ctx"][r], gam=T["gam"][r], gyear=np.concatenate(pgy))
    return PT, dict(srcday=np.concatenate(srcday), vr=np.concatenate(vr), pgy=PT["gyear"])


def noise_grid(T, h, src, rng):
    """raw outcomes for the pseudo days: within each pseudo year, whole source days in shuffled order, scaled by the VIX ratio."""
    pm = src["srcday"].copy()
    for p in np.unique(src["pgy"]):
        ii = np.flatnonzero(src["pgy"] == p); pm[ii] = rng.permutation(pm[ii])
    return T[f"grid{h}"][pm] * src["vr"][:, None]


def plant_v1(pre, edge, rng):
    """weak effects in every usable factor of a random half of the families (sign +, [fill]); size set so that the planted-only
    scorecard (true signs, family-averaged, train percentiles) has a true judged gap equal to the edge."""
    fams = [k for k in range(len(pre["fams"])) if (pre["hascut"] & (pre["W"][:, k] > 0)).any()]
    pick = rng.choice(fams, max(1, len(fams) // 2), replace=False); pf = pre["hascut"] & (pre["W"][:, pick].sum(1) > 0)
    Z = pre["V"][:, pf].sum(1).astype(float); sc, _ = scores(pre, pf.astype(np.float32), pf); wi, ag, _ = classify(pre, sc)
    jd = pre["jd"]; zj = Z[jd]
    if not (wi[jd].any() and ag[jd].any()): return None
    unit = zj[wi[jd]].mean() - zj[ag[jd]].mean()
    if not unit > 0: return None
    d = edge / unit; Vj = pre["V"][jd]
    alone = [d * (zj[Vj[:, j] > 0].mean() - zj[Vj[:, j] < 0].mean()) for j in np.flatnonzero(pf) if (Vj[:, j] > 0).any() and (Vj[:, j] < 0).any()]
    return dict(Z=Z * d, delta=d, n_factors=int(pf.sum()), families=[pre["fams"][k] for k in pick], alone_median=float(np.median(alone)) if alone else None)


def family_table():
    out = {}
    for c, (bl, m) in F2.FACTORS.items():
        out[c] = dict(id=c[:3], family=family(c), bars=[f"{b}m" for b in bl], moomoo=bool(m), forms="B" if m else "A, B")
    return out


def votes_per_cell():
    out = {}
    for fm in FORMS:
        for b in (1, 5, 15, 30, 60):
            cnt = {}
            for c, (bl, m) in F2.FACTORS.items():
                if b in bl and (FORMS[fm]["moo"] or not m): cnt[family(c)] = cnt.get(family(c), 0) + 1
            out[f"{fm}|{b}m"] = dict(sorted(cnt.items()), total=sum(cnt.values()))
    return out


def rehearse_v1():
    """v1 rehearsal as committed in 8f7ca6e (heading families, ideal-scorecard planting); kept for reproduction."""
    global GROUP; GROUP = "heading"
    t0 = time.time(); rep = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), family_table=family_table(), votes_per_cell=votes_per_cell())
    info = F2.year_info(); rep["year_info"] = info; LOG("year info", info)
    tabs, S = F2.build(DRY, F2.TRAIN); tabs = {k: tabs[k] for k in BARS}
    for T in tabs.values():
        if not set(np.unique(T["year"])) <= set(DRY): raise SystemExit("sc5: a non-train year in the dry run")
        HO.refuse(F2.di_of(T["gdate"]), "sc5 dry rows")
    rep["dry_rows"] = {k: dict(rows=int(len(T["day"])), per_year={y: int((T["year"] == y).sum()) for y in DRY}) for k, T in tabs.items()}
    LOG("dry run", rep["dry_rows"])
    POW, A_, B_, C_ = {}, {}, {}, {}
    for fm in FORMS:
        for ib, name in enumerate(BARS):
            PT, src = pseudo(tabs[name], fm, info); pre = prep(PT, fm)
            for h in HS:
                cell = f"{fm}|{name}|H{h}"; edge = F2.EDGE[(name, h)]; rng = np.random.default_rng(SEED * 100 + 10 * ib + h + (0 if fm == "A" else 5000))
                # power line: day-shuffled outcomes plus the planted edge, NPOW draws
                pas, gaps, ses, dl, al, nf, skip = 0, [], [], [], [], [], 0; t1 = time.time()
                for _ in range(NPOW):
                    pl = plant_v1(pre, edge, rng)
                    if pl is None: skip += 1; continue
                    r = evaluate(pre, yof(pre, noise_grid(tabs[name], h, src, rng)) + pl["Z"], edge)
                    pas += r["WORD"] == "PASS"; gaps.append(r.get("gap_bp", np.nan)); ses.append(r.get("se", np.nan)); dl.append(pl["delta"]); nf.append(pl["n_factors"])
                    if pl["alone_median"] is not None: al.append(pl["alone_median"] / edge)
                POW[cell] = dict(power=round(pas / NPOW, 3), draws=NPOW, skipped=skip, edge_bp=edge, median_judged_gap=round(float(np.nanmedian(gaps)), 3),
                                 median_se=round(float(np.nanmedian(ses)), 3), median_planted_factors=float(np.median(nf)) if nf else None,
                                 median_alone_gap_share_of_edge=round(float(np.median(al)), 3) if al else None, seconds=round(time.time() - t1))
                LOG("power", cell, POW[cell])
                # (b) noise: shuffled outcomes, no plant, 20 seeds
                B_[cell] = [evaluate(pre, yof(pre, noise_grid(tabs[name], h, src, np.random.default_rng(SEED + k))), edge)["WORD"] for k in range(NNOISE)]
                # (a) planted edge through the run path (cell_report: words, splits, luck check with NSH shuffles)
                pl = plant_v1(pre, edge, np.random.default_rng(SEED + 7)); G = noise_grid(tabs[name], h, src, np.random.default_rng(SEED + 8))
                G[pre["day"], pre["slot"]] += pl["Z"] * SGN[pre["ctx"]]
                r = cell_report(pre, G, PT["gyear"], edge, NSH, SEED)
                A_[cell] = dict(WORD=r["WORD"], gap_bp=r.get("gap_bp"), range95=r.get("range95"), luck_p95=r["luck"]["p95"], planted_families=pl["families"],
                                votes_per_family=r["votes_per_family"], equal_points_word=r["equal_points_per_factor"]["WORD"], power=POW[cell]["power"])
                LOG("rehearsal a", cell, A_[cell]["WORD"], A_[cell]["gap_bp"], "b", B_[cell].count("PASS"))
            # (c) judged rows cannot move any fitted quantity: replace judged outcomes by wild values, compare signs, used votes, cuts, thresholds
            y = yof(pre, noise_grid(tabs[name], 1, src, np.random.default_rng(SEED + 9))); y2 = y.copy()
            y2[pre["jd"]] = np.random.default_rng(1).normal(0, 1e4, len(pre["jd"]))
            f1, f2 = fit(pre, y), fit(pre, y2); s1, s2 = scores(pre, f1[0], f1[1])[0], scores(pre, f2[0], f2[1])[0]
            C_[f"{fm}|{name}"] = bool(np.array_equal(f1[0], f2[0]) and np.array_equal(f1[1], f2[1]) and classify(pre, s1)[2] == classify(pre, s2)[2])
            del pre, PT
    try:
        only_train(["2016", "2017"], "A", "cut"); neg = False
    except AssertionError:
        neg = True
    rep["power"] = POW; rep["rehearsal_b_words"] = B_; rep["rehearsal_a"] = A_
    rep["rehearsal_c"] = dict(judged_outcomes_change_nothing=C_, guard_refuses_a_judged_row=neg, rows_checked=dict(GUARD))
    seen = {c: v["power"] >= 0.8 for c, v in POW.items()}
    rep["REHEARSAL"] = dict(
        a_planted_PASS_where_power_ge_80=all(A_[c]["WORD"] == "PASS" for c in A_ if seen[c]),
        a_cells_checked=[c for c in A_ if seen[c]],
        b_noise_PASS_per_form={fm: sum(v.count("PASS") for c, v in B_.items() if c.startswith(fm + "|")) for fm in FORMS},
        b_ok_per_form={fm: sum(v.count("PASS") for c, v in B_.items() if c.startswith(fm + "|")) <= 1 for fm in FORMS},
        c_ok=bool(neg and all(C_.values())),
        under_50={fm: [c for c, v in POW.items() if c.startswith(fm + "|") and v["power"] < 0.5] for fm in FORMS})
    rep["seconds"] = round(time.time() - t0)
    json.dump(rep, open(REH1, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); LOG("REHEARSAL", rep["REHEARSAL"])


# ----------------------------------------------------------------------------------------------------------- v2 power line and rehearsal
NCAL, NCAL2, CAL_TOL, CAL_MAX = 300, 100, 0.01, 14         # calibration draws v3 (v2: 100), common to every step; tolerance; most steps
NA_DRAWS = 20                                              # v3 rehearsal (a): planted draws per 80%+ cell


def plant_draw(pre, rng):
    """v2 planting: every usable factor of a random half of the IDs (rounded down, at least 1) gets +1 in its top fifth, -1 in its bottom
    fifth (sign +); the strength (bp per vote) multiplies this pattern."""
    ids = [k for k in range(len(pre["fams"])) if (pre["hascut"] & (pre["W"][:, k] > 0)).any()]
    pick = rng.choice(ids, max(1, len(ids) // 2), replace=False); pf = pre["hascut"] & (pre["W"][:, pick].sum(1) > 0)
    return pre["V"][:, pf].sum(1).astype(np.float32), pf


def alone_gap(pre, Z, pf):
    """median single-factor top-minus-bottom gap of the planted factors on judged rows, for a planted pattern Z (unit strength)."""
    jd = pre["jd"]; zj = Z[jd]; Vj = pre["V"][jd]
    a = [zj[Vj[:, j] > 0].mean() - zj[Vj[:, j] < 0].mean() for j in np.flatnonzero(pf) if (Vj[:, j] > 0).any() and (Vj[:, j] < 0).any()]
    return float(np.median(a)) if a else np.nan


def calibrate(pre, T, h, src, edge, seed, ncal=None):
    """strength d (bp per vote) such that the median judged gap of the fitted scorecard over NCAL fixed draws equals the edge.
    The same draws (noise and planted IDs) are used at every step; ratio steps until bracketed, then bisection on log d."""
    ncal = NCAL if ncal is None else ncal; rng = np.random.default_rng(seed); Y, Zs = [], []
    for _ in range(ncal):
        Z, _ = plant_draw(pre, rng); Zs.append(Z); Y.append(yof(pre, noise_grid(T, h, src, rng)).astype(np.float32))
    def med(d):
        g = [evaluate(pre, Y[k] + d * Zs[k], edge).get("gap_bp", np.nan) for k in range(ncal)]
        return float(np.nanmedian(g))
    path = []; d = edge / 8.0; lo = hi = None
    for _ in range(CAL_MAX):
        m = med(d); path.append([round(d, 5), round(m, 4)])
        if abs(m - edge) <= CAL_TOL * edge: break
        if m < edge: lo = (d, m)
        else: hi = (d, m)
        if lo is not None and hi is not None: d = float(np.sqrt(lo[0] * hi[0]))
        else: d = d * min(4.0, max(0.25, edge / m)) if m > 0 else d * 4.0
    return d, path


def rehearse_v2():
    """v2 rehearsal as committed in 422dd3f (100 calibration draws, one planted draw per cell); kept for reproduction."""
    global GROUP; GROUP = "id"
    t0 = time.time(); rep = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), amendment="v2", family_table=family_table(), ids_per_cell=ids_per_cell())
    info = F2.year_info(); rep["year_info"] = info; LOG("year info", info)
    tabs, S = F2.build(DRY, F2.TRAIN); tabs = {k: tabs[k] for k in BARS}
    for T in tabs.values():
        if not set(np.unique(T["year"])) <= set(DRY): raise SystemExit("sc5: a non-train year in the dry run")
        HO.refuse(F2.di_of(T["gdate"]), "sc5 dry rows")
    rep["dry_rows"] = {k: dict(rows=int(len(T["day"])), per_year={y: int((T["year"] == y).sum()) for y in DRY}) for k, T in tabs.items()}
    LOG("dry run", rep["dry_rows"])
    POW, A_, B_, C_ = {}, {}, {}, {}
    for fm in FORMS:
        for ib, name in enumerate(BARS):
            PT, src = pseudo(tabs[name], fm, info); pre = prep(PT, fm)
            for h in HS:
                cell = f"{fm}|{name}|H{h}"; edge = F2.EDGE[(name, h)]; cs = SEED * 100 + 10 * ib + h + (0 if fm == "A" else 5000); t1 = time.time()
                d, path = calibrate(pre, tabs[name], h, src, edge, cs + 777, NCAL2)
                LOG("calibrated", cell, "strength bp/vote", round(d, 4), "path", path, round(time.time() - t1))
                rng = np.random.default_rng(cs); pas, gaps, ses, al, nf = 0, [], [], [], []
                for k in range(NPOW):
                    Z, pf = plant_draw(pre, rng); r = evaluate(pre, yof(pre, noise_grid(tabs[name], h, src, rng)) + d * Z, edge)
                    pas += r["WORD"] == "PASS"; gaps.append(r.get("gap_bp", np.nan)); ses.append(r.get("se", np.nan)); nf.append(int(pf.sum()))
                    if k < 50: al.append(d * alone_gap(pre, Z, pf))
                POW[cell] = dict(power=round(pas / NPOW, 3), draws=NPOW, edge_bp=edge, strength_bp_per_vote=round(d, 5), calibration_path=path,
                                 median_judged_gap=round(float(np.nanmedian(gaps)), 3), median_se=round(float(np.nanmedian(ses)), 3),
                                 median_planted_factors=float(np.median(nf)), ids=len(pre["fams"]),
                                 implied_single_factor_gap_bp=round(float(np.nanmedian(al)), 3), implied_single_factor_share_of_edge=round(float(np.nanmedian(al)) / edge, 3),
                                 seconds=round(time.time() - t1))
                LOG("power", cell, {k_: v for k_, v in POW[cell].items() if k_ != "calibration_path"})
                B_[cell] = [evaluate(pre, yof(pre, noise_grid(tabs[name], h, src, np.random.default_rng(SEED + k))), edge)["WORD"] for k in range(NNOISE)]
                ra = np.random.default_rng(SEED + 7 + 100 * ib + h + (0 if fm == "A" else 50)); Z, pf = plant_draw(pre, ra); G = noise_grid(tabs[name], h, src, ra)
                G[pre["day"], pre["slot"]] += d * Z * SGN[pre["ctx"]]
                r = cell_report(pre, G, PT["gyear"], edge, NSH, SEED)
                A_[cell] = dict(WORD=r["WORD"], gap_bp=r.get("gap_bp"), range95=r.get("range95"), luck_p95=r["luck"]["p95"], planted_factors=int(pf.sum()),
                                planted_ids=sorted({group(c) for j, c in enumerate(pre["cols"]) if pf[j]}), used_votes=sum(v[0] for v in r["votes_per_family"].values()),
                                equal_points_word=r["equal_points_per_factor"]["WORD"], power=POW[cell]["power"])
                LOG("rehearsal a", cell, A_[cell]["WORD"], A_[cell]["gap_bp"], A_[cell]["range95"], "b", B_[cell].count("PASS"))
            y = yof(pre, noise_grid(tabs[name], 1, src, np.random.default_rng(SEED + 9))); y2 = y.copy()
            y2[pre["jd"]] = np.random.default_rng(1).normal(0, 1e4, len(pre["jd"]))
            f1, f2 = fit(pre, y), fit(pre, y2); s1, s2 = scores(pre, f1[0], f1[1])[0], scores(pre, f2[0], f2[1])[0]
            C_[f"{fm}|{name}"] = bool(np.array_equal(f1[0], f2[0]) and np.array_equal(f1[1], f2[1]) and classify(pre, s1)[2] == classify(pre, s2)[2])
            del pre, PT
    try:
        only_train(["2016", "2017"], "A", "cut"); neg = False
    except AssertionError:
        neg = True
    rep["power"] = POW; rep["rehearsal_b_words"] = B_; rep["rehearsal_a"] = A_
    rep["rehearsal_c"] = dict(judged_outcomes_change_nothing=C_, guard_refuses_a_judged_row=neg, rows_checked=dict(GUARD))
    seen = [c for c, v in POW.items() if v["power"] >= 0.8]
    rep["REHEARSAL"] = dict(
        a_cells_power_ge_80=seen, a_all_PASS=all(A_[c]["WORD"] == "PASS" for c in seen), a_not_PASS=[c for c in seen if A_[c]["WORD"] != "PASS"],
        b_noise_PASS_per_form={fm: sum(v.count("PASS") for c, v in B_.items() if c.startswith(fm + "|")) for fm in FORMS},
        b_ok_per_form={fm: sum(v.count("PASS") for c, v in B_.items() if c.startswith(fm + "|")) <= 1 for fm in FORMS},
        c_ok=bool(neg and all(C_.values())),
        under_50={fm: [c for c, v in POW.items() if c.startswith(fm + "|") and v["power"] < 0.5] for fm in FORMS})
    rep["seconds"] = round(time.time() - t0)
    json.dump(rep, open(REH2, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); LOG("REHEARSAL", rep["REHEARSAL"])


def ids_per_cell():
    out = {}
    for fm in FORMS:
        for b in (1, 5, 15, 30, 60):
            ids = sorted({c[:3] for c, (bl, m) in F2.FACTORS.items() if b in bl and (FORMS[fm]["moo"] or not m)})
            nfac = sum(1 for c, (bl, m) in F2.FACTORS.items() if b in bl and (FORMS[fm]["moo"] or not m))
            out[f"{fm}|{b}m"] = dict(ids=len(ids), factor_numbers=nfac, list=ids)
    return out


# ----------------------------------------------------------------------------------------------------------- v3 (amendment v3)
def dry_tables():
    info = F2.year_info(); LOG("year info", info)
    tabs, S = F2.build(DRY, F2.TRAIN); tabs = {k: tabs[k] for k in BARS}
    for T in tabs.values():
        if not set(np.unique(T["year"])) <= set(DRY): raise SystemExit("sc5: a non-train year in the dry run")
        HO.refuse(F2.di_of(T["gdate"]), "sc5 dry rows")
    return info, tabs


def cell_seed(fm, ib, h): return SEED * 100 + 10 * ib + h + (0 if fm == "A" else 5000)
def a_seed(fm, ib, h): return SEED + 7 + 100 * ib + h + (0 if fm == "A" else 50)


def path_check(tabs, info, fm, name, h):
    """v2's rehearsal (a) draw of a cell, redone exactly (v2 calibration on 100 draws, v2 seeds): the run path (cell_report on a grid
    with the plant added) against the power-line path (evaluate on noise + plant); then v2's 500 power draws for the tail."""
    global GROUP; GROUP = "id"; ib = BARS.index(name); T = tabs[name]; PT, src = pseudo(T, fm, info); pre = prep(PT, fm); edge = F2.EDGE[(name, h)]
    cs = cell_seed(fm, ib, h); d, path = calibrate(pre, T, h, src, edge, cs + 777, NCAL2)
    ra = np.random.default_rng(a_seed(fm, ib, h)); Z, pf = plant_draw(pre, ra); Gn = noise_grid(T, h, src, ra)
    G = Gn.copy(); G[pre["day"], pre["slot"]] += d * Z * SGN[pre["ctx"]]
    rr = cell_report(pre, G, PT["gyear"], edge, 0, SEED); rp = evaluate(pre, yof(pre, Gn) + d * Z, edge)
    nanrows = int(np.isnan(Gn[pre["day"], pre["slot"]]).sum())
    rng = np.random.default_rng(cs); gaps, pas = [], 0
    for _ in range(NPOW):
        Z2, _ = plant_draw(pre, rng); r = evaluate(pre, yof(pre, noise_grid(T, h, src, rng)) + d * Z2, edge)
        gaps.append(r.get("gap_raw", np.nan)); pas += r["WORD"] == "PASS"
    g = np.array(gaps); g0 = rr.get("gap_raw", np.nan)
    out = dict(cell=f"{fm}|{name}|H{h}", strength=d, run_path=dict(WORD=rr["WORD"], gap_raw=g0, range95=rr.get("range95")),
               power_path=dict(WORD=rp["WORD"], gap_raw=rp.get("gap_raw"), range95=rp.get("range95")), difference=float(g0 - rp.get("gap_raw", np.nan)),
               equal_to_1e_6=bool(abs(g0 - rp.get("gap_raw", np.nan)) <= 1e-6), noise_nan_at_rows=nanrows,
               planted_ids=sorted({group(c) for j, c in enumerate(pre["cols"]) if pf[j]}),
               v2_power_redone=round(pas / NPOW, 3), v2_draws_gap_le_this=round(float(np.mean(g[np.isfinite(g)] <= g0)), 4),
               v2_draws_gap_quantiles={q: round(float(np.nanquantile(g, q / 100)), 4) for q in (1, 5, 10, 25, 50)})
    LOG("path check", out); return out


def pathcheck():
    info, tabs = dry_tables(); res = [path_check(tabs, info, "A", "15m", 1), path_check(tabs, info, "A", "5m", 1)]
    json.dump(res, open(PCK, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); return res


def rehearse():
    global GROUP; GROUP = "id"
    t0 = time.time(); rep = dict(written=time.strftime("%Y-%m-%d %H:%M:%S"), amendment="v3", ids_per_cell=ids_per_cell(), ncal=NCAL, npow=NPOW, na_draws=NA_DRAWS)
    info, tabs = dry_tables(); rep["year_info"] = info
    rep["dry_rows"] = {k: dict(rows=int(len(T["day"])), per_year={y: int((T["year"] == y).sum()) for y in DRY}) for k, T in tabs.items()}
    rep["path_check"] = [path_check(tabs, info, "A", "15m", 1), path_check(tabs, info, "A", "5m", 1)]
    if not all(x["equal_to_1e_6"] for x in rep["path_check"]):
        json.dump(rep, open(REH, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))
        raise SystemExit("sc5: the run path and the power-line path disagree: a bug, stop")
    POW, A_, B_, C_ = {}, {}, {}, {}; GAPS = {}
    for fm in FORMS:
        for ib, name in enumerate(BARS):
            PT, src = pseudo(tabs[name], fm, info); pre = prep(PT, fm)
            for h in HS:
                cell = f"{fm}|{name}|H{h}"; edge = F2.EDGE[(name, h)]; cs = cell_seed(fm, ib, h); t1 = time.time()
                d, path = calibrate(pre, tabs[name], h, src, edge, cs + 777)
                LOG("calibrated", cell, "strength bp/vote", round(d, 4), "path", path, round(time.time() - t1))
                rng = np.random.default_rng(cs + 333); pas, gaps, ses, al, nf = 0, [], [], [], []      # fresh draws (not the calibration draws)
                for k in range(NPOW):
                    Z, pf = plant_draw(pre, rng); r = evaluate(pre, yof(pre, noise_grid(tabs[name], h, src, rng)) + d * Z, edge)
                    pas += r["WORD"] == "PASS"; gaps.append(r.get("gap_raw", np.nan)); ses.append(r.get("se", np.nan)); nf.append(int(pf.sum()))
                    if k < 50: al.append(d * alone_gap(pre, Z, pf))
                GAPS[cell] = [round(float(x), 4) for x in gaps]
                POW[cell] = dict(power=round(pas / NPOW, 3), draws=NPOW, edge_bp=edge, strength_bp_per_vote=round(d, 5), calibration_path=path,
                                 median_judged_gap=round(float(np.nanmedian(gaps)), 3), median_se=round(float(np.nanmedian(ses)), 3),
                                 median_planted_factors=float(np.median(nf)), ids=len(pre["fams"]),
                                 implied_single_factor_gap_bp=round(float(np.nanmedian(al)), 3), implied_single_factor_share_of_edge=round(float(np.nanmedian(al)) / edge, 3),
                                 seconds=round(time.time() - t1))
                LOG("power", cell, {k_: v for k_, v in POW[cell].items() if k_ != "calibration_path"})
                B_[cell] = [evaluate(pre, yof(pre, noise_grid(tabs[name], h, src, np.random.default_rng(SEED + k))), edge)["WORD"] for k in range(NNOISE)]
                if POW[cell]["power"] >= 0.8:                                # (a): NA_DRAWS planted draws through the run path, luck check off
                    ws = []
                    for k in range(NA_DRAWS):
                        ra = np.random.default_rng([a_seed(fm, ib, h), k]); Z, pf = plant_draw(pre, ra); G = noise_grid(tabs[name], h, src, ra)
                        G[pre["day"], pre["slot"]] += d * Z * SGN[pre["ctx"]]; r = cell_report(pre, G, PT["gyear"], edge, 0, SEED)
                        ws.append([r["WORD"], r.get("gap_bp"), r.get("range95")])
                    A_[cell] = dict(words=ws, PASS=sum(w[0] == "PASS" for w in ws), share=round(sum(w[0] == "PASS" for w in ws) / NA_DRAWS, 3), power=POW[cell]["power"])
                    LOG("rehearsal a", cell, A_[cell]["PASS"], "of", NA_DRAWS)
                LOG("rehearsal b", cell, B_[cell].count("PASS"))
            y = yof(pre, noise_grid(tabs[name], 1, src, np.random.default_rng(SEED + 9))); y2 = y.copy()
            y2[pre["jd"]] = np.random.default_rng(1).normal(0, 1e4, len(pre["jd"]))
            f1, f2 = fit(pre, y), fit(pre, y2); s1, s2 = scores(pre, f1[0], f1[1])[0], scores(pre, f2[0], f2[1])[0]
            C_[f"{fm}|{name}"] = bool(np.array_equal(f1[0], f2[0]) and np.array_equal(f1[1], f2[1]) and classify(pre, s1)[2] == classify(pre, s2)[2])
            del pre, PT
    try:
        only_train(["2016", "2017"], "A", "cut"); neg = False
    except AssertionError:
        neg = True
    t15 = rep["path_check"][0]["run_path"]["gap_raw"]; g15 = np.array(GAPS["A|15m|H1"], float)
    rep["tail_check"] = dict(cell="A|15m|H1", failed_draw_gap=t15, v3_draws_gap_le=round(float(np.mean(g15[np.isfinite(g15)] <= t15)), 4),
                             v2_draws_gap_le=rep["path_check"][0]["v2_draws_gap_le_this"])
    rep["power"] = POW; rep["power_draw_gaps"] = GAPS; rep["rehearsal_b_words"] = B_; rep["rehearsal_a"] = A_
    rep["rehearsal_c"] = dict(judged_outcomes_change_nothing=C_, guard_refuses_a_judged_row=neg, rows_checked=dict(GUARD))
    tot = sum(v["PASS"] for v in A_.values()); n = NA_DRAWS * len(A_)
    rep["REHEARSAL"] = dict(
        path_check_equal=all(x["equal_to_1e_6"] for x in rep["path_check"]), tail_share_le_failed_gap=rep["tail_check"]["v3_draws_gap_le"],
        a_cells=list(A_), a_pooled_PASS_share=round(tot / n, 3) if n else None, a_min_cell_share=min((v["share"] for v in A_.values()), default=None),
        a_met=bool(n and tot / n >= 0.7 and all(v["share"] >= 0.5 for v in A_.values())),
        b_noise_PASS_per_form={fm: sum(v.count("PASS") for c, v in B_.items() if c.startswith(fm + "|")) for fm in FORMS},
        b_ok_per_form={fm: sum(v.count("PASS") for c, v in B_.items() if c.startswith(fm + "|")) <= 1 for fm in FORMS},
        c_ok=bool(neg and all(C_.values())),
        power_ge_80={fm: [c for c, v in POW.items() if c.startswith(fm + "|") and v["power"] >= 0.8] for fm in FORMS},
        under_50={fm: [c for c, v in POW.items() if c.startswith(fm + "|") and v["power"] < 0.5] for fm in FORMS})
    rep["seconds"] = round(time.time() - t0)
    json.dump(rep, open(REH, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); LOG("REHEARSAL", rep["REHEARSAL"])


def run():
    if os.path.exists(RES): raise SystemExit("run already")
    try: os.close(os.open(RES + ".started", os.O_CREAT | os.O_EXCL | os.O_WRONLY))   # review N1: one start only, even if it dies part-way
    except FileExistsError: raise SystemExit("run already started once (" + RES + ".started exists)")
    import hashlib; md5 = hashlib.md5(open(__file__, "rb").read()).hexdigest()   # review N2
    global GROUP; GROUP = "id"
    t0 = time.time(); tabs, S = F2.build(F2.YEARS, F2.TRAIN); out = dict(amendment="v2 run rules (v3 rehearsal)", script_md5=md5, started_utc=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), cells={}, rows={}, family_table=family_table(), ids_per_cell=ids_per_cell())
    for name in BARS:
        T = tabs[name]; HO.refuse(F2.di_of(T["gdate"]), "sc5 rows"); out["rows"][name] = int(len(T["day"]))
        for fm in FORMS:
            pre = prep(T, fm)
            for h in HS:
                cell = f"{fm}|{name}|H{h}"; out["cells"][cell] = cell_report(pre, T[f"grid{h}"], T["gyear"], F2.EDGE[(name, h)], NSH, SEED)
                LOG(cell, out["cells"][cell]["WORD"], out["cells"][cell].get("gap_bp"), out["cells"][cell].get("range95"))
    out["summary"] = {fm: {w: sum(1 for c, v in out["cells"].items() if c.startswith(fm + "|") and v["WORD"] == w) for w in ("PASS", "FAIL", "NOT RESOLVED")} for fm in FORMS}
    out["guard_rows_checked"] = dict(GUARD); out["seconds"] = round(time.time() - t0)
    json.dump(out, open(RES, "w"), indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o)); os.chmod(RES, 0o444)
    LOG("summary", out["summary"])


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "rehearse": rehearse()
    elif mode == "pathcheck": pathcheck()
    elif mode == "rehearse_v2": rehearse_v2()
    elif mode == "rehearse_v1": rehearse_v1()
    elif mode == "run": run()
    else: raise SystemExit("mode: rehearse | pathcheck | rehearse_v2 | rehearse_v1 | run")
