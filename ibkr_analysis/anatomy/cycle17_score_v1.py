"""Cycle 17 scorer: do four fresh seeds of the order-flow transformer repeat the lean? Scores ONLY Mar - Apr 2026, at index level.
Rules fixed in CYCLE_LOG_0dte_v1.md (1 Dec 14:20 AEST). Usage: py -3.14 -X utf8 cycle17_score_v1.py"""
import glob, numpy as np, pandas as pd
P = pd.read_parquet("confluence_v1_preds.parquet", columns=["date", "e", "c"]); C = P.set_index(["date", "e"]).c


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu, mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2)


fs = sorted(glob.glob("colab_cycle8/cycle17_seeds/cycle17_preds_seed*.csv")); Z = None
for f in fs:
    A = pd.read_csv(f); sd = A[A.date <= "2026-02-28"].flow_900.std(); A[f"z{f[-6:-4]}"] = A.flow_900 / sd
    Z = A[["date", "e", f"z{f[-6:-4]}"]] if Z is None else Z.merge(A[["date", "e", f"z{f[-6:-4]}"]], on=["date", "e"])
cols = [c for c in Z.columns if c.startswith("z")]; Z["ens"] = Z[cols].mean(1)
Z[["date", "e", "ens"] + cols].round(5).to_csv("colab_cycle8/cycle17_seeds/cycle17_ens_preds.csv", index=False)          # all days written; only Mar - Apr scored below
X = Z[(Z.date >= "2026-03-01") & (Z.date <= "2026-04-30")].copy()
X["mv"] = (C.reindex(pd.MultiIndex.from_arrays([X.date, X.e + 15])).values / C.reindex(pd.MultiIndex.from_arrays([X.date, X.e])).values - 1) * 100; X = X[X.mv.notna()]
print(f"{len(fs)} seeds. Mar - Apr 2026, {len(X)} minutes, {X.date.nunique()} days. Signed 15-minute SPY move, % of the index; t day-clustered.")
for k in ["ens"] + cols:
    s = np.sign(X[k]) * X.mv; m, t = clt(s, X.date); mm = " ".join(f"{mo} {s[X.date.str[:7] == mo].mean():+.4f}%" for mo in ("2026-03", "2026-04"))
    print(f"  {'four-seed mean (RULE)' if k == 'ens' else 'seed ' + k[1:]:22s} {m:+.4f}% (t {t:+.2f}) | {mm} | corr with the move {np.corrcoef(X[k], X.mv)[0, 1]:+.3f}")
print("  seed-to-seed correlation of forecasts:", np.round(X[cols].corr().values[np.triu_indices(len(cols), 1)], 2))
print("  gate: four-seed mean >= +0.008% with t >= 2.5, March and April both positive, at least 3 of 4 seeds positive.")
