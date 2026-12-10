"""Owner 7 Dec: "in the 233 lost categorise the reason conduct factor analysis". The 574 either-model trades of 16 Nov - 4 Dec (233 lost).
Descriptive, same sample the rule was built on; nothing here is a test. train2 ~/mm/crypto1s.
CATEGORIES of a loss, fixed before looking (token price by minute from Polymarket, minutes 1 - 14 after the open):
  late flip          : price at minute 12 (nearest of 11 - 13) was 0.60 or more - favoured with three minutes left, then lost
  led, then reversed : not a late flip, and the price reached 0.70 or more in minutes 1 - 11
  never ahead        : the price never reached 0.60 in minutes 1 - 14
  back and forth     : the rest;   no path: minute history missing or under 10 minutes
FACTORS, all turned to the side bought (positive = in the trade's favour) where they have a direction."""
import json
import numpy as np
import pandas as pd
from scipy import stats
from sklearn.decomposition import FactorAnalysis
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold, cross_val_predict
from sklearn.metrics import roc_auc_score
from crypto_newrule_wf_v1 import D, fee

T = pd.DataFrame(json.load(open(f"{D}/exit_paths_v1.json")))
X = pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet").rename(columns={"p": "p1", "p_m2": "p2"}); P = pd.read_parquet(f"{D}/panel_dev_v1.parquet")
W = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).rename(columns={"p": "p1"}).merge(
    pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"]).rename(columns={"p_m2": "p2"}), on=["coin", "t0"])
RAW = ["H60", "H30", "last5", "late_share", "range60", "r1m", "r5m", "r15m", "r60m", "r240m", "rsi14", "rv60", "vratio", "taker5", "taker15", "x_H60", "x_r5m", "hour", "wday", "move_end"]
F = pd.concat([X[["coin", "t0", "p1", "p2"] + RAW], P[["coin", "t0"] + RAW].merge(W, on=["coin", "t0"])], ignore_index=True)
T = T.merge(F, on=["coin", "t0"], how="left"); assert T.p1.notna().all() and len(T) == 574
s = np.where(T.side == "Up", 1, -1); T["loss"] = 1 - T.win; T["ret"] = T.win / (T.ask + fee(T.ask)) - 1; c1 = np.where(s > 0, T.p1, 1 - T.p1); c2 = np.where(s > 0, T.p2, 1 - T.p2)
vol15 = np.maximum(T.rv60, 0.5) * np.sqrt(14 + 1 / 3)
A = pd.DataFrame({"head start (bp)": T.H60 * s, "head start / vol": T.H60 * s / vol15, "head start, last 30 s": T.H30 * s, "last 5 s move": T.last5 * s, "late share of head start": T.late_share,
                  "60 s range": T.range60, "1-min return": T.r1m * s, "5-min return": T.r5m * s, "15-min return": T.r15m * s, "60-min return": T.r60m * s, "4-hour return": T.r240m * s,
                  "RSI toward side": (T.rsi14 - 50) * s, "60-min volatility": T.rv60, "volume ratio": T.vratio, "taker buying 5 min toward side": (T.taker5 - .5) * s,
                  "taker buying 15 min toward side": (T.taker15 - .5) * s, "other coin head start": T.x_H60 * s, "other coin 5-min return": T.x_r5m * s,
                  "ask paid": T.ask, "S1-base chance for side": c1, "M2 chance for side": c2, "edge (best model)": np.maximum(c1, c2) - T.ask - fee(T.ask), "models' gap (S1 - M2)": c1 - c2})
A = A.fillna(A.median())

# ---- 1. categories of the losses
def cat(r):
    m = {int(dt // 60): p for dt, p in (r.path or []) if 60 <= dt < 900}
    if len(m) < 10: return "no path"
    p12 = next((m[k] for k in (12, 11, 13) if k in m), None)
    if p12 is not None and p12 >= .60: return "late flip"
    if max([v for k, v in m.items() if k <= 11] or [0]) >= .70: return "led, then reversed"
    if max(m.values()) < .60: return "never ahead"
    return "back and forth"
T["cat"] = T.apply(cat, axis=1); L = T[T.loss == 1]; margin = -(L.move_end * np.where(L.side == "Up", 1, -1)); print(f"LOSSES {len(L)} of {len(T)}")
for k, g in L.groupby("cat"):
    mg = -(g.move_end * np.where(g.side == "Up", 1, -1)); print(f"  {k}: {len(g)} ({len(g) / len(L):.0%}) | lost by a median {mg.median():.1f} bp | by coin {g.coin.value_counts().to_dict()}")
print(f"  size of the miss, all losses: under 2 bp {int((margin < 2).sum())} ({(margin < 2).mean():.0%}), 2-10 bp {int(((margin >= 2) & (margin < 10)).sum())}, 10-30 bp {int(((margin >= 10) & (margin < 30)).sum())}, over 30 bp {int((margin >= 30).sum())}")
Wn = T[T.loss == 0]; wm = Wn.move_end * np.where(Wn.side == "Up", 1, -1); print(f"  for comparison, wins: {len(Wn)}, won by under 2 bp {int((wm < 2).sum())} ({(wm < 2).mean():.0%}); winners that were behind (price under 0.40) at minute 12: {int(sum(1 for r in Wn.itertuples() if any(60 * 11 <= dt < 60 * 14 and p < .40 for dt, p in (r.path or []))))}")

# ---- 2. each factor on its own
print("\nEACH FACTOR ALONE (loss rate by fifths, lowest to highest value; overall %.1f%%)" % (100 * T.loss.mean())); res = []
for k in A.columns:
    r, p = stats.pointbiserialr(T.loss, A[k]); q = pd.qcut(A[k].rank(method="first"), 5, labels=False); lr = T.loss.groupby(q).mean(); rr = T.ret.groupby(q).mean(); res.append((p, k, r, lr.values, rr.values))
for p, k, r, lr, rr in sorted(res):
    print(f"  {k}: corr with losing {r:+.3f} (p {p:.3f}) | loss rate {' '.join(f'{x:.0%}' for x in lr)} | return {' '.join(f'{x:+.2f}' for x in rr)}")
print("  23 factors: about 1 would show p < 0.05 by luck alone; Bonferroni line p < %.4f" % (0.05 / len(A.columns)))
for nm, col in (("coin", T.coin), ("side", T.side), ("cleared by", T.by), ("AEST hours", pd.cut((T.hour + 10) % 24, [-1, 5, 11, 17, 23], labels=["0-6", "6-12", "12-18", "18-24"])), ("weekend", T.wday >= 5)):
    tab = pd.crosstab(col, T.loss); chi = stats.chi2_contingency(tab)[1]; print(f"  {nm} (p {chi:.3f}):", {str(i): f"{r[1] / r.sum():.0%} of {int(r.sum())}" for i, r in tab.iterrows()})

# ---- 3. all factors together: can losses be predicted at all?
Z = (A - A.mean()) / A.std(); g = (T.t0 // 86400).values
pr = cross_val_predict(LogisticRegression(C=0.3, max_iter=2000), Z, T.loss, cv=GroupKFold(6), groups=g, method="predict_proba")[:, 1]
print(f"\nALL FACTORS TOGETHER: predicting a loss on days the fit never saw: AUC {roc_auc_score(T.loss, pr):.3f} (0.50 = no better than a coin)")
q = pd.qcut(pr, 4, labels=False); print("  loss rate by predicted risk quarter (low to high):", " ".join(f"{x:.0%}" for x in T.loss.groupby(q).mean()), "| return:", " ".join(f"{x:+.2f}" for x in T.ret.groupby(q).mean()))
m = LogisticRegression(C=0.3, max_iter=2000).fit(Z, T.loss); co = pd.Series(m.coef_[0], index=A.columns).sort_values(key=np.abs, ascending=False)
print("  largest weights in the full-sample fit (+ = more losing):", {k: round(float(v), 2) for k, v in co.head(6).items()})

# ---- 4. factor analysis proper: the 23 inputs boiled down to a few underlying factors
fa = FactorAnalysis(n_components=5, rotation="varimax", random_state=0).fit(Z); S = pd.DataFrame(fa.transform(Z), index=T.index); Ld = pd.DataFrame(fa.components_.T, index=A.columns)
print("\nFACTOR ANALYSIS (5 underlying factors, varimax): what each is made of, then loss rate and return by third of its score")
for j in range(5):
    top = Ld[j].sort_values(key=np.abs, ascending=False).head(4); r, p = stats.pointbiserialr(T.loss, S[j]); q = pd.qcut(S[j].rank(method="first"), 3, labels=False)
    print(f"  factor {j + 1}: {', '.join(f'{k} ({v:+.2f})' for k, v in top.items())} | corr with losing {r:+.3f} (p {p:.3f}) | loss rate low/mid/high {' '.join(f'{x:.0%}' for x in T.loss.groupby(q).mean())} | return {' '.join(f'{x:+.2f}' for x in T.ret.groupby(q).mean())}")
