"""One consensus score per trade type from the corrected batch (clean inputs): each model's score is turned into a percentile using
its own calibration scores, the four models of a kind are averaged, and the cut is set on the calibration consensus (no test data).
This replaces 'pick the best of many variants' with ONE rule per kind. 2018-2023 only; judged after 16 May 2022; real commissions."""
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.argv = sys.argv[:1]
import sweep as S  # noqa: E402

HERE = Path(__file__).parent
PD_ = HERE / "server_out5" / "opt0dte_cl" / "preds5"
side = S.side; side["buy30"] = side.ror30 / 100 * side.cost
SIDE = side.set_index(["night", "T", "right"]); FLY = S.fly.set_index(["night", "T"])
PAY = {"side30": ("buy30", 1), "side45": ("buy45", 1), "side60": ("buy60", 1), "c_big45": ("buy45", 1), "c_win45": ("buy45", 1), "fly45": ("buy45", 2), "c_flywin": ("buy45", 2)}
ADJ = 0.78
rows = []; alltr = {}
for kind, (col, legs) in PAY.items():
    te_parts = []
    for fold in range(5):
        tes = []; cals = []
        for jf in sorted(glob.glob(str(PD_ / f"{kind}__*__clean5__{fold}.json"))):
            te = pd.read_parquet(jf[:-5] + ".parquet"); cal = pd.read_parquet(jf[:-5] + ".cal.parquet")
            ref = np.sort(cal.score.to_numpy())
            te["pct"] = np.searchsorted(ref, te.score.to_numpy()) / len(ref); cal["pct"] = (cal.score.rank(method="average") - 0.5) / len(cal)
            tes.append(te.set_index(["night", "T", "right"]).pct); cals.append(cal.set_index(["night", "T", "right"]).pct)
        if not tes:
            continue
        cte = pd.concat(tes, axis=1).mean(axis=1); ccal = pd.concat(cals, axis=1).mean(axis=1)
        t = cte.rename("cons").reset_index(); t["fold"] = fold
        for q in (0.05, 0.02, 0.01, 0.005):
            t[f"thr{q}"] = float(np.quantile(ccal.to_numpy(), 1 - q))
        te_parts.append(t)
    o = pd.concat(te_parts, ignore_index=True)
    lab = FLY if legs == 2 else SIDE; idx = pd.MultiIndex.from_frame(o[["night", "T"]] if legs == 2 else o[["night", "T", "right"]])
    o["usd"] = lab[col].reindex(idx).to_numpy() - ADJ * legs; o = o.dropna(subset=["usd"])
    for q in (0.05, 0.02, 0.01, 0.005):
        sel = o[o.cons >= o[f"thr{q}"]].sort_values(["night", "T", "cons"], ascending=[True, True, False]).groupby("night").first().reset_index()
        alltr[(kind, q)] = sel
        for lab_, x in (("after May 2022", sel[sel.night >= "2022-05-16"]), ("before", sel[sel.night < "2022-05-16"])):
            v = x.usd.to_numpy(); n = len(v)
            if n < 8:
                rows.append(dict(kind=kind, top=f"{q * 100:g}%", period=lab_, n=n)); continue
            eq = np.cumsum(v); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max()); srt = np.sort(v)
            per = [x[(x.night >= a) & (x.night < b)].usd.mean() for a, b in (("2022-05-16", "2023-01-01"), ("2023-01-01", "2023-07-01"), ("2023-07-01", "2024-01-01"))] if lab_.startswith("after") else []
            rows.append(dict(kind=kind, top=f"{q * 100:g}%", period=lab_, n=n, mean=round(v.mean(), 2), t=round(v.mean() / (v.std(ddof=1) / math.sqrt(n)), 2), total=round(v.sum()), win=round((v > 0).mean(), 2),
                             worst=round(v.min()), max_dd=round(dd), wo_best2=round(float(srt[:-2].mean()), 2), halves=" / ".join(f"{p:+.0f}" for p in per),
                             calls=int((x.right == "C").sum()) if legs == 1 else None))
R = pd.DataFrame(rows); R.to_csv(HERE / "consensus_results.csv", index=False)
pd.set_option("display.width", 230); pd.set_option("display.max_rows", 200)
print("CONSENSUS RULES (one per kind and cut), one trade a day, dollars for one contract after real costs:\n")
print(R[R.period == "after May 2022"].drop(columns=["period"]).to_string(index=False))
print("\nsame rules BEFORE May 2022 (for contrast):\n" + R[R.period == "before"][["kind", "top", "n", "mean", "t", "total"]].to_string(index=False))
pd.to_pickle(alltr, HERE / "consensus_trades.pkl")
