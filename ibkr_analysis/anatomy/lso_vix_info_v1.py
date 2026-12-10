# Information only (after the result): research signal 3 asks for the late selloff ONLY on high-VIX / inverted-curve days. Split of tonight's 66 SPY signal days.
import numpy as np, pandas as pd, os, lso_train2_v1 as L
H = os.path.expanduser("~"); T = L.signals("SPY", 20160104, 20251119); sg = T[T.sig].copy()
v = pd.read_csv(H + "/mm/in/vix_family_yahoo/VIX_daily.csv"); v3 = pd.read_csv(H + "/mm/in/vix_family_yahoo/VIX3M_daily.csv")
V = dict(zip(pd.to_datetime(v.date).dt.strftime("%Y%m%d").astype(int), v.close)); V3 = dict(zip(pd.to_datetime(v3.date).dt.strftime("%Y%m%d").astype(int), v3.close))
sg["vix"] = sg.d.map(V); sg["inv"] = sg.d.map(lambda x: V.get(x, np.nan) / V3.get(x, np.nan))
for nm, m in (("all", sg.vix.notna()), ("VIX >= 25", sg.vix >= 25), ("VIX < 25", sg.vix < 25), ("VIX/VIX3M >= 1", sg.inv >= 1), ("VIX/VIX3M < 1", sg.inv < 1)):
    x = sg[m]; print(f"{nm:16s} n {len(x):3d}  close->next open {x.on.mean():+6.1f} bp (up {100 * (x.on > 0).mean():.0f}%)  -> next 10:30 {x.t1030.mean():+6.1f}  -> next close {x.tclose.mean():+6.1f}")
