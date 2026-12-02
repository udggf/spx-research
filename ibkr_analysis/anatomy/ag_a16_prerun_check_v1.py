import numpy as np
from scipy.stats import spearmanr
D = np.load("ag_a16_dataset.npz"); A = np.load("ag_a12_dataset.npz")
sym = D["dec_sym"]; dt = D["dec_dt"]; tm = D["dec_tm"]; Y = D["Y_moves"].astype(np.float32); X = D["Xctx"]; vol = D["dec_vol"].astype(np.float64)
s0 = sym == 0
print("SPY block identical to the A12 dataset: inputs %s, outcomes %s" % (bool((X[s0][:, :48] == A["Xctx"]).all()), bool((Y[s0] == A["Y_moves"].astype(np.float32)).all())))
for i, name in enumerate(("SPY", "QQQ", "IWM", "DIA")):
    m = sym == i
    same_rows = bool((dt[m] == dt[s0]).all() and (tm[m] == tm[s0]).all())
    print("%s: rows %d | same days and minutes as SPY %s | outcome sd per action %s | corr of call-runner outcome with SPY %.3f | corr of 15-min move with SPY %.3f" % (
        name, m.sum(), same_rows, np.round(Y[m].std(0)).astype(int).tolist(), np.corrcoef(Y[m][:, 2], Y[s0][:, 2])[0, 1], np.corrcoef(D["mv_15m"][m], D["mv_15m"][s0])[0, 1]))
ev = X[:, 48:]; names = ["fed_day", "fed_before_2pm", "fed_after_2pm", "mon", "tue", "wed", "thu", "fri", "monthly_expiry", "quarterly_expiry", "month_end", "month_start", "first_friday", "vix9d_ratio", "vix3m_ratio"]
d1 = np.unique(dt[s0], return_index=True)[1]
print("calendar columns, share of SPY days:", {n: round(float(ev[s0][d1, j].mean()), 3) for j, n in enumerate(names[:13]) if j != 1 and j != 2})
print("VIX curve columns: mean %.3f / %.3f, sd %.3f / %.3f | nonfinite in Xctx %d" % (ev[:, 13].mean(), ev[:, 14].mean(), ev[:, 13].std(), ev[:, 14].std(), int((~np.isfinite(X)).sum())))
push = X[:, 31].astype(np.float64); worst = 0.0
for tr_end in (20210630, 20250430):
    mt = dt <= tr_end
    s = (np.median(vol[mt]) / np.maximum(vol, 1e-6)).astype(np.float32)[:, None]; Ys = (Y * s)[mt]; st = s[mt]
    R = np.clip((Ys - Ys.mean(0, keepdims=True) - 9.0 * st) / np.maximum(Ys.std(0, keepdims=True), 1.0) * float(Ys.std(0).mean()), -150, 250)
    worst = max(worst, max(abs(spearmanr(push[mt], R[:, a])[0] - spearmanr(push[mt], Ys[:, a])[0]) for a in range(6)))
print("NO-BUILT-IN-ANSWER CHECK (pooled target):", "OK" if worst <= 0.02 else "STOP", "worst difference %.4f" % worst)
