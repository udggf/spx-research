"""Stage 4 P2 "C2f-Clean-8" (PREREG_STAGE4_P2_c2f-clean-8_v1.md, fixed before running). Fast gate only: out-of-sample AUC per head.
Rows: 8 decision times, C2 labels. 25 lean inputs (decomposed order flow, AAPL + TSLA, previous-day flow, flow-vs-price residuals
fitted inside each split, vol-normalised context). Robust scaling + clipping, return-magnitude weights equalised per time of day,
balanced classes, lighter LightGBM, no HMM. Antigravity audits before the run.
python -I stage4_P2_c2f_clean8_v1.py <mm dir> <flow extract incl. AAPL / TSLA (NY dates <= 2023-12-31)> <out dir>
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
from antigravity_replay.a100_run_wave1 import build_k8_paths, calendar_year_cpcv_masks  # noqa: E402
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
ROWS_FULL, ROWS_EARLY = [599, 629, 689, 719, 779, 809, 869, 899], [599, 629, 689, 719]
COST = 0.029
INPUTS = (["F_spy_np_15m", "F_spy_np_60m", "F_spy_np_sess", "F_spy_nf_15m", "F_spy_nf_sess", "F_spy_call_aggr_15m", "F_spy_call_aggr_sess",
           "F_spy_put_aggr_15m", "F_spy_put_aggr_sess", "F_spy_aggr_share_15m", "F_spy_pc_sess", "F_spy_act_15m", "F_qqq_np_sess",
           "F_iwm_np_sess", "F_megacap_np_sess", "F_spy_np_prevday", "F_spy_pc_prevday", "D_np15_resid", "D_npsess_resid"]
          + ["B_minutes_to_close", "gap_atr", "vwap_h", "R_range_pos", "rv_atr", "L4_vix_pct252_prev"])
assert len(INPUTS) == 25
FLOW_IDX = list(range(19))


def load(block, cols):
    d = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", block, f"{y}.parquet"), columns=["date", "minute"] + cols) for y in YEARS],
                  ignore_index=True)
    d["date"] = d["date"].astype(str); d["minute"] = d["minute"].astype(int)
    return d


W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
base = load("base", ["B_ffill", "B_minutes_to_close", "B_gap_bp", "B_close", "B_hi_sofar", "B_lo_sofar", "B_vwap_hlc3"])
l1 = load("L1", ["L1_rv60_bp", "L1_atr_bp_daily"]); l4 = load("L4", ["L4_vix_pct252_prev"])
M = base.merge(l1, on=["date", "minute"], validate="one_to_one").merge(l4, on=["date", "minute"], validate="one_to_one")
Mi = M.set_index(["date", "minute"])
early = set(NYSE_EARLY_CLOSES)
ff = set(zip(M.loc[M.B_ffill == 1, "date"], M.loc[M.B_ffill == 1, "minute"]))
keys = set(zip(M.date, M.minute))
year_bounds = {yi: (int(np.where(W.yr == y)[0][0]), int(np.where(W.yr == y)[0][-1])) for yi, y in enumerate(YEARS)}
SPLITS, PATHS = build_k8_paths()

# ---------------- rows and C2 labels (C2 logic, 8 times)
recs = []
for t in range(W.start_idx, W.n):
    d = str(W.dates[t])
    if not W.is_full_day[t] or t == 0:
        continue
    for m in (ROWS_EARLY if d in early else ROWS_FULL):
        if (d, m) in keys and (d, m) not in ff and (d, m + 1) not in ff:
            pi = int(W.panel_idx[t]); o = W.m_open[pi]; flat = 777 if d in early else 957
            ent = float(o[m + 1 - 570]); ex = float(o[flat + 1 - 570])
            recs.append(dict(day_idx=t, date=d, minute=m, lng=((ex - ent) - COST) / ent, sht=((ent - ex) - COST) / ent, xm=flat + 1))
E = pd.DataFrame(recs)
G = Mi.loc[list(zip(E.date, E.minute))].reset_index()
P(f"{len(E):,} rows ({time.time() - T0:.0f}s)")

# ---------------- flow inputs
FS = FlowState(FLOWX)  # SPY / QQQ / IWM quantities exactly as L3f
FLW = FS.feats(E.date.values, E.minute.values - 570)
fl = lambda c: FLW[:, FLOW_COLS.index(c)]  # noqa: E731
X = {c: fl(c) for c in ("F_spy_np_15m", "F_spy_np_60m", "F_spy_np_sess", "F_spy_nf_15m", "F_spy_nf_sess", "F_spy_pc_sess", "F_spy_act_15m",
                        "F_qqq_np_sess", "F_iwm_np_sess")}
FL = pd.read_parquet(FLOWX)
assert FL.date.max() <= "2023-12-31"
FL = FL[(FL["mod"] >= 570) & (FL["mod"] <= 970) & ((FL["mod"] - 570) % 5 == 0)].copy()
FL["k"] = ((FL["mod"] - 570) // 5).astype(int)
DAYS = FS.days; DI = FS.fdi
QTY = {"cap": "call_ask_premium", "cbp": "call_bid_premium", "cp": "call_premium", "pap": "put_ask_premium", "pbp": "put_bid_premium",
       "pp": "put_premium", "cav": "call_ask_volume", "cbv": "call_bid_volume", "pav": "put_ask_volume", "pbv": "put_bid_volume",
       "cv": "call_volume", "pv": "put_volume"}
CS = {}
for sym in ("SPY", "AAPL", "TSLA"):
    g = FL[FL.symbol == sym]
    have = np.zeros(len(DAYS), bool); have[[DI[d] for d in g.date.unique() if d in DI]] = True
    g = g[g.date.isin(DI)]
    for q, col in QTY.items():
        Mq = np.zeros((len(DAYS), 81)); Mq[g.date.map(DI).values, g.k.values] = g[col].fillna(0.0).values
        C = np.concatenate([np.zeros((len(DAYS), 1)), np.cumsum(Mq, axis=1)], axis=1); C[~have] = np.nan
        CS[(sym, q)] = C
di = np.array([DI.get(d, -1) for d in E.date]); okd = di >= 0; dis = np.where(okd, di, 0)
n = np.clip((E.minute.values - 570 + 1) // 5, 0, 81)


def ws(sym, q, w):
    C = CS[(sym, q)]; lo = np.zeros_like(n) if w is None else np.maximum(n - w, 0)
    return np.where(okd, C[dis, n] - C[dis, lo], np.nan)


def ratio(num, den):
    return np.where(np.isfinite(den), np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0), np.nan)


for w, nm in ((3, "15m"), (None, "sess")):
    X[f"F_spy_call_aggr_{nm}"] = ratio(ws("SPY", "cap", w) - ws("SPY", "cbp", w), ws("SPY", "cp", w))
    X[f"F_spy_put_aggr_{nm}"] = ratio(ws("SPY", "pap", w) - ws("SPY", "pbp", w), ws("SPY", "pp", w))
X["F_spy_aggr_share_15m"] = ratio(ws("SPY", "cav", 3) + ws("SPY", "cbv", 3) + ws("SPY", "pav", 3) + ws("SPY", "pbv", 3),
                                  ws("SPY", "cv", 3) + ws("SPY", "pv", 3))
num_m = sum(ws(s, "cap", None) - ws(s, "cbp", None) - (ws(s, "pap", None) - ws(s, "pbp", None)) for s in ("AAPL", "TSLA"))
den_m = sum(ws(s, "cp", None) + ws(s, "pp", None) for s in ("AAPL", "TSLA"))
X["F_megacap_np_sess"] = ratio(num_m, den_m)
# previous session (the previous day in the flow calendar), all 81 buckets
dprev = np.where(okd & (di > 0), di - 1, 0); okp = okd & (di > 0)


def full(sym, q):
    return np.where(okp, CS[(sym, q)][dprev, 81], np.nan)


npn = full("SPY", "cap") - full("SPY", "cbp") - (full("SPY", "pap") - full("SPY", "pbp"))
X["F_spy_np_prevday"] = ratio(npn, full("SPY", "cp") + full("SPY", "pp"))
X["F_spy_pc_prevday"] = np.log((full("SPY", "pv") + 1.0) / (full("SPY", "cv") + 1.0))
# sanity: the decomposed SPY net premium reproduces the L3f session ratio
chk = ratio(ws("SPY", "cap", None) - ws("SPY", "cbp", None) - (ws("SPY", "pap", None) - ws("SPY", "pbp", None)), ws("SPY", "cp", None) + ws("SPY", "pp", None))
assert np.nanmax(np.abs(chk - X["F_spy_np_sess"])) < 1e-9, "decomposed flow does not reproduce L3f"

# ---------------- price context and the regressors for the residual inputs (fitted per split)
atr_frac = G.L1_atr_bp_daily.values * 1e-4
cls = np.array([float(W.m_close[int(W.panel_idx[t])][m - 570]) for t, m in zip(E.day_idx, E.minute)])
c15 = np.array([float(W.m_close[int(W.panel_idx[t])][m - 15 - 570]) for t, m in zip(E.day_idx, E.minute)])
o930 = np.array([float(W.m_open[int(W.panel_idx[t])][0]) for t in E.day_idx])
af_safe = np.where(np.isfinite(atr_frac) & (atr_frac > 1e-8), atr_frac, np.nanmedian(atr_frac))  # Antigravity M1 (2016-01-04 NaN ATR)
r15 = np.clip((cls / c15 - 1) / (af_safe * math.sqrt(15 / 390)), -4, 4)  # S2: clipped regressor
rsess = np.clip((cls / o930 - 1) / (af_safe * np.sqrt((E.minute.values - 569.0) / 390.0)), -4, 4)  # S1: scaled by elapsed time; S2
X["D_np15_resid"] = np.full(len(E), np.nan); X["D_npsess_resid"] = np.full(len(E), np.nan)  # filled per split
X["B_minutes_to_close"] = G.B_minutes_to_close.values.astype(float)
X["gap_atr"] = G.B_gap_bp.values / G.L1_atr_bp_daily.values
X["vwap_h"] = (1e4 * (G.B_close.values - G.B_vwap_hlc3.values) / G.B_close.values) / (G.L1_atr_bp_daily.values * math.sqrt(60 / 390))
rg = (G.B_hi_sofar - G.B_lo_sofar).values
X["R_range_pos"] = np.where(rg > 0, (G.B_close.values - G.B_lo_sofar.values) / np.where(rg > 0, rg, 1.0), 0.5)
X["rv_atr"] = G.L1_rv60_bp.values / G.L1_atr_bp_daily.values
X["L4_vix_pct252_prev"] = G.L4_vix_pct252_prev.values.astype(float)
XA = np.column_stack([X[c] for c in INPUTS])
miss = {c: round(float(np.isnan(X[c]).mean()), 4) for c in INPUTS if c not in ("D_np15_resid", "D_npsess_resid")}
P(f"inputs built; missing share: {miss} ({time.time() - T0:.0f}s)")
iD1, iD2 = INPUTS.index("D_np15_resid"), INPUTS.index("D_npsess_resid")
i15, isess = INPUTS.index("F_spy_np_15m"), INPUTS.index("F_spy_np_sess")


def with_resid(A, tr_rows, rows):
    """Fill the two residual inputs for `rows` from OLS fits on `tr_rows` only (flow on the same-window SPY return)."""
    B = A[rows].copy()
    for idx_out, idx_f, reg in ((iD1, i15, r15), (iD2, isess, rsess)):
        f_tr, r_tr = A[tr_rows, idx_f], reg[tr_rows]; ok = np.isfinite(f_tr) & np.isfinite(r_tr)
        b, a = np.polyfit(r_tr[ok], f_tr[ok], 1)
        B[:, idx_out] = A[rows, idx_f] - (a + b * reg[rows])
    return B


def robust(Xtr, Xte):
    med = np.nanmedian(Xtr, axis=0); q75, q25 = np.nanpercentile(Xtr, 75, axis=0), np.nanpercentile(Xtr, 25, axis=0)
    iqr = np.where((q75 - q25) > 1e-12, q75 - q25, 1.0); med = np.where(np.isfinite(med), med, 0.0)
    z = lambda M_: np.nan_to_num(np.clip((M_ - med) / iqr, -4, 4), nan=0.0)  # noqa: E731
    return z(Xtr), z(Xte)


def fit_predict(Ztr, ytr, wtr, Zte, seed, share=False):
    # Antigravity M2: class balance is in the weights (weighted class mass 50 / 50), so class_weight=None in both members
    lr = LogisticRegression(C=0.005, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=150, n_estimators=100, learning_rate=0.03, subsample=0.8,
                            subsample_freq=1, colsample_bytree=0.8, reg_lambda=25.0, random_state=seed, verbose=-1)
    gb.fit(Ztr, ytr, sample_weight=wtr)
    p = 0.5 * (lr.predict_proba(Zte)[:, 1] + gb.predict_proba(Zte)[:, 1])
    if not share:
        return p, None
    c_lr = np.abs(Zte * lr.coef_[0]); c_gb = np.abs(gb.booster_.predict(Zte, pred_contrib=True)[:, :-1])
    return p, dict(lr=float(c_lr[:, FLOW_IDX].sum(1).mean() / max(c_lr.sum(1).mean(), 1e-12)),
                   gb=float(c_gb[:, FLOW_IDX].sum(1).mean() / max(c_gb.sum(1).mean(), 1e-12)))


def train_weights(net, y, mins, af):
    """Return-magnitude weights (capped at 3), then raked so every time of day has equal total weight AND the two classes have equal
    weighted mass (Antigravity M1: NaN-safe ATR; M2: explicit class balance instead of class_weight)."""
    af = np.where(np.isfinite(af) & (af > 1e-8), af, np.nanmedian(af))
    w = np.minimum(np.abs(net) / af, 3.0)
    w = np.where(np.isfinite(w) & (w > 0), w, np.nanmedian(w[np.isfinite(w) & (w > 0)]))
    n = len(w)
    for _ in range(20):
        for m in np.unique(mins):
            k = mins == m; w[k] *= (n / len(np.unique(mins))) / w[k].sum()
        for c in (0, 1):
            k = y == c; w[k] *= (n / 2.0) / w[k].sum()
    return w * n / w.sum()


def judge(y, p, dates, level=0.975, n_boot=2000, seed=7):
    auc = roc_auc_score(y, p)
    ud, inv = np.unique(np.array(dates), return_inverse=True)
    order = np.argsort(inv, kind="stable"); st = np.searchsorted(inv[order], np.arange(len(ud))); en = np.r_[st[1:], len(inv)]
    rng = np.random.default_rng(seed); boots = []
    for _ in range(n_boot):
        idx = np.concatenate([order[st[k]:en[k]] for k in rng.integers(0, len(ud), len(ud))])
        if len(np.unique(y[idx])) == 2:
            boots.append(roc_auc_score(y[idx], p[idx]))
    lo, hi = np.percentile(boots, [100 * (1 - level) / 2, 100 * (1 + level) / 2])
    yrs = np.array([d[:4] for d in dates])
    per = {k: round(float(roc_auc_score(y[yrs == k], p[yrs == k])), 4) for k in YEARS}
    return dict(auc_oos=round(float(auc), 4), ci=[round(float(lo), 4), round(float(hi), 4)], ci_level=level,
                mean_per_year=round(float(np.mean(list(per.values()))), 4), years_above_half=int(sum(v > 0.5 for v in per.values())), auc_by_year=per)


dates = E.date.values; day_idx = E.day_idx.values.astype(int); yrs = np.array([d[:4] for d in dates]); mins = E.minute.values
RES = {}
for head, col in (("long", "lng"), ("short", "sht")):
    net = E[col].values; y = (net > 0).astype(int)
    preds = np.full((len(E), len(SPLITS)), np.nan); shares = []
    for s_i, sp in enumerate(SPLITS):
        tr, te, _ = calendar_year_cpcv_masks(yrs, day_idx, day_idx, sp, year_bounds)
        tri, tei = np.where(tr)[0], np.where(te)[0]
        Atr, Ate = with_resid(XA, tri, tri), with_resid(XA, tri, tei)
        Ztr, Zte = robust(Atr, Ate)
        w = train_weights(net[tri], y[tri], mins[tri], atr_frac[tri])
        preds[tei, s_i], sh = fit_predict(Ztr, y[tri], w, Zte, 42 + s_i, share=True); shares.append(sh)
    p = np.nanmean(preds, axis=1)
    assert (np.isfinite(preds).sum(1) == 7).all()
    alli = np.arange(len(E)); Aall = with_resid(XA, alli, alli); Zall, _ = robust(Aall, Aall)
    p_in = fit_predict(Zall, y, train_weights(net, y, mins, atr_frac), Zall, 42)[0]
    r = judge(y, p, dates)
    r["auc_in_sample"] = round(float(roc_auc_score(y, p_in)), 4); r["is_oos_gap"] = round(r["auc_in_sample"] - r["auc_oos"], 4)
    q = pd.qcut(pd.Series(p).rank(method="first"), 10, labels=False); dec = pd.Series(y).groupby(q).mean()
    r.update(n=int(len(E)), base_rate=round(float(y.mean()), 4), top10_win=round(float(dec.iloc[-1]), 4), bottom10_win=round(float(dec.iloc[0]), 4),
             flow_share=dict(lr=round(float(np.mean([s["lr"] for s in shares])), 3), gb=round(float(np.mean([s["gb"] for s in shares])), 3)))
    r["PASS"] = bool(r["auc_oos"] >= 0.60 and r["ci"][0] > 0.5 and r["years_above_half"] >= 7 and r["is_oos_gap"] <= 0.05)
    RES[head] = r
    P(f"P2 {head}: OOS {r['auc_oos']} {r['ci']} | mean per-year {r['mean_per_year']} | {r['years_above_half']}/8 | in-sample {r['auc_in_sample']} "
      f"(gap {r['is_oos_gap']}) | top10 {r['top10_win']} vs base {r['base_rate']} | flow share {r['flow_share']} | PASS {r['PASS']} ({time.time() - T0:.0f}s)")
    pd.DataFrame(dict(date=dates, minute=mins, y=y, net=net, p_oos=p)).to_parquet(os.path.join(OUT, f"P2_{head}_oos_v1.parquet"))
json.dump(dict(prereg="PREREG_STAGE4_P2_c2f-clean-8_v1.md", results=RES, ledger="428,609 -> 428,611", elapsed_s=round(time.time() - T0, 1)),
          open(os.path.join(OUT, "P2_summary_v1.json"), "w"), indent=1)
P(f"done in {time.time() - T0:.0f}s")
