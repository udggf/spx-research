"""Stage 4 step 1 - strategy menu check (PREREG_STAGE4_strategy-menu-check_v1.md, fixed before running). Diagnostic, no money
test. Six strategies armed at 30-minute decision points; per strategy the fast-gate model predicts "this strategy's trade wins
after costs from here". Model / CPCV / HMM / weights / judge copied verbatim from stage3_L3F_fastgate_v1.py.
python -I stage4_strategy_menu_v1.py <mm dir> <flow extract (NY dates <= 2023-12-31)> <out dir>
"""
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd

MM, FLOWX, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import NYSE_EARLY_CLOSES  # noqa: E402
from antigravity_replay.a100_run_wave1 import HMM_BASE_COLS, build_k8_paths, calendar_year_cpcv_masks  # noqa: E402
from antigravity_replay.a100_topdown_trainer import CausalStickyHMM, compute_uniqueness_weights  # noqa: E402
from antigravity_replay.market_data import load_market_world  # noqa: E402
import lightgbm as lgb  # noqa: E402
from sklearn.linear_model import LogisticRegression  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402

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
ALIGN_FLOW = ["F_spy_nf_15m", "F_spy_np_15m", "F_spy_nf_sess", "F_spy_np_sess"]
REGIME = ["R_volratio", "R_er_30", "R_er_60", "R_range_pos"]
COST = 0.029
STRATS = ["S1_trend", "S2_fade_vwap", "S3_orb", "S4_level_reversal", "S5_flow_close", "S6_kit_setups"]


def load(block, cols):
    parts = [pd.read_parquet(os.path.join(MM, "out", "full", block, f"{y}.parquet"), columns=["date", "minute", "t"] + cols) for y in YEARS]
    d = pd.concat(parts, ignore_index=True); d["date"] = d["date"].astype(str)
    return d


# ---------------- data (verbatim base / F / DAY569 construction + extra base columns for the strategies)
W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
base = load("base", ["B_minutes_to_close", "B_gap_bp", "B_ffill", "B_close", "B_hi_sofar", "B_lo_sofar", "B_vwap_hlc3"])
F = base[["date", "minute", "t", "B_minutes_to_close", "B_gap_bp", "B_ffill"]].copy()
for blk in ("L1", "L2", "L3a", "L4"):
    cols = [c for c in FIXED if c.startswith(blk + "_") and (blk != "L3a" or c.startswith("L3a_"))]
    if blk == "L2":
        cols = cols + TOUCH
    d = load(blk, cols)
    assert (d["date"].values == F["date"].values).all() and (d["minute"].values == F["minute"].values).all()
    F = pd.concat([F, d[cols]], axis=1)
for c in ("B_close", "B_hi_sofar", "B_lo_sofar", "B_vwap_hlc3"):
    F[c] = base[c].values
r569 = F[F.minute == 569].set_index("date")
w1b = pd.concat([pd.read_parquet(os.path.join(MM, "antigravity_replay", "wave1b_v1", f"{y}.parquet"),
                                 columns=["date", "minute"] + [c for c in HMM_BASE_COLS if c.startswith("AFML_")]) for y in YEARS])
w1b["date"] = w1b["date"].astype(str)
r569 = r569.join(w1b[w1b.minute == 569].drop(columns="minute").set_index("date"))
DAY569 = r569[list(HMM_BASE_COLS)]
year_bounds = {yi: (int(np.where(W.yr == y)[0][0]), int(np.where(W.yr == y)[0][-1])) for yi, y in enumerate(YEARS)}
SPLITS, PATHS = build_k8_paths()
early = set(NYSE_EARLY_CLOSES)
dirs = pd.read_csv(os.path.join(MM, "L4S_SETUP_DIRECTIONS_v1.csv"))
dirs = dirs[dirs.tf.isin(["15m", "1h"])].reset_index(drop=True)
L4s = load("L4s", list(dirs.column))
assert (L4s.date.values == F.date.values).all() and (L4s.minute.values == F.minute.values).all()
FS = FlowState(FLOWX)
P(f"data loaded ({time.time() - T0:.0f}s)")

# ---------------- decision rows (every 30 minutes) and the intraday regime inputs
F["key"] = list(zip(F.date.values, F.minute.values.astype(int)))
pos_of = dict(zip(F["key"], range(len(F))))
ff = set(zip(F.loc[F.B_ffill == 1, "date"], F.loc[F.B_ffill == 1, "minute"].astype(int)))
ROWS_FULL, ROWS_EARLY = list(range(599, 900, 30)), list(range(599, 720, 30))
recs = []
for t in range(W.start_idx, W.n):
    d = str(W.dates[t])
    if not W.is_full_day[t] or t == 0 or W.panel_idx[t] < 0 or not np.isfinite(W.atr14_adj[t - 1]):
        continue
    for m in (ROWS_EARLY if d in early else ROWS_FULL):
        if (d, m) in pos_of and (d, m) not in ff and (d, m + 1) not in ff:
            recs.append((t, d, m))
R = pd.DataFrame(recs, columns=["day_idx", "date", "minute"])
ix = np.array([pos_of[(d, m)] for d, m in zip(R.date, R.minute)])
G = F.iloc[ix].reset_index(drop=True)
# R_volratio: rv60 / median of rv60 at the same minute over the previous 20 sessions (sessions with a value)
pv = F[F.minute.isin(ROWS_FULL)].pivot_table(index="date", columns="minute", values="L1_rv60_bp")
med = pv.copy() * np.nan
for col in pv.columns:
    s = pv[col].dropna()
    med.loc[s.index, col] = s.shift(1).rolling(20, min_periods=20).median().values
R["R_volratio"] = G.L1_rv60_bp.values / np.array([med.at[d, m] if (d in med.index and m in med.columns) else np.nan for d, m in zip(R.date, R.minute)])


def eff(t, m, w):
    c = np.asarray(W.m_close[int(W.panel_idx[t])], float); k = m - 570; k0 = max(k - w, 0)
    seg = c[k0:k + 1]; den = np.nansum(np.abs(np.diff(seg)))
    return abs(seg[-1] - seg[0]) / den if den > 0 else 0.0


R["R_er_30"] = [eff(t, m, 30) for t, m in zip(R.day_idx, R.minute)]
R["R_er_60"] = [eff(t, m, 60) for t, m in zip(R.day_idx, R.minute)]
rng_ = (G.B_hi_sofar - G.B_lo_sofar).values
R["R_range_pos"] = np.where(rng_ > 0, (G.B_close.values - G.B_lo_sofar.values) / np.where(rng_ > 0, rng_, 1.0), 0.5)
FL = FS.feats(R.date.values, R.minute.values - 570)
P(f"{len(R):,} decision rows; regime inputs missing share {R[REGIME].isna().mean().round(3).to_dict()} ({time.time() - T0:.0f}s)")

# ---------------- arming and direction per strategy (row m data only)
H = np.array([W.atr14_adj[t - 1] / W.fac[t - 1] * math.sqrt(60 / 390) for t in R.day_idx])
close_m = G.B_close.values; vwap = G.B_vwap_hlc3.values
st1h, st15 = G.L1_state_1h.values, G.L1_state_15m.values
s1_arm = np.isin(st1h, [2, -2]) & (np.sign(st15) == np.sign(st1h)); s1_dir = np.sign(st1h)
s2_arm = np.abs(close_m - vwap) >= H; s2_dir = -np.sign(close_m - vwap)
orh, orl = G.L2_ORH_d_bp.values, G.L2_ORL_d_bp.values
s3_dir = np.where(orh > 0, 1.0, np.where(orl < 0, -1.0, 0.0)); s3_arm = (R.minute.values >= 629) & (s3_dir != 0)
touch_m = F[TOUCH].values
s4_dir = np.zeros(len(R))
for i, p in enumerate(ix):
    win = touch_m[max(p - 29, 0):p + 1]
    same_day = F.date.values[max(p - 29, 0):p + 1] == F.date.values[p]
    win = win[same_day]
    nz = np.where(np.isfinite(win) & (win != 0))
    if len(nz[0]):
        last = nz[0].max(); s4_dir[i] = np.sign(win[last][np.isfinite(win[last]) & (win[last] != 0)][-1])
s4_arm = s4_dir != 0
fnp = FL[:, FLOW_COLS.index("F_spy_np_sess")]
s5_dir = np.sign(np.nan_to_num(fnp)); s5_arm = s5_dir != 0
ages = L4s[list(dirs.column)].values[ix]
s6_sum = np.nansum(np.where(ages == 0, dirs.dir.values[None, :], 0), axis=1); s6_dir = np.sign(s6_sum); s6_arm = s6_dir != 0
ARM = dict(S1_trend=(s1_arm, s1_dir), S2_fade_vwap=(s2_arm, s2_dir), S3_orb=(s3_arm, s3_dir), S4_level_reversal=(s4_arm, s4_dir),
           S5_flow_close=(s5_arm, s5_dir), S6_kit_setups=(s6_arm, s6_dir))


def simulate(t, m, side, h, target, mode):
    """Conservative 1-minute exit simulation. Returns (net return, exit minute)."""
    pi = int(W.panel_idx[t]); o, hi, lo, c = (np.asarray(a[pi], float) for a in (W.m_open, W.m_high, W.m_low, W.m_close))
    flat_k = (777 if str(W.dates[t]) in early else 957) + 1 - 570
    ek = m + 1 - 570; ent = o[ek]
    tk = flat_k if mode == "close" else min(ek + 60, flat_k)
    stop = None if mode == "close" else ent - side * h
    for k in range(ek, tk):
        if stop is not None:
            if side > 0 and (lo[k] <= stop or (k > ek and o[k] <= stop)):
                px = o[k] if (k > ek and o[k] <= stop) else stop
                return (px - ent - COST) / ent, k + 570
            if side < 0 and (hi[k] >= stop or (k > ek and o[k] >= stop)):
                px = o[k] if (k > ek and o[k] >= stop) else stop
                return (ent - px - COST) / ent, k + 570
        if target is not None and k + 1 <= flat_k and ((side > 0 and c[k] >= target) or (side < 0 and c[k] <= target)):
            return (side * (o[k + 1] - ent) - COST) / ent, k + 1 + 570
    return (side * (o[tk] - ent) - COST) / ent, tk + 570


# ---------------- model (verbatim from stage3_L3F_fastgate_v1.py; share = contribution share of the regime inputs)
def prep(Xtr, Xte):
    med_ = np.nanmedian(Xtr, axis=0); med_ = np.where(np.isfinite(med_), med_, 0.0)
    a = np.where(np.isnan(Xtr), med_, Xtr); b = np.where(np.isnan(Xte), med_, Xte)
    mu, sd = a.mean(0), a.std(0); sd = np.where(sd > 1e-12, sd, 1.0)
    return (a - mu) / sd, (b - mu) / sd


def fit_predict(Xtr, ytr, wtr, Xte, seed, idx=None):
    Ztr, Zte = prep(Xtr, Xte)
    lr = LogisticRegression(C=0.1, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=1000, n_estimators=200, learning_rate=0.05, subsample=0.8,
                            subsample_freq=1, colsample_bytree=0.8, reg_lambda=10.0, random_state=seed, verbose=-1)
    gb.fit(Ztr, ytr, sample_weight=wtr)
    p = 0.5 * (lr.predict_proba(Zte)[:, 1] + gb.predict_proba(Zte)[:, 1])
    if idx is None:
        return p, None
    c_lr = np.abs(Zte * lr.coef_[0]); c_gb = np.abs(gb.booster_.predict(Zte, pred_contrib=True)[:, :-1])
    return p, dict(lr=float(c_lr[:, idx].sum(1).mean() / max(c_lr.sum(1).mean(), 1e-12)),
                   gb=float(c_gb[:, idx].sum(1).mean() / max(c_gb.sum(1).mean(), 1e-12)))


def hmm_feats(dates_ev, fit_years, seed):
    yrs = np.array([d[:4] for d in DAY569.index]); X = DAY569.values.astype(float)
    ok = np.isin(yrs, list(fit_years)) & np.isfinite(X).all(1)
    h = CausalStickyHMM(n_states=3, sticky_kappa=10.0, n_iter=25, seed=seed).fit(X[ok])
    Xf = np.where(np.isfinite(X), X, np.nanmedian(X[ok], axis=0))
    p, ent = h.filter_causal(Xf)
    return pd.DataFrame(np.column_stack([p, ent]), index=DAY569.index).reindex(dates_ev).values


def judge(y, p, dates, n_boot=2000, seed=7):
    auc = roc_auc_score(y, p)
    ud, inv = np.unique(np.array(dates), return_inverse=True)
    order = np.argsort(inv, kind="stable"); st = np.searchsorted(inv[order], np.arange(len(ud))); en = np.r_[st[1:], len(inv)]
    rng = np.random.default_rng(seed); boots = []
    for _ in range(n_boot):
        idx = np.concatenate([order[st[k]:en[k]] for k in rng.integers(0, len(ud), len(ud))])
        if len(np.unique(y[idx])) == 2:
            boots.append(roc_auc_score(y[idx], p[idx]))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    yrs = np.array([d[:4] for d in dates])
    per_year = {yy: round(float(roc_auc_score(y[yrs == yy], p[yrs == yy])), 4) for yy in YEARS if len(np.unique(y[yrs == yy])) == 2}
    n_up = sum(v > 0.5 for v in per_year.values())
    return dict(auc_oos=round(float(auc), 4), ci95=[round(float(lo), 4), round(float(hi), 4)], years_above_half=n_up, auc_by_year=per_year,
                STEP2_ELIGIBLE=bool(auc >= 0.60 and lo > 0.5 and n_up >= 6))


RES = {}
for sname in STRATS:
    arm, side = ARM[sname]
    sel = np.where(arm & np.isfinite(H) & (H > 0))[0]
    mode = "close" if sname == "S5_flow_close" else "intraday"
    nets, xm = np.empty(len(sel)), np.empty(len(sel), int)
    for j, i in enumerate(sel):
        t_, m_ = int(R.day_idx[i]), int(R.minute[i])
        if sname == "S2_fade_vwap":
            tgt = vwap[i]  # VWAP at the decision
        elif sname == "S6_kit_setups":
            tgt = float(W.m_open[int(W.panel_idx[t_])][m_ + 1 - 570]) + side[i] * H[i]  # fill-anchored 1 H target (C1's exit)
        else:
            tgt = None
        nets[j], xm[j] = simulate(t_, m_, side[i], H[i], tgt, mode)
    y = (nets > 0).astype(int)
    Rs = R.iloc[sel].reset_index(drop=True)
    sd_ = side[sel][:, None]
    X = np.column_stack([G.iloc[sel][FIXED].values.astype(float), FL[sel], side[sel],
                         FL[sel][:, [FLOW_COLS.index(c) for c in ALIGN_FLOW]] * sd_, Rs[REGIME].values.astype(float)])
    reg_idx = list(range(X.shape[1] - 4, X.shape[1]))
    dates = Rs.date.values; day_idx = Rs.day_idx.values.astype(int); yrs = np.array([d[:4] for d in dates])
    g0 = day_idx * 1000 + Rs.minute.values + 1; g1 = day_idx * 1000 + xm
    preds = np.full((len(sel), len(SPLITS)), np.nan); shares = []
    for s_i, sp in enumerate(SPLITS):
        tr, te, _ = calendar_year_cpcv_masks(yrs, day_idx, day_idx, sp, year_bounds)
        Hm = hmm_feats(dates, sorted(set(yrs[tr])), 42 + s_i)
        w, _ = compute_uniqueness_weights(g0[tr], g1[tr], np.ones(int(tr.sum())))
        A = np.column_stack([X, Hm])
        preds[te, s_i], sh = fit_predict(A[tr], y[tr], w, A[te], 42 + s_i, idx=reg_idx); shares.append(sh)
    p = np.nanmean(preds, axis=1)
    assert (np.isfinite(preds).sum(1) == 7).all()
    Hm = hmm_feats(dates, YEARS, 42); w, _ = compute_uniqueness_weights(g0, g1, np.ones(len(y))); A = np.column_stack([X, Hm])
    p_in = fit_predict(A, y, w, A, 42)[0]
    q = pd.qcut(pd.Series(p).rank(method="first"), 10, labels=False); dec = pd.Series(y).groupby(q).mean()
    r = dict(n_armed=int(len(sel)), share_of_rows=round(len(sel) / len(R), 3), base_win=round(float(y.mean()), 4),
             mean_net_bp=round(float(1e4 * nets.mean()), 2), **judge(y, p, dates), auc_in_sample=round(float(roc_auc_score(y, p_in)), 4),
             top10_win=round(float(dec.iloc[-1]), 4), bottom10_win=round(float(dec.iloc[0]), 4),
             regime_share=dict(lr=round(float(np.mean([s["lr"] for s in shares])), 3), gb=round(float(np.mean([s["gb"] for s in shares])), 3)))
    RES[sname] = r
    P(f"{sname:18s} armed {r['n_armed']:6,} ({r['share_of_rows']:.0%}) | base win {r['base_win']:.3f}, mean {r['mean_net_bp']:+.2f} bp | "
      f"OOS AUC {r['auc_oos']:.4f} {r['ci95']} {r['years_above_half']}/8 | in-sample {r['auc_in_sample']:.4f} | top10 {r['top10_win']:.3f} | "
      f"regime share lr {r['regime_share']['lr']:.2f} gb {r['regime_share']['gb']:.2f} | STEP2 {r['STEP2_ELIGIBLE']} ({time.time() - T0:.0f}s)")
    pd.DataFrame(dict(date=dates, minute=Rs.minute.values, side=side[sel], y=y, net=nets, p_oos=p)).to_parquet(os.path.join(OUT, f"{sname}_oos_v1.parquet"))

json.dump(dict(prereg="PREREG_STAGE4_strategy-menu-check_v1.md", results=RES, ledger="428,603 -> 428,609", elapsed_s=round(time.time() - T0, 1)),
          open(os.path.join(OUT, "stage4_menu_summary_v1.json"), "w"), indent=1)
P(f"done in {time.time() - T0:.0f}s")
