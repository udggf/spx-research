#!/usr/bin/env python3
"""Calibration of the LW statistic C on NOISE-mode (scrambled) outcomes: whole days of y reshuffled within each test fold, scores fixed, 2,000 draws.
Prints gamma, the outcome-free term, the bootstrap SD next to the reshuffle SD, and the share of draws that would meet condition (2)."""
import os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(HERE); sys.path.insert(0, HERE); sys.argv = ["g", "noise"]
src = open("lw_gates_train2_v1.py", encoding="utf-8").read(); G = {"__file__": os.path.join(HERE, "lw_gates_train2_v1.py"), "__name__": "g"}
exec(compile(src[: src.index('ct = test("C-tree"')], "g", "exec"), G)
O, PM, cvals, boot_c = G["O"], G["PM"], G["cvals"], G["boot_c"]; spy = PM[PM["sym"] == "SPY"]
for big, small in (("B2", "B0"), ("B2", "B1"), ("B1", "B0")):
    ob, os_ = O[("folds", big)], O[("folds", small)]; x = cvals(spy, ob, os_); pb, sdb = boot_c(x); r = np.full(len(x), np.nan); gs = []
    for k in np.unique(x["fold"]):
        i = (x["fold"] == k).to_numpy(); sb, ss = x["score"].to_numpy()[i], x["sm"].to_numpy()[i]; g = max(0.0, float((sb * ss).sum() / (ss ** 2).sum())); gs.append(round(g, 2)); r[i] = sb - g * ss
    Yt = ob.reset_index(); Yt = Yt[Yt["sym"] == "SPY"].pivot(index="di", columns="m", values="y"); fo = ob.reset_index(); fo = fo[fo["sym"] == "SPY"].groupby("di")["fold"].first().reindex(Yt.index).to_numpy()
    row = {d: i for i, d in enumerate(Yt.index)}; col = {m: i for i, m in enumerate(Yt.columns)}; ri, ci = x["di"].map(row).to_numpy(), x["m"].map(col).to_numpy(); V = Yt.to_numpy()
    ss = x["sm"].to_numpy(); rng = np.random.default_rng(7); Cs = []
    for _ in range(2000):
        p_ = np.arange(len(V))
        for k in np.unique(fo): j = np.where(fo == k)[0]; p_[j] = rng.permutation(j)
        y = V[p_[ri], ci]; ok = np.isfinite(y); Cs.append(float(((y - ss) * r)[ok].mean()))
    Cs = np.array(Cs); thr = 0.0009
    print(big, "vs", small, "gamma by fold", gs, "| outcome-free term %.6f" % float((ss * r).mean()), "| C %.6f p %.3f" % (x["c"].mean(), pb),
          "| SD bootstrap %.6f reshuffle %.6f" % (sdb, Cs.std()), "| reshuffle mean %.6f, share C >= threshold %.4f" % (Cs.mean(), (Cs >= thr).mean()), "| share above bootstrap 2.33 SD %.4f" % (Cs > 2.33 * sdb).mean(), flush=True)
