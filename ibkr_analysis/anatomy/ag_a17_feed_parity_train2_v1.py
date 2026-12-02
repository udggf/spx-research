#!/usr/bin/env python3
"""Cycle A17 feed parity test (`ag_a17_feed_parity_train2_v1.py`): does the model see the same thing through Yahoo bars?
On 20-25 Nov 2026 both feeds exist. The same four days are built three ways (moomoo bars; Yahoo bars with raw volume;
Yahoo bars with the cleaned volume) and the frozen model scores each. No outcome is read. Reported: how many of the
70 inputs move, how far the score moves, and how often the chosen action or the trade decision would differ."""
import json, os, sys
import numpy as np
import lightgbm as lgb

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a16_score_train2_v1 as S
FWD = os.path.join(HERE, "a17_fwd"); MODEL_DIR = os.path.join(FWD, "model")
meta = json.load(open(os.path.join(MODEL_DIR, "meta.json")))
BOOST = [[lgb.Booster(model_file=os.path.join(MODEL_DIR, "T_s%d_a%d.txt" % (s, a))) for a in range(6)] for s in meta["seeds"]]


def load(name):
    F = np.load(os.path.join(FWD, name)); m = (F["dec_dt"] >= 20261120) & (F["dec_dt"] <= 20261125)
    gk = F["dec_gk"].astype(np.int64)[m]
    X = np.concatenate([F["Xctx"][m][:, :48].astype(np.float32), F["X1m"][gk].astype(np.float32), F["X5m"][gk].astype(np.float32)], axis=1)
    qs = np.stack([np.stack([b.predict(X) for b in row], axis=1) for row in BOOST]).astype(np.float32)
    sc, sct, act = S.ensemble(qs, True)
    return F["dec_dt"][m] * 10000 + F["dec_tm"][m].astype(np.int64), X, sc, sct, act


k0, X0, sc0, sct0, a0 = load("fwd_SPY.npz")
lvl = meta["val_score_level_at_q_star"]
print("rows on 20-25 Nov (moomoo bars): %d | score sd %.2f | reference trade level (validation months) %.2f | rows at or above it %d" % (len(k0), float(sc0.std()), lvl, int((sct0 >= lvl).sum())))
for name in ("raw", "clean"):
    k1, X1, sc1, sct1, a1 = load("parity_%s.npz" % name)
    assert (k0 == k1).all(), "row keys differ"
    d = np.abs(X1 - X0); cols = np.where(d.max(axis=0) > 0.02)[0]; top = np.argsort(-d.mean(axis=0))[:5]
    print("Yahoo, %s volume: inputs that move by more than 0.02 anywhere %d of 70 | largest mean movers (column: mean |diff|) %s" % (
        name, len(cols), {int(c): round(float(d[:, c].mean()), 3) for c in top}))
    print("   score: correlation %.4f, mean |diff| %.2f (%.0f%% of the score sd) | same action %.1f%% of rows | same side of the trade level %.1f%% (above it: moomoo %d, Yahoo %d, both %d)" % (
        float(np.corrcoef(sc0, sc1)[0, 1]), float(np.abs(sc1 - sc0).mean()), 100 * float(np.abs(sc1 - sc0).mean() / sc0.std()), 100 * float((a0 == a1).mean()),
        100 * float(((sct0 >= lvl) == (sct1 >= lvl)).mean()), int((sct0 >= lvl).sum()), int((sct1 >= lvl).sum()), int(((sct0 >= lvl) & (sct1 >= lvl)).sum())))
