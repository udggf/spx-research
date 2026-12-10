import numpy as np
from scipy.stats import spearmanr
D = np.load("ag_a15_dataset.npz"); A = np.load("ag_a12_dataset.npz")
X = D["Xctx"]; dt = D["dec_dt"]; Y = D["Y_moves"].astype(np.float32); vol = D["dec_vol"].astype(np.float64); gk = D["dec_gk"]
print("first 48 columns identical to A12:", bool((X[:, :48] == A["Xctx"]).all()), "| outcomes identical:", bool((D["Y_moves"] == A["Y_moves"]).all()))
c = X[:, 48:]; m = dt >= 20200101
sd = c[m].std(0)
print("cross columns: std min/median/max %.2f %.2f %.2f | share exactly zero %.4f | clipped at 6: %.4f" % (sd.min(), np.median(sd), sd.max(), float((c[m] == 0).mean()), float((np.abs(c[m]) >= 6).mean())))
x5 = D["X5m"][gk][m, 9].astype(np.float32)
print("SPY 5-min return column vs the 5-min momentum input already in the model: corr %.3f | SPY vs QQQ 5-min %.3f | SPY vs VXX 5-min %.3f | SPY vs TLT 5-min %.3f" % (
    np.corrcoef(c[m, 0], x5)[0, 1], np.corrcoef(c[m, 0], c[m, 3])[0, 1], np.corrcoef(c[m, 0], c[m, 12])[0, 1], np.corrcoef(c[m, 0], c[m, 15])[0, 1]))
print("dec_vol: min %.4f median %.4f max %.4f | one value per day: %s" % (vol.min(), np.median(vol), vol.max(), bool(all(len(np.unique(vol[dt == d])) == 1 for d in np.unique(dt)[::50]))))
push = X[:, 31].astype(np.float64); worst = 0.0
for tr_end in (20210630, 20220630, 20230630, 20240430, 20250430):
    mt = dt <= tr_end
    s = (np.median(vol[mt]) / np.maximum(vol, 1e-6)).astype(np.float32)[:, None]
    Ys = (Y * s)[mt]; st = s[mt]
    R = np.clip((Ys - Ys.mean(0, keepdims=True) - 9.0 * st) / np.maximum(Ys.std(0, keepdims=True), 1.0) * float(Ys.std(0).mean()), -150, 250)
    d = max(abs(spearmanr(push[mt], R[:, a])[0] - spearmanr(push[mt], Ys[:, a])[0]) for a in range(6)); worst = max(worst, d)
print("NO-BUILT-IN-ANSWER CHECK:", "OK" if worst <= 0.02 else "STOP", "worst difference %.4f" % worst)
