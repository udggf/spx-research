"""Cycle 19 scorer: 16-seed mean of the order-flow transformer, strongest forecasts only. Scores ONLY Mar - Apr 2026, at index level.
Rules fixed in CYCLE_LOG_0dte_v1.md (1 Dec 13:13 AEST) before the extra seeds were trained. Usage: py -3.14 -X utf8 cycle19_score_v1.py"""
import glob, re, numpy as np, pandas as pd
P = pd.read_parquet("confluence_v1_preds.parquet", columns=["date", "e", "c"]); C = P.set_index(["date", "e"]).c


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu, mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2)


fs = sorted(glob.glob("colab_cycle8/cycle17_seeds/cycle17_preds_seed*.csv")); Z = None
for f in fs:
    k = "z" + re.search(r"seed(\d+)", f).group(1); A = pd.read_csv(f, usecols=["date", "e", "flow_900"]); A[k] = A.flow_900 / A[A.date <= "2026-02-28"].flow_900.std()
    Z = A[["date", "e", k]] if Z is None else Z.merge(A[["date", "e", k]], on=["date", "e"])
cols = [c for c in Z.columns if c.startswith("z")]; assert len(cols) == 16, len(cols)
Z["ens"] = Z[cols].mean(1); Z[["date", "e", "ens"]].round(5).to_csv("colab_cycle8/cycle17_seeds/cycle19_ens16_preds.csv", index=False)   # all days written; only Mar - Apr scored
TR = Z[Z.date <= "2026-02-28"]; X = Z[(Z.date >= "2026-03-01") & (Z.date <= "2026-04-30")].copy()
X["mv"] = (C.reindex(pd.MultiIndex.from_arrays([X.date, X.e + 15])).values / C.reindex(pd.MultiIndex.from_arrays([X.date, X.e])).values - 1) * 100; X = X[X.mv.notna()]; s = np.sign(X.ens) * X.mv
print(f"16 seeds. Mar - Apr 2026, {len(X)} minutes, {X.date.nunique()} days. Signed 15-minute SPY move, % of the index; t day-clustered. Cut-offs from the training days.")
for q, nm in ((1.0, "all minutes"), (0.2, "strongest 20%"), (0.1, "strongest 10% (RULE)"), (0.05, "strongest 5%")):
    sel = (X.ens.abs() >= TR.ens.abs().quantile(1 - q)) if q < 1 else pd.Series(True, index=X.index); m, t = clt(s[sel], X.date[sel])
    print(f"  {nm:22s} {m:+.4f}% (t {t:+.2f}) | n {int(sel.sum())} ({sel.mean() * 100:.0f}% of minutes, {X.date[sel].nunique()} days) | " + " ".join(f"{mo} {s[sel & (X.date.str[:7] == mo)].mean():+.4f}%" for mo in ("2026-03", "2026-04")))
print(f"  correlation of the 16-seed mean with the move {np.corrcoef(X.ens, X.mv)[0, 1]:+.3f}; mean single-seed correlation {np.mean([np.corrcoef(X[c], X.mv)[0, 1] for c in cols]):+.3f}; "
      f"seeds positive on their own {sum(float((np.sign(X[c]) * X.mv).mean()) > 0 for c in cols)} of 16; mean seed-to-seed correlation {X[cols].corr().values[np.triu_indices(16, 1)].mean():+.2f}")
print("  gate: strongest 10% >= +0.012% with t >= 2.5, positive in March and in April.")
