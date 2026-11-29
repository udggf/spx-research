"""Stage 2 (laptop): the model's top picks x exit policy, one contract, ONE POSITION AT A TIME (next entry only on a later day than the
exit day). Cut-offs from calibration scores. Judged over 2021H2-2023 and after 16 May 2022. 2024 locked.
Usage: score_exit.py <preds folder> <tag>"""
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent; PD_ = Path(sys.argv[1]); TAG = sys.argv[2]
KEYS = ["night", "T", "expiry", "right", "itm"]
X = pd.read_parquet(HERE / "exit_sim_stage2.parquet"); assert X.night.max() <= "2023-12-31"
POL = [c[4:] for c in X.columns if c.startswith("usd_")]
store = {}
for jf in sorted(glob.glob(str(PD_ / "*.json"))):
    j = json.load(open(jf)); p = pd.read_parquet(jf[:-5] + ".parquet").merge(X, on=KEYS, how="inner")
    name = (j["hold"], j.get("target", "ret"), j["fs"], j["model"])
    for side in ("C", "P"):
        for q in (0.20, 0.10, 0.05, 0.02):
            cq = j["cal_q"][side]; k = str(round(1 - q, 3)); thr = cq[k] if k in cq else cq[str(1 - q)]
            store.setdefault(name + (side, q), []).append(p[(p.right == side) & (p.score >= thr)])
rows = []
for key, parts in store.items():
    s = pd.concat(parts).sort_values(["night", "T", "score"], ascending=[True, True, False])
    nt = s.night.to_numpy()
    for pol in POL:
        u = s[f"usd_{pol}"].to_numpy(); fr = s[f"free_{pol}"].to_numpy(); keep = []; busy = ""
        for i in range(len(s)):
            if nt[i] > busy:
                keep.append(i); busy = fr[i]
        v_all = u[keep]; n_all = nt[keep]
        for lab, m in (("all", np.ones(len(keep), bool)), ("after May 2022", n_all >= "2022-05-16")):
            v = v_all[m]; n = len(v)
            if n < 15:
                continue
            eq = np.cumsum(v); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
            half = pd.Series(v).groupby(pd.Series(n_all[m]).str[:4].to_numpy() + np.where(pd.Series(n_all[m]).str[5:7] < "07", "H1", "H2")).mean()
            rows.append(dict(hold=key[0], target=key[1], fs=key[2], model=key[3], side="call" if key[4] == "C" else "put", top=f"{int(key[5] * 100)}%", exit=pol, period=lab, n=n,
                             mean=round(float(v.mean()), 2), t=round(float(v.mean() / (v.std(ddof=1) / math.sqrt(n))), 2), total=round(float(v.sum())), win=round(float((v > 0).mean()), 2),
                             worst=round(float(v.min())), max_dd=round(dd), wo_best2=round(float(np.sort(v)[:-2].mean()), 2), halves_pos=f"{int((half > 0).sum())}/{len(half)}"))
R = pd.DataFrame(rows); R.to_csv(HERE / f"score_exit_{TAG}.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
with open(HERE / f"score_exit_{TAG}.txt", "w", encoding="utf-8") as fh:
    def P(*a):
        print(*a); print(*a, file=fh)
    A = R[R.period == "after May 2022"]; al = R[R.period == "all"]
    P(f"MODEL PICKS x EXIT POLICY ({TAG}): {len(store)} pick rules x {len(POL)} exits; one contract, one position at a time, after costs")
    P(f"after May 2022: results {len(A)}, positive {float((A['mean'] > 0).mean()) * 100:.0f}%, t>=2: {int((A.t >= 2).sum())} (chance ~{len(A) * 0.023:.0f}), t>=3: {int((A.t >= 3).sum())}; pass (t>=3, max_dd<500): {int(((A.t >= 3) & (A.max_dd < 500)).sum())}")
    for side in ("call", "put"):
        for lab, d in (("whole test period", al), ("after May 2022", A)):
            x = d[d.side == side]
            P(f"\n{side.upper()}S, {lab}: average over models -- dollars per trade by exit and selectivity\n" + x.groupby(["exit", "top"])["mean"].mean().round(1).unstack().to_string())
            P(f"\n{side.upper()}S, {lab}: average max drawdown by exit and selectivity\n" + x.groupby(["exit", "top"])["max_dd"].mean().round(0).unstack().to_string())
            P(f"\n{side.upper()}S, {lab}: average t by exit and selectivity\n" + x.groupby(["exit", "top"])["t"].mean().round(2).unstack().to_string())
        P(f"\nTOP 15 {side.upper()} by t after May 2022:\n" + A[A.side == side].sort_values("t", ascending=False).head(15).drop(columns=["period", "side"]).to_string(index=False))
    P("\nby model hold target (calls, after May 2022), average $ per trade by exit:\n" + A[A.side == "call"].groupby(["hold", "exit"])["mean"].mean().round(1).unstack().to_string())
