"""split_trips(D): give each moomoo round trip its own key (29 Nov 2026; LOCAL ONLY). The v1 studies grouped deals by contract `code`, which
merged repeat round trips in the same contract into one row (found by Antigravity, Task 5). This rewrites `code` as "<trip>~<code>": a trip
starts when the position in that contract is flat (or short) and a buy arrives, and lasts until it is flat again. A sell while flat starts its
own trip, so stray sells are kept apart. The original contract text stays at the end of the key, so code[-k:] and regex parsing still work."""
import numpy as np


def split_trips(D):
    D = D.sort_values("t", kind="stable").copy(); sg = np.where(D.trd_side.astype(str).str.contains("BUY"), 1, -1); keys = []
    pos, trip = {}, {}
    for c, s, q in zip(D.code.values, sg, D.qty.values):
        p = pos.get(c, 0.0)
        if abs(p) < 1e-9 or (p < 0 and s > 0) or c not in trip: trip[c] = trip.get(c, -1) + 1
        pos[c] = p + s * q; keys.append(f"{trip[c]}~{c}")
    D["code"] = keys; return D
