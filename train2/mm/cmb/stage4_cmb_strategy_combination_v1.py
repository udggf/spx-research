"""Stage 4 CMB: strategy combination and conditional use (PREREG_STAGE4_CMB_strategy-combination_v1.md). Saved predictions only, no refit.
python -I stage4_cmb_strategy_combination_v1.py [minute-matrix dir with base / L1 / L4]"""
import json
import os

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

AN = os.path.dirname(os.path.abspath(__file__))
import sys
MMV = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AN, "..", "minute_matrix", "v1")
YEARS = [str(y) for y in range(2016, 2024)]
STRATS = ["S1_trend", "S2_fade_vwap", "S3_orb", "S4_level_reversal", "S5_flow_close", "S6_kit_setups"]
OUT = os.path.join(AN, "stage4_cmb_out_v1"); os.makedirs(OUT, exist_ok=True)


def load(block, cols):
    d = pd.concat([pd.read_parquet(os.path.join(MMV, block, f"{y}.parquet"), columns=["date", "minute"] + cols) for y in YEARS], ignore_index=True)
    d["date"] = d.date.astype(str); d["minute"] = d.minute.astype(int)
    return d


# ---------------- conditions (label-free)
base = load("base", ["B_close", "B_gap_bp"]).merge(load("L1", ["L1_rv60_bp", "L1_atr_bp_daily"]), on=["date", "minute"]).merge(
    load("L4", ["L4_vix_pct252_prev"]), on=["date", "minute"])
base = base[base.minute >= 539].sort_values(["date", "minute"]).reset_index(drop=True)
piv = base.pivot_table(index="date", columns="minute", values="B_close").sort_index()
rvp = base.pivot_table(index="date", columns="minute", values="L1_rv60_bp").sort_index()
grid = list(range(599, 900, 30))
cond = []
for m in grid:
    s = rvp[m].dropna(); med = s.shift(1).rolling(20, min_periods=20).median()
    win = piv.loc[:, m - 60:m]
    er = (win.iloc[:, -1] - win.iloc[:, 0]).abs() / win.diff(axis=1).abs().sum(axis=1)
    cond.append(pd.DataFrame(dict(date=piv.index, minute=m, R_volratio=(rvp[m] / med.reindex(piv.index)).values, R_er_60=er.values)))
C = pd.concat(cond, ignore_index=True).merge(base[["date", "minute", "B_gap_bp", "L1_atr_bp_daily", "L4_vix_pct252_prev"]], on=["date", "minute"], how="left")
C["gap_abs_atr"] = (C.B_gap_bp.abs() / C.L1_atr_bp_daily)
C["TOD"] = np.select([C.minute <= 689, C.minute <= 809], ["AM", "MID"], "PM")
for c, nm in (("R_volratio", "VOL"), ("R_er_60", "TREND"), ("L4_vix_pct252_prev", "VIX"), ("gap_abs_atr", "GAP")):
    C[nm] = pd.qcut(C[c], 3, labels=["low", "mid", "high"]).astype(str)
DIMS = ["TOD", "VOL", "TREND", "VIX", "GAP"]

S = {}
for s in STRATS:
    d = pd.read_parquet(os.path.join(AN, "stage4_menu_out_v1", f"{s}_oos_v1.parquet")); d["date"] = d.date.astype(str); d["minute"] = d.minute.astype(int)
    S[s] = d.merge(C[["date", "minute"] + DIMS], on=["date", "minute"], how="left")


def blocks(dates):
    ud, inv = np.unique(dates, return_inverse=True)
    order = np.argsort(inv, kind="stable"); st = np.searchsorted(inv[order], np.arange(len(ud))); en = np.r_[st[1:], len(inv)]
    return ud, order, st, en


def boot_idx(dates, n_boot=2000, seed=7):
    ud, order, st, en = blocks(dates)
    rng = np.random.default_rng(seed)
    return [np.concatenate([order[st[k]:en[k]] for k in rng.integers(0, len(ud), len(ud))]) for _ in range(n_boot)]


def auc_judge(y, p, dates, level=0.975, ref=None):
    B = boot_idx(dates); a = roc_auc_score(y, p); bs, bd = [], []
    for idx in B:
        if len(np.unique(y[idx])) == 2:
            bs.append(roc_auc_score(y[idx], p[idx]))
            if ref is not None:
                bd.append(bs[-1] - roc_auc_score(y[idx], ref[idx]))
    q = [100 * (1 - level) / 2, 100 * (1 + level) / 2]; yrs = np.array([x[:4] for x in dates])
    per = {k: round(float(roc_auc_score(y[yrs == k], p[yrs == k])), 4) for k in YEARS if len(np.unique(y[yrs == k])) == 2}
    r = dict(auc=round(float(a), 4), ci=[round(float(v), 4) for v in np.percentile(bs, q)], years_above_half=int(sum(v > 0.5 for v in per.values())),
             auc_by_year=per, n=int(len(y)))
    if ref is not None:
        r["delta_vs_ref"] = round(float(a - roc_auc_score(y, ref)), 4); r["delta_ci"] = [round(float(v), 4) for v in np.percentile(bd, q)]
    return r


# ---------------- Part A: conditional map (exploratory)
rowsA = []
for s, d in S.items():
    for dim in DIMS:
        for b in sorted(d[dim].dropna().unique()):
            g = d[d[dim] == b]
            if len(g) < 100:
                continue
            net = g.net.values * 1e4; dts = g.date.values
            ud, order, st, en = blocks(dts); rng = np.random.default_rng(3)
            bm = [net[np.concatenate([order[st[k]:en[k]] for k in rng.integers(0, len(ud), len(ud))])].mean() for _ in range(1000)]
            lo, hi = np.percentile(bm, [2.5, 97.5])
            auc = roc_auc_score(g.y, g.p_oos) if g.y.nunique() == 2 else np.nan
            rowsA.append(dict(strategy=s, dim=dim, bucket=b, n=len(g), win=round(g.y.mean(), 4), mean_net_bp=round(net.mean(), 2),
                              ci_lo=round(lo, 2), ci_hi=round(hi, 2), meta_auc=round(auc, 4)))
A = pd.DataFrame(rowsA); A.to_csv(os.path.join(OUT, "CMB_partA_conditional_map_v1.csv"), index=False)
n_pos = int((A.ci_lo > 0).sum()); n_neg = int((A.ci_hi < 0).sum())
print(f"Part A: {len(A)} cells; mean-net interval above 0 in {n_pos} (about {0.025 * len(A):.1f} expected by chance), below 0 in {n_neg}")
print(A.pivot_table(index=["dim", "bucket"], columns="strategy", values="mean_net_bp").round(2).to_string())
print(A.pivot_table(index=["dim", "bucket"], columns="strategy", values="meta_auc").round(3).to_string())

# ---------------- Part B: best-probability chooser
allp = pd.concat([d.assign(strategy=s)[["date", "minute", "strategy", "side", "y", "net", "p_oos"]] for s, d in S.items()], ignore_index=True)
allp = allp.dropna(subset=["p_oos"])
best = allp.sort_values(["date", "minute", "p_oos"], ascending=[True, True, False]).drop_duplicates(["date", "minute"], keep="first").reset_index(drop=True)
rB = auc_judge(best.y.values, best.p_oos.values, best.date.values)
hi_ = best.p_oos > 0.5
rB.update(decision_points=int(len(best)), share_score_gt_half=round(float(hi_.mean()), 3), mean_net_bp_score_gt_half=round(float(best.net[hi_].mean() * 1e4), 2),
          win_score_gt_half=round(float(best.y[hi_].mean()), 4), picks=best.strategy.value_counts(normalize=True).round(3).to_dict())
grp = allp.groupby(["date", "minute"]).indices; keys = list(grp.keys())
ctrl = []
for sd in range(200):
    rng = np.random.default_rng(sd); pick = np.array([v[rng.integers(len(v))] for v in grp.values()])
    ctrl.append(roc_auc_score(allp.y.values[pick], allp.p_oos.values[pick]))
rB["control_mean"] = round(float(np.mean(ctrl)), 4); rB["control_p95"] = round(float(np.percentile(ctrl, 95)), 4)
rB["PASS"] = bool(rB["auc"] >= 0.60 and rB["ci"][0] > 0.5 and rB["years_above_half"] >= 7 and rB["auc"] > rB["control_p95"])
print(f"Part B best-probability chooser: {json.dumps(rB)}")

# ---------------- Part C: combination vote at P2's rows
p2l = pd.read_parquet(os.path.join(AN, "stage4_P2_out_v1", "P2_long_oos_v1.parquet")); p2s = pd.read_parquet(os.path.join(AN, "stage4_P2_out_v1", "P2_short_oos_v1.parquet"))
for d in (p2l, p2s):
    d["date"] = d.date.astype(str); d["minute"] = d.minute.astype(int)
V = p2l[["date", "minute", "y", "p_oos"]].rename(columns={"y": "y_long", "p_oos": "p_long"}).merge(
    p2s[["date", "minute", "y", "p_oos"]].rename(columns={"y": "y_short", "p_oos": "p_short"}), on=["date", "minute"], validate="one_to_one")
comp = {"P2": (V.p_long - V.p_short).values}
for s, d in S.items():
    v = d.assign(vote=d.side * (2 * d.p_oos - 1))[["date", "minute", "vote"]]
    comp[s] = V[["date", "minute"]].merge(v, on=["date", "minute"], how="left").vote.values
D = np.zeros(len(V)); armed_n = np.zeros(len(V))
for k, v in comp.items():
    sd = np.nanstd(v); D += np.nan_to_num(v / sd, nan=0.0); armed_n += np.isfinite(v)
rC = {}
for head, y, score, ref in (("long", V.y_long.values, D, V.p_long.values), ("short", V.y_short.values, -D, V.p_short.values)):
    r = auc_judge(y, score, V.date.values, ref=ref)
    r["PASS"] = bool(r["auc"] >= 0.60 and r["ci"][0] > 0.5 and r["years_above_half"] >= 7 and r["delta_ci"][0] > 0)
    rC[head] = r
    print(f"Part C combination {head}: {json.dumps(r)}")
print(f"Part C components per row: mean {armed_n.mean():.2f}; corr of component votes with P2: "
      + str({k: round(float(pd.Series(v).corr(pd.Series(comp['P2']))), 3) for k, v in comp.items() if k != 'P2'}))
json.dump(dict(prereg="PREREG_STAGE4_CMB_strategy-combination_v1.md", partA_cells=len(A), partA_pos=n_pos, partA_neg=n_neg, partB=rB, partC=rC,
               ledger="428,627 -> 428,630"), open(os.path.join(OUT, "CMB_summary_v1.json"), "w"), indent=1)
