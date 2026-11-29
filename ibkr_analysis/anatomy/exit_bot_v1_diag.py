"""Diagnostic for exit_bot_v1 (NOT pre-registered; does not change the verdict): do the 10 inputs carry any information about when he exits?
Weak-penalty fit and simple tables on the moomoo training rows."""
import numpy as np, pandas as pd
src = open("exit_bot_v1.py", encoding="utf8").read()
exec(src.split("mu, sd = Xtr.mean(0)")[0])
mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; Z = (Xtr - mu) / sd
def fit(lam):
    w = np.zeros(Z.shape[1]); b = np.log(ytr.mean() / (1 - ytr.mean()))
    for _ in range(4000):
        p = 1 / (1 + np.exp(-(Z @ w + b))); w -= 0.5 * (Z.T @ (p - ytr) / len(ytr) + lam * w); b -= 0.5 * (p - ytr).mean()
    p = 1 / (1 + np.exp(-(Z @ w + b))); ll = np.mean(ytr * np.log(p) + (1 - ytr) * np.log(1 - p)); return w, ll
p0 = ytr.mean(); ll0 = np.mean(ytr * np.log(p0) + (1 - ytr) * np.log(1 - p0))
for lam in (0.1, 0.01, 0.001):
    w, ll = fit(lam); print(f"L2 {lam}: log-lik per row {ll:.4f} vs constant {ll0:.4f} (gain {ll - ll0:+.4f}) | weights", dict(zip(NAMES, np.round(w, 2))))
D = pd.DataFrame(Xtr, columns=NAMES).assign(y=ytr)
D["state"] = np.where(D.move > 0.03, "up > 0.03%", np.where(D.move < -0.03, "down > 0.03%", "flat"))
D["kb"] = pd.cut(np.exp(D.logheld), [0, 2, 5, 10, 20, 60, 999])
print("\nexit rate per minute by position state:"); print(D.groupby("state").y.agg(["size", "mean"]).round(4))
print("\nexit rate per minute by minutes held:"); print(D.groupby("kb", observed=True).y.agg(["size", "mean"]).round(4))
print("\nexit rate by state x minutes held:"); print(D.pivot_table(index="kb", columns="state", values="y", aggfunc="mean", observed=True).round(3))
