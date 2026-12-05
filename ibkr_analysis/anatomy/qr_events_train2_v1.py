#!/usr/bin/env python3
"""Level-touch events for the quote-rejection test (count only: no outcome). Dev = first 60% of kept SPY sessions; the last 40% is not processed unless argv[1] = sealed (and never before the freeze).
Event: the first minute in which SPY trades at a level it had NOT reached in the previous 15 finished minutes: prior-day high / low, first-15-minute high / low, or the day's high / low so far."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import lw_common as LC
OUT = os.path.join(HERE, "qr_out"); os.makedirs(OUT, exist_ok=True); SEALED = len(sys.argv) > 1 and sys.argv[1] == "sealed"
if SEALED: assert os.path.exists(os.path.join(OUT, "FROZEN.json")), "the sealed part opens only after the freeze"
EARLY = {20181123, 20181224, 20190703, 20191129, 20191224, 20201127, 20201224, 20221125, 20230703, 20231124, 20240703, 20241129, 20241224, 20250703}   # 13:00 closes: whole day dropped
px = LC.Px(LC.data("SPY")); days = px.days; H, L, C = px.HM, px.LM, px.CM; n = len(days); ndev = int(0.6 * n); rows = []
for i in (range(ndev, n) if SEALED else range(1, ndev)):
    if i == 0 or px.era[i] != px.era[i - 1] or int(days[i]) in EARLY or int(days[i - 1]) in EARLY: continue   # no prior-day level across the gap between eras or after a half-day
    pdh, pdl = np.nanmax(H[i - 1]), np.nanmin(L[i - 1]); h, l, c = H[i], L[i], C[i]
    if np.isfinite(c).sum() < 360: continue
    orh, orl = np.nanmax(h[:15]), np.nanmin(l[:15])
    for j in range(16, 361):                                                                  # end minutes 09:47 - 15:31
        if not (np.isfinite(h[j - 15:j + 1]).all() and np.isfinite(l[j - 15:j + 1]).all()): continue
        up_old, dn_old = np.nanmax(h[j - 15:j]), np.nanmin(l[j - 15:j]); hod, lod = np.nanmax(h[:j]), np.nanmin(l[:j])
        for s, lv, ext, old in ((1, ((0, pdh), (1, orh), (2, hod)), h[j], up_old), (-1, ((0, pdl), (1, orl), (2, lod)), l[j], dn_old)):
            fresh = [(abs(v - c[j - 1]), p, v) for p, v in lv if np.isfinite(v) and ((v > old) if s > 0 else (v < old))]   # not reached in the last 15 finished minutes; ties: prior-day, opening range, day extreme
            if not fresh: continue
            _, p, v = min(fresh)
            if (ext >= v) if s > 0 else (ext <= v): rows.append((int(days[i]), 571 + j, s, p, round(float(v), 4)))
E = pd.DataFrame(rows, columns=["di", "m", "side", "lt", "price"]).sort_values(["di", "m", "side"]).reset_index(drop=True); E.to_csv(os.path.join(OUT, "events_sealed_v2.csv" if SEALED else "events_dev_v2.csv"), index=False)
print("sealed" if SEALED else "dev", "sessions", n - ndev if SEALED else ndev, "first / last", int(days[ndev] if SEALED else days[1]), int(days[-1] if SEALED else days[ndev - 1]), "| events", len(E), "per session %.1f" % (len(E) / max(n - ndev if SEALED else ndev, 1)))
print(E.groupby(["side", "lt"]).size().to_dict()); print(E.groupby(E.di // 10000).size().to_dict(), "both sides in one minute", int(E.duplicated(["di", "m"]).sum()))
