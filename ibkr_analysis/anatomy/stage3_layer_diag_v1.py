"""Layer-by-layer diagnostic (DIAG_2026-11-23_layer-by-layer_v1.md). Diagnostic only: nothing is chosen or traded.
Same 50,509 C1b trigger rows, 13 input groups x 2 labels (DIRECTION = the trigger's trade wins after costs; VOLATILITY = next-60-min
range above its same-minute median of the previous 60 sessions). Fast-gate model, 28 purged calendar-year splits, per-split HMM.
python -I stage3_layer_diag_v1.py <mm dir> <C1b out dir> <out dir>
"""
import json
import os
import sys
import time

import numpy as np
import pandas as pd

MM, C1B, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, MM)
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
FAMCSV = pd.read_csv(os.path.join(MM, "STAGE3_INPUT_FAMILIES_v1.csv"))
COLS = list(FAMCSV[FAMCSV.candidate == "C1b_optA"].sort_values("position").input)
FAM_OF = dict(zip(FAMCSV[FAMCSV.candidate == "C1b_optA"].input, FAMCSV[FAMCSV.candidate == "C1b_optA"].family))
FIXED = COLS[:41]
GROUPS = {
    "L1 trend structure": ["trend"], "L1 volatility + regime": ["volatility_regime"], "L2 levels": ["location"],
    "L3 all": ["participation", "candles", "volume_sequences", "contraction", "momentum", "flow"],
    "L3a participation": ["participation"], "L3b candles": ["candles"], "L3c volume sequences": ["volume_sequences"],
    "L3c contraction": ["contraction"], "L3d momentum": ["momentum"], "L3e flow": ["flow"],
    "L4 setups + daily": ["trigger", "daily"], "Time of day": ["time"], "All layers": sorted(set(FAM_OF.values())),
}

# ---------------- data
W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
EV = pd.read_parquet(os.path.join(C1B, "stage3_C1b_events_v1.parquet"))
EV["date_dec"] = EV.date_dec.astype(str)


def load(block, cols):
    d = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", block, f"{y}.parquet"), columns=["date", "minute"] + cols) for y in YEARS],
                  ignore_index=True)
    d["date"] = d["date"].astype(str); d["minute"] = d["minute"].astype(int)
    return d


keys = pd.DataFrame(dict(date=EV.date_dec.values, minute=EV.t_dec.values.astype(int) + 570))
BLOCK_OF = lambda c: "base" if (c == "t" or c.startswith("B_")) else c.split("_")[0]  # noqa: E731  t / B_* live in base
Fx = keys.copy()
for blk in ("base", "L1", "L2", "L3a", "L4"):
    cols = [c for c in FIXED if BLOCK_OF(c) == blk]
    d = load(blk, [c for c in cols if c != "t"] + (["t"] if "t" in cols else []))
    Fx = Fx.merge(d[["date", "minute"] + cols], on=["date", "minute"], how="left", validate="many_to_one")
assert Fx[FIXED].shape[1] == 41 and len(Fx) == len(EV)
X = np.column_stack([Fx[FIXED].values.astype(float), EV[COLS[41:len(COLS) - 4]].values.astype(float)])  # FIXED + dir + FAM + CX
assert X.shape[1] == len(COLS) - 4
# HMM inputs on the pre-open row 569 (as stage3_fastgate_v1.py): L4 VIX columns + Wave 1B AFML columns
l4_569 = load("L4", [c for c in HMM_BASE_COLS if c.startswith("L4_")]).query("minute == 569").drop(columns="minute").set_index("date")
w1b = pd.concat([pd.read_parquet(os.path.join(MM, "antigravity_replay", "wave1b_v1", f"{y}.parquet"),
                                 columns=["date", "minute"] + [c for c in HMM_BASE_COLS if c.startswith("AFML_")]) for y in YEARS])
w1b["date"] = w1b["date"].astype(str)
DAY569 = l4_569.join(w1b[w1b.minute == 569].drop(columns="minute").set_index("date"))[list(HMM_BASE_COLS)]
P(f"data loaded: {len(EV):,} rows, {X.shape[1]} inputs + 4 HMM ({time.time() - T0:.0f}s)")

# ---------------- labels
y_dir = EV.y.values.astype(int)
day_idx = EV.day_idx.values.astype(int); tdec = EV.t_dec.values.astype(int)
R = np.full((W.n, 390), np.nan)
early = set(__import__("antigravity_replay.a100_run_stage2_minute", fromlist=["NYSE_EARLY_CLOSES"]).NYSE_EARLY_CLOSES)
for t in range(W.start_idx, W.n):
    pi = int(W.panel_idx[t]); o, h, l = np.asarray(W.m_open[pi], float), np.asarray(W.m_high[pi], float), np.asarray(W.m_low[pi], float)
    lim = (777 if str(W.dates[t]) in early else 957) + 1 - 570
    hh = pd.Series(h[:lim][::-1]).rolling(60, min_periods=1).max().values[::-1]
    ll = pd.Series(l[:lim][::-1]).rolling(60, min_periods=1).min().values[::-1]
    k = np.arange(390) + 1
    ok = k < lim
    R[t, ok] = (hh[k[ok]] - ll[k[ok]]) / o[k[ok]]
# median of the previous 60 sessions that HAVE this minute (early closes lack the afternoon; a plain rolling window would drop
# every afternoon row for 60 sessions after each early close)
MED = np.full_like(R, np.nan)
for tt in range(390):
    rows = np.where(np.isfinite(R[:, tt]))[0]
    MED[rows, tt] = pd.Series(R[rows, tt]).shift(1).rolling(60, min_periods=60).median().values
r_ev, m_ev = R[day_idx, tdec], MED[day_idx, tdec]
keep_vol = np.isfinite(r_ev) & np.isfinite(m_ev)
y_vol = (r_ev > m_ev).astype(int)
P(f"labels: direction base {y_dir.mean():.3f} on {len(y_dir):,}; volatility base {y_vol[keep_vol].mean():.3f} on {int(keep_vol.sum()):,} "
  f"({time.time() - T0:.0f}s)")

# ---------------- splits, HMM and weights (cached once; the same for every group)
dates = EV.date_dec.values; yrs = np.array([d[:4] for d in dates])
year_bounds = {yi: (int(np.where(W.yr == y)[0][0]), int(np.where(W.yr == y)[0][-1])) for yi, y in enumerate(YEARS)}
SPLITS, PATHS = build_k8_paths()


def hmm_feats(fit_years, seed):
    yy = np.array([d[:4] for d in DAY569.index]); Xd = DAY569.values.astype(float)
    ok = np.isin(yy, list(fit_years)) & np.isfinite(Xd).all(1)
    hm = CausalStickyHMM(n_states=3, sticky_kappa=10.0, n_iter=25, seed=seed).fit(Xd[ok])
    p, ent = hm.filter_causal(np.where(np.isfinite(Xd), Xd, np.nanmedian(Xd[ok], axis=0)))
    return pd.DataFrame(np.column_stack([p, ent]), index=DAY569.index).reindex(dates).values


MASKS = [calendar_year_cpcv_masks(yrs, day_idx, day_idx, sp, year_bounds)[:2] for sp in SPLITS]
H = [hmm_feats(sorted(set(yrs[tr])), 42 + s) for s, (tr, _) in enumerate(MASKS)]
H_all = hmm_feats(YEARS, 42)
g0 = day_idx * 1000 + tdec + 571
g1_dir = day_idx * 1000 + EV.exit_min.values.astype(int)
g1_vol = g0 + 60
P(f"splits and HMM cached ({time.time() - T0:.0f}s)")


def fit_predict(Xtr, ytr, wtr, Xte, seed):
    med = np.nanmedian(Xtr, axis=0); med = np.where(np.isfinite(med), med, 0.0)
    a = np.where(np.isnan(Xtr), med, Xtr); b = np.where(np.isnan(Xte), med, Xte)
    mu, sd = a.mean(0), a.std(0); sd = np.where(sd > 1e-12, sd, 1.0)
    Ztr, Zte = (a - mu) / sd, (b - mu) / sd
    lr = LogisticRegression(C=0.1, max_iter=2000).fit(Ztr, ytr, sample_weight=wtr)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=1000, n_estimators=200, learning_rate=0.05, subsample=0.8,
                            subsample_freq=1, colsample_bytree=0.8, reg_lambda=10.0, random_state=seed, verbose=-1)
    gb.fit(Ztr, ytr, sample_weight=wtr)
    return 0.5 * (lr.predict_proba(Zte)[:, 1] + gb.predict_proba(Zte)[:, 1])


def judge(y, p, d, n_boot=2000, seed=7):
    auc = roc_auc_score(y, p)
    ud, inv = np.unique(d, return_inverse=True)
    order = np.argsort(inv, kind="stable"); st = np.searchsorted(inv[order], np.arange(len(ud))); en = np.r_[st[1:], len(inv)]
    rng = np.random.default_rng(seed); boots = []
    for _ in range(n_boot):
        idx = np.concatenate([order[st[k]:en[k]] for k in rng.integers(0, len(ud), len(ud))])
        boots.append(roc_auc_score(y[idx], p[idx]))
    lo, hi = np.percentile(boots, [2.5, 97.5])
    yy = np.array([x[:4] for x in d])
    per_year = {k: round(float(roc_auc_score(y[yy == k], p[yy == k])), 4) for k in YEARS}
    return dict(auc_oos=round(float(auc), 4), ci95=[round(float(lo), 4), round(float(hi), 4)],
                years_above_half=int(sum(v > 0.5 for v in per_year.values())), auc_by_year=per_year)


W_CACHE = {}
for lab, keep, g1 in (("direction", np.ones(len(EV), bool), g1_dir), ("volatility", keep_vol, g1_vol)):
    W_CACHE[lab] = [compute_uniqueness_weights(g0[tr & keep], g1[tr & keep], np.ones(int((tr & keep).sum())))[0] for tr, _ in MASKS]
    W_CACHE[lab + "_all"] = compute_uniqueness_weights(g0[keep], g1[keep], np.ones(int(keep.sum())))[0]

RES = []
for lab, y, keep in (("direction", y_dir, np.ones(len(EV), bool)), ("volatility", y_vol, keep_vol)):
    for gname, fams in GROUPS.items():
        idx = [j for j, c in enumerate(COLS) if FAM_OF[c] in fams]
        preds = np.full((len(EV), len(SPLITS)), np.nan)
        for s, (tr, te) in enumerate(MASKS):
            XA = np.column_stack([X, H[s]])[:, idx]
            trk, tek = tr & keep, te & keep
            preds[tek, s] = fit_predict(XA[trk], y[trk], W_CACHE[lab][s], XA[tek], 42 + s)
        p = np.nanmean(preds[keep], axis=1)
        assert (np.isfinite(preds[keep]).sum(1) == 7).all()
        XA = np.column_stack([X, H_all])[:, idx]
        p_in = fit_predict(XA[keep], y[keep], W_CACHE[lab + "_all"], XA[keep], 42)
        r = dict(label=lab, group=gname, n_inputs=len(idx), n_rows=int(keep.sum()), base_rate=round(float(y[keep].mean()), 4),
                 **judge(y[keep], p, dates[keep]), auc_in_sample=round(float(roc_auc_score(y[keep], p_in)), 4))
        RES.append(r)
        P(f"{lab:10s} | {gname:24s} | {len(idx):3d} inputs | OOS {r['auc_oos']:.4f} {r['ci95']} | {r['years_above_half']}/8 yrs | "
          f"in-sample {r['auc_in_sample']:.4f} ({time.time() - T0:.0f}s)")

with open(os.path.join(OUT, "layer_diag_v1.json"), "w") as fh:
    json.dump(dict(diag="DIAG_2026-11-23_layer-by-layer_v1.md", results=RES, ledger="428,564 -> 428,590", elapsed_s=round(time.time() - T0, 1)),
              fh, indent=1)
P(f"done in {time.time() - T0:.0f}s")
