"""Stage 3 L3f order flow: identification (step A) + paired fast gate (step B). PREREG_STAGE3_L3F_orderflow_v1.md, fixed before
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

MM, FLOW, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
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

# ---------------- order flow arrays (per symbol: days x 82 cumulative sums over the 81 buckets)
FL = pd.read_parquet(FLOW)
assert FL.date.max() <= "2023-12-31", "SEAL: flow extract goes past 2023"
FL = FL[(FL["mod"] >= 570) & (FL["mod"] <= 970) & ((FL["mod"] - 570) % 5 == 0)].copy()
FL["k"] = ((FL["mod"] - 570) // 5).astype(int)
FL["nf_num"] = (FL.call_ask_volume - FL.call_bid_volume) - (FL.put_ask_volume - FL.put_bid_volume)
FL["nf_den"] = FL.call_volume + FL.put_volume
FL["np_num"] = (FL.call_ask_premium - FL.call_bid_premium) - (FL.put_ask_premium - FL.put_bid_premium)
FL["np_den"] = FL.call_premium + FL.put_premium
FDAYS = sorted(FL.date.unique()); FDI = {d: i for i, d in enumerate(FDAYS)}
CS = {}
for sym in ("SPY", "QQQ", "IWM"):
    g = FL[FL.symbol == sym]
    have = np.zeros(len(FDAYS), bool); have[[FDI[d] for d in g.date.unique()]] = True
    for q in ("nf_num", "nf_den", "np_num", "np_den", "put_volume", "call_volume"):
        M = np.zeros((len(FDAYS), 81))
        M[g.date.map(FDI).values, g.k.values] = g[q].fillna(0.0).values
        C = np.concatenate([np.zeros((len(FDAYS), 1)), np.cumsum(M, axis=1)], axis=1)
        C[~have] = np.nan
        CS[(sym, q)] = C
# activity: SPY total option volume in the last 3 completed buckets / median of the same window over the previous 20 sessions
TOT = CS[("SPY", "nf_den")]
V3 = np.full_like(TOT, np.nan)
for n in range(82):
    V3[:, n] = TOT[:, n] - TOT[:, max(n - 3, 0)]
MED3 = np.full_like(V3, np.nan)
for n in range(82):
    rows = np.where(np.isfinite(V3[:, n]))[0]
    MED3[rows, n] = pd.Series(V3[rows, n]).shift(1).rolling(20, min_periods=20).median().values


def flow_feats(dates, t_rows):
    """Raw L3f inputs at decision rows t (minute = 570 + t, decision time = t + 571); only buckets with stamp + 5 <= decision time."""
    di = np.array([FDI.get(d, -1) for d in dates]); ok_d = di >= 0; di_s = np.where(ok_d, di, 0)
    n = np.clip((np.asarray(t_rows) + 1) // 5, 0, 81)

    def wsum(sym, q, w):
        C = CS[(sym, q)]
        lo = np.zeros_like(n) if w is None else np.maximum(n - w, 0)
        v = C[di_s, n] - C[di_s, lo]
        return np.where(ok_d, v, np.nan)

    def ratio(sym, kind, w):
        num, den = wsum(sym, kind + "_num", w), wsum(sym, kind + "_den", w)
        return np.where(np.isfinite(den), np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0), np.nan)

    out = {"F_spy_nf_15m": ratio("SPY", "nf", 3), "F_spy_nf_60m": ratio("SPY", "nf", 12), "F_spy_nf_sess": ratio("SPY", "nf", None),
           "F_spy_np_15m": ratio("SPY", "np", 3), "F_spy_np_60m": ratio("SPY", "np", 12), "F_spy_np_sess": ratio("SPY", "np", None),
           "F_spy_pc_sess": np.log((wsum("SPY", "put_volume", None) + 1.0) / (wsum("SPY", "call_volume", None) + 1.0)),
           "F_qqq_np_15m": ratio("QQQ", "np", 3), "F_qqq_np_sess": ratio("QQQ", "np", None),
           "F_iwm_np_15m": ratio("IWM", "np", 3), "F_iwm_np_sess": ratio("IWM", "np", None)}
    v3, m3 = V3[di_s, n], MED3[di_s, n]
    out["F_spy_act_15m"] = np.where(ok_d & np.isfinite(m3) & (m3 > 0), v3 / np.where(m3 > 0, m3, 1.0), np.nan)
    return np.column_stack([out[c] for c in FLOW_COLS])


# ---------------- STEP A: identification (same-window SPY move only; no forward outcome)
def bal_acc(x, y):
    m = np.isfinite(x) & np.isfinite(y) & (x != 0) & (y != 0)
    xs, ys = np.sign(x[m]), np.sign(y[m])
    up, dn = ys > 0, ys < 0
    return 100 * 0.5 * ((xs[up] > 0).mean() + (xs[dn] < 0).mean()), int(up.sum()), int(dn.sum())


Bp = base.pivot_table(index="date", columns="minute", values=["B_open", "B_close"])
BO, BC = Bp["B_open"], Bp["B_close"]
ida = {}
recs = []
for d in BO.index:
    if d not in FDI:
        continue
    o, c = BO.loc[d], BC.loc[d]
    lastm = 779 if d in early else 959
    for k in range(2, 78):
        m_end = 570 + 5 * k + 4
        if m_end > lastm:
            break
        recs.append((d, k, o.get(570 + 5 * (k - 2), np.nan), c.get(m_end, np.nan), o.get(570 + 5 * k, np.nan), c.get(570 + 5 * k + 4, np.nan),
                     o.get(570 + 5 * k - 5, np.nan), c.get(570 + 5 * k - 1, np.nan)))
R = pd.DataFrame(recs, columns=["date", "k", "o15", "c15", "o_start", "c_start", "o_prev", "c_prev"])
di_r = R.date.map(FDI).values; kk = R.k.values
y15 = R.c15.values / R.o15.values - 1
for nm, num in (("F_spy_nf_15m", "nf_num"), ("F_spy_np_15m", "np_num")):
    C = CS[("SPY", num)]
    x = C[di_r, kk + 1] - C[di_r, kk - 2]
    per = {}
    for y in YEARS:
        msk = R.date.str[:4].values == y
        per[y] = round(bal_acc(x[msk], y15[msk])[0], 1)
    ida[nm] = dict(per_year=per, worst=min(per.values()), PASS=bool(min(per.values()) >= 65.0))
for sym in ("QQQ", "IWM"):
    C = CS[(sym, "np_num")]
    x = C[di_r, kk + 1] - C[di_r, kk - 2]
    ida[f"F_{sym.lower()}_np_15m (vs SPY, report only)"] = round(bal_acc(x, y15)[0], 1)
C1b_ = CS[("SPY", "nf_num")]
one = C1b_[di_r, kk + 1] - C1b_[di_r, kk]
ida["convention_check"] = dict(bucket_vs_bar_starting_at_stamp=round(bal_acc(one, R.c_start.values / R.o_start.values - 1)[0], 1),
                               bucket_vs_bar_ending_at_stamp=round(bal_acc(one, R.c_prev.values / R.o_prev.values - 1)[0], 1))
STEP_A = bool(ida["F_spy_nf_15m"]["PASS"] and ida["F_spy_np_15m"]["PASS"])
P(f"STEP A identification: {json.dumps(ida)} -> {'PASS' if STEP_A else 'FAIL'} ({time.time() - T0:.0f}s)")
if not STEP_A:
    json.dump(dict(step_A=ida, STEP_A_PASS=False, note="step B not run (prereg)"), open(os.path.join(OUT, "L3F_summary_v1.json"), "w"), indent=1)
    sys.exit(0)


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


RESULTS = dict(step_A=ida, STEP_A_PASS=True)
FIDX = list(range(0, 0))  # set per candidate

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
FL2 = flow_feats(E2.date.values, E2.minute.values - 570)
X2f = np.column_stack([X2, FL2]); fidx2 = list(range(X2.shape[1], X2f.shape[1]))
g0 = E2.day_idx.values * 1000 + E2.minute.values + 1; g1 = E2.day_idx.values * 1000 + E2.flat.values + 1
for side, col, ref in (("long", "c2_long", 0.5337), ("short", "c2_short", 0.5339)):
    y = (E2[col].values > 0).astype(int)
    q0, qf, ins, sh = cpcv_pair(X2, X2f, y, E2.date.values, E2.day_idx.values, g0, g1, fidx2 + [X2f.shape[1] + i for i in range(0)])
    b = judge(f"C2_{side}_base", y, q0, E2.date.values, level=0.975)
    assert abs(b["auc_oos"] - ref) <= 0.0005, f"C2 {side} baseline {b['auc_oos']} does not reproduce the fast gate {ref}"
    q1 = judge(f"C2f_{side}", y, qf, E2.date.values, level=0.975); q2 = paired(f"C2f_{side}", y, q0, qf, E2.date.values, level=0.975)
    RESULTS[f"C2_{side}"] = dict(baseline=b, Q1=q1, Q2=q2, GO=bool(q1["PASS"] and q2["PASS"]), in_sample=ins, flow_contribution=sh,
                                 deciles_flow=deciles(y, qf), deciles_base=deciles(y, q0))
    P(f"C2 {side}: base {b['auc_oos']} | +flow {q1['auc_oos']} {q1['ci']} Q1 {q1['PASS']} | delta {q2['delta_auc']} {q2['ci']} "
      f"{q2['years_positive']}/8 Q2 {q2['PASS']} ({time.time() - T0:.0f}s)")
    pd.DataFrame(dict(date=E2.date, minute=E2.minute, y=y, p_base=q0, p_flow=qf)).to_parquet(os.path.join(OUT, f"L3F_C2_{side}_oos_v1.parquet"))

# ---------------- C1 (verbatim events and labels; all 72 setups + 19 level tests, 13 families)
dirs = pd.read_csv(os.path.join(MM, "L4S_SETUP_DIRECTIONS_v1.csv"))
L4s = load("L4s", list(dirs.column))
ends = {"15m": set(range(14, 390, 15)), "1h": set(list(range(59, 360, 60)) + [389]), "4h": {239, 389}, "daily": {389}}
vix_daily = {"CONNORS_R5", "GIOT_VIX90"}
ev = []
tt = L4s["t"].values
for _, r in dirs.iterrows():
    a = L4s[r.column].values
    hit = ((a == 0) & (tt == -1)) if r.setup in vix_daily else ((a == 0) & np.isin(tt, list(ends[r.tf])))
    for i in np.where(hit)[0]:
        ev.append((L4s.date.values[i], int(tt[i]), int(r.dir), family(r.setup)))
tt_f = F["t"].values
for c in TOUCH:
    a = F[c].values
    for i in np.where(np.isfinite(a) & (a != 0))[0]:
        ev.append((F.date.values[i], int(tt_f[i]), int(np.sign(a[i])), "L2SW" if c.startswith("L2_sw") else "L2DAY"))
EV = pd.DataFrame(ev, columns=["date", "t_event", "dir", "family"])
LB = build_stage2_triple_barrier_events(W, base.drop(columns=["B_open", "B_close"]).assign(minute=base.minute.astype(np.int16)),
                                        stride=1, horizon_min=60, k_sl=1.0, k_tp=1.0)
LB["t"] = LB.minute.astype(int) - 570
lab_days = sorted(set(LB.date)); first_t = LB.groupby("date").t.min().to_dict(); last_t = LB.groupby("date").t.max().to_dict()
lab_key = set(zip(LB.date, LB.t)); nxt = dict(zip(lab_days[:-1], lab_days[1:]))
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
lab = LB.set_index(["date", "t"]).loc[list(zip(EV.date_dec, EV.t_dec))]
EV["net"] = np.where(EV.dir > 0, lab.long_net_ret.values, lab.short_net_ret.values)
EV["exit_min"] = np.where(EV.dir > 0, lab.long_exit_min.values, lab.short_exit_min.values)
EV["day_idx"] = lab.day_idx.values
y = (EV.net.values > 0).astype(int)
X1 = np.column_stack([Fi.loc[list(zip(EV.date_dec, EV.t_dec + 570)), FIXED].values.astype(float), EV.dir.values, EV[FAMILIES].values])
FR = flow_feats(EV.date_dec.values, EV.t_dec.values)
s = EV.dir.values.astype(float)[:, None]
FA = np.where(np.isin(FLOW_COLS, DIRECTIONAL)[None, :], FR * s, FR)  # aligned to the trigger direction, activity unaligned
X1f = np.column_stack([X1, FA]); fidx1 = list(range(X1.shape[1], X1f.shape[1]))
g0 = EV.day_idx.values * 1000 + EV.t_dec.values + 571; g1 = EV.day_idx.values * 1000 + EV.exit_min.values
P(f"C1 samples {len(EV):,}; flow inputs missing share {np.isnan(FR).mean():.3f}; fitting ({time.time() - T0:.0f}s)")
q0, qf, ins, sh = cpcv_pair(X1, X1f, y, EV.date_dec.values, EV.day_idx.values, g0, g1, fidx1)
b = judge("C1_base", y, q0, EV.date_dec.values)
assert abs(b["auc_oos"] - 0.5308) <= 0.0005, f"C1 baseline {b['auc_oos']} does not reproduce the fast gate 0.5308"
q1 = judge("C1f", y, qf, EV.date_dec.values); q2 = paired("C1f", y, q0, qf, EV.date_dec.values, level=0.95)
RESULTS["C1"] = dict(baseline=b, Q1=q1, Q2=q2, GO=bool(q1["PASS"] and q2["PASS"]), in_sample=ins, flow_contribution=sh,
                     deciles_flow=deciles(y, qf), deciles_base=deciles(y, q0))
P(f"C1: base {b['auc_oos']} | +flow {q1['auc_oos']} {q1['ci']} Q1 {q1['PASS']} | delta {q2['delta_auc']} {q2['ci']} "
  f"{q2['years_positive']}/8 Q2 {q2['PASS']} ({time.time() - T0:.0f}s)")
pd.DataFrame(dict(date=EV.date_dec, t=EV.t_dec, dir=EV.dir, y=y, p_base=q0, p_flow=qf)).to_parquet(os.path.join(OUT, "L3F_C1_oos_v1.parquet"))
RESULTS["ledger"] = "428,590 -> 428,593"; RESULTS["elapsed_s"] = round(time.time() - T0, 1)
json.dump(RESULTS, open(os.path.join(OUT, "L3F_summary_v1.json"), "w"), indent=1)
P(f"done in {time.time() - T0:.0f}s")
