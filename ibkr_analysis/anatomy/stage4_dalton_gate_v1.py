"""Stage 4 Dalton stand-aside gate on P2's saved out-of-sample predictions (PREREG_STAGE4_DALTON_gate_v1.md). No refit.
python -I stage4_dalton_gate_v1.py   (run from anatomy/)"""
import json
import os

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

AN = os.path.dirname(os.path.abspath(__file__))
YEARS = [str(y) for y in range(2016, 2024)]
MMB = os.path.join(AN, "..", "minute_matrix", "v1", "base")
W1B = os.path.join(AN, "antigravity_replay", "wave1b_v1")
DCOLS = ["L2_dalton_ib_width_atr", "L2_dalton_ib_ext_up_atr", "L2_dalton_ib_ext_dn_atr", "L1_dalton_open_rel_prev_va", "L1_dalton_intraday_1tf_30m"]

dal = pd.concat([pd.read_parquet(os.path.join(W1B, f"{y}.parquet"), columns=["date", "minute"] + DCOLS) for y in YEARS], ignore_index=True)
dal["date"] = dal.date.astype(str); dal["minute"] = dal.minute.astype(int)
vol = pd.concat([pd.read_parquet(os.path.join(MMB, f"{y}.parquet"), columns=["date", "minute", "B_volume"]) for y in YEARS], ignore_index=True)
vol["date"] = vol.date.astype(str); vol["minute"] = vol.minute.astype(int)
vol = vol[vol.minute >= 570].sort_values(["date", "minute"])
vol["cumvol"] = vol.groupby("date").B_volume.cumsum()

# IB_Rel: today's IB width / median of the previous 20 sessions' IB width (IB fixed from 10:29)
ib = dal[dal.minute == 629].set_index("date").L2_dalton_ib_width_atr.sort_index()
ib_rel = ib / ib.shift(1).rolling(20, min_periods=20).median()
# vol_pace at each minute: cumulative volume / median of the previous 20 sessions' cumulative volume at the same minute
piv = vol.pivot_table(index="date", columns="minute", values="cumvol").sort_index()
med = piv.copy() * np.nan
for c in piv.columns:
    s = piv[c].dropna(); med.loc[s.index, c] = s.shift(1).rolling(20, min_periods=20).median().values
pace = (piv / med)

RES = {}
for head in ("long", "short"):
    d = pd.read_parquet(os.path.join(AN, "stage4_P2_out_v1", f"P2_{head}_oos_v1.parquet"))
    d["date"] = d.date.astype(str); d["minute"] = d.minute.astype(int)
    d = d[d.minute >= 629].merge(dal, on=["date", "minute"], how="left").reset_index(drop=True)
    d["ib_rel"] = d.date.map(ib_rel)
    d["vol_pace"] = [pace.at[a, b] if (a in pace.index and b in pace.columns) else np.nan for a, b in zip(d.date, d.minute)]
    f1 = (d.ib_rel <= 0.65) & (d.L2_dalton_ib_ext_up_atr == 0) & (d.L2_dalton_ib_ext_dn_atr == 0) & (d.vol_pace <= 0.70)
    f2 = (d.L1_dalton_open_rel_prev_va == 0) & (d.L1_dalton_intraday_1tf_30m == 0)
    stand = (f1 | f2).fillna(False).values  # missing gate inputs -> kept
    y, p, dates = d.y.values, d.p_oos.values, d.date.values
    keep = ~stand
    yrs = np.array([x[:4] for x in dates])

    def auc_ci(msk, level=0.975, n_boot=2000, seed=7):
        yy, pp, dd = y[msk], p[msk], dates[msk]
        ud, inv = np.unique(dd, return_inverse=True)
        order = np.argsort(inv, kind="stable"); st = np.searchsorted(inv[order], np.arange(len(ud))); en = np.r_[st[1:], len(inv)]
        rng = np.random.default_rng(seed); bs = []
        for _ in range(n_boot):
            idx = np.concatenate([order[st[k]:en[k]] for k in rng.integers(0, len(ud), len(ud))])
            bs.append(roc_auc_score(yy[idx], pp[idx]))
        lo, hi = np.percentile(bs, [100 * (1 - level) / 2, 100 * (1 + level) / 2])
        return round(float(roc_auc_score(yy, pp)), 4), [round(float(lo), 4), round(float(hi), 4)]

    auc_k, ci_k = auc_ci(keep)
    per = {k: round(float(roc_auc_score(y[keep & (yrs == k)], p[keep & (yrs == k)])), 4) for k in YEARS}
    rng = np.random.default_rng(11); nk = int(keep.sum())
    rand = np.array([roc_auc_score(y[s], p[s]) for s in (rng.choice(len(y), nk, replace=False) for _ in range(1000))])
    r = dict(n_rows=int(len(y)), kept=nk, kept_share=round(nk / len(y), 3), f1_share=round(float(f1.fillna(False).mean()), 3),
             f2_share=round(float(f2.fillna(False).mean()), 3), auc_all_ge1030=round(float(roc_auc_score(y, p)), 4),
             auc_kept=auc_k, ci_kept=ci_k, years_above_half=int(sum(v > 0.5 for v in per.values())), auc_kept_by_year=per,
             auc_stood_aside=round(float(roc_auc_score(y[stand], p[stand])), 4) if stand.sum() > 50 and len(np.unique(y[stand])) == 2 else None,
             random_subset_p95=round(float(np.percentile(rand, 95)), 4), kept_percentile_vs_random=round(float((rand < auc_k).mean() * 100), 1),
             p_value_vs_random=round(float((rand >= auc_k).mean()), 3))
    r["PASS"] = bool(auc_k >= 0.60 and ci_k[0] > 0.5 and r["years_above_half"] >= 6 and auc_k > r["random_subset_p95"])
    RES[head] = r
    print(f"{head}: rows>=10:30 {r['n_rows']:,} | stand aside {100 - 100 * r['kept_share']:.1f}% (F1 {100 * r['f1_share']:.1f}%, F2 {100 * r['f2_share']:.1f}%) | "
          f"AUC all {r['auc_all_ge1030']} -> kept {auc_k} {ci_k} ({r['years_above_half']}/8) | stood aside {r['auc_stood_aside']} | "
          f"random p95 {r['random_subset_p95']} (kept at {r['kept_percentile_vs_random']} pct, p {r['p_value_vs_random']}) | PASS {r['PASS']}")
os.makedirs(os.path.join(AN, "stage4_dalton_out_v1"), exist_ok=True)
json.dump(dict(prereg="PREREG_STAGE4_DALTON_gate_v1.md", results=RES, ledger="+2"),
          open(os.path.join(AN, "stage4_dalton_out_v1", "dalton_gate_summary_v1.json"), "w"), indent=1)
