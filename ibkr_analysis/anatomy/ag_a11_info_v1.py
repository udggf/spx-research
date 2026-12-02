# A11 (clean target: raw outcome minus training drift minus 7c). Does its score rank RAW outcomes on test rows?
import os, numpy as np, pandas as pd
os.chdir(os.path.expanduser("~/mm/ag_work"))
from scipy.stats import spearmanr
D = np.load("ag_a11_dataset.npz"); dt = D["dec_dt"]; Y = D["Y_moves"].astype(np.float64); m15 = D["mv_15m"].astype(np.float64); dpush = D["Xctx"][:, 31].astype(np.float64)
F = [(1,20220101,20221231),(2,20230101,20231231),(3,20240101,20241031),(4,20241101,20251031),(5,20251101,20260430)]
tops = []
for fid, a, b in F:
    mm = (dt >= a) & (dt <= b); n = int(mm.sum())
    q = np.mean([np.load("a11_preds/fold%d_seed%d.npz" % (fid, sd))["q_te"].astype(np.float32) + 25.0*np.load("a11_preds/fold%d_seed%d.npz" % (fid, sd))["p_te"].astype(np.float32) for sd in (101,102,103,104)], axis=0)
    act = q.argmax(1); sc = q.max(1); yr = Y[mm][np.arange(n), act]; side = np.where(act < 3, 1.0, -1.0); y15 = side * m15[mm]
    dec = pd.qcut(pd.Series(sc).rank(method="first"), 10, labels=False)
    ic = [round(float(spearmanr(q[:, k], Y[mm][:, k])[0]), 3) for k in range(6)]
    days = dt[mm]; top = sc >= np.quantile(sc, 0.99)
    dfm = pd.DataFrame(dict(d=days[top], y=yr[top], y15=y15[top])); dm = dfm.groupby("d").mean()
    tt = lambda v: v.mean() / v.std() * np.sqrt(len(v))
    tops.append(dm)
    print(" fold %d: chosen action RAW mean by score decile (low->high) %s" % (fid, pd.Series(yr).groupby(dec).mean().round(1).tolist()))
    print("         fixed-15m RAW mean by score decile            %s" % (pd.Series(y15).groupby(dec).mean().round(1).tolist()))
    print("         IC vs raw per action %s | top 1%% of rows: chosen exit %+.1fc (day-mean t %+.2f), fixed-15m %+.1fc (t %+.2f), %d days | calls %.0f%% | corr(score call-runner, day push) %+.2f" % (
        ic, yr[top].mean(), tt(dm.y), y15[top].mean(), tt(dm.y15), len(dm), (act[top] < 3).mean()*100, spearmanr(q[:, 2], dpush[mm])[0]))
A = pd.concat(tops[:4]); tt = lambda v: v.mean() / v.std() * np.sqrt(len(v))
print(" folds 1-4, top 1%% rows, day means: chosen exit %+.1fc (t %+.2f), fixed-15m %+.1fc (t %+.2f), %d days" % (A.y.mean(), tt(A.y), A.y15.mean(), tt(A.y15), len(A)))
