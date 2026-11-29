"""Stage 3 L3g cross-asset + volatility curve on top of C2f (PREREG_STAGE3_L3G_crossasset_v1.md). Paired fast gate, C2 rows only.
Derived from stage3_L3F_fastgate_v1.py (data / model / judge code unchanged). PREREG_STAGE3_L3F_orderflow_v1.md, fixed before
running. C1 / C2 rows, model, CPCV, HMM, weights and judge are copied verbatim from stage3_fastgate_v1.py; the baselines must
reproduce the approved fast gate (C1 0.5308, C2 long 0.5337, C2 short 0.5339) within 0.0005.
python -I stage3_L3F_fastgate_v1.py <mm dir> <flow parquet (NY dates <= 2023-12-31)> <out dir>
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

MM, FLOWT, XT, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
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
P = lambda *a: print(*a, flush=True)  # noqa: E731
YEARS = [str(y) for y in range(2016, 2024)]
FIXED = (["t", "B_minutes_to_close"]
         + [f"L1_ruleA_{tf}" for tf in ("1m", "15m", "1h", "4h", "daily")] + [f"L1_state_{tf}" for tf in ("15m", "1h", "daily")]
         + [f"L1_dH_bp_{tf}" for tf in ("15m", "1h", "daily")] + [f"L1_dL_bp_{tf}" for tf in ("15m", "1h", "daily")]
         + ["L1_rv60_bp", "L1_atr_bp_daily", "L4_vix_prev", "L4_vix_pct252_prev"]
         + [f"L2_{x}_d_bp" for x in ("PDH", "PDL", "PDC", "ORH", "ORL", "POC", "VAH", "VAL")]
         + ["L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp", "L2_swdaily_up1_d_bp", "L2_swdaily_dn1_d_bp"]
         + ["L3a_rvol_15m", "L3a_rvol_1h", "L3a_rvol_daily", "L3a_xform_ratio_15m", "B_gap_bp"]
         + ["L4_B_cumrsi2_prev", "L4_B_above200_prev", "L4_dow", "L4_tdom"])
assert len(FIXED) == 41
DAY_LV = ["PDH", "PDL", "PDC", "ORH", "ORL", "PWH", "PWL", "PMH", "PML", "POC", "VAH", "VAL", "wPOC", "wVAH", "wVAL"]
TOUCH = [f"L2_{x}_touch" for x in DAY_LV] + [f"L2_sw{tf}_touch" for tf in ("15m", "1h", "4h", "daily")]
FAMILIES = ["NISON", "SEQ", "BULKH", "BULKC", "GRIMES", "CARVER", "CRABEL", "THARP", "AVWAP", "OWN", "DAILY", "L2DAY", "L2SW"]
FLOW_COLS = ["F_spy_nf_15m", "F_spy_nf_60m", "F_spy_nf_sess", "F_spy_np_15m", "F_spy_np_60m", "F_spy_np_sess", "F_spy_pc_sess",
             "F_spy_act_15m", "F_qqq_np_15m", "F_qqq_np_sess", "F_iwm_np_15m", "F_iwm_np_sess"]
DIRECTIONAL = [c for c in FLOW_COLS if c != "F_spy_act_15m"]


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
    parts = [pd.read_parquet(os.path.join(MM, "out", "full", block, f"{y}.parquet"), columns=["date", "minute", "t"] + cols) for y in YEARS]
    d = pd.concat(parts, ignore_index=True); d["date"] = d["date"].astype(str)
    return d


# ---------------- data (verbatim from stage3_fastgate_v1.py; base also keeps B_open / B_close for the identification yardstick)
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
year_bounds = {}
for yi, y in enumerate(YEARS):
    idx = np.where(W.yr == y)[0]
    year_bounds[yi] = (int(idx[0]), int(idx[-1]))
SPLITS, PATHS = build_k8_paths()
early = set(NYSE_EARLY_CLOSES)
P(f"matrix loaded ({time.time() - T0:.0f}s)")

# ---------------- model, CPCV, judge (verbatim from stage3_fastgate_v1.py; fit also returns flow-input contributions)
def prep(Xtr, Xte):
    med = np.nanmedian(Xtr, axis=0); med = np.where(np.isfinite(med), med, 0.0)
    a = np.where(np.isnan(Xtr), med, Xtr); b = np.where(np.isnan(Xte), med, Xte)
    mu, sd = a.mean(0), a.std(0); sd = np.where(sd > 1e-12, sd, 1.0)
    return (a - mu) / sd, (b - mu) / sd


def fit_predict(Xtr, ytr, wtr, Xte, seed, flow_idx=None):
    Ztr, Zte = prep(Xtr, Xte)
    lr = LogisticRegression(C=0.1, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=1000, n_estimators=200, learning_rate=0.05, subsample=0.8,
                            subsample_freq=1, colsample_bytree=0.8, reg_lambda=10.0, random_state=seed, verbose=-1)
    gb.fit(Ztr, ytr, sample_weight=wtr)
    p = 0.5 * (lr.predict_proba(Zte)[:, 1] + gb.predict_proba(Zte)[:, 1])
    if flow_idx is None:
        return p, None
    c_lr = np.abs(Zte * lr.coef_[0]); c_gb = np.abs(gb.booster_.predict(Zte, pred_contrib=True)[:, :-1])
    share = dict(lr_flow=float(c_lr[:, flow_idx].sum(1).mean()), lr_all=float(c_lr.sum(1).mean()),
                 gb_flow=float(c_gb[:, flow_idx].sum(1).mean()), gb_all=float(c_gb.sum(1).mean()))
    return p, share


def hmm_feats(dates_ev, fit_years, seed):
    yrs = np.array([d[:4] for d in DAY569.index])
    X = DAY569.values.astype(float)
    ok = np.isin(yrs, list(fit_years)) & np.isfinite(X).all(1)
    h = CausalStickyHMM(n_states=3, sticky_kappa=10.0, n_iter=25, seed=seed).fit(X[ok])
    Xf = np.where(np.isfinite(X), X, np.nanmedian(X[ok], axis=0))
    p, ent = h.filter_causal(Xf)
    return pd.DataFrame(np.column_stack([p, ent]), index=DAY569.index).reindex(dates_ev).values


def cpcv_pair(X0, Xf, y, dates, day_idx, g0, g1, flow_idx, seed=42):
    """Baseline (X0) and with-flow (Xf) fitted on identical splits, HMM features and weights -> paired out-of-sample predictions."""
    yrs = np.array([d[:4] for d in dates])
    p0 = np.full((len(y), len(SPLITS)), np.nan); pf = np.full((len(y), len(SPLITS)), np.nan); shares = []
    for s_i, sp in enumerate(SPLITS):
        tr, te, _ = calendar_year_cpcv_masks(yrs, day_idx, day_idx, sp, year_bounds)
        H = hmm_feats(dates, sorted(set(yrs[tr])), seed + s_i)
        w, _ = compute_uniqueness_weights(g0[tr], g1[tr], np.ones(int(tr.sum())))
        A0, Af = np.column_stack([X0, H]), np.column_stack([Xf, H])
        p0[te, s_i] = fit_predict(A0[tr], y[tr], w, A0[te], seed + s_i)[0]
        pf[te, s_i], sh = fit_predict(Af[tr], y[tr], w, Af[te], seed + s_i, flow_idx=flow_idx)
        shares.append(sh)
    q0, qf = np.nanmean(p0, axis=1), np.nanmean(pf, axis=1)
    assert (np.isfinite(p0).sum(1) == 7).all() and (np.isfinite(pf).sum(1) == 7).all()
    H = hmm_feats(dates, YEARS, seed); w, _ = compute_uniqueness_weights(g0, g1, np.ones(len(y)))
    Af = np.column_stack([Xf, H]); A0 = np.column_stack([X0, H])
    ins = dict(base=roc_auc_score(y, fit_predict(A0, y, w, A0, seed)[0]), flow=roc_auc_score(y, fit_predict(Af, y, w, Af, seed)[0]))
    sh = {k: float(np.mean([s[k] for s in shares])) for k in shares[0]}
    return q0, qf, ins, sh


def blocks(dates):
    ud, inv = np.unique(np.array(dates), return_inverse=True)
    order = np.argsort(inv, kind="stable"); st = np.searchsorted(inv[order], np.arange(len(ud))); en = np.r_[st[1:], len(inv)]
    return ud, order, st, en


def judge(name, y, p, dates, level=0.95, n_boot=2000, seed=7):
    auc = roc_auc_score(y, p)
    ud, order, st, en = blocks(dates)
    rng = np.random.default_rng(seed); boots = []
    for _ in range(n_boot):
        idx = np.concatenate([order[st[k]:en[k]] for k in rng.integers(0, len(ud), len(ud))])
        if len(np.unique(y[idx])) == 2:
            boots.append(roc_auc_score(y[idx], p[idx]))
    lo, hi = np.percentile(boots, [100 * (1 - level) / 2, 100 * (1 + level) / 2])
    yrs = np.array([d[:4] for d in dates])
    per_year = {yy: round(float(roc_auc_score(y[yrs == yy], p[yrs == yy])), 4) for yy in YEARS if len(np.unique(y[yrs == yy])) == 2}
    n_up = sum(v > 0.5 for v in per_year.values())
    return dict(candidate=name, n=int(len(y)), base_rate=round(float(y.mean()), 4), auc_oos=round(float(auc), 4),
                ci=[round(float(lo), 4), round(float(hi), 4)], ci_level=level, years_above_half=n_up, auc_by_year=per_year,
                PASS=bool(auc >= 0.53 and lo > 0.5 and n_up >= 6))


def paired(name, y, p0, pf, dates, level, seed=11, n_boot=2000):
    ud, order, st, en = blocks(dates)
    rng = np.random.default_rng(seed); diffs = []
    for _ in range(n_boot):
        idx = np.concatenate([order[st[k]:en[k]] for k in rng.integers(0, len(ud), len(ud))])
        if len(np.unique(y[idx])) == 2:
            diffs.append(roc_auc_score(y[idx], pf[idx]) - roc_auc_score(y[idx], p0[idx]))
    lo, hi = np.percentile(diffs, [100 * (1 - level) / 2, 100 * (1 + level) / 2])
    yrs = np.array([d[:4] for d in dates])
    dy = {yy: round(float(roc_auc_score(y[yrs == yy], pf[yrs == yy]) - roc_auc_score(y[yrs == yy], p0[yrs == yy])), 4) for yy in YEARS}
    npos = sum(v > 0 for v in dy.values())
    return dict(candidate=name, delta_auc=round(float(roc_auc_score(y, pf) - roc_auc_score(y, p0)), 4), ci=[round(float(lo), 4), round(float(hi), 4)],
                ci_level=level, delta_by_year=dy, years_positive=npos, PASS=bool(lo > 0 and npos >= 5))


def deciles(y, p):
    q = pd.qcut(pd.Series(p).rank(method="first"), 10, labels=False); g = pd.Series(y).groupby(q).mean()
    return dict(bottom10=round(float(g.iloc[0]), 4), top20=round(float(g.iloc[-2:].mean()), 4), top10=round(float(g.iloc[-1]), 4))


RESULTS = {}

# ---------------- C2 (verbatim rows and labels)
keyset = set(F["key"]); ff = set(zip(F.loc[F.B_ffill == 1, "date"], F.loc[F.B_ffill == 1, "minute"].astype(int)))
recs = []
for t in range(W.start_idx, W.n):
    d = str(W.dates[t])
    if not W.is_full_day[t] or t == 0:
        continue
    for m in ([599, 689] if d in early else [599, 689, 779, 869]):
        if (d, m) in keyset and (d, m) not in ff and (d, m + 1) not in ff:
            pi = int(W.panel_idx[t]); o = W.m_open[pi]; flat = 777 if d in early else 957
            ent = float(o[m + 1 - 570]); ex = float(o[flat + 1 - 570])
            recs.append(dict(day_idx=t, date=d, minute=m, c2_long=((ex - ent) - 0.029) / ent, c2_short=((ent - ex) - 0.029) / ent, flat=flat))
E2 = pd.DataFrame(recs)
Fi = F.set_index("key")
X2 = Fi.loc[list(zip(E2.date, E2.minute)), FIXED].values.astype(float)
FT = pd.read_parquet(FLOWT); XTB = pd.read_parquet(XT)
key = E2[['date', 'minute']].astype({'minute': int})
FLc = [c for c in FT.columns if c.startswith('F_')]; XGc = [c for c in XTB.columns if c.startswith('X_')]
assert len(FLc) == 12 and len(XGc) == 16
J = key.merge(FT.astype({'minute': int}), on=['date', 'minute'], how='left', validate='one_to_one').merge(XTB.astype({'minute': int}), on=['date', 'minute'], how='left', validate='one_to_one')
assert len(J) == len(E2) == 7996 and not J[FLc + XGc].isna().any().any()
X2b = np.column_stack([X2, J[FLc].values.astype(float)])  # C2f baseline
X2f = np.column_stack([X2b, J[XGc].values.astype(float)]); fidx2 = list(range(X2b.shape[1], X2f.shape[1]))
g0 = E2.day_idx.values * 1000 + E2.minute.values + 1; g1 = E2.day_idx.values * 1000 + E2.flat.values + 1
for side, col, ref in (("long", "c2_long", 0.5489), ("short", "c2_short", 0.5539)):
    y = (E2[col].values > 0).astype(int)
    q0, qf, ins, sh = cpcv_pair(X2b, X2f, y, E2.date.values, E2.day_idx.values, g0, g1, fidx2 + [X2f.shape[1] + i for i in range(0)])
    b = judge(f"C2f_{side}_base", y, q0, E2.date.values, level=0.975)
    assert abs(b["auc_oos"] - ref) <= 0.0005, f"C2f {side} baseline {b['auc_oos']} does not reproduce the L3f result {ref}"
    q1 = judge(f"C2fx_{side}", y, qf, E2.date.values, level=0.975); q2 = paired(f"C2fx_{side}", y, q0, qf, E2.date.values, level=0.975)
    RESULTS[f"C2fx_{side}"] = dict(baseline=b, Q1=q1, Q2=q2, GO=bool(q1["PASS"] and q2["PASS"]), in_sample=ins, l3g_contribution=sh,
                                 deciles_l3g=deciles(y, qf), deciles_c2f=deciles(y, q0))
    P(f"C2fx {side}: C2f base {b['auc_oos']} | +L3g {q1['auc_oos']} {q1['ci']} Q1 {q1['PASS']} | delta {q2['delta_auc']} {q2['ci']} "
      f"{q2['years_positive']}/8 Q2 {q2['PASS']} ({time.time() - T0:.0f}s)")
    pd.DataFrame(dict(date=E2.date, minute=E2.minute, y=y, p_c2f=q0, p_c2fx=qf)).to_parquet(os.path.join(OUT, f"L3G_C2_{side}_oos_v1.parquet"))

RESULTS["ledger"] = "428,593 -> 428,595"; RESULTS["elapsed_s"] = round(time.time() - T0, 1)
json.dump(RESULTS, open(os.path.join(OUT, "L3G_summary_v1.json"), "w"), indent=1)
P(f"done in {time.time() - T0:.0f}s")
