# Information only: the 4h oversold shape (4h close < lower band AND 4h J < 0, UP) on SPY - its case days, time fired, outcome, and overlap with Model V1 days.
import sys, os, json, numpy as np, pandas as pd
sys.path.insert(0, "."); import hss_train2_v1 as S, rss_train2_v1 as R
ix = {k: i for i, k in enumerate(S.NAMES)}; c = (ix["FS3"], ix["FS5"])
P = json.load(open(os.path.expanduser("~/dipq/plan.json"))); F1 = {int(v["date"].replace("-", "")) for v in P.values() if v["fund"] == "SPY"}
data, VIX = R.load(); parts = R.build(data["SPY"], VIX); dd = np.concatenate([p[0] for p in parts]); MM = np.concatenate([p[1] for p in parts]); ri = {k: i for i, k in enumerate(R.NAMES)}
S1 = {int(d) for d, a in zip(dd, MM[:, ri["S5"]] & MM[:, ri["C7"]]) if a}
SES = S.SES; pos = {d: i for i, d in enumerate(SES)}; V1i = {pos[d] for d in F1 | S1 if d in pos}
near = lambda d: any(pos[d] + k in V1i for k in (-1, 0, 1))  # noqa: E731
HR = ["10:30", "11:30", "12:30", "13:30", "14:30", "15:30", "16:00"]
for lab, lo, hi in (("2016-2020", S.D_LO, S.D_HI), ("2022-2025", S.C_LO, S.C_HI)):
    seg = S.build("SPY", lo, hi)[0]; A = seg["M"][:, :, c[0]] & seg["M"][:, :, c[1]] & seg["ok"]; first = A & (np.cumsum(A, 1) == 1)
    rows = [(int(seg["days"][d]), HR[k], bool(seg["up"][d, k])) for d, k in zip(*np.where(first))]
    new = [r for r in rows if not near(r[0])]; old = [r for r in rows if near(r[0])]
    print(f"== {lab}: case days {len(rows)}, up first {np.mean([r[2] for r in rows]) * 100:.0f}% | near a Model V1 day {len(old)} ({np.mean([r[2] for r in old]) * 100 if old else 0:.0f}% up) | NEW {len(new)} ({np.mean([r[2] for r in new]) * 100 if new else 0:.0f}% up, {len(new) / (5 if lab[0:4] == '2016' else 3.9):.1f} a year)")
    print("   fired at:", pd.Series([r[1] for r in rows]).value_counts().to_dict())
    print("   new days:", " ".join(f"{r[0]}{'+' if r[2] else '-'}@{r[1]}" for r in new))
