"""Stage 3 FAST GATE (PREREG_STAGE3_DRAFT_v1.md + owner approval, 23 Nov 2026): out-of-sample AUC only, no replay, no P&L.
Candidates: C1 structural events, C2 fixed times to the close (long and short heads), C3 next-60-minute range (input only).
Same purged calendar-year CPCV as Stage 2 (28 splits, 7 paths, nested), simple models (L2 logistic + depth-2 LightGBM),
fixed feature list. python -I stage3_fastgate_v1.py <mm dir> <out dir> [--only C1,C2,C3]"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

MM, OUT = sys.argv[1], sys.argv[2]
ONLY = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else ["C1", "C2", "C3"]
sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES, build_stage2_triple_barrier_events  # noqa: E402
from antigravity_replay.a100_run_wave1 import HMM_BASE_COLS, build_k8_paths, calendar_year_cpcv_masks  # noqa: E402
from antigravity_replay.a100_topdown_trainer import CausalStickyHMM, compute_uniqueness_weights  # noqa: E402
from antigravity_replay.market_data import load_market_world  # noqa: E402
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

np.seterr(all="ignore")
os.makedirs(OUT, exist_ok=True)
T0 = time.time()
YEARS = [str(y) for y in range(2016, 2024)]
FIXED = (["t", "B_minutes_to_close"]
         + [f"L1_ruleA_{tf}" for tf in ("1m", "15m", "1h", "4h", "daily")] + [f"L1_state_{tf}" for tf in ("15m", "1h", "daily")]
         + [f"L1_dH_bp_{tf}" for tf in ("15m", "1h", "daily")] + [f"L1_dL_bp_{tf}" for tf in ("15m", "1h", "daily")]
         + ["L1_rv60_bp", "L1_atr_bp_daily", "L4_vix_prev", "L4_vix_pct252_prev"]
         + [f"L2_{x}_d_bp" for x in ("PDH", "PDL", "PDC", "ORH", "ORL", "POC", "VAH", "VAL")]
         + ["L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp", "L2_swdaily_up1_d_bp", "L2_swdaily_dn1_d_bp"]
         + ["L3a_rvol_15m", "L3a_rvol_1h", "L3a_rvol_daily", "L3a_xform_ratio_15m", "B_gap_bp"]
         + ["L4_B_cumrsi2_prev", "L4_B_above200_prev", "L4_dow", "L4_tdom"])
assert len(FIXED) == 41, len(FIXED)
DAY_LV = ["PDH", "PDL", "PDC", "ORH", "ORL", "PWH", "PWL", "PMH", "PML", "POC", "VAH", "VAL", "wPOC", "wVAH", "wVAL"]
TOUCH = [f"L2_{x}_touch" for x in DAY_LV] + [f"L2_sw{tf}_touch" for tf in ("15m", "1h", "4h", "daily")]
FAMILIES = ["NISON", "SEQ", "BULKH", "BULKC", "GRIMES", "CARVER", "CRABEL", "THARP", "AVWAP", "OWN", "DAILY", "L2DAY", "L2SW"]
P = lambda *a: print(*a, flush=True)  # noqa: E731


def family(setup):
    for pre, fam in (("NISON", "NISON"), ("SEQ", "SEQ"), ("GRIMES", "GRIMES"), ("CARVER", "CARVER"), ("CRABEL", "CRABEL"),
                     ("THARP", "THARP"), ("AVWAP", "AVWAP"), ("OWN_rev", "OWN"), ("CONNORS", "DAILY"), ("DAVEY", "DAILY"),
                     ("GIOT", "DAILY")):
        if setup.startswith(pre):
            return fam
    if setup.startswith("BULK_flag") or setup.startswith("BULK_HTflag") or setup.startswith("BULK_Vtop"):
        return "BULKC"
    if setup.startswith("BULK_"):
        return "BULKH"
    raise ValueError(setup)


def load(block, cols):
    parts = []
    for y in YEARS:
        d = pd.read_parquet(os.path.join(MM, "out", "full", block, f"{y}.parquet"), columns=["date", "minute", "t"] + cols)
        parts.append(d)
    d = pd.concat(parts, ignore_index=True); d["date"] = d["date"].astype(str)
    return d


# ---------------- data
W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
base = load("base", ["B_minutes_to_close", "B_gap_bp", "B_ffill"])
F = base.copy()
for blk in ("L1", "L2", "L3a", "L4"):
    cols = [c for c in FIXED if c.startswith(blk + "_") and (blk != "L3a" or c.startswith("L3a_"))]
    if blk == "L2":
        cols = cols + TOUCH
    d = load(blk, cols)
    assert (d["date"].values == F["date"].values).all() and (d["minute"].values == F["minute"].values).all()
    F = pd.concat([F, d[cols]], axis=1)
F["key"] = list(zip(F["date"].values, F["minute"].values.astype(int)))
r569 = F[F.minute == 569].set_index("date")
w1b = pd.concat([pd.read_parquet(os.path.join(MM, "antigravity_replay", "wave1b_v1", f"{y}.parquet"),
                                 columns=["date", "minute"] + [c for c in HMM_BASE_COLS if c.startswith("AFML_")]) for y in YEARS])
w1b["date"] = w1b["date"].astype(str)
r569 = r569.join(w1b[w1b.minute == 569].drop(columns="minute").set_index("date"))
DAY569 = r569[list(HMM_BASE_COLS)]
P(f"loaded {len(F):,} matrix rows, {len(FIXED)} fixed columns ({time.time() - T0:.0f}s)")
day_of = {d: i for i, d in enumerate(W.dates)}
year_bounds = {}
for yi, y in enumerate(YEARS):
    idx = np.where(W.yr == y)[0]
    year_bounds[yi] = (int(idx[0]), int(idx[-1]))
SPLITS, PATHS = build_k8_paths()


# ---------------- model
def prep(Xtr, Xte):
    med = np.nanmedian(Xtr, axis=0); med = np.where(np.isfinite(med), med, 0.0)
    a = np.where(np.isnan(Xtr), med, Xtr); b = np.where(np.isnan(Xte), med, Xte)
    mu, sd = a.mean(0), a.std(0); sd = np.where(sd > 1e-12, sd, 1.0)
    return (a - mu) / sd, (b - mu) / sd


def fit_predict(Xtr, ytr, wtr, Xte, seed):
    Ztr, Zte = prep(Xtr, Xte)
    lr = LogisticRegression(C=0.1, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=1000, n_estimators=200, learning_rate=0.05, subsample=0.8,
                            subsample_freq=1, colsample_bytree=0.8, reg_lambda=10.0, random_state=seed, verbose=-1)
    gb.fit(Ztr, ytr, sample_weight=wtr)
    return 0.5 * (lr.predict_proba(Zte)[:, 1] + gb.predict_proba(Zte)[:, 1])


def hmm_feats(dates_ev, fit_years, seed):
    yrs = np.array([d[:4] for d in DAY569.index])
    X = DAY569.values.astype(float)
    ok = np.isin(yrs, list(fit_years)) & np.isfinite(X).all(1)
    h = CausalStickyHMM(n_states=3, sticky_kappa=10.0, n_iter=25, seed=seed).fit(X[ok])
    Xf = np.where(np.isfinite(X), X, np.nanmedian(X[ok], axis=0))
    p, ent = h.filter_causal(Xf)
    tab = pd.DataFrame(np.column_stack([p, ent]), index=DAY569.index)
    return tab.reindex(dates_ev).values


def cpcv(name, X, y, dates, day_idx, g0, g1, seed=42):
    """returns averaged out-of-sample prediction per event (mean of its 7 path predictions) and the in-sample AUC."""
    yrs = np.array([d[:4] for d in dates])
    preds = np.full((len(y), len(SPLITS)), np.nan)
    for s_i, sp in enumerate(SPLITS):
        tr, te, _ = calendar_year_cpcv_masks(yrs, day_idx, day_idx, sp, year_bounds)
        fit_years = sorted(set(yrs[tr]))
        H = hmm_feats(dates, fit_years, seed + s_i)
        Xa = np.column_stack([X, H])
        w, _ = compute_uniqueness_weights(g0[tr], g1[tr], np.ones(int(tr.sum())))
        preds[te, s_i] = fit_predict(Xa[tr], y[tr], w, Xa[te], seed + s_i)
    p_oos = np.nanmean(preds, axis=1)
    assert np.isfinite(p_oos).all() and (np.isfinite(preds).sum(1) == 7).all(), "every event needs its 7 out-of-sample predictions"
    H = hmm_feats(dates, YEARS, seed)
    Xa = np.column_stack([X, H])
    w, _ = compute_uniqueness_weights(g0, g1, np.ones(len(y)))
    p_in = fit_predict(Xa, y, w, Xa, seed)
    return p_oos, roc_auc_score(y, p_in)


def judge(name, y, p, dates, level=0.95, n_boot=2000, seed=7):
    auc = roc_auc_score(y, p)
    days = np.array(dates); ud, inv = np.unique(days, return_inverse=True)
    order = np.argsort(inv, kind="stable"); starts = np.searchsorted(inv[order], np.arange(len(ud)))
    ends = np.r_[starts[1:], len(inv)]
    rng = np.random.default_rng(seed); boots = []
    for _ in range(n_boot):
        pick = rng.integers(0, len(ud), len(ud))
        idx = np.concatenate([order[starts[k]:ends[k]] for k in pick])
        if len(np.unique(y[idx])) == 2:
            boots.append(roc_auc_score(y[idx], p[idx]))
    lo, hi = np.percentile(boots, [100 * (1 - level) / 2, 100 * (1 + level) / 2])
    yrs = np.array([d[:4] for d in dates])
    per_year = {yy: round(float(roc_auc_score(y[yrs == yy], p[yrs == yy])), 4) for yy in YEARS if len(np.unique(y[yrs == yy])) == 2}
    n_up = sum(v > 0.5 for v in per_year.values())
    passed = bool(auc >= 0.53 and lo > 0.5 and n_up >= 6)
    return dict(candidate=name, n=int(len(y)), base_rate=round(float(y.mean()), 4), auc_oos=round(float(auc), 4),
                ci=[round(float(lo), 4), round(float(hi), 4)], ci_level=level, years_above_half=n_up, auc_by_year=per_year, PASS=passed)


RESULTS = []
early = set(NYSE_EARLY_CLOSES)


def fixed_rows(rows):
    """C2 / C3 decision rows: 599, 689, 779, 869 on full sessions; 599, 689 on early closes; skip halted m or m+1."""
    keyset = set(F["key"])
    ff = set(zip(F.loc[F.B_ffill == 1, "date"], F.loc[F.B_ffill == 1, "minute"].astype(int)))
    out = []
    for t in range(W.start_idx, W.n):
        d = str(W.dates[t])
        if not W.is_full_day[t] or t == 0:
            continue
        rws = [599, 689] if d in early else rows
        for m in rws:
            if (d, m) in keyset and (d, m) not in ff and (d, m + 1) not in ff:
                out.append((t, d, m))
    return out


# ---------------- C2 and C3
if "C2" in ONLY or "C3" in ONLY:
    rows = fixed_rows([599, 689, 779, 869]); Fi = F.set_index("key")
    recs = []
    for t, d, m in rows:
        pi = int(W.panel_idx[t]); o, h, l = W.m_open[pi], W.m_high[pi], W.m_low[pi]
        flat = 777 if d in early else 957; k = m + 1 - 570
        ent = float(o[k]); ex = float(o[flat + 1 - 570])
        c2_l = ((ex - ent) - 0.029) / ent; c2_s = ((ent - ex) - 0.029) / ent
        kk = min(k + 60, flat + 1 - 570)
        rng_ = (float(np.max(h[k:kk])) - float(np.min(l[k:kk]))) / ent
        recs.append(dict(day_idx=t, date=d, minute=m, c2_long=c2_l, c2_short=c2_s, rng=rng_, flat=flat))
    E2 = pd.DataFrame(recs)
    X2 = Fi.loc[list(zip(E2.date, E2.minute)), FIXED].values.astype(float)
    g0 = E2.day_idx.values * 1000 + E2.minute.values + 1
    if "C2" in ONLY:
        g1 = E2.day_idx.values * 1000 + E2.flat.values + 1
        for side, col in (("long", "c2_long"), ("short", "c2_short")):
            y = (E2[col].values > 0).astype(int)
            p, auc_in = cpcv(f"C2_{side}", X2, y, E2.date.values, E2.day_idx.values, g0, g1)
            r = judge(f"C2_{side}", y, p, E2.date.values, level=0.975); r["auc_in_sample"] = round(float(auc_in), 4)
            RESULTS.append(r); P(json.dumps(r))
            pd.DataFrame(dict(date=E2.date, minute=E2.minute, y=y, p_oos=p)).to_parquet(os.path.join(OUT, f"stage3_C2_{side}_oos_v1.parquet"))
    if "C3" in ONLY:
        E3 = E2.copy(); E3["med_prev60"] = E3.groupby("minute")["rng"].transform(lambda s: s.shift(1).rolling(60, min_periods=60).median())
        keep = E3.med_prev60.notna().values
        E3 = E3[keep].reset_index(drop=True); X3 = X2[keep]
        y = (E3.rng.values > E3.med_prev60.values).astype(int)
        g0c = E3.day_idx.values * 1000 + E3.minute.values + 1; g1c = g0c + 60
        p, auc_in = cpcv("C3_range", X3, y, E3.date.values, E3.day_idx.values, g0c, g1c)
        r = judge("C3_range", y, p, E3.date.values); r["auc_in_sample"] = round(float(auc_in), 4)
        RESULTS.append(r); P(json.dumps(r))
        pd.DataFrame(dict(date=E3.date, minute=E3.minute, y=y, p_oos=p)).to_parquet(os.path.join(OUT, "stage3_C3_oos_v1.parquet"))

# ---------------- C1
if "C1" in ONLY:
    dirs = pd.read_csv(os.path.join(MM, "L4S_SETUP_DIRECTIONS_v1.csv"))
    L4s = load("L4s", list(dirs.column))
    ends = {"15m": set(range(14, 390, 15)), "1h": set(list(range(59, 360, 60)) + [389]), "4h": {239, 389}, "daily": {389}}
    vix_daily = {"CONNORS_R5", "GIOT_VIX90"}
    ev = []
    tt = L4s["t"].values
    for _, r in dirs.iterrows():
        a = L4s[r.column].values
        if r.setup in vix_daily:
            hit = (a == 0) & (tt == -1)
        else:
            hit = (a == 0) & np.isin(tt, list(ends[r.tf]))
        for i in np.where(hit)[0]:
            ev.append((L4s.date.values[i], int(tt[i]), int(r.dir), family(r.setup)))
    tt_f = F["t"].values
    for c in TOUCH:
        a = F[c].values
        for i in np.where(np.isfinite(a) & (a != 0))[0]:
            ev.append((F.date.values[i], int(tt_f[i]), int(np.sign(a[i])), "L2SW" if c.startswith("L2_sw") else "L2DAY"))
    EV = pd.DataFrame(ev, columns=["date", "t_event", "dir", "family"])
    P(f"C1 raw events {len(EV):,} ({time.time() - T0:.0f}s); building labels (stride 1, SL = TP = 1.0)")
    LB = build_stage2_triple_barrier_events(W, base.assign(minute=base.minute.astype(np.int16)), stride=1, horizon_min=60, k_sl=1.0, k_tp=1.0)
    LB["t"] = LB.minute.astype(int) - 570
    lab_days = sorted(set(LB.date))
    first_t = LB.groupby("date").t.min().to_dict(); last_t = LB.groupby("date").t.max().to_dict()
    lab_key = set(zip(LB.date, LB.t))
    nxt = dict(zip(lab_days[:-1], lab_days[1:]))
    dd, tdec = [], []
    for d, te in zip(EV.date.values, EV.t_event.values):
        if d in first_t and te <= last_t[d]:
            t = max(te, first_t[d])
            while t <= last_t[d] and (d, t) not in lab_key:
                t += 1
            if t <= last_t[d]:
                dd.append(d); tdec.append(t); continue
        n = nxt.get(d) if d in first_t else next((x for x in lab_days if x > d), None)
        dd.append(n); tdec.append(first_t.get(n) if n else None)
    EV["date_dec"], EV["t_dec"] = dd, tdec
    EV = EV.dropna(subset=["date_dec", "t_dec"]); EV["t_dec"] = EV.t_dec.astype(int)
    flags = pd.get_dummies(EV.family).reindex(columns=FAMILIES, fill_value=0).astype(int)
    EV = pd.concat([EV[["date_dec", "t_dec", "dir"]], flags], axis=1).groupby(["date_dec", "t_dec", "dir"], as_index=False).max()
    LBi = LB.set_index(["date", "t"])
    lab = LBi.loc[list(zip(EV.date_dec, EV.t_dec))]
    EV["net"] = np.where(EV.dir > 0, lab.long_net_ret.values, lab.short_net_ret.values)
    EV["exit_min"] = np.where(EV.dir > 0, lab.long_exit_min.values, lab.short_exit_min.values)
    EV["day_idx"] = lab.day_idx.values
    y = (EV.net.values > 0).astype(int)
    Fi = F.set_index("key")
    X1 = np.column_stack([Fi.loc[list(zip(EV.date_dec, EV.t_dec + 570)), FIXED].values.astype(float), EV.dir.values, EV[FAMILIES].values])
    g0 = EV.day_idx.values * 1000 + EV.t_dec.values + 571; g1 = EV.day_idx.values * 1000 + EV.exit_min.values
    P(f"C1 samples {len(EV):,} (base rate {y.mean():.3f}); fitting 28 splits")
    p, auc_in = cpcv("C1_events", X1, y, EV.date_dec.values, EV.day_idx.values, g0, g1)
    r = judge("C1_events", y, p, EV.date_dec.values); r["auc_in_sample"] = round(float(auc_in), 4)
    RESULTS.append(r); P(json.dumps(r))
    pd.DataFrame(dict(date=EV.date_dec, t=EV.t_dec, dir=EV.dir, y=y, p_oos=p)).to_parquet(os.path.join(OUT, "stage3_C1_oos_v1.parquet"))

with open(os.path.join(OUT, "stage3_fastgate_summary_v1.json"), "w") as fh:
    json.dump(dict(results=RESULTS, elapsed_s=round(time.time() - T0, 1)), fh, indent=2)
P(f"done in {time.time() - T0:.0f}s")
