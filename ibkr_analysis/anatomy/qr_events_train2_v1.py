#!/usr/bin/env python3
"""Level-touch events for the quote-rejection test (count only: no outcome is computed). Dev = first 60% of kept SPY sessions; the last 40% is not processed."""
import json, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "qr_out"); os.makedirs(OUT, exist_ok=True)
px = LC.Px(LC.data("SPY")); days = px.days; H, L, C = px.HM, px.LM, px.CM; n = len(days); ndev = int(0.6 * n); rows = []
for i in range(1, ndev):
    if px.era[i] != px.era[i - 1]: continue                                                  # no prior-day level across the gap between eras
    pdh, pdl = np.nanmax(H[i - 1]), np.nanmin(L[i - 1]); h, l, c = H[i], L[i], C[i]
    if np.isfinite(c).sum() < 360: continue
    orh, orl = np.nanmax(h[:15]), np.nanmin(l[:15]); last = {1: -99, -1: -99}                 # first 15 minutes
    for j in range(16, 361):                                                                  # end minutes 09:47 - 15:31
        if not (np.isfinite(h[j]) and np.isfinite(l[j]) and np.isfinite(c[j - 1])): continue
        hod, lod = np.nanmax(h[: j - 15]) if j > 15 else np.nan, np.nanmin(l[: j - 15]) if j > 15 else np.nan  # extreme at least 15 minutes old
        for s, lv, ext in ((1, (("PDH", pdh), ("ORH", orh), ("HOD", hod)), h[j]), (-1, (("PDL", pdl), ("ORL", orl), ("LOD", lod)), l[j])):
            if j - last[s] < 5: continue
            ahead = [(v, k) for k, v in lv if np.isfinite(v) and (v > c[j - 1] if s > 0 else v < c[j - 1])]     # levels not yet passed at the previous close
            if not ahead: continue
            v, k = min(ahead) if s > 0 else max(ahead)
            if (ext >= v) if s > 0 else (ext <= v): rows.append((int(days[i]), 571 + j, s, k, round(float(v), 4))); last[s] = j
E = pd.DataFrame(rows, columns=["di", "m", "side", "level", "price"]); E.to_csv(os.path.join(OUT, "events_dev_v1.csv"), index=False)
print("kept sessions", n, "dev sessions", ndev, "dev ends", int(days[ndev - 1]), "| events", len(E), "per session %.1f" % (len(E) / ndev)); print(E.groupby(["side", "level"]).size().to_string()); print(E.groupby(E.di // 10000).size().to_dict())
