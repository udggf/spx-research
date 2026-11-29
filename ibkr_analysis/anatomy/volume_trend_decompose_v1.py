"""Explorer follow-up: is 'volume trend with the 60-min move' (steady AUC 0.47 / 0.46 / 0.48 to the close) a volume effect or just the
60-min price reversal? Splits it into its parts per period. train2: python -I volume_trend_decompose_v1.py ~/mm/in/lockbox_build"""
import os, sys
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score

BD = sys.argv[1]; YEARS = [str(y) for y in range(2016, 2026)]
EARLY = {"2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23", "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27", "2020-12-24",
         "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24", "2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03"}
b = pd.concat([pd.read_parquet(os.path.join(BD, "base", f"{y}.parquet"), columns=["date", "minute", "B_close", "B_volume", "B_ffill"]) for y in YEARS], ignore_index=True)
b["date"] = b.date.astype(str).str[:10]; b["minute"] = b.minute.astype(int)
days = sorted(b.date.unique()); dord = {d: i for i, d in enumerate(days)}; ND = len(days)
C = np.full((ND, 390), np.nan); V = np.zeros((ND, 390)); inn = (b.minute >= 570) & (b.minute <= 959); di = b.date.map(dord).values
C[di[inn], b.minute.values[inn] - 570] = b.B_close.values[inn]; V[di[inn], b.minute.values[inn] - 570] = np.nan_to_num(b.B_volume.values[inn])
C = pd.DataFrame(C.T).ffill().values.T; cs = np.cumsum(V, 1)
ok = (~b.date.isin(EARLY)) & (b.minute >= 600) & (b.minute <= 900) & (b.B_ffill != 1) & ((b.minute - 599 - b.date.map(dord) % 5) % 5 == 0)
ok = ok & (b.minute >= 630)                       # 60-min look-back must stay inside the session (fix 26 Nov 15:15 AEST)
R = b[ok]; d_i = R.date.map(dord).values; m_i = R.minute.values - 570; cl = C[d_i, m_i]
y = C[d_i, 385] / cl - 1; r60 = cl / C[d_i, m_i - 60] - 1; so = cl / C[d_i, 1] - 1
v30 = cs[d_i, m_i] - cs[d_i, m_i - 30]; v60 = cs[d_i, m_i - 30] - cs[d_i, m_i - 60]; vr = np.log(np.maximum(v30, 1) / np.maximum(v60, 1))
x = vr * np.sign(r60); yr = R.date.str[:4].values
PER = {"2016-19": yr <= "2019", "2020-23": (yr >= "2020") & (yr <= "2023"), "2024-25": yr >= "2024"}
A = lambda s, m: roc_auc_score(y[m] > 0, s[m])  # noqa: E731
v = np.isfinite(y) & (y != 0) & np.isfinite(x)
print("to 15:55, AUC (higher score -> up) per period 2016-19 / 2020-23 / 2024-25")
for nm, s, extra in (("combined measure (volume trend x sign of 60-min move)", x, True), ("minus sign of the 60-min move (reversal only)", -np.sign(r60), True),
                     ("minus 60-min move size", -r60, True), ("volume rising (last 30 vs 30 before), ALL moments", vr, True),
                     ("volume rising, when price UP over 60 min", vr, r60 > 0), ("volume rising, when price DOWN over 60 min", vr, r60 < 0),
                     ("minus day-so-far move", -so, True)):
    print(f"  {nm:58s} " + " / ".join(f"{A(s, v & pm & extra):.3f}" for pm in PER.values()))
print("share up to 15:55 by group (2016-19 / 2020-23 / 2024-25):")
q = {}
for p, pm in PER.items():
    m = v & pm; lo, hi = np.quantile(vr[m], [1 / 3, 2 / 3])
    for dn, dm in (("price up 60m", r60 > 0), ("price down 60m", r60 < 0)):
        for vn, vm in (("volume falling", vr <= lo), ("volume flat", (vr > lo) & (vr < hi)), ("volume rising", vr >= hi)):
            mm = m & dm & vm; q.setdefault((dn, vn), []).append(f"{100 * (y[mm] > 0).mean():.1f}% ({pd.unique(R.date.values[mm]).size} d)")
for k, s in q.items():
    print(f"  {k[0]:15s} {k[1]:15s} " + " / ".join(s))
