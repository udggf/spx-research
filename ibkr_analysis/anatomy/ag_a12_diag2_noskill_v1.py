# Is the within-day target predictable from the PAST of the day (no forecasting skill)? And: information on RAW outcomes.
import sys, os, numpy as np, pandas as pd
os.chdir(os.path.expanduser("~/mm/ag_work"))
from scipy.stats import spearmanr
D = np.load("ag_a12_dataset.npz"); dt = D["dec_dt"]; Y = D["Y_moves"].astype(np.float64); X = D["Xctx"].astype(np.float64)
_, inv = np.unique(dt, return_inverse=True); s = np.zeros((inv.max()+1, 6)); np.add.at(s, inv, Y); Ydm = Y - (s/np.bincount(inv)[:, None])[inv]
dpush = X[:, 31]   # (price - day open) / daily ATR: known at the decision minute, says only what the day has done SO FAR
m = dt >= 20220101
print("NO-SKILL RULE (score = how far the day has already moved): rank correlation with the outcome, all rows 2022-Apr 2026")
print("  vs A12 within-day target: call-runner with -push %.3f | put-runner with +push %.3f" % (spearmanr(-dpush[m], Ydm[m, 2])[0], spearmanr(dpush[m], Ydm[m, 5])[0]))
print("  vs RAW outcome:           call-runner with -push %.3f | put-runner with +push %.3f" % (spearmanr(-dpush[m], Y[m, 2])[0], spearmanr(dpush[m], Y[m, 5])[0]))
hi = m & (dpush > 0.5); lo = m & (dpush < -0.5)
print("  mean within-day target when the day is already UP by 0.5 ATR+: call-runner %+.1fc, put-runner %+.1fc | already DOWN: call-runner %+.1fc, put-runner %+.1fc" % (Ydm[hi, 2].mean(), Ydm[hi, 5].mean(), Ydm[lo, 2].mean(), Ydm[lo, 5].mean()))
print("  mean RAW outcome        when the day is already UP by 0.5 ATR+: call-runner %+.1fc, put-runner %+.1fc | already DOWN: call-runner %+.1fc, put-runner %+.1fc" % (Y[hi, 2].mean(), Y[hi, 5].mean(), Y[lo, 2].mean(), Y[lo, 5].mean()))
F = [(1,20220101,20221231),(2,20230101,20231231),(3,20240101,20241031),(4,20241101,20251031),(5,20251101,20260430)]
print("\nA12 MODEL on RAW outcomes (no day average removed), all test rows")
for fid, a, b in F:
    mm = (dt >= a) & (dt <= b)
    q = np.mean([np.load("a12_preds/fold%d_seed%d.npz" % (fid, sd))["q_te"].astype(np.float32) + 25.0*np.load("a12_preds/fold%d_seed%d.npz" % (fid, sd))["p_te"].astype(np.float32) for sd in (101,102,103,104)], axis=0)
    act = q.argmax(1); sc = q.max(1); yr = Y[mm][np.arange(mm.sum()), act]; yd = Ydm[mm][np.arange(mm.sum()), act]
    dec = pd.qcut(pd.Series(sc).rank(method="first"), 10, labels=False)
    print(" fold %d: chosen action, RAW mean by score decile (low->high) %s | all rows raw %+.1fc, within-day %+.1fc | corr(model call-runner score, -push) %.2f" % (
        fid, pd.Series(yr).groupby(dec).mean().round(1).tolist(), yr.mean(), yd.mean(), spearmanr(q[:, 2], -dpush[mm])[0]))
