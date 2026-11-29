"""Price the copy model's leave-one-out Buy / Sell calls on the same option quotes as the owner's (owner_calls_priced_v1.csv: per moment the
ATM call and put return at his holding time, ask in / bid out)."""
import numpy as np, pandas as pd
F = pd.read_csv("owner_copy_model_v1_features.csv"); P = pd.read_csv(r"owner_calls_options\owner_calls_priced_v1.csv").set_index("id")
y = F.y.values; ids = F.id.values; Xm = F.drop(columns=["y", "id"]).values
exec(open("owner_copy_model_v1.py", encoding="utf8").read().split("def fit_logit")[1].join(["def fit_logit", ""]).split("def pred")[0]) if False else None


def fit_logit(X, y, lam, it=600, lr=0.1):
    mu, sdv = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sdv; W = np.zeros((Z.shape[1], 3)); b = np.zeros(3); Y = np.eye(3)[y]
    for _ in range(it):
        Pp = np.exp(Z @ W + b); Pp /= Pp.sum(1, keepdims=True); G = Z.T @ (Pp - Y) / len(y) + lam * W
        W -= lr * G; b -= lr * (Pp - Y).mean(0)
    return mu, sdv, W, b


di = np.where(y != 1)[0]; bot = {}
for j, i in enumerate(di):
    tr = np.delete(di, j); m = fit_logit(Xm[tr], y[tr], 0.2); s = ((Xm[i] - m[0]) / m[1]) @ m[2] + m[3]
    bot[ids[i]] = "buy" if s[0] > s[2] else "sell"
P = P[P.index.isin(bot)]
P["bot"] = [P.call[i] if bot[i] == "buy" else P.put[i] for i in P.index]
P["agree"] = [bot[i] == P.dir[i] for i in P.index]
for name, col in (("OWNER", "own"), ("COPY BOT (leave-one-out)", "bot")):
    s = np.sort(P[col].values)
    print(f"{name:26s} n {len(P)} | win {np.mean(P[col] > 0):4.0%} | mean {P[col].mean():+5.1f}% | trimmed (2 best + 2 worst out) {s[2:-2].mean():+5.1f}% "
          f"| with 4h/D part {P[P.late][col].mean():+5.1f}% | 60-min holds {P[P.h == 60][col].mean():+5.1f}%")
print("bot agrees with owner on", int(P.agree.sum()), "of", len(P), "priced calls")
