"""Dump book T's trades, folds 1-4 (Jan 2022 - Oct 2025), SPY, as scored by ag_a16_score_train2_v1 (PREREG_2026-12-05_t-trades-reversal-exit_v1.md)."""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a16_score_train2_v1 as S
import holdout_2021 as HO
D = np.load(S.DATA_NPZ); D = {k: D[k] for k in D.files}
out = []
for ft in S.B.FOLDS:
    if ft[0] > 4: continue
    tr, n_td, summ, _, _ = S.score_fold(D, "T", ft, S.ARMS["T"], 0, True)
    tr["fold"] = ft[0]; out.append(tr); print(f"fold {ft[0]}: {len(tr)} trades, mean {summ.get('mean_c')} c", flush=True)
T = pd.concat(out, ignore_index=True)
T = T[HO.keep(T["date_int"].to_numpy())]
assert T["date_int"].min() >= 20220101 and T["date_int"].max() <= 20251031
T.to_parquet(os.path.join(HERE, "rx_out", "t_trades.parquet")); print(f"all: {len(T)} trades, mean {T['mv_c'].mean():.2f} c")
