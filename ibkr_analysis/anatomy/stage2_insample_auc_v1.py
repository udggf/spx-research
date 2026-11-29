"""Diagnostic only (owner 23 Nov 2026: "was the model overfitting?"): in-sample AUC of the FROZEN Stage 2 model (trained once on
all 2016-23 decision minutes) against its own training labels. Compare with the out-of-sample AUC (0.496 long / 0.491 short).
In-sample about 0.5 -> the inputs carry no learnable signal; in-sample well above 0.5 with out-of-sample about 0.5 -> overfitting.
Nothing is refitted, re-chosen or re-scored.  python stage2_insample_auc_v1.py <mm dir> <stage2 out dir>"""
import os
import pickle
import sys

import numpy as np

MM, OUT = sys.argv[1], sys.argv[2]
sys.path.insert(0, MM)
from antigravity_replay.a100_run_stage2_minute import build_stage2_triple_barrier_events, load_stage2_strided_matrix  # noqa: E402
from antigravity_replay.market_data import load_market_world  # noqa: E402
from sklearn.metrics import roc_auc_score  # noqa: E402

W = load_market_world(cut="2023-12-31", panel_path=f"{MM}/in/spy_1m_2016_2023_panel.parquet", daily_path=f"{MM}/in/spy_daily_to2023.csv",
                      vix_path=f"{MM}/in/VIX_History_to2023.csv", div_path=f"{MM}/in/spy_dividends_to2023.csv")
row569, base_all, feat, learner_cols = load_stage2_strided_matrix(
    f"{MM}/out/full", f"{MM}/antigravity_replay/wave1b_v1", f"{MM}/antigravity_replay/wave1b_extra_v1",
    f"{MM}/LEARNER_EXCLUDE_LEVEL_COLUMNS_v1.csv", stride=5, cut="2023-12-31")
ev = build_stage2_triple_barrier_events(W, base_all, stride=5, horizon_min=60, k_sl=1.0, k_tp=1.5)
X = feat.set_index(["date", "minute"]).reindex(list(zip(ev["date"].values, ev["minute"].values)))[learner_cols].values.astype(np.float32)
import antigravity_replay.a100_run_stage2_minute as R  # noqa: E402


class _MainToRunner(pickle.Unpickler):
    """The frozen bundle was pickled while the runner ran as __main__, so its classes are recorded under __main__.
    Map them to the importable runner module (same code, sha 25bc0a49...)."""

    def find_class(self, module, name):
        if module == "__main__":
            module = R.__name__
        return super().find_class(module, name)


with open(os.path.join(OUT, "FROZEN_stage2_minute_L1_L9_v1.pkl"), "rb") as fh:
    B = _MainToRunner(fh).load()
assert B["learner_cols"] == learner_cols, "frozen model columns differ from the matrix columns"
mdl = B["model"]
p_l, p_s = mdl.predict_actions(X, ev["date"].values, row569)
print(f"frozen model ensemble: {[nm for nm, _, _ in mdl.head_long_.models_]} | frozen threshold {mdl.best_thr_}")
print(f"IN-SAMPLE AUC (frozen model on its own 2016-23 training minutes): long {roc_auc_score(ev.y_long, p_l):.4f} | "
      f"short {roc_auc_score(ev.y_short, p_s):.4f}")
print("OUT-OF-SAMPLE AUC (28 CPCV splits, from the diagnosis): long 0.4964 | short 0.4913")
print(f"in-sample probability spread: p_long 1%-99% {np.percentile(p_l, 1):.3f}-{np.percentile(p_l, 99):.3f}, "
      f"p_short {np.percentile(p_s, 1):.3f}-{np.percentile(p_s, 99):.3f}")
for y in range(2016, 2024):
    m = ev["date"].str[:4].values == str(y)
    print(f"  {y}: in-sample AUC long {roc_auc_score(ev.y_long[m], p_l[m]):.3f} short {roc_auc_score(ev.y_short[m], p_s[m]):.3f}")
