"""Score the one-week models (laptop). One contract, ONE POSITION AT A TIME (a $1,000 account): a new trade is taken only when the
previous one has been closed. Cut-offs come from calibration scores only. Judged overall and after 16 May 2022. 2024 locked.
Usage: score_w.py <preds folder>"""
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
PD_ = Path(sys.argv[1])
W = pd.concat([pd.read_parquet(HERE / f"w_{y}.parquet") for y in range(2018, 2024)], ignore_index=True); assert W.night.max() <= "2023-12-31"
KEYS = ["night", "T", "expiry", "right", "itm"]; W = W.set_index(KEYS)
tdays = sorted(W.index.get_level_values("night").unique()); nxt = {d: tdays[i + 1] if i + 1 < len(tdays) else "9999" for i, d in enumerate(tdays)}; nx2 = {d: tdays[i + 2] if i + 2 < len(tdays) else "9999" for i, d in enumerate(tdays)}
rows = []; meta = []; store = {}
for jf in sorted(glob.glob(str(PD_ / "*.json"))):
    j = json.load(open(jf)); p = pd.read_parquet(jf[:-5] + ".parquet"); hold = j["hold"]
    p["usd"] = W[f"usd_{hold}"].reindex(pd.MultiIndex.from_frame(p[KEYS])).to_numpy(); p["cost"] = W["cost"].reindex(pd.MultiIndex.from_frame(p[KEYS])).to_numpy()
    p["bdte"] = W["bdte"].reindex(pd.MultiIndex.from_frame(p[KEYS])).to_numpy()
    p["free"] = p.expiry if hold == "exp" else (p.night.map(nx2) if hold == "d2" else p.night.map(nxt))        # day the position is closed
    meta.append((hold, j["fs"], j["model"], j["fold"], j["rho"], j["rho_call"], j["rho_put"]))
    for side in ("C", "P"):
        for q in (0.20, 0.10, 0.05, 0.02):
            thr = j["cal_q"][side][str(round(1 - q, 3)) if str(round(1 - q, 3)) in j["cal_q"][side] else str(1 - q)]
            s = p[(p.right == side) & (p.score >= thr)].dropna(subset=["usd"]).sort_values(["night", "T", "score"], ascending=[True, True, False])
            store.setdefault((hold, j["fs"], j["model"], side, q), []).append(s)
for key, parts in store.items():
    hold, fs, model, side, q = key; s = pd.concat(parts).sort_values(["night", "T", "score"], ascending=[True, True, False])
    keep = []; busy = ""                                                # one position at a time
    for r in s.itertuples():
        if r.night > busy or (hold == "on" and r.night >= busy and r.night > busy):
            keep.append(r.Index); busy = r.free if hold != "exp" else r.expiry
            if hold in ("on", "d1", "d2"):
                busy = r.free
    t = s.loc[keep]
    for lab, x in (("all", t), ("after May 2022", t[t.night >= "2022-05-16"])):
        v = x.usd.to_numpy(); n = len(v)
        if n < 15:
            continue
        eq = np.cumsum(v); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()); by = x.groupby(x.night.str[:4] + np.where(x.night.str[5:7] < "07", "H1", "H2")).usd.mean()
        rows.append(dict(hold=hold, fs=fs, model=model, side="call" if side == "C" else "put", top=f"{int(q * 100)}%", period=lab, n=n, mean=round(v.mean(), 2), t=round(v.mean() / (v.std(ddof=1) / math.sqrt(n)), 2),
                         total=round(v.sum()), win=round((v > 0).mean(), 2), worst=round(v.min()), max_dd=round(dd), wo_best2=round(float(np.sort(v)[:-2].mean()), 2), halves_pos=f"{int((by > 0).sum())}/{len(by)}",
                         avg_cost=round(float(x.cost.mean())), ret_on_cost=round(float((x.usd / x.cost).mean() * 100), 1)))
R = pd.DataFrame(rows); R.to_csv(HERE / "score_w.csv", index=False); M = pd.DataFrame(meta, columns=["hold", "fs", "model", "fold", "rho", "rho_call", "rho_put"])
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
with open(HERE / "score_w.txt", "w", encoding="utf-8") as fh:
    def P(*a):
        print(*a); print(*a, file=fh)
    P(f"ONE-WEEK MODELS: {M.groupby(['hold', 'fs', 'model']).ngroups} models, {len(R)} rule results; one contract, one position at a time, after costs")
    P("\nranking skill (mean rank correlation over the forward periods): all / calls / puts\n" + M.groupby(["hold", "fs", "model"])[["rho", "rho_call", "rho_put"]].mean().round(4).to_string())
    P("\nranking skill for calls by period (fold 0 = 2021H2 ... 4 = 2023H2):\n" + M.groupby(["hold", "fold"]).rho_call.mean().round(3).unstack().to_string())
    A = R[R.period == "after May 2022"]; al = R[R.period == "all"]
    P(f"\nafter May 2022: variants {len(A)}, positive mean {float((A['mean'] > 0).mean()) * 100:.0f}%, t >= 2: {int((A.t >= 2).sum())} (chance about {len(A) * 0.023:.0f}), t >= 3: {int((A.t >= 3).sum())}")
    for side in ("call", "put"):
        P(f"\nTOP 15 {side.upper()} rules by t, whole test period 2021H2-2023:\n" + al[al.side == side].sort_values("t", ascending=False).head(15).drop(columns=["period", "side"]).to_string(index=False))
        P(f"\nTOP 10 {side.upper()} rules by t, after May 2022:\n" + A[A.side == side].sort_values("t", ascending=False).head(10).drop(columns=["period", "side"]).to_string(index=False))
    P("\naverage dollars per trade by hold and selectivity (calls, whole test period):\n" + al[al.side == "call"].groupby(["hold", "top"])["mean"].mean().round(2).unstack().to_string())
    P("\naverage dollars per trade by hold and selectivity (calls, after May 2022):\n" + A[A.side == "call"].groupby(["hold", "top"])["mean"].mean().round(2).unstack().to_string())
    P("\nfor comparison, blind call buyer per trade (at the money): to expiry +9.7, two days +1.6, one day -5.8, overnight -4.3")
