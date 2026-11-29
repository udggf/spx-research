"""Stage 3 C1b FAST GATE: model-led confirmation (PREREG_STAGE3_C1b_DRAFT_v1.md; owner approval 23 Nov 2026: option A, W = 3,
sections 3-7 approved). Out-of-sample AUC only: no replay, no P&L.

- Triggers = C1's triggers minus the 15 kit Nison and 2 kit sequence setups (option A). Context = the 41 CX inputs (section 3),
  computed at the decision row and aligned to the trade direction s.
- C1b-base = C1 inputs on the C1b events. C1b = C1b-base + CX. Model, label, CPCV, HMM, weights and judge are copied verbatim
  from stage3_fastgate_v1.py; fit_explain() fits the same two members and also returns per-input contributions.
- Q1: judge(C1b) PASS. Q2: paired AUC(C1b) - AUC(C1b-base): 95% day-block interval excludes 0 AND positive in >= 5 / 8 years.
- Explanation logging (section 6): mean contributions over each event's 7 out-of-sample predictions, family sums, top 5 inputs,
  per-split coefficients / gain, per-split models + a fresh-process load test.

python -I stage3_C1b_fastgate_v1.py <mm dir> <out dir>
"""
import json
import os
import pickle
import subprocess
import sys
import time

import numpy as np
import pandas as pd

MM, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES, build_stage2_triple_barrier_events  # noqa: E402
from antigravity_replay.a100_run_wave1 import HMM_BASE_COLS, build_k8_paths, calendar_year_cpcv_masks  # noqa: E402
from antigravity_replay.a100_topdown_trainer import CausalStickyHMM, compute_uniqueness_weights  # noqa: E402
from antigravity_replay.market_data import load_market_world  # noqa: E402
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

np.seterr(all="ignore")
os.makedirs(os.path.join(OUT, "split_models"), exist_ok=True)
T0 = time.time()
P = lambda *a: print(*a, flush=True)  # noqa: E731
YEARS = [str(y) for y in range(2016, 2024)]

# ---------------- C1 definitions (verbatim from stage3_fastgate_v1.py)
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
FAMILIES_C1 = ["NISON", "SEQ", "BULKH", "BULKC", "GRIMES", "CARVER", "CRABEL", "THARP", "AVWAP", "OWN", "DAILY", "L2DAY", "L2SW"]
FAMILIES = [f for f in FAMILIES_C1 if f not in ("NISON", "SEQ")]  # option A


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


# ---------------- CX definitions (prereg section 3)
TFS = ("1m", "15m", "1h", "4h", "daily")
NISON_DIR = {"HAM": 1, "HM": -1, "HMp": -1, "BE": 1, "SE": -1, "DCC": -1, "PRC": 1, "MS": 1, "ES": -1, "DJS_T": -1, "DJS_B": 1,
             "SS": -1, "IH": 1, "IHp": 1, "HAR_B": 1, "HAR_S": -1, "HX_B": 1, "HX_S": -1, "TWT": -1, "TWB": 1, "BH_B": 1, "BH_S": -1,
             "UG2C": -1, "3BC": -1, "3WS": 1, "CA_B": 1, "CA_S": -1, "RW": 1, "FW": -1, "R3M": 1, "F3M": -1, "SL_B": 1, "SL_S": -1,
             "DJ_N": -1, "DJ_S": 1, "LLD": 0, "GD": -1, "DD": 1, "TS_T": -1, "TS_B": 1, "x_3WSsym": 1}  # nison_patterns.CODES
SEQ_DIR = {"SV": 1, "TV": -1, "ST": 1, "STx": -1, "DT": -1, "DTx": 1, "WVm": -1, "WVp": 1, "SOTmh": -1, "SOTml": -1, "SOTph": 1,
           "SOTpl": 1}  # sequences_v2.CODES (WV- = WVm, SOT+h = SOTph ...)
CONTRACT = ["NR4", "NR7", "ID", "IDNR4", "2NR", "3NR", "4NR", "8NR"]
WIDEST = ["WS4", "WS7"]
SEQ_GROUPS = {"short": ("1m", "15m"), "long": ("1h", "4h", "daily")}
WIN = 2  # age <= 2 = fired on one of the last 3 completed bars of its own timeframe (owner D2)
CX = ([f"CX_trend_{t}" for t in TFS] + [f"CX_ruleA_{t}" for t in TFS[1:]] + ["CX_room_atr", "CX_backing_atr", "CX_volbar_15m", "CX_volbar_1h"]
      + [f"CX_candle_{k}_{t}" for t in TFS for k in ("agree", "against")]
      + [f"CX_seq_{k}_{g}" for g in ("short", "long") for k in ("agree", "against")]
      + [f"CX_seqconf_{k}_{g}" for g in ("short", "long") for k in ("agree", "against")]
      + ["CX_contract", "CX_widest", "CX_rsi_1m", "CX_rsi_4h", "CX_vwapz", "CX_cmf_1m", "CX_cmf_4h", "CX_weis_1m", "CX_above200",
         "CX_cumrsi2"])
assert len(CX) == 41
FAMCSV = pd.read_csv(os.path.join(MM, "STAGE3_INPUT_FAMILIES_v1.csv"))
COLS_BASE = FIXED + ["dir"] + [f"FAM_{f}" for f in FAMILIES] + ["HMM_P0", "HMM_P1", "HMM_P2", "HMM_H"]
COLS_C1B = FIXED + ["dir"] + [f"FAM_{f}" for f in FAMILIES] + CX + ["HMM_P0", "HMM_P1", "HMM_P2", "HMM_H"]
assert COLS_BASE == list(FAMCSV[FAMCSV.candidate == "C1b_base_optA"].sort_values("position").input), "input order differs from the CSV"
assert COLS_C1B == list(FAMCSV[FAMCSV.candidate == "C1b_optA"].sort_values("position").input), "input order differs from the CSV"
FAM_OF = {r.input: r.family for r in FAMCSV[FAMCSV.candidate == "C1b_optA"].itertuples()}
FAMS12 = ["trigger", "time", "trend", "location", "participation", "candles", "volume_sequences", "contraction", "momentum", "flow",
          "daily", "volatility_regime"]
assert set(FAM_OF.values()) == set(FAMS12)


def load(block, cols):
    parts = []
    for y in YEARS:
        d = pd.read_parquet(os.path.join(MM, "out", "full", block, f"{y}.parquet"), columns=["date", "minute", "t"] + cols)
        parts.append(d)
    d = pd.concat(parts, ignore_index=True); d["date"] = d["date"].astype(str)
    return d


# ---------------- data (verbatim from stage3_fastgate_v1.py, plus B_open / B_close for CX_volbar)
W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
base = load("base", ["B_minutes_to_close", "B_gap_bp", "B_ffill", "B_open", "B_close"])
F = base.drop(columns=["B_open", "B_close"]).copy()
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
P(f"loaded {len(F):,} matrix rows ({time.time() - T0:.0f}s)")
year_bounds = {}
for yi, y in enumerate(YEARS):
    idx = np.where(W.yr == y)[0]
    year_bounds[yi] = (int(idx[0]), int(idx[-1]))
SPLITS, PATHS = build_k8_paths()
early = set(NYSE_EARLY_CLOSES)


# ---------------- model (prep / hmm_feats / judge verbatim; fit_explain = fit_predict + contributions)
def prep_stats(Xtr):
    med = np.nanmedian(Xtr, axis=0); med = np.where(np.isfinite(med), med, 0.0)
    a = np.where(np.isnan(Xtr), med, Xtr)
    mu, sd = a.mean(0), a.std(0); sd = np.where(sd > 1e-12, sd, 1.0)
    return med, mu, sd


def apply_prep(X, med, mu, sd):
    return (np.where(np.isnan(X), med, X) - mu) / sd


def logit(p):
    return np.log(p / (1.0 - p))


def fit_explain(Xtr, ytr, wtr, Xte, seed):
    med, mu, sd = prep_stats(Xtr)
    Ztr, Zte = apply_prep(Xtr, med, mu, sd), apply_prep(Xte, med, mu, sd)
    lr = LogisticRegression(C=0.1, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=1000, n_estimators=200, learning_rate=0.05, subsample=0.8,
                            subsample_freq=1, colsample_bytree=0.8, reg_lambda=10.0, random_state=seed, verbose=-1)
    gb.fit(Ztr, ytr, sample_weight=wtr)
    p_lr, p_gb = lr.predict_proba(Zte)[:, 1], gb.predict_proba(Zte)[:, 1]
    c_lr = Zte * lr.coef_[0]
    cg = gb.booster_.predict(Zte, pred_contrib=True)
    assert np.allclose(c_lr.sum(1) + lr.intercept_[0], logit(p_lr), atol=1e-5), "logistic contributions do not add up"
    assert np.allclose(cg.sum(1), logit(p_gb), atol=1e-5), "LightGBM contributions do not add up"
    return dict(p=0.5 * (p_lr + p_gb), p_lr=p_lr, p_gb=p_gb, c_lr=c_lr, c_gb=cg[:, :-1], b_gb=cg[:, -1], b_lr=float(lr.intercept_[0]),
                model=dict(med=med, mu=mu, sd=sd, lr=lr, gb=gb), coef=lr.coef_[0].copy(),
                gain=gb.booster_.feature_importance(importance_type="gain").astype(float))


def hmm_feats(dates_ev, fit_years, seed):
    yrs = np.array([d[:4] for d in DAY569.index])
    X = DAY569.values.astype(float)
    ok = np.isin(yrs, list(fit_years)) & np.isfinite(X).all(1)
    h = CausalStickyHMM(n_states=3, sticky_kappa=10.0, n_iter=25, seed=seed).fit(X[ok])
    Xf = np.where(np.isfinite(X), X, np.nanmedian(X[ok], axis=0))
    p, ent = h.filter_causal(Xf)
    tab = pd.DataFrame(np.column_stack([p, ent]), index=DAY569.index)
    return tab.reindex(dates_ev).values


def day_blocks(dates):
    ud, inv = np.unique(np.array(dates), return_inverse=True)
    order = np.argsort(inv, kind="stable"); starts = np.searchsorted(inv[order], np.arange(len(ud)))
    ends = np.r_[starts[1:], len(inv)]
    return ud, order, starts, ends


def judge(name, y, p, dates, level=0.95, n_boot=2000, seed=7):
    auc = roc_auc_score(y, p)
    ud, order, starts, ends = day_blocks(dates)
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


def cpcv_explain(name, X, y, dates, day_idx, g0, g1, cols, seed=42):
    """cpcv() of stage3_fastgate_v1.py (same splits, HMM, weights, seeds) + mean per-input contributions over the 7 out-of-sample
    predictions of each event, per-split coefficients / gain and per-split models."""
    yrs = np.array([d[:4] for d in dates]); n, k = len(y), len(cols)
    preds = np.full((n, len(SPLITS)), np.nan)
    s_plr, s_pgb, s_blr, s_bgb = np.zeros(n), np.zeros(n), np.zeros(n), np.zeros(n)
    s_clr, s_cgb = np.zeros((n, k)), np.zeros((n, k))
    wrows = []
    for s_i, sp in enumerate(SPLITS):
        tr, te, _ = calendar_year_cpcv_masks(yrs, day_idx, day_idx, sp, year_bounds)
        fit_years = sorted(set(yrs[tr]))
        H = hmm_feats(dates, fit_years, seed + s_i)
        Xa = np.column_stack([X, H])
        w, _ = compute_uniqueness_weights(g0[tr], g1[tr], np.ones(int(tr.sum())))
        r = fit_explain(Xa[tr], y[tr], w, Xa[te], seed + s_i)
        preds[te, s_i] = r["p"]
        s_plr[te] += r["p_lr"]; s_pgb[te] += r["p_gb"]; s_blr[te] += r["b_lr"]; s_bgb[te] += r["b_gb"]
        s_clr[te] += r["c_lr"]; s_cgb[te] += r["c_gb"]
        for j, c in enumerate(cols):
            wrows.append(dict(candidate=name, split=s_i, test_years="+".join(YEARS[i] for i in sp), input=c, family=FAM_OF[c],
                              lr_coef=float(r["coef"][j]), lgbm_gain=float(r["gain"][j])))
        te_idx = np.where(te)[0][:50]
        with open(os.path.join(OUT, "split_models", f"{name}_split{s_i:02d}.pkl"), "wb") as fh:
            pickle.dump(dict(cols=cols, **r["model"], X_sample=Xa[te_idx], p_sample=preds[te_idx, s_i]), fh)
    p_oos = np.nanmean(preds, axis=1)
    cnt = np.isfinite(preds).sum(1)
    assert np.isfinite(p_oos).all() and (cnt == 7).all(), "every event needs its 7 out-of-sample predictions"
    H = hmm_feats(dates, YEARS, seed)
    Xa = np.column_stack([X, H])
    w, _ = compute_uniqueness_weights(g0, g1, np.ones(len(y)))
    p_in = fit_explain(Xa, y, w, Xa, seed)["p"]
    ex = dict(p_lr=s_plr / 7, p_gb=s_pgb / 7, b_lr=s_blr / 7, b_gb=s_bgb / 7, c_lr=s_clr / 7, c_gb=s_cgb / 7)
    return p_oos, roc_auc_score(y, p_in), ex, pd.DataFrame(wrows)


# ---------------- C1b events (C1 code verbatim, kit NISON / SEQ setups removed = option A)
dirs_all = pd.read_csv(os.path.join(MM, "L4S_SETUP_DIRECTIONS_v1.csv"))
dirs = dirs_all[~dirs_all.setup.str.startswith(("NISON", "SEQ"))].reset_index(drop=True)
P(f"triggers: {len(dirs)} kit setups (removed {len(dirs_all) - len(dirs)} NISON / SEQ) + {len(TOUCH)} level-test columns")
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
P(f"C1b raw events {len(EV):,} ({time.time() - T0:.0f}s); building labels (stride 1, SL = TP = 1.0)")
LB = build_stage2_triple_barrier_events(W, base.drop(columns=["B_open", "B_close"]).assign(minute=base.minute.astype(np.int16)),
                                        stride=1, horizon_min=60, k_sl=1.0, k_tp=1.0)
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
    n_ = nxt.get(d) if d in first_t else next((x for x in lab_days if x > d), None)
    dd.append(n_); tdec.append(first_t.get(n_) if n_ else None)
EV["date_dec"], EV["t_dec"] = dd, tdec
EV = EV.dropna(subset=["date_dec", "t_dec"]); EV["t_dec"] = EV.t_dec.astype(int)
flags = pd.get_dummies(EV.family).reindex(columns=FAMILIES, fill_value=0).astype(int)
EV = pd.concat([EV[["date_dec", "t_dec", "dir"]], flags], axis=1).groupby(["date_dec", "t_dec", "dir"], as_index=False).max()
LBi = LB.set_index(["date", "t"])
lab = LBi.loc[list(zip(EV.date_dec, EV.t_dec))]
EV["net"] = np.where(EV.dir > 0, lab.long_net_ret.values, lab.short_net_ret.values)
EV["exit_min"] = np.where(EV.dir > 0, lab.long_exit_min.values, lab.short_exit_min.values)
EV["day_idx"] = lab.day_idx.values
EV = EV.reset_index(drop=True)
y = (EV.net.values > 0).astype(int)
s = EV.dir.values.astype(float)
P(f"C1b samples {len(EV):,} (base rate {y.mean():.3f})")

# ---------------- CX block at the decision rows (inputs only)
keys = pd.DataFrame(dict(date=EV.date_dec.values, minute=(EV.t_dec.values + 570).astype(np.int16))).drop_duplicates()


def ctx(path_fmt, cols):
    parts = []
    for yy in YEARS:
        d = pd.read_parquet(path_fmt.format(y=yy), columns=["date", "minute"] + cols)
        d["date"] = d["date"].astype(str); d["minute"] = d["minute"].astype(np.int16)
        parts.append(d.merge(keys[keys.date.str.startswith(yy)], on=["date", "minute"], how="inner"))
    return pd.concat(parts, ignore_index=True)


l3b_cols = [f"L3b_{c}_{tf}_age" for c in NISON_DIR for tf in TFS]
l3c_cols = ([f"L3c_{c}_{tf}_{k}" for c in SEQ_DIR for tf in TFS for k in ("age", "c_age", "x_age")]
            + [f"L3c_{c}_{tf}_age" for c in CONTRACT + WIDEST for tf in ("15m", "1h")])
lvl_cols = [f"L2_{x}_d_bp" for x in DAY_LV] + [f"L2_sw{tf}_{u}1_d_bp" for tf in ("15m", "1h", "4h", "daily") for u in ("up", "dn")]
blocks = [
    (f"{MM}/out/full/L1/{{y}}.parquet", [f"L1_state_{t}" for t in TFS] + [f"L1_ruleA_{t}" for t in TFS[1:]] + ["L1_atr_bp_daily"]),
    (f"{MM}/out/full/L2/{{y}}.parquet", lvl_cols),
    (f"{MM}/out/full/L3a/{{y}}.parquet", ["L3a_rvol_15m", "L3a_rvol_1h"]),
    (f"{MM}/out/full/L3b/{{y}}.parquet", l3b_cols),
    (f"{MM}/out/full/L3c/{{y}}.parquet", l3c_cols),
    (f"{MM}/out/full/L4/{{y}}.parquet", ["L4_B_above200_prev", "L4_B_cumrsi2_prev"]),
    (f"{MM}/antigravity_replay/wave1b_v1/{{y}}.parquet", ["L3d_rsi14_1m", "L3d_vwap_z_1m", "L3e_cmf20_1m", "L3e_weis_wave_dir_1m"]),
    (f"{MM}/antigravity_replay/wave1b_extra_v1/{{y}}.parquet", ["L3d_rsi14_4h", "L3e_cmf20_4h"]),
]
C = keys.copy()
for pf, cols in blocks:
    C = C.merge(ctx(pf, cols), on=["date", "minute"], how="left", validate="one_to_one")
C = pd.DataFrame(dict(date=EV.date_dec.values, minute=(EV.t_dec.values + 570).astype(np.int16))).merge(
    C, on=["date", "minute"], how="left", validate="many_to_one")
assert len(C) == len(EV)
P(f"context columns gathered ({time.time() - T0:.0f}s)")

cx = {}
z = lambda a: np.nan_to_num(np.asarray(a, dtype=float), nan=0.0)  # noqa: E731  missing -> 0 (prereg section 3)
for t in TFS:
    cx[f"CX_trend_{t}"] = s * z(C[f"L1_state_{t}"])
for t in TFS[1:]:
    cx[f"CX_ruleA_{t}"] = s * z(C[f"L1_ruleA_{t}"])
# room / backing: d > 0 = level below price; distances in hourly-ATR units; none or missing ATR -> 5; cap [0, 5]
Dm = C[lvl_cols].values.astype(float)
above = np.where(Dm <= 0, -Dm, np.inf); below = np.where(Dm >= 0, Dm, np.inf)
ma, mb = np.nanmin(np.where(np.isnan(above), np.inf, above), 1), np.nanmin(np.where(np.isnan(below), np.inf, below), 1)
Hbp = C["L1_atr_bp_daily"].values.astype(float) * np.sqrt(60.0 / 390.0)
ok_h = np.isfinite(Hbp) & (Hbp > 0)
room = np.where(s > 0, ma, mb) / np.where(ok_h, Hbp, np.nan); back = np.where(s > 0, mb, ma) / np.where(ok_h, Hbp, np.nan)
cx["CX_room_atr"] = np.clip(np.where(np.isfinite(room), room, 5.0), 0, 5)
cx["CX_backing_atr"] = np.clip(np.where(np.isfinite(back), back, 5.0), 0, 5)
# last completed 15m / 1h bar direction x relative volume
Bo = base.assign(minute=base.minute.astype(int)).set_index(["date", "minute"])[["B_open", "B_close"]]
tdec = EV.t_dec.values.astype(int); ddec = EV.date_dec.values


def bar_dir(starts, ends_):
    ok = ends_ >= 0
    o = Bo.reindex(list(zip(ddec, (np.where(ok, starts, 0) + 570).astype(int)))).B_open.values
    c = Bo.reindex(list(zip(ddec, (np.where(ok, ends_, 0) + 570).astype(int)))).B_close.values
    return np.where(ok, np.sign(z(c - o)), 0.0)


e15 = ((tdec + 1) // 15) * 15 - 1
d15 = bar_dir(e15 - 14, np.where(e15 >= 14, e15, -1))
H_ENDS = np.array([59, 119, 179, 239, 299, 359, 389])
e1h = np.array([H_ENDS[H_ENDS <= t].max() if (H_ENDS <= t).any() else -1 for t in tdec])
s1h = np.array([0 if e < 0 or e == 59 else (H_ENDS[H_ENDS < e].max() + 1) for e in e1h])
d1h = bar_dir(s1h, e1h)
cx["CX_volbar_15m"] = s * d15 * np.minimum(z(C["L3a_rvol_15m"]), 5.0)
cx["CX_volbar_1h"] = s * d1h * np.minimum(z(C["L3a_rvol_1h"]), 5.0)
# candles (L3b): count of codes fired within the window, by book direction
fired = lambda col: (C[col].values.astype(float) <= WIN)  # noqa: E731  NaN -> False
for t in TFS:
    up = sum(fired(f"L3b_{c}_{t}_age").astype(int) for c, dv in NISON_DIR.items() if dv > 0)
    dn = sum(fired(f"L3b_{c}_{t}_age").astype(int) for c, dv in NISON_DIR.items() if dv < 0)
    cx[f"CX_candle_agree_{t}"] = np.where(s > 0, up, dn).astype(float)
    cx[f"CX_candle_against_{t}"] = np.where(s > 0, dn, up).astype(float)
# volume sequences (L3c): events (climax failure counted with its direction flipped) and confirmations
for g, tfg in SEQ_GROUPS.items():
    eu = ed = cu = cd = 0
    for t in tfg:
        for c, dv in SEQ_DIR.items():
            e_ = fired(f"L3c_{c}_{t}_age").astype(int); x_ = fired(f"L3c_{c}_{t}_x_age").astype(int)
            k_ = fired(f"L3c_{c}_{t}_c_age").astype(int)
            if dv > 0:
                eu = eu + e_; ed = ed + x_; cu = cu + k_
            else:
                ed = ed + e_; eu = eu + x_; cd = cd + k_
    cx[f"CX_seq_agree_{g}"] = np.where(s > 0, eu, ed).astype(float); cx[f"CX_seq_against_{g}"] = np.where(s > 0, ed, eu).astype(float)
    cx[f"CX_seqconf_agree_{g}"] = np.where(s > 0, cu, cd).astype(float)
    cx[f"CX_seqconf_against_{g}"] = np.where(s > 0, cd, cu).astype(float)
at0 = lambda col: (C[col].values.astype(float) == 0)  # noqa: E731
cx["CX_contract"] = sum(at0(f"L3c_{c}_{t}_age").astype(int) for c in CONTRACT for t in ("15m", "1h")).astype(float)
cx["CX_widest"] = sum(at0(f"L3c_{c}_{t}_age").astype(int) for c in WIDEST for t in ("15m", "1h")).astype(float)
cx["CX_rsi_1m"] = s * z((C["L3d_rsi14_1m"].values - 50.0) / 50.0)
cx["CX_rsi_4h"] = s * z((C["L3d_rsi14_4h"].values - 50.0) / 50.0)
cx["CX_vwapz"] = s * z(C["L3d_vwap_z_1m"])
cx["CX_cmf_1m"] = s * z(C["L3e_cmf20_1m"]); cx["CX_cmf_4h"] = s * z(C["L3e_cmf20_4h"]); cx["CX_weis_1m"] = s * z(C["L3e_weis_wave_dir_1m"])
cx["CX_above200"] = s * z(2.0 * C["L4_B_above200_prev"].values - 1.0)
cx["CX_cumrsi2"] = s * z((C["L4_B_cumrsi2_prev"].values - 100.0) / 100.0)
CXM = np.column_stack([cx[c] for c in CX])
assert np.isfinite(CXM).all()

# ---------------- inputs and the pre-run descriptive check (inputs only, no labels)
Fi = F.set_index("key")
X_fixed = Fi.loc[list(zip(EV.date_dec, EV.t_dec + 570)), FIXED].values.astype(float)
X_base = np.column_stack([X_fixed, EV.dir.values, EV[FAMILIES].values])
X_c1b = np.column_stack([X_base, CXM])
assert X_base.shape[1] == len(COLS_BASE) - 4 and X_c1b.shape[1] == len(COLS_C1B) - 4
dates = EV.date_dec.values; day_idx = EV.day_idx.values
g0 = EV.day_idx.values * 1000 + EV.t_dec.values + 571; g1 = EV.day_idx.values * 1000 + EV.exit_min.values
yrs = np.array([d[:4] for d in dates])
nz = CXM != 0
min_train = np.full(len(CX), np.inf)
for sp in SPLITS:
    tr, _, _ = calendar_year_cpcv_masks(yrs, day_idx, day_idx, sp, year_bounds)
    min_train = np.minimum(min_train, nz[tr].sum(0))
check = {c: dict(nonzero_share=round(float(nz[:, j].mean()), 4), min_train_nonzero=int(min_train[j])) for j, c in enumerate(CX)}
thin = [c for c, v in check.items() if v["min_train_nonzero"] < 1000]
P(f"pre-run check: {len(thin)} CX inputs non-zero in < 1,000 training events (reported, not dropped): {thin}")
pd.DataFrame(dict(date_dec=dates, t_dec=EV.t_dec.values, dir=EV.dir.values, **{f"FAM_{f}": EV[f].values for f in FAMILIES},
                  **{c: cx[c] for c in CX}, net=EV.net.values, exit_min=EV.exit_min.values, day_idx=day_idx, y=y)).to_parquet(
    os.path.join(OUT, "stage3_C1b_events_v1.parquet"), index=False)

# ---------------- fits (same seeds, same splits, same HMM, same weights -> a paired comparison)
P(f"fitting C1b-base ({len(COLS_BASE)} inputs) and C1b ({len(COLS_C1B)} inputs) on 28 splits each ({time.time() - T0:.0f}s)")
p_base, ins_base, ex_base, w_base = cpcv_explain("C1b_base", X_base, y, dates, day_idx, g0, g1, COLS_BASE)
P(f"  C1b-base done ({time.time() - T0:.0f}s)")
p_c1b, ins_c1b, ex_c1b, w_c1b = cpcv_explain("C1b", X_c1b, y, dates, day_idx, g0, g1, COLS_C1B)
P(f"  C1b done ({time.time() - T0:.0f}s)")
pd.concat([w_base, w_c1b], ignore_index=True).to_parquet(os.path.join(OUT, "stage3_C1b_split_weights_v1.parquet"), index=False)

# ---------------- Q1, Q2
r_base = judge("C1b_base", y, p_base, dates); r_base["auc_in_sample"] = round(float(ins_base), 4)
r_c1b = judge("C1b", y, p_c1b, dates); r_c1b["auc_in_sample"] = round(float(ins_c1b), 4)
ud, order, starts, ends_ = day_blocks(dates)
rng = np.random.default_rng(11); diffs = []
for _ in range(2000):
    pick = rng.integers(0, len(ud), len(ud))
    idx = np.concatenate([order[starts[k]:ends_[k]] for k in pick])
    if len(np.unique(y[idx])) == 2:
        diffs.append(roc_auc_score(y[idx], p_c1b[idx]) - roc_auc_score(y[idx], p_base[idx]))
dlo, dhi = np.percentile(diffs, [2.5, 97.5])
d_year = {yy: round(float(roc_auc_score(y[yrs == yy], p_c1b[yrs == yy]) - roc_auc_score(y[yrs == yy], p_base[yrs == yy])), 4) for yy in YEARS}
n_pos = sum(v > 0 for v in d_year.values())
delta = float(roc_auc_score(y, p_c1b) - roc_auc_score(y, p_base))
q2 = dict(delta_auc=round(delta, 4), ci95=[round(float(dlo), 4), round(float(dhi), 4)], delta_by_year=d_year, years_positive=n_pos,
          PASS=bool(dlo > 0 and n_pos >= 5))
Q1, Q2 = r_c1b["PASS"], q2["PASS"]


# ---------------- explanation outputs (section 6) and reported-only diagnostics
def explain_frame(ex, cols, p):
    fam_idx = {f: [j for j, c in enumerate(cols) if FAM_OF[c] == f] for f in FAMS12}
    out = dict(date=dates, t=EV.t_dec.values, dir=EV.dir.values, y=y, p_oos=p, p_lr=ex["p_lr"], p_gb=ex["p_gb"],
               intercept_lr=ex["b_lr"], base_gb=ex["b_gb"])
    for m in ("lr", "gb"):
        Cm = ex[f"c_{m}"]
        for f, js in fam_idx.items():
            out[f"fam_{f}_{m}"] = (Cm[:, js].sum(1) if js else np.zeros(len(y))).astype(np.float32)
        top = np.argsort(-np.abs(Cm), axis=1)[:, :5]
        for r_ in range(5):
            out[f"top5_{m}_col_{r_ + 1}"] = np.array(cols)[top[:, r_]]
            out[f"top5_{m}_val_{r_ + 1}"] = Cm[np.arange(len(y)), top[:, r_]].astype(np.float32)
    return pd.DataFrame(out)


exp_c1b = explain_frame(ex_c1b, COLS_C1B, p_c1b)
exp_c1b["p_oos_base"] = p_base
exp_c1b.to_parquet(os.path.join(OUT, "stage3_C1b_oos_explained_v1.parquet"), index=False)
explain_frame(ex_base, COLS_BASE, p_base).to_parquet(os.path.join(OUT, "stage3_C1b_base_oos_explained_v1.parquet"), index=False)
full = pd.DataFrame({**{f"{c}__lr": ex_c1b["c_lr"][:, j].astype(np.float32) for j, c in enumerate(COLS_C1B)},
                     **{f"{c}__gb": ex_c1b["c_gb"][:, j].astype(np.float32) for j, c in enumerate(COLS_C1B)}})
full.insert(0, "t", EV.t_dec.values); full.insert(0, "date", dates)
full.to_parquet(os.path.join(OUT, "stage3_C1b_contrib_full_v1.parquet"), index=False)


def deciles(p):
    q = pd.qcut(pd.Series(p).rank(method="first"), 10, labels=False)
    g = pd.Series(y).groupby(q).mean()
    return dict(bottom10=round(float(g.iloc[0]), 4), middle=round(float(g.iloc[4:6].mean()), 4), top20=round(float(g.iloc[-2:].mean()), 4),
                top10=round(float(g.iloc[-1]), 4))


fam_mean_abs = {m: {f: round(float(np.abs(exp_c1b[f"fam_{f}_{m}"]).mean()), 5) for f in FAMS12} for m in ("lr", "gb")}

# ---------------- fresh-process load test of one saved split model (prereg section 6)
test_py = (
    "import pickle,sys,numpy as np\n"
    "d=pickle.load(open(sys.argv[1],'rb'))\n"
    "Z=(np.where(np.isnan(d['X_sample']),d['med'],d['X_sample'])-d['mu'])/d['sd']\n"
    "p=0.5*(d['lr'].predict_proba(Z)[:,1]+d['gb'].predict_proba(Z)[:,1])\n"
    "assert np.allclose(p,d['p_sample'],atol=1e-12), 'fresh-process predictions differ'\n"
    "print('fresh-process load test PASS', len(p), 'rows')\n")
lt = subprocess.run([sys.executable, "-I", "-c", test_py, os.path.join(OUT, "split_models", "C1b_split05.pkl")], capture_output=True, text=True)
P(lt.stdout.strip() or lt.stderr.strip())
load_ok = lt.returncode == 0

summary = dict(
    prereg="PREREG_STAGE3_C1b_DRAFT_v1.md (owner approval 23 Nov 2026: option A, W = 3, approved)",
    n_events=int(len(EV)), base_rate=round(float(y.mean()), 4), Q1_C1b_gate=r_c1b, C1b_base=r_base, Q2_context_adds=q2,
    GO_TO_FULL_TEST=bool(Q1 and Q2), reported_only=dict(deciles_C1b=deciles(p_c1b), deciles_base=deciles(p_base),
                                                         family_mean_abs_contribution=fam_mean_abs),
    pre_run_check=check, thin_inputs=thin, fresh_process_load_test=load_ok, ledger_strict_N="428,562 -> 428,564",
    elapsed_s=round(time.time() - T0, 1))
with open(os.path.join(OUT, "stage3_C1b_fastgate_summary_v1.json"), "w") as fh:
    json.dump(summary, fh, indent=2)
P(json.dumps(dict(Q1=r_c1b, base=r_base, Q2=q2, GO_TO_FULL_TEST=summary["GO_TO_FULL_TEST"]), indent=1))
P(f"done in {time.time() - T0:.0f}s")
