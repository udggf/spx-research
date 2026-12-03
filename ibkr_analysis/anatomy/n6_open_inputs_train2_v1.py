#!/usr/bin/env python3
"""Plan N6, description only (`n6_open_inputs_train2_v1.py`): how much each input speaks in the frozen model's score at the 907 gate entries,
alone (its own additive curve) and inside the candle-with-momentum pair terms. Reuses n6_open_model_train2_v1.py up to the model columns. Nothing fitted."""
import os
HERE = os.path.dirname(os.path.abspath(__file__)); src = open(os.path.join(HERE, "n6_open_model_train2_v1.py")).read()
exec(compile(src[:src.index("contrib = {}")], "n6_open_model_head", "exec"))
import numpy as np  # noqa: E402
w = lambda cols: np.abs(np.where(call, PHI[:, cols] @ beta[cols, 1], PHI[:, cols] @ beta[cols, 5])).mean()  # noqa: E731
tot = sum(w(lab == g) for g in np.unique(lab)); res = {}
pos = 0
for j in range(14):
    k = Bz[j].shape[1]; cols = np.zeros(PHI.shape[1], bool); cols[pos:pos + k] = True; pos += k; res[L.STAGE1[j]] = [100 * w(cols) / tot, 0.0]
cols = np.zeros(PHI.shape[1], bool); cols[pos:pos + 2] = True; res["s_htf_raw"] = [100 * w(cols) / tot, 0.0]; pos += 2
for i, (ch, c, m) in enumerate(PAIRS):
    cols = np.zeros(PHI.shape[1], bool); cols[58 + 16 * i:58 + 16 * (i + 1)] = True; cols[58 + 480 + 12 * i:58 + 480 + 12 * (i + 1)] = True; v = 100 * w(cols) / tot
    res[L.STAGE1[C_[c]]][1] += v / 2; res[L.STAGE1[M_[m]]][1] += v / 2
print("share of the score at entry (%): alone | in pairs (each pair split half to its candle input, half to its momentum input)")
for nm, (a, b) in sorted(res.items(), key=lambda kv: -(kv[1][0] + kv[1][1])): print("  %-48s %5.1f | %5.1f" % (PLAIN[nm], a, b))
print("pairs used:", PAIRS); print("OPEN_INPUTS_END")
