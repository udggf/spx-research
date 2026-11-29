"""Playbook A (VRP put credit spreads) trade table for EVERY possible entry day, both DTE rows and both VIX variants.
PREREG_2026-11-22_v2-9layer-funnel.md (owner confirmation + implementation details). Runs on train2 (data lives there).
Gating (layers 1, 3, 6) is applied later on the laptop; this script only prices spreads. Nothing after 2023-12-31 is read.
python3 funnel_A_options_v1.py <dir with 2016..2023.parquet (by expiry year)> <spy 1m panel parquet> <VIX_History.csv> <out csv>"""
import math
import sys

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

OPT, PANEL, VIXF, OUT = sys.argv[1:5]
END = "2023-12-31"
rows = []
for y in range(2016, 2024):
    f = pq.ParquetFile(f"{OPT}/{y}.parquet")
    for rg in range(f.num_row_groups):
        t = f.read_row_group(rg, columns=["ts", "expiry", "right", "strike", "close"]).to_pandas()
        t = t[t.right.astype(str).str.upper().str[0] == "P"]
        ts = pd.to_datetime(t.ts, utc=True).dt.tz_convert("America/New_York")
        hm = ts.dt.hour * 60 + ts.dt.minute
        keep = (hm >= 930) & (hm <= 944)                               # bars 15:30 .. 15:44 (all end by 15:45)
        t = t[keep.values].assign(d=ts[keep].dt.strftime("%Y-%m-%d").values, hm=hm[keep].values)
        rows.append(t[["d", "hm", "expiry", "strike", "close"]])
    print("read", y, flush=True)
Q = pd.concat(rows, ignore_index=True)
Q["expiry"] = pd.to_datetime(Q.expiry).dt.strftime("%Y-%m-%d")
Q = Q[(Q.d <= END) & (Q.expiry <= "2023-12-29")]
Q = Q.sort_values("hm").groupby(["d", "expiry", "strike"], as_index=False).last()             # last trade 15:30-15:45
print("quote rows", len(Q), flush=True)
PX = {(d, e, k): p for d, e, k, p in zip(Q.d, Q.expiry, Q.strike, Q.close)}
BYDAY = {d: g for d, g in Q.groupby("d")}
A = pd.read_parquet(PANEL); A["d"] = A["d"].astype(str)
S1545 = A[A.m == 944].set_index("d").close.to_dict(); SCL = A[A.m == 959].set_index("d").close.to_dict()
days = sorted(d for d in S1545 if d <= END)
V = pd.read_csv(VIXF); V["d"] = pd.to_datetime(V.DATE, format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
vser = V.set_index("d").CLOSE
vprev = {d: vser[vser.index < d].iloc[-1] for d in days} if False else None
vix_dates = vser.index.values; vix_vals = vser.values
vprev = {d: vix_vals[np.searchsorted(vix_dates, d) - 1] for d in days}
di = {d: k for k, d in enumerate(days)}
out = []
# OWNER REVISION 2: short strike {0.75, 1.0, 1.5} SD x profit-take {25, 50, 75}% of the credit, both DTE buckets, both VIX variants
for row, (lo, hi, tgt, exit_dte) in (("A30", (25, 45, 30, 21)), ("A7", (5, 10, 7, 1))):
    for d in days:
        g = BYDAY.get(d)
        if g is None:
            continue
        S = S1545[d]; vx = vprev[d]
        dte = (pd.to_datetime(g.expiry) - pd.Timestamp(d)).dt.days
        cand = g[(dte >= lo) & (dte <= hi)]
        if cand.empty:
            continue
        cd = (pd.to_datetime(cand.expiry) - pd.Timestamp(d)).dt.days
        exp = cand.expiry.values[np.argmin(np.abs(cd.values - tgt))]; DTE = int((pd.Timestamp(exp) - pd.Timestamp(d)).days)
        ks = np.sort(cand[cand.expiry == exp].strike.unique())
        for ksd in (0.75, 1.0, 1.5):
            target = S * (1 - ksd * vx / 100 * math.sqrt(DTE / 365))
            k1s = ks[ks <= target]
            if not len(k1s):
                continue
            K1 = k1s.max(); k2s = ks[ks <= 0.95 * K1]
            if not len(k2s):
                continue
            K2 = k2s.max(); p1, p2 = PX[(d, exp, K1)], PX[(d, exp, K2)]; credit = p1 - p2
            if credit <= 0.05:
                continue
            for pt in (0.25, 0.50, 0.75):
                for variant in ("H", "F"):
                    ex_d, val, why = None, None, None
                    for d2 in days[di[d] + 1:]:
                        if d2 > exp:
                            break
                        left = (pd.Timestamp(exp) - pd.Timestamp(d2)).days
                        if d2 == exp:                                    # expiry: intrinsic at the close
                            sc = SCL.get(d2, S1545[d2]); ex_d, val, why = d2, max(K1 - sc, 0) - max(K2 - sc, 0), "expiry"; break
                        m1, m2 = PX.get((d2, exp, K1)), PX.get((d2, exp, K2))
                        if m1 is None or m2 is None:
                            continue                                     # no fresh trade for a leg: exit delayed
                        v_ = m1 - m2
                        if v_ <= (1 - pt) * credit:                      # profit-take: pt of the maximum profit (= the credit) captured
                            ex_d, val, why = d2, v_, f"pt{int(pt * 100)}"; break
                        if left <= exit_dte:
                            ex_d, val, why = d2, v_, f"{exit_dte}dte"; break
                        if variant == "F" and vprev[d2] >= 35:
                            ex_d, val, why = d2, v_, "vix35"; break
                    if ex_d is None:                                     # expiry not in the panel (half-day / holiday)
                        continue
                    out.append(dict(row=row, ksd=ksd, pt=pt, variant=variant, date_in=d, date_out=ex_d, expiry=exp, dte=DTE, K1=K1, K2=K2,
                                    S=S, vix_prev=vx, credit=credit, exit_value=val, width=K1 - K2, why=why))
    print(row, "done", flush=True)
pd.DataFrame(out).to_csv(OUT, index=False)
print("trades", len(out))
