"""Stage 4 L5-G: dealer-gamma-conditioned last-half-hour momentum (PREREG_STAGE4_L5G_gamma-last30_v1.md, fixed before running).
One row per full session at 15:30; label = the last 28 minutes (15:30 open -> 15:58 open) after $0.029 / share.
python -I stage4_L5G_gamma_last30_v1.py <mm dir> <flow extract (NY dates <= 2023-12-31)> <out dir>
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
M_DEC, COST = 929, 0.029


def load(block, cols):
    d = pd.concat([pd.read_parquet(os.path.join(MM, "out", "full", block, f"{y}.parquet"), columns=["date", "minute"] + cols) for y in YEARS],
                  ignore_index=True)
    d["date"] = d["date"].astype(str); d["minute"] = d["minute"].astype(int)
    return d[d.minute == M_DEC] if cols and "B_ffill" not in cols else d


W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
bf = load("base", ["B_ffill"])
ff = set(zip(bf.loc[bf.B_ffill == 1, "date"], bf.loc[bf.B_ffill == 1, "minute"]))
B = load("base", ["B_close", "B_prev_close", "B_gap_bp", "B_vwap_hlc3"]).merge(load("L1", ["L1_rv60_bp", "L1_atr_bp_daily"]), on=["date", "minute"]) \
    .merge(load("L4", ["L4_vix_pct252_prev"]), on=["date", "minute"]).set_index("date")
early = set(NYSE_EARLY_CLOSES)
year_bounds = {yi: (int(np.where(W.yr == y)[0][0]), int(np.where(W.yr == y)[0][-1])) for yi, y in enumerate(YEARS)}
SPLITS, PATHS = build_k8_paths()

recs = []
for t in range(W.start_idx, W.n):
    d = str(W.dates[t])
    if not W.is_full_day[t] or t == 0 or d in early or W.panel_idx[t] < 0 or d not in B.index:
        continue
    if (d, M_DEC) in ff or (d, M_DEC + 1) in ff:
        continue
    pi = int(W.panel_idx[t]); o, c = W.m_open[pi], W.m_close[pi]
    ent, ex = float(o[M_DEC + 1 - 570]), float(o[958 - 570])
    pc = float(B.at[d, "B_prev_close"])
    recs.append(dict(day_idx=t, date=d, lng=((ex - ent) - COST) / ent, sht=((ent - ex) - COST) / ent, ret=(ex - ent) / ent,
                     r_rod=float(c[M_DEC - 570]) / pc - 1, r_first30=float(c[599 - 570]) / pc - 1,
                     r_mid=float(c[M_DEC - 570]) / float(c[599 - 570]) - 1))
E = pd.DataFrame(recs)
G = B.loc[E.date]
P(f"{len(E):,} sessions ({time.time() - T0:.0f}s)")

# ---------------- free dealer-gamma proxy from signed SPY option flow (customers buying options -> dealers short gamma)
FL = pd.read_parquet(FLOWX)
assert FL.date.max() <= "2023-12-31"
FL = FL[(FL.symbol == "SPY") & (FL["mod"] >= 570) & (FL["mod"] <= 970) & ((FL["mod"] - 570) % 5 == 0)].copy()
FL["k"] = ((FL["mod"] - 570) // 5).astype(int)
FL["buy"] = (FL.call_ask_volume - FL.call_bid_volume) + (FL.put_ask_volume - FL.put_bid_volume)
FL["tot"] = FL.call_volume + FL.put_volume
DAYS = sorted(FL.date.unique()); DI = {d: i for i, d in enumerate(DAYS)}
n_today = (M_DEC - 570 + 1) // 5  # buckets complete by 15:30 (stamp + 5 <= decision time)
day_buy = FL.groupby("date").buy.sum().reindex(DAYS).values; day_tot = FL.groupby("date").tot.sum().reindex(DAYS).values
part = FL[FL.k < n_today].groupby("date")[["buy", "tot"]].sum().reindex(DAYS)
tb, tt = part.buy.values, part.tot.values


def gp(d, nprev):
    i = DI.get(d)
    if i is None or i < nprev:
        return np.nan
    b = tb[i] + np.nansum(day_buy[i - nprev:i]); s = tt[i] + np.nansum(day_tot[i - nprev:i])
    return -b / s if s > 0 else np.nan


E["GP_today"] = [gp(d, 0) for d in E.date]; E["GP_5d"] = [gp(d, 5) for d in E.date]; E["GP_20d"] = [gp(d, 20) for d in E.date]
E["r_rod_x_GP5"] = E.r_rod * E.GP_5d; E["r_rod_x_GP20"] = E.r_rod * E.GP_20d
FS = FlowState(FLOWX)
FLW = FS.feats(E.date.values, np.full(len(E), M_DEC - 570))
for j, cname in enumerate(FLOW_COLS):
    E[cname] = FLW[:, j]
E["rv_atr"] = G.L1_rv60_bp.values / G.L1_atr_bp_daily.values
E["gap_atr"] = G.B_gap_bp.values / G.L1_atr_bp_daily.values
E["vwap_h"] = (1e4 * (G.B_close.values - G.B_vwap_hlc3.values) / G.B_close.values) / (G.L1_atr_bp_daily.values * math.sqrt(60 / 390))
E["L4_vix_pct252_prev"] = G.L4_vix_pct252_prev.values
INPUTS = ["r_rod", "r_first30", "r_mid", "GP_today", "GP_5d", "GP_20d", "r_rod_x_GP5", "r_rod_x_GP20"] + FLOW_COLS + \
         ["rv_atr", "gap_atr", "vwap_h", "L4_vix_pct252_prev"]
assert len(INPUTS) == 24
XA = E[INPUTS].values.astype(float)
P(f"inputs: missing share {E[INPUTS].isna().mean().round(4).to_dict()} ({time.time() - T0:.0f}s)")

# ---------------- mechanism check (descriptive): slope of the last-28-min return on r_rod by GP_5d tercile
cut = E.GP_5d.quantile([1 / 3, 2 / 3]).values
E["gp_t"] = np.where(E.GP_5d <= cut[0], "neg (dealers short)", np.where(E.GP_5d <= cut[1], "mid", "pos (dealers long)"))
mech = {}
for per, msk in (("2016-23", np.ones(len(E), bool)), ("2016-19", E.date.str[:4].astype(int).values <= 2019),
                 ("2020-23", E.date.str[:4].astype(int).values >= 2020)):
    for tg in ("neg (dealers short)", "mid", "pos (dealers long)"):
        s = E[msk & (E.gp_t == tg).values & E.GP_5d.notna().values & np.isfinite(E.r_rod.values) & np.isfinite(E.ret.values)]
        if len(s) > 30:
            x, yv = s.r_rod.values, s.ret.values
            b = np.polyfit(x, yv, 1)[0]; res = yv - np.polyval(np.polyfit(x, yv, 1), x)
            se = math.sqrt(np.sum(res ** 2) / (len(x) - 2) / np.sum((x - x.mean()) ** 2))
            mech[f"{per} | {tg}"] = dict(n=int(len(s)), slope=round(float(b), 4), t=round(float(b / se), 2))
P("mechanism check (slope of last-28-min return on r_rod):")
for k, v in mech.items():
    P(f"   {k:32s} n {v['n']:4d}  slope {v['slope']:+.4f}  t {v['t']:+.2f}")


def robust(Xtr, Xte):
    med = np.nanmedian(Xtr, axis=0); q75, q25 = np.nanpercentile(Xtr, 75, axis=0), np.nanpercentile(Xtr, 25, axis=0)
    iqr = np.where((q75 - q25) > 1e-12, q75 - q25, 1.0); med = np.where(np.isfinite(med), med, 0.0)
    z = lambda M_: np.nan_to_num(np.clip((M_ - med) / iqr, -4, 4), nan=0.0)  # noqa: E731
    return z(Xtr), z(Xte)


def fit_predict(Ztr, ytr, Zte, seed):
    lr = LogisticRegression(C=0.005, class_weight="balanced", max_iter=2000).fit(Ztr, ytr)
    gb = lgb.LGBMClassifier(max_depth=2, num_leaves=4, min_child_samples=150, n_estimators=100, learning_rate=0.03, subsample=0.8,
                            subsample_freq=1, colsample_bytree=0.8, reg_lambda=25.0, class_weight="balanced", random_state=seed, verbose=-1)
    gb.fit(Ztr, ytr)
    return 0.5 * (lr.predict_proba(Zte)[:, 1] + gb.predict_proba(Zte)[:, 1])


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
    per = {k: round(float(roc_auc_score(y[yrs == k], p[yrs == k])), 4) for k in YEARS if len(np.unique(y[yrs == k])) == 2}
    return dict(n=int(len(y)), auc_oos=round(float(auc), 4), ci=[round(float(lo), 4), round(float(hi), 4)], ci_level=level,
                mean_per_year=round(float(np.mean(list(per.values()))), 4), years_above_half=int(sum(v > 0.5 for v in per.values())), auc_by_year=per)


dates = E.date.values; day_idx = E.day_idx.values.astype(int); yrs = np.array([d[:4] for d in dates])
RES = dict(mechanism_check=mech)
for head, col in (("long", "lng"), ("short", "sht")):
    y = (E[col].values > 0).astype(int)
    preds = np.full((len(E), len(SPLITS)), np.nan); negflag = np.zeros(len(E)); nflag = np.zeros(len(E))
    for s_i, sp in enumerate(SPLITS):
        tr, te, _ = calendar_year_cpcv_masks(yrs, day_idx, day_idx, sp, year_bounds)
        Ztr, Zte = robust(XA[tr], XA[te])
        preds[te, s_i] = fit_predict(Ztr, y[tr], Zte, 42 + s_i)
        c33 = np.nanpercentile(XA[tr, INPUTS.index("GP_5d")], 100 / 3)
        negflag[te] += (XA[te, INPUTS.index("GP_5d")] <= c33); nflag[te] += 1
    p = np.nanmean(preds, axis=1)
    assert (np.isfinite(preds).sum(1) == 7).all()
    Zall, _ = robust(XA, XA); p_in = fit_predict(Zall, y, Zall, 42)
    r = judge(y, p, dates); r["auc_in_sample"] = round(float(roc_auc_score(y, p_in)), 4); r["is_oos_gap"] = round(r["auc_in_sample"] - r["auc_oos"], 4)
    neg = negflag >= 4
    r["neg_gp_days"] = judge(y[neg], p[neg], dates[neg]); r["other_days"] = judge(y[~neg], p[~neg], dates[~neg])
    r["base_rate"] = round(float(y.mean()), 4)
    r["PASS"] = bool(r["auc_oos"] >= 0.60 and r["ci"][0] > 0.5 and r["years_above_half"] >= 6)
    ng = r["neg_gp_days"]
    r["GATED_FOLLOWUP_ELIGIBLE"] = bool(ng["auc_oos"] >= 0.60 and ng["ci"][0] > 0.5 and ng["years_above_half"] >= 6)
    RES[head] = r
    P(f"L5G {head}: OOS {r['auc_oos']} {r['ci']} | mean per-year {r['mean_per_year']} | {r['years_above_half']}/8 | in-sample {r['auc_in_sample']} | "
      f"neg-GP days (n {ng['n']}) {ng['auc_oos']} {ng['ci']} {ng['years_above_half']}/8 | other {r['other_days']['auc_oos']} | PASS {r['PASS']} | "
      f"gated-eligible {r['GATED_FOLLOWUP_ELIGIBLE']} ({time.time() - T0:.0f}s)")
    pd.DataFrame(dict(date=dates, y=y, ret=E.ret.values, p_oos=p, neg_gp=neg)).to_parquet(os.path.join(OUT, f"L5G_{head}_oos_v1.parquet"))
json.dump(dict(prereg="PREREG_STAGE4_L5G_gamma-last30_v1.md", results=RES, ledger="+2", elapsed_s=round(time.time() - T0, 1)),
          open(os.path.join(OUT, "L5G_summary_v1.json"), "w"), indent=1)
P(f"done in {time.time() - T0:.0f}s")
