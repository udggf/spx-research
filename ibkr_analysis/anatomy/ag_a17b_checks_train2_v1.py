#!/usr/bin/env python3
"""Cycle A17b checks on the network's own inputs (`ag_a17b_checks_train2_v1.py`), Antigravity's condition:
the A17 checks covered arm T's 70 values at the decision bar; arm S reads 24 one-minute bars and 8 five-minute steps.
  `hindsight`: the 12 frozen-future cases of A17; the full input tensors (24 x 12, 8 x 10, 48 context) of each decision
               must be identical in the frozen build. Needs the freeze files (`ag_a17_nohindsight_check_train2_v1.py run`).
  `parity`:    20-25 Nov built from Yahoo bars (raw and cleaned volume) and from moomoo bars, scored by the 12 saved
               models. No outcome is read. Below 0.99 score correlation with cleaned volume = the book does not start."""
import json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_a16_score_train2_v1 as S
import ag_a17b_net_lib_v1 as N

# the same 12 cases as `ag_a17_nohindsight_check_train2_v1.py` (copied: importing that script would run it)
CASES = [("2026-11-10", 585), ("2026-11-10", 660), ("2026-11-10", 765), ("2026-11-10", 900),
         ("2026-11-18", 600), ("2026-11-18", 705), ("2026-11-18", 810), ("2026-11-18", 935),
         ("2026-11-24", 630), ("2026-11-24", 750), ("2026-11-24", 855), ("2026-11-24", 940)]

FWD = os.path.join(HERE, "a17_fwd")

if sys.argv[1] == "hindsight":
    full = np.load(os.path.join(FWD, "fwd_SPY.npz")); n_bad = 0
    for d, t in CASES:
        fz = np.load(os.path.join(FWD, "freeze_%s_%d.npz" % (d, t))); di = int(d.replace("-", ""))
        ka = np.where((full["dec_dt"] == di) & (full["dec_tm"] == t))[0]; kb = np.where((fz["dec_dt"] == di) & (fz["dec_tm"] == t))[0]
        if len(ka) != 1 or len(kb) != 1:
            print(d, t, "ROW MISSING"); n_bad += 1; continue
        diffs = [float(np.abs(a.astype(np.float64) - b.astype(np.float64)).max()) for a, b in zip(N.tensors(full, ka), N.tensors(fz, kb))]
        n_bad += int(max(diffs) > 0)
        print("%s minute %d: largest difference in the 24 one-minute bars %.4f, the 8 five-minute steps %.4f, the context %.4f" % (d, t, diffs[0], diffs[1], diffs[2]), flush=True)
    print("NO-HINDSIGHT CHECK (network inputs):", "OK, all %d cases identical" % len(CASES) if n_bad == 0 else "STOP, %d of %d cases differ" % (n_bad, len(CASES)))
else:
    meta = json.load(open(os.path.join(N.MODEL_DIR, "meta.json"))); models = N.load_models(); lvl = meta["val_score_level_at_q_star"]
    def load(name):
        F = np.load(os.path.join(FWD, name)); rows = np.where((F["dec_dt"] >= 20261120) & (F["dec_dt"] <= 20261125))[0]
        sc, sct, act = S.ensemble(N.score(F, models, rows), True)
        return F["dec_dt"][rows].astype(np.int64) * 10000 + F["dec_tm"][rows], N.tensors(F, rows), sc, sct, act
    k0, x0, sc0, sct0, a0 = load("fwd_SPY.npz")
    print("rows on 20-25 Nov (moomoo bars): %d | score sd %.2f | reference trade level %.2f | rows at or above it %d" % (len(k0), float(sc0.std()), lvl, int((sct0 >= lvl).sum())))
    for name in ("raw", "clean"):
        k1, x1, sc1, sct1, a1 = load("parity_%s.npz" % name)
        assert (k0 == k1).all(), "row keys differ"
        corr = float(np.corrcoef(sc0, sc1)[0, 1])
        print("Yahoo, %s volume: mean |input difference| one-minute %.4f, five-minute %.4f, context %.4f" % (name, float(np.abs(x1[0] - x0[0]).mean()), float(np.abs(x1[1] - x0[1]).mean()), float(np.abs(x1[2] - x0[2]).mean())))
        print("   score: correlation %.4f, mean |diff| %.2f (%.0f%% of the score sd) | same action %.1f%% of rows | same side of the trade level %.1f%% (above it: moomoo %d, Yahoo %d, both %d)" % (
            corr, float(np.abs(sc1 - sc0).mean()), 100 * float(np.abs(sc1 - sc0).mean() / sc0.std()), 100 * float((a0 == a1).mean()),
            100 * float(((sct0 >= lvl) == (sct1 >= lvl)).mean()), int((sct0 >= lvl).sum()), int((sct1 >= lvl).sum()), int(((sct0 >= lvl) & (sct1 >= lvl)).sum())))
        if name == "clean":
            print("FEED PARITY CHECK (network):", "OK" if corr >= 0.99 else "STOP, correlation below 0.99")
