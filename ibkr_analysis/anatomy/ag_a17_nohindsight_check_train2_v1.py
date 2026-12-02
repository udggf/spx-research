#!/usr/bin/env python3
"""Cycle A17 no-hindsight check (`ag_a17_nohindsight_check_train2_v1.py`): the recorder builds a day after its close, so the
features of a decision must not depend on anything after the decision minute. For each case the forward prep is re-run with
the future frozen (`A17_FREEZE`: later days dropped, later bars of the day flat with zero volume) and the 70 inputs of that
decision are compared with the normal run. Any difference = the feature code looks ahead = STOP.
`run` builds the frozen files (about a minute each); `compare` reads them."""
import os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); FWD = os.path.join(HERE, "a17_fwd")
CASES = [("2026-11-10", 585), ("2026-11-10", 660), ("2026-11-10", 765), ("2026-11-10", 900),
         ("2026-11-18", 600), ("2026-11-18", 705), ("2026-11-18", 810), ("2026-11-18", 935),
         ("2026-11-24", 630), ("2026-11-24", 750), ("2026-11-24", 855), ("2026-11-24", 940)]


def row(F, d, t):
    di = int(d.replace("-", "")); k = np.where((F["dec_dt"] == di) & (F["dec_tm"] == t))[0]
    if len(k) != 1: return None
    g = int(F["dec_gk"][k[0]])
    return np.concatenate([F["Xctx"][k[0], :48].astype(np.float64), F["X1m"][g].astype(np.float64), F["X5m"][g].astype(np.float64)])


if sys.argv[1] == "run":
    for d, t in CASES:
        env = dict(os.environ, A17_FREEZE="%s,%d" % (d, t))
        r = subprocess.run([sys.executable, "-I", os.path.join(HERE, "ag_a17_forward_prep_train2_v1.py"), "SPY"], env=env, capture_output=True, text=True)
        print(d, t, "ok" if r.returncode == 0 else "FAILED: " + r.stderr[-300:], flush=True)
else:
    full = np.load(os.path.join(FWD, "fwd_SPY.npz")); worst = 0.0; n_bad = 0
    for d, t in CASES:
        fz = np.load(os.path.join(FWD, "freeze_%s_%d.npz" % (d, t)))
        a, b = row(full, d, t), row(fz, d, t)
        if a is None or b is None:
            print(d, t, "ROW MISSING"); n_bad += 1; continue
        df = np.abs(a - b); cols = np.where(df > 0)[0]
        worst = max(worst, float(df.max())); n_bad += int(len(cols) > 0)
        print("%s minute %d: inputs that differ %d of 70 %s, largest difference %.4f" % (d, t, len(cols), cols.tolist()[:12], float(df.max())), flush=True)
    print("NO-HINDSIGHT CHECK:", "OK, all %d cases identical" % len(CASES) if n_bad == 0 else "STOP, %d of %d cases differ (worst %.4f)" % (n_bad, len(CASES), worst))
