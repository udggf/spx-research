"""Re-score all saved server scores with the audit's fixes (18 Nov 2026). Laptop only. 2018-2023 only; 2024 locked.
 - commission at the broker's real minimum ($1.00 a leg) plus pass-through fees: $0.39 extra per leg-execution on top of the labels
 - results from input sets that contained the leaking VIX1D gap are flagged LEAK and excluded from every table
 - hold-to-close models set aside (stale end-of-day prices), sell-side set aside (the account cannot place spreads)
 - every rule is judged on trades AFTER 16 May 2022 (daily expiries); the earlier period is shown only for contrast
Usage: score2.py <tag> <preds folder> [<preds folder> ...]"""
import glob
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ARGS = sys.argv[1:]; sys.argv = sys.argv[:1]
import sweep as S  # noqa: E402

HERE = Path(__file__).parent
TAG, DIRS = ARGS[0], ARGS[1:]
ADJ = 0.39 * 2                                   # extra cost per single option, round trip
side = S.side
side["buy30"] = side.ror30 / 100 * side.cost
SIDE = side.set_index(["night", "T", "right"]); FLY = S.fly.set_index(["night", "T"])
BUY = {"side30": ("buy30", 1), "side45": ("buy45", 1), "side60": ("buy60", 1), "c_win45": ("buy45", 1), "c_big45": ("buy45", 1), "c_mv45": ("buy45", 1),
       "fly45": ("buy45", 2), "c_flywin": ("buy45", 2)}
CUTS = {0.20: "0.8", 0.10: "0.9", 0.05: "0.95", 0.02: "0.98", 0.01: "0.99", 0.005: "0.995"}
SPLIT = "2022-05-16"
trades = []; meta = []
for dname in DIRS:
    for jf in sorted(glob.glob(str(Path(dname) / "*.json"))):
        j = json.load(open(jf)); kind = j["kind"]
        if kind not in BUY:
            continue
        leak = (j["window"] != "clean5") and (j["fs"] in ("all", "base_extra"))
        p = pd.read_parquet(jf[:-5] + ".parquet"); col, legs = BUY[kind]; is_fly = legs == 2
        lab = FLY if is_fly else SIDE; idx = pd.MultiIndex.from_frame(p[["night", "T"]] if is_fly else p[["night", "T", "right"]])
        pay = lab[col].reindex(idx).to_numpy() - ADJ * legs
        meta.append((kind, j["fs"], j["model"], j["window"], j["fold"], j["rho"], leak))
        for q, k in CUTS.items():
            if k not in j["cal_q"]:
                continue
            m = (p.score.to_numpy() >= j["cal_q"][k]) & ~np.isnan(pay)
            if not m.any():
                continue
            s = p[m].assign(pay=pay[m]).sort_values(["night", "T", "score"], ascending=[True, True, False]).groupby("night").first()
            trades.append(pd.DataFrame({"kind": kind, "fs": j["fs"], "model": j["model"], "window": j["window"], "q": q, "leak": leak, "legs": legs, "night": s.index, "usd": s.pay.to_numpy(),
                                        "right": s.right.to_numpy(), "T": s["T"].to_numpy()}))
T = pd.concat(trades, ignore_index=True); M = pd.DataFrame(meta, columns=["kind", "fs", "model", "window", "fold", "rho", "leak"])
T.to_parquet(HERE / f"score2_{TAG}_trades.parquet", index=False)


def st(x):
    n = len(x)
    if n < 2:
        return dict(n=n, mean=np.nan, t=np.nan, total=np.nan, win=np.nan, dd=np.nan)
    eq = np.cumsum(x); dd = float((np.maximum.accumulate(np.maximum(eq, 0)) - eq).max())
    return dict(n=n, mean=round(x.mean(), 2), t=round(x.mean() / (x.std(ddof=1) / math.sqrt(n)), 2), total=round(x.sum()), win=round((x > 0).mean(), 2), dd=round(dd))


out = []
for key, g in T.groupby(["kind", "fs", "model", "window", "q", "leak", "legs"]):
    g = g.sort_values("night"); post = g[g.night >= SPLIT]; pre = g[g.night < SPLIT]
    a = st(post.usd.to_numpy()); b = st(pre.usd.to_numpy())
    if a["n"] < 20:
        continue
    per = [post[(post.night >= lo) & (post.night < hi)].usd.mean() for lo, hi in (("2022-05-16", "2023-01-01"), ("2023-01-01", "2023-07-01"), ("2023-07-01", "2024-01-01"))]
    srt = np.sort(post.usd.to_numpy())
    out.append(dict(zip(["kind", "fs", "model", "window", "q", "leak", "legs"], key)) | {"n": a["n"], "mean": a["mean"], "t": a["t"], "total": a["total"], "win": a["win"], "dd": a["dd"],
                                                                                          "wo_best2": round(float(srt[:-2].mean()), 2), "periods_pos": int(sum(x > 0 for x in per if x == x)),
                                                                                          "pre_n": b["n"], "pre_mean": b["mean"]})
R = pd.DataFrame(out)
R["trade"] = np.where(R.legs == 2, "STRADDLE", "SINGLE")
C = R[~R.leak].copy(); C["CAND"] = (C.n >= 50) & (C.t >= 3.0) & (C.periods_pos == 3) & (C.dd < 500) & (C.wo_best2 > 0)
R.to_csv(HERE / f"score2_{TAG}.csv", index=False)
pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
with open(HERE / f"score2_{TAG}.txt", "w", encoding="utf-8") as fh:
    def P(*a):
        print(*a); print(*a, file=fh)
    P(f"BUY-SIDE RULES, judged on trades after {SPLIT}, real commissions. Variants scored: {len(R)}; using a leaking input (excluded below): {int(R.leak.sum())}; clean: {len(C)}")
    P(f"clean variants with a positive mean: {float((C['mean'] > 0).mean()) * 100:.1f}% | t >= 2: {int((C.t >= 2).sum())} (chance about {len(C) * 0.023:.0f}) | t >= 3: {int((C.t >= 3).sum())} (chance about {len(C) * 0.0013:.1f})")
    P(f"CANDIDATES (after May 2022: at least 50 trades, t >= 3, profit in all 3 periods, drawdown under $500, positive without the best 2): {int(C.CAND.sum())}")
    cols = ["trade", "kind", "fs", "model", "window", "q", "n", "mean", "t", "total", "win", "dd", "wo_best2", "periods_pos", "pre_n", "pre_mean"]
    for tr in ("STRADDLE", "SINGLE"):
        P(f"\nTOP 15 {tr} buys by t (after May 2022, clean inputs only):\n" + C[C.trade == tr].sort_values("t", ascending=False).head(15)[cols].to_string(index=False))
    P("\naverage dollars per trade by selectivity, after May 2022 (clean), with the earlier period beside it:")
    g = C.groupby(["trade", "q"]).agg(variants=("mean", "size"), after=("mean", "mean"), share_positive=("mean", lambda x: round(float((x > 0).mean()), 2)), before=("pre_mean", "mean"), avg_trades=("n", "mean")).round(2)
    P(g.to_string())
    P("\nby model family (window), after May 2022, top 2% and tighter:\n" + C[C.q <= 0.02].groupby(["trade", "window", "fs"]).agg(variants=("mean", "size"), after=("mean", "mean"), t=("t", "mean")).round(2).to_string())
    P("\nLEAK CHECK: same rules on the contaminated input sets (for contrast only):\n" + R[R.leak].groupby(["trade", "q"]).agg(variants=("mean", "size"), after=("mean", "mean")).round(2).to_string())
    P("\nranking skill (mean rank correlation over the 5 periods):\n" + M.groupby(["kind", "window", "fs"]).rho.mean().round(4).unstack().to_string())
