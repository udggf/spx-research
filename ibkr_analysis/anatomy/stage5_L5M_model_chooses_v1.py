"""Stage 5 L5-M: the model chooses the strategy (PREREG_STAGE5_L5M_model-chooses-strategy_v1.md, fixed before running).
14 trade heads (side x holding time x exit) scored at every 30-minute decision point from all layer inputs; a mechanical EV policy picks.
Data loading / regime inputs / stop simulator follow stage4_strategy_menu_v1.py; model / weights / scaling are P2's.
python -I stage5_L5M_model_chooses_v1.py <mm dir> <flow extract (NY dates <= 2023-12-31)> <out dir>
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
FIXED = (["t", "B_minutes_to_close"]
         + [f"L1_ruleA_{tf}" for tf in ("1m", "15m", "1h", "4h", "daily")] + [f"L1_state_{tf}" for tf in ("15m", "1h", "daily")]
         + [f"L1_dH_bp_{tf}" for tf in ("15m", "1h", "daily")] + [f"L1_dL_bp_{tf}" for tf in ("15m", "1h", "daily")]
         + ["L1_rv60_bp", "L1_atr_bp_daily", "L4_vix_prev", "L4_vix_pct252_prev"]
         + [f"L2_{x}_d_bp" for x in ("PDH", "PDL", "PDC", "ORH", "ORL", "POC", "VAH", "VAL")]
         + ["L2_sw15m_up1_d_bp", "L2_sw15m_dn1_d_bp", "L2_swdaily_up1_d_bp", "L2_swdaily_dn1_d_bp"]
         + ["L3a_rvol_15m", "L3a_rvol_1h", "L3a_rvol_daily", "L3a_xform_ratio_15m", "B_gap_bp"]
         + ["L4_B_cumrsi2_prev", "L4_B_above200_prev", "L4_dow", "L4_tdom"])
assert len(FIXED) == 41
REGIME = ["R_volratio", "R_er_30", "R_er_60", "R_range_pos"]
INPUTS = FIXED + FLOW_COLS + REGIME
assert len(INPUTS) == 57
COST = 0.029
LEVEL = 1 - 0.05 / 14
HEADS = [(s, h) for s in (1, -1) for h in ("H15", "H60", "H60S", "HC", "HCS", "HN", "H3D")]
HNAME = lambda s, h: ("L_" if s > 0 else "S_") + h  # noqa: E731


def load(block, cols):
    parts = [pd.read_parquet(os.path.join(MM, "out", "full", block, f"{y}.parquet"), columns=["date", "minute", "t"] + cols) for y in YEARS]
    d = pd.concat(parts, ignore_index=True); d["date"] = d["date"].astype(str)
    return d


W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
base = load("base", ["B_minutes_to_close", "B_gap_bp", "B_ffill", "B_close", "B_hi_sofar", "B_lo_sofar"])
F = base[["date", "minute", "t", "B_minutes_to_close", "B_gap_bp", "B_ffill"]].copy()
for blk in ("L1", "L2", "L3a", "L4"):
    cols = [c for c in FIXED if c.startswith(blk + "_")]
    d = load(blk, cols)
    assert (d["date"].values == F["date"].values).all() and (d["minute"].values == F["minute"].values).all()
    F = pd.concat([F, d[cols]], axis=1)
for c in ("B_close", "B_hi_sofar", "B_lo_sofar"):
    F[c] = base[c].values
year_bounds = {yi: (int(np.where(W.yr == y)[0][0]), int(np.where(W.yr == y)[0][-1])) for yi, y in enumerate(YEARS)}
SPLITS, _ = build_k8_paths()
early = set(NYSE_EARLY_CLOSES)
FS = FlowState(FLOWX)
P(f"data loaded ({time.time() - T0:.0f}s)")

# ---------------- decision rows (the menu's) and the intraday regime inputs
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
pv = F[F.minute.isin(ROWS_FULL)].pivot_table(index="date", columns="minute", values="L1_rv60_bp")
med = pv.copy() * np.nan
for col in pv.columns:
    s = pv[col].dropna(); med.loc[s.index, col] = s.shift(1).rolling(20, min_periods=20).median().values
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
XA = np.column_stack([G[c].values.astype(float) for c in FIXED] + [FL[:, j] for j in range(len(FLOW_COLS))] + [R[c].values for c in REGIME])
P(f"{len(R):,} decision rows; inputs {XA.shape[1]}; missing share {np.round(np.isnan(XA).mean(), 3)} ({time.time() - T0:.0f}s)")

# ---------------- labels for the 14 heads
H = np.array([W.atr14_adj[t - 1] / W.fac[t - 1] * math.sqrt(60 / 390) for t in R.day_idx])
n = len(R)
NET = {HNAME(s, h): np.full(n, np.nan) for s, h in HEADS}
T1 = {HNAME(s, h): np.full(n, -1) for s, h in HEADS}


def flat_k(t):
    return (777 if str(W.dates[t]) in early else 957) + 1 - 570


for i, (t, m) in enumerate(zip(R.day_idx.values, R.minute.values)):
    pi = int(W.panel_idx[t]); o, hi, lo = (np.asarray(a[pi], float) for a in (W.m_open, W.m_high, W.m_low))
    fk = flat_k(t); ek = m + 1 - 570; ent = o[ek]
    for side in (1, -1):
        for h, end in (("H15", min(ek + 15, fk)), ("H60", min(ek + 60, fk)), ("HC", fk)):
            NET[HNAME(side, h)][i] = (side * (o[end] - ent) - COST) / ent; T1[HNAME(side, h)][i] = t
        for h, end in (("H60S", min(ek + 60, fk)), ("HCS", fk)):
            stop = ent - side * H[i]
            hit = np.nonzero((lo[ek:end] <= stop) if side > 0 else (hi[ek:end] >= stop))[0]
            if len(hit):
                k = ek + hit[0]
                beyond = (k > ek) and ((o[k] <= stop) if side > 0 else (o[k] >= stop))
                px = o[k] if beyond else stop
            else:
                px = o[end]
            NET[HNAME(side, h)][i] = (side * (px - ent) - COST) / ent; T1[HNAME(side, h)][i] = t
        if t + 1 < W.n and W.panel_idx[t + 1] >= 0:
            nx = float(np.asarray(W.m_open[int(W.panel_idx[t + 1])], float)[0])
            NET[HNAME(side, "HN")][i] = (side * (nx - ent + W.div[t + 1]) - COST) / ent; T1[HNAME(side, "HN")][i] = t + 1
        if t + 3 < W.n and all(W.panel_idx[t + j] >= 0 for j in (1, 2, 3)):
            x3 = float(np.asarray(W.m_open[int(W.panel_idx[t + 3])], float)[flat_k(t + 3)])
            NET[HNAME(side, "H3D")][i] = (side * (x3 - ent + W.div[t + 1:t + 4].sum()) - COST) / ent; T1[HNAME(side, "H3D")][i] = t + 3
P(f"labels built; win rates { {k: round(float(np.nanmean(v > 0)), 3) for k, v in NET.items()} } ({time.time() - T0:.0f}s)")

dates = R.date.values; day_idx = R.day_idx.values.astype(int); yrs = np.array([d[:4] for d in dates]); mins = R.minute.values
atr_frac = G.L1_atr_bp_daily.values * 1e-4


def robust(Xtr, Xte):
    med_ = np.nanmedian(Xtr, axis=0); q75, q25 = np.nanpercentile(Xtr, 75, axis=0), np.nanpercentile(Xtr, 25, axis=0)
    iqr = np.where((q75 - q25) > 1e-12, q75 - q25, 1.0); med_ = np.where(np.isfinite(med_), med_, 0.0)
    z = lambda M_: np.nan_to_num(np.clip((M_ - med_) / iqr, -4, 4), nan=0.0)  # noqa: E731
    return z(Xtr), z(Xte)


def fit_predict(Ztr, ytr, wtr, Zte, seed):
    lr = LogisticRegression(C=0.005, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=150, n_estimators=100, learning_rate=0.03, subsample=0.8,
                            subsample_freq=1, colsample_bytree=0.8, reg_lambda=25.0, random_state=seed, verbose=-1)
    gb.fit(Ztr, ytr, sample_weight=wtr)
    return 0.5 * (lr.predict_proba(Zte)[:, 1] + gb.predict_proba(Zte)[:, 1])


def train_weights(net, y, mm_, af):
    af = np.where(np.isfinite(af) & (af > 1e-8), af, np.nanmedian(af))
    w = np.minimum(np.abs(net) / af, 3.0)
    w = np.where(np.isfinite(w) & (w > 0), w, np.nanmedian(w[np.isfinite(w) & (w > 0)]))
    nn = len(w)
    for _ in range(20):
        for m_ in np.unique(mm_):
            k = mm_ == m_; w[k] *= (nn / len(np.unique(mm_))) / w[k].sum()
        for c in (0, 1):
            k = y == c; w[k] *= (nn / 2.0) / w[k].sum()
    return w * nn / w.sum()


ud, inv = np.unique(dates, return_inverse=True)
order = np.argsort(inv, kind="stable"); st = np.searchsorted(inv[order], np.arange(len(ud))); en = np.r_[st[1:], len(inv)]
BOOT_DAYS = np.random.default_rng(7).integers(0, len(ud), (2000, len(ud)))


def judge(y, p, msk):
    pos = np.where(msk)[0]; keep = np.zeros(n, bool); keep[pos] = True
    a = roc_auc_score(y[msk], p[msk]); bs = []
    for r in BOOT_DAYS:
        idx = np.concatenate([order[st[k]:en[k]] for k in r]); idx = idx[keep[idx]]
        if len(np.unique(y[idx])) == 2:
            bs.append(roc_auc_score(y[idx], p[idx]))
    q = [100 * (1 - LEVEL) / 2, 100 * (1 + LEVEL) / 2]
    per = {k: round(float(roc_auc_score(y[msk & (yrs == k)], p[msk & (yrs == k)])), 4) for k in YEARS}
    return dict(auc_oos=round(float(a), 4), ci=[round(float(v), 4) for v in np.percentile(bs, q)], ci_level=round(LEVEL, 4),
                years_above_half=int(sum(v > 0.5 for v in per.values())), auc_by_year=per, n=int(msk.sum()))


RES, PRED, EV = {}, {}, {}
for s, h in HEADS:
    name = HNAME(s, h); net = NET[name]; ok = np.isfinite(net); y = (net > 0).astype(int)
    preds = np.full((n, len(SPLITS)), np.nan); evs = np.full((n, len(SPLITS)), np.nan)
    for s_i, sp in enumerate(SPLITS):
        tr, te, _ = calendar_year_cpcv_masks(yrs, day_idx, T1[name], sp, year_bounds)
        tr &= ok; te &= ok
        tri, tei = np.where(tr)[0], np.where(te)[0]
        Ztr, Zte = robust(XA[tri], XA[tei])
        w = train_weights(net[tri], y[tri], mins[tri], atr_frac[tri])
        p = fit_predict(Ztr, y[tri], w, Zte, 42 + s_i)
        gain = net[tri][y[tri] == 1].mean(); loss = -net[tri][y[tri] == 0].mean()
        preds[tei, s_i] = p; evs[tei, s_i] = p * gain - (1 - p) * loss
    assert (np.isfinite(preds[ok]).sum(1) == 7).all()
    PRED[name] = np.nanmean(preds, axis=1); EV[name] = np.nanmean(evs, axis=1)
    Zall, _ = robust(XA[ok], XA[ok])
    p_in = fit_predict(Zall, y[ok], train_weights(net[ok], y[ok], mins[ok], atr_frac[ok]), Zall, 42)
    r = judge(y, PRED[name], ok)
    r["auc_in_sample"] = round(float(roc_auc_score(y[ok], p_in)), 4); r["is_oos_gap"] = round(r["auc_in_sample"] - r["auc_oos"], 4)
    r.update(base_rate=round(float(y[ok].mean()), 4), mean_net_bp=round(float(np.nanmean(net) * 1e4), 2))
    r["PASS"] = bool(r["auc_oos"] >= 0.60 and r["ci"][0] > 0.5 and r["years_above_half"] >= 7 and r["is_oos_gap"] <= 0.05)
    RES[name] = r
    P(f"{name}: OOS {r['auc_oos']} {r['ci']} | {r['years_above_half']}/8 | in-sample {r['auc_in_sample']} (gap {r['is_oos_gap']}) | "
      f"base {r['base_rate']} | mean net {r['mean_net_bp']} bp | PASS {r['PASS']} ({time.time() - T0:.0f}s)")

# ---------------- the policy: highest EV head if EV > 0
names = [HNAME(s, h) for s, h in HEADS]
EVM = np.column_stack([EV[k] for k in names]); NETM = np.column_stack([NET[k] for k in names])
EVM = np.where(np.isfinite(NETM), EVM, -np.inf)
best = np.argmax(EVM, axis=1); best_ev = EVM[np.arange(n), best]; take = best_ev > 0
chosen_net = NETM[np.arange(n), best]
pol = dict(decision_points=int(n), traded=int(take.sum()), share_traded=round(float(take.mean()), 3))
if take.sum() > 0:
    yc = (chosen_net > 0).astype(int)
    pol.update(win_rate=round(float(yc[take].mean()), 4), mean_net_bp=round(float(chosen_net[take].mean() * 1e4), 2),
               picks={names[k]: round(float(v), 3) for k, v in pd.Series(best[take]).value_counts(normalize=True).items()},
               mean_net_bp_by_year={y_: round(float(chosen_net[take & (yrs == y_)].mean() * 1e4), 2) for y_ in YEARS},
               trades_by_year={y_: int((take & (yrs == y_)).sum()) for y_ in YEARS},
               auc_chosen_ev_all_points=round(float(roc_auc_score(yc[np.isfinite(best_ev)], best_ev[np.isfinite(best_ev)])), 4))
    allnet = NETM.ravel(); ok_all = np.isfinite(allnet); allnet = allnet[ok_all]
    rng = np.random.default_rng(11)
    ctrl = [allnet[rng.integers(0, len(allnet), int(take.sum()))].mean() * 1e4 for _ in range(200)]
    pol.update(random_control_mean_bp=round(float(np.mean(ctrl)), 2), random_control_p95_bp=round(float(np.percentile(ctrl, 95)), 2))
P(f"POLICY: {json.dumps(pol)}")
pd.DataFrame(dict(date=dates, minute=mins, **{f"p_{k}": PRED[k] for k in names}, **{f"ev_{k}": EV[k] for k in names},
                  **{f"net_{k}": NET[k] for k in names}, chosen=[names[k] for k in best], take=take)).to_parquet(os.path.join(OUT, "L5M_oos_v1.parquet"))
json.dump(dict(prereg="PREREG_STAGE5_L5M_model-chooses-strategy_v1.md", heads=RES, policy=pol, ledger="428,632 -> 428,646",
               elapsed_s=round(time.time() - T0, 1)), open(os.path.join(OUT, "L5M_summary_v1.json"), "w"), indent=1)
P(f"done in {time.time() - T0:.0f}s")
