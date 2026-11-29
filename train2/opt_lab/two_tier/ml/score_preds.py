"""Turn the saved server scores into trading-rule results (laptop only; no server needed). 2018-2023 only; 2024 locked.
Usage: score_preds.py <folder with preds/*.json + *.parquet> [tag]"""
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
import sweep as S  # noqa: E402  labels and frames, built from the local 2018-2023 files

HERE = Path(__file__).parent
PRED = Path(ARGS[0]); TAG = ARGS[1] if len(ARGS) > 1 else "preview"
FEE = 0.65
side = S.side; df = S.df
side["buy30"] = side.ror30 / 100 * side.cost
sg = np.where(side.right == "C", 1.0, -1.0)
for h in (45, 60):
    cr = (side.c_in - 0.01) - (side.in_w1 + 0.01); deb = (side[f"x{h}"] + 0.01) - (side[f"x{h}_w1"] - 0.01).clip(lower=0)
    side[f"sell1_{h}"] = np.where(cr >= 0.05, (cr - deb) * 100 - 4 * FEE, np.nan)
cr = (side.c_in - 0.01) - (side.in_w1 + 0.01); ok_e = (side["T"] <= 870) & side.xe.notna()
intr_s = np.maximum(0, (side.spot_close - side.strike) * sg); intr_l = np.maximum(0, (side.spot_close - (side.strike + sg * 1)) * sg)
pe = (cr - (intr_s - intr_l)) * 100 - 2 * FEE; pc = (cr - ((side.xe + 0.01) - (side.xe_w1 - 0.01).clip(lower=0)).clip(upper=1.02)) * 100 - 4 * FEE
side["sell1_eod"] = np.where(ok_e & (cr >= 0.05), np.where(side.xe <= 0.02, pe, pc), np.nan)
SIDE = side.set_index(["night", "T", "right"]); FLY = S.fly.set_index(["night", "T"])
RULES = {"side30": {"BUY": ("buy30", "hi")},
         "side45": {"BUY": ("buy45", "hi"), "SELL1": ("sell1_45", "lo"), "SELL2": ("sell2_45", "lo"), "SELL3": ("sell3_45", "lo")},
         "side60": {"BUY": ("buy60", "hi"), "SELL1": ("sell1_60", "lo"), "SELL2": ("sell2_60", "lo"), "SELL3": ("sell3_60", "lo")},
         "sideEOD": {"BUY": ("buy_eod", "hi"), "SELL1": ("sell1_eod", "lo"), "SELL2": ("sell2_eod", "lo"), "SELL3": ("sell3_eod", "lo")},
         "fly45": {"BUYSTRAD": ("buy45", "hi"), "FLY2": ("sell2_45", "lo"), "FLY3": ("sell3_45", "lo")},
         # second batch: the model was trained directly on a payoff or a probability; high score = take the trade named
         "d_sell2_45": {"SELL2": ("sell2_45", "hi")}, "d_sell3_eod": {"SELL3": ("sell3_eod", "hi")}, "d_fly2": {"FLY2": ("sell2_45", "hi")}, "d_fly3": {"FLY3": ("sell3_45", "hi")},
         "c_win45": {"BUY": ("buy45", "hi"), "SELL2": ("sell2_45", "lo")}, "c_big45": {"BUY": ("buy45", "hi"), "SELL2": ("sell2_45", "lo")},
         "c_loss45": {"SELL2": ("sell2_45", "hi"), "BUY": ("buy45", "lo")}, "c_mv45": {"BUY": ("buy45", "hi")}}
CUTS = {0.20: ("0.8", "0.2"), 0.10: ("0.9", "0.1"), 0.05: ("0.95", "0.05"), 0.02: ("0.98", "0.02")}
trades = []; meta = []
for jf in sorted(glob.glob(str(PRED / "*.json"))):
    j = json.load(open(jf)); p = pd.read_parquet(jf[:-5] + ".parquet"); kind = j["kind"]
    is_fly = kind in ("fly45", "d_fly2", "d_fly3")
    lab = FLY if is_fly else SIDE; idx = pd.MultiIndex.from_frame(p[["night", "T"]] if is_fly else p[["night", "T", "right"]])
    meta.append((kind, j["fs"], j["model"], j["window"], j["fold"], j["rho"]))
    for rname, (col, tail) in RULES[kind].items():
        pay = lab[col].reindex(idx).to_numpy()
        for q, (hi_k, lo_k) in CUTS.items():
            thr = j["cal_q"][hi_k if tail == "hi" else lo_k]
            m = ((p.score.to_numpy() >= thr) if tail == "hi" else (p.score.to_numpy() <= thr)) & ~np.isnan(pay)
            if not m.any():
                continue
            s = p[m].assign(pay=pay[m]).sort_values(["night", "T", "score"], ascending=[True, True, tail != "hi"]).groupby("night").first()
            trades.append(pd.DataFrame({"kind": kind, "fs": j["fs"], "model": j["model"], "window": j["window"], "fold": j["fold"], "rule": rname, "q": q, "night": s.index, "usd": s.pay.to_numpy()}))
T = pd.concat(trades, ignore_index=True); M = pd.DataFrame(meta, columns=["kind", "fs", "model", "window", "fold", "rho"])
out = []
for key, g in T.groupby(["kind", "fs", "model", "window", "rule", "q"]):
    g = g.sort_values("night"); x = g.usd.to_numpy(); n = len(x); fm = g.groupby("fold").usd.mean()
    if n < 30 or len(fm) < 5:
        continue
    eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    out.append(dict(zip(["kind", "fs", "model", "window", "rule", "q"], key)) | dict(n=n, mean=round(x.mean(), 2), t=round(x.mean() / (x.std(ddof=1) / math.sqrt(n)), 2), total=round(x.sum()), win=round((x > 0).mean(), 2),
                                                                                     worst=round(x.min()), max_dd=round(dd), folds_pos=int((fm > 0).sum()), worst_fold=round(fm.min(), 2)))
R = pd.DataFrame(out).sort_values("t", ascending=False)
R["CAND"] = (R.n >= 100) & (R.t >= 3.0) & (R.folds_pos >= 4) & (R.max_dd < 500)
R.to_csv(HERE / f"scored_{TAG}.csv", index=False); T.to_parquet(HERE / f"scored_{TAG}_trades.parquet", index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 300)
with open(HERE / f"scored_{TAG}.txt", "w", encoding="utf-8") as fh:
    def P(*a):
        print(*a); print(*a, file=fh)
    nm = M.groupby(["kind", "fs", "model", "window"]).ngroups; full = int((M.groupby(["kind", "fs", "model", "window"]).fold.nunique() == 5).sum())
    P(f"models with scores: {nm} (complete across all 5 periods: {full}); rule variants scored: {len(R)}")
    P(f"variants with a positive mean: {float((R['mean'] > 0).mean()) * 100:.1f}% | t >= 2: {int((R.t >= 2).sum())} (chance about {len(R) * 0.023:.0f}) | t >= 3: {int((R.t >= 3).sum())} (chance about {len(R) * 0.0013:.0f}) | t <= -3: {int((R.t <= -3).sum())}")
    P(f"CANDIDATES (n >= 100, t >= 3, profit in at least 4 of 5 periods, drawdown under $500): {int(R.CAND.sum())}")
    P("\nTOP 25 by t (dollars per trade, one contract, harsh costs):\n" + R.head(25).drop(columns=["CAND"]).to_string(index=False))
    buy = R[R.rule.isin(["BUY", "BUYSTRAD"])]
    P("\nBUY side only (tradeable in a cash account), top 20:\n" + buy.head(20).drop(columns=["CAND"]).to_string(index=False))
    P("\naverage result by rule family:\n" + R.groupby(["kind", "rule"])[["mean", "t", "folds_pos"]].mean().round(2).to_string())
    P("\naverage result by selectivity:\n" + R.groupby(["rule", "q"])["mean"].mean().round(2).unstack().to_string())
    P("\nranking skill (mean rank correlation over the 5 periods) by inputs:\n" + M.groupby(["kind", "fs"]).rho.mean().round(4).unstack().to_string())
    P("\nranking skill by training history:\n" + M.groupby(["kind", "window"]).rho.mean().round(4).unstack().to_string())
    P("\nranking skill by model size:\n" + M.groupby(["kind", "model"]).rho.mean().round(4).unstack().to_string())
    P("\nranking skill by period (fold 0 = 2021H2 ... fold 4 = 2023H2):\n" + M.groupby(["kind", "fold"]).rho.mean().round(4).unstack().to_string())
