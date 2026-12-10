"""PREREG_2026-12-09_crypto-5m-interaction-step1-depth-and-headstart_v1.md: M3-5m inputs at depth 1 / 2 / 3 by quarter folds inside 2025, and its AUC
inside head-start tenths. 2025 only. train2 ~/mm/crypto1s."""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.expanduser("~/mm/crypto1s")); os.chdir(os.path.expanduser("~/mm/crypto1s"))
src = open("crypto_5m_native_v1.py").read()
exec(src.split("cut = int(")[0])   # noqa: S102  X, Fi (2025 BTC + ETH with M3 + native inputs), M3F, mirror_x, aug

F = M3F
Q = pd.to_datetime(Fi.t0, unit="s").dt.quarter.values
oof = {d: np.full(len(Fi), np.nan) for d in (1, 2, 3)}
for q in (1, 2, 3, 4):
    te = Q == q
    lo, hi = Fi.t0[te].min() - 86400, Fi.t0[te].max() + 86400
    trn = Fi[(~te) & ((Fi.t0 < lo) | (Fi.t0 > hi))]
    days = np.sort(trn.t0.floordiv(86400).unique()); stop_days = set(days[int(len(days) * 0.85):])
    is_stop = trn.t0.floordiv(86400).isin(stop_days)
    a, b = aug(trn[~is_stop], F), aug(trn[is_stop], F)
    for d in (1, 2, 3):
        m = xgb.XGBClassifier(max_depth=d, n_estimators=3000, learning_rate=0.05, subsample=0.8, eval_metric="logloss", early_stopping_rounds=100, n_jobs=4)
        m.fit(a[F], a.y5, eval_set=[(b[F], b.y5)], verbose=False)
        oof[d][te] = m.predict_proba(Fi[te][F])[:, 1]
        print(f"   quarter {q}, depth {d}: trees {m.best_iteration + 1}, test log loss {log_loss(Fi[te].y5, oof[d][te]):.5f}")

y = Fi.y5.values
print("== A. depth (pooled out-of-fold log loss, 2025)")
L = {d: log_loss(y, oof[d]) for d in (1, 2, 3)}
for d in (1, 2, 3): print(f"   depth {d}: {L[d]:.5f}, AUC {roc_auc_score(y, oof[d]):.4f}")
inter = False
for d in (2, 3):
    gain = L[1] - L[d]; wins = sum(log_loss(y[Q == q], oof[1][Q == q]) - log_loss(y[Q == q], oof[d][Q == q]) > 0 for q in (1, 2, 3, 4))
    print(f"   depth {d} vs depth 1: gain {gain:+.5f}, better in {wins} of 4 quarters")
    inter |= gain >= 0.0005 and wins >= 3
print(f"   INTERACTIONS MATTER: {'YES' if inter else 'no (additive is enough)'}")

print("== B. head start")
lo3 = np.log(np.clip(oof[3], 1e-6, 1 - 1e-6) / (1 - np.clip(oof[3], 1e-6, 1 - 1e-6))); hz = Fi.hs_z.values
ok = np.isfinite(hz)
print(f"   correlation of M3-5m log-odds with hs_z: {np.corrcoef(lo3[ok], hz[ok])[0, 1]:.3f}; AUC of hs_z alone {roc_auc_score(y[ok], hz[ok]):.4f}")
tenth = pd.qcut(hz[ok], 10, labels=False); aucs = []
for k in range(10):
    s = tenth == k; aucs.append(roc_auc_score(y[ok][s], oof[3][ok][s]))
print("   AUC inside hs_z tenths: " + " ".join(f"{v:.3f}" for v in aucs) + f" | mean {np.mean(aucs):.4f}")
reader = np.mean(aucs) <= 0.52
print(f"   HEAD-START READER: {'YES' if reader else 'no (sees something besides the head start)'}")
print(f"== NEXT (fixed in prereg): full three-arm test starts from {'the native inputs' if (not inter and reader) else 'M3 candle inputs as the C block'}")
