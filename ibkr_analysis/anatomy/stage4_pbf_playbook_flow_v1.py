"""Stage 4 PBF (PREREG_STAGE4_PBF_playbook-flow-check_v1.md): fixed options-flow scores on Playbook B / E base trades. No fit.
python -I stage4_pbf_playbook_flow_v1.py   (run from anatomy/)"""
import json
import os

import numpy as np
import pandas as pd

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from l3f_orderflow_v1 import FLOW_COLS, FlowState  # noqa: E402

AN = os.path.dirname(os.path.abspath(__file__))
FS = FlowState(os.path.join(AN, "options_flow_5m_spy_qqq_iwm_aapl_tsla_2015_2023_v1.parquet"))


def auc(y, s):
    r = pd.Series(s).rank().values; n1 = y.sum(); n0 = len(y) - n1
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * n0)) if n1 and n0 else np.nan


RES = {}
for pb, path, cfg, col in (("B", "playbook_B_blotter_unit_v1.csv", "BASE (L1 off, L2 off, L3 off, no stop, exit close>SMA5)", "F_spy_np_sess"),
                           ("E", "playbook_E_blotter_unit_v1.csv", "L1=OFF L2=OFF L3=OFF", "F_spy_np_60m")):
    T = pd.read_csv(os.path.join(AN, path)); T = T[T.config == cfg].copy()
    T["entry_date"] = T.entry_date.astype(str)
    assert T.entry_date.max() <= "2023-12-31"
    F = FS.feats(T.entry_date.values, np.full(len(T), 954 - 570))[:, FLOW_COLS.index(col)]
    side = np.where(T.side.astype(str).isin(["1", "1.0", "long"]), 1.0, -1.0)
    s = F if pb == "B" else side * F
    ok = np.isfinite(s); T, s = T[ok], s[ok]
    y = (T.raw_ret.values > 0).astype(int)
    a = auc(y, s); rng = np.random.default_rng(7)
    bs = [auc(y[i], s[i]) for i in (rng.integers(0, len(y), len(y)) for _ in range(2000))]
    lo, hi = np.nanpercentile(bs, [2.5, 97.5])
    h1 = T.entry_date.str[:4].astype(int) <= 2019
    a1, a2 = auc(y[h1.values], s[h1.values]), auc(y[~h1.values], s[~h1.values])
    med = np.median(s)
    r = dict(trades=int(len(y)), missing_flow=int((~ok).sum()), win_rate=round(float(y.mean()), 3), auc=round(a, 4), ci95=[round(lo, 4), round(hi, 4)],
             auc_2016_19=round(a1, 4), auc_2020_23=round(a2, 4),
             mean_bp_score_above_median=round(float(T.raw_ret.values[s > med].mean() * 1e4), 1),
             mean_bp_score_below_median=round(float(T.raw_ret.values[s <= med].mean() * 1e4), 1),
             mean_bp_all=round(float(T.raw_ret.mean() * 1e4), 1))
    r["PASS"] = bool(a >= 0.60 and lo > 0.5 and a1 > 0.5 and a2 > 0.5)
    RES[pb] = r
    print(f"Playbook {pb}: {json.dumps(r)}")
os.makedirs(os.path.join(AN, "stage4_pbf_out_v1"), exist_ok=True)
json.dump(dict(prereg="PREREG_STAGE4_PBF_playbook-flow-check_v1.md", results=RES, ledger="428,630 -> 428,632"),
          open(os.path.join(AN, "stage4_pbf_out_v1", "pbf_summary_v1.json"), "w"), indent=1)
