"""Cycle 19 self-checks before anything is spent on it (Mar - Apr 2026 and the training months only; May - Oct never scored).
1. Clock alignment: is the minute price used by the scorer (column c) at or after the decision second?
2. Same score with the move measured on the per-second mid instead of c.
3. Is the 16-seed forecast just plain momentum? Correlations, and what it adds beyond momentum.
Usage: py -3.14 -X utf8 cycle19_checks_v1.py"""
import numpy as np, pandas as pd
Z = np.load("colab_cycle8/cycle8_data.npz", allow_pickle=False); dates = np.array([str(x) for x in Z["dates"]]); di = {d: i for i, d in enumerate(dates)}
bid = np.cumsum(Z["dbid"].astype(np.int64), 1) / 100.0; spr = Z["sprc"].astype(np.float64) / 100.0; S = bid.shape[1]
for d in range(len(dates)):                                                                    # carry the last good quote over stub quotes
    bad = spr[d] > 0.20
    if bad.any():
        idx = np.where(~bad, np.arange(S), 0); np.maximum.accumulate(idx, out=idx); bid[d], spr[d] = bid[d][idx], spr[d][idx]
mid = bid + spr / 2
P = pd.read_parquet("confluence_v1_preds.parquet", columns=["date", "e", "c"]); P = P[(P.date >= "2025-11-03") & (P.date <= "2026-04-30")]
E = pd.read_csv("colab_cycle8/cycle17_seeds/cycle19_ens16_preds.csv"); E = E[E.date <= "2026-04-30"].merge(P, on=["date", "e"]); E["d"] = E.date.map(di); E["s"] = (E.e - 570) * 60
dd, ss = E.d.values.astype(int), E.s.values.astype(int)
print("1. Clock alignment: mean absolute gap between column c at minute e and the per-second mid at e:00 shifted by k seconds (smallest = where c sits)")
print("   " + " | ".join(f"k {k:+4d}s: {np.nanmean(np.abs(E.c.values - mid[dd, np.clip(ss + k, 0, S - 1)])) * 100:.2f}c" for k in (-120, -60, -30, 0, 30, 60, 120)))


def clt(x, d):
    x = np.asarray(x, float); mu = x.mean(); r = pd.Series(x - mu).groupby(np.asarray(d)).sum().values; G = len(r)
    return mu, mu / np.sqrt(G / (G - 1) * (r ** 2).sum() / len(x) ** 2)


C = P.set_index(["date", "e"]).c
for H in (15, 30, 60):
    ok = ss + H * 60 < S; E[f"mv_mid{H}"] = np.where(ok, (mid[dd, np.clip(ss + H * 60, 0, S - 1)] / mid[dd, ss] - 1) * 100, np.nan)
    E[f"mv_c{H}"] = (C.reindex(pd.MultiIndex.from_arrays([E.date, E.e + H])).values / E.c.values - 1) * 100
    E[f"mv_lag{H}"] = np.where(ok, (mid[dd, np.clip(ss + 60 + H * 60, 0, S - 1)] / mid[dd, np.clip(ss + 60, 0, S - 1)] - 1) * 100, np.nan)      # entry one minute AFTER the decision
for w in (60, 300, 600, 1800): E[f"mom{w}"] = (mid[dd, ss] / mid[dd, np.clip(ss - w, 0, S - 1)] - 1) * 100
TR = E[E.date <= "2026-02-28"]; X = E[E.date >= "2026-03-01"].copy(); cut = TR.ens.abs().quantile(0.9); top = X.ens.abs() >= cut
print(f"\n2. Mar - Apr 2026, {len(X)} minutes, {X.date.nunique()} days. Signed SPY move in cents at $680 (t). 'one minute later' = entered 60 seconds after the forecast.")
for H in (15, 30, 60):
    out = []
    for nm, col in (("minute file c", f"mv_c{H}"), ("per-second mid", f"mv_mid{H}"), ("per-second mid, one minute later", f"mv_lag{H}")):
        for lab, sel in (("all", X[col].notna()), ("strongest tenth", top & X[col].notna())):
            m, t = clt(np.sign(X.ens[sel]) * X[col][sel], X.date[sel]); out.append(f"{nm}, {lab}: {m * 680:+.1f}c (t {t:+.2f})")
    print(f"   hold {H:2d}: " + " | ".join(out))
print("\n3. Is it plain momentum? (Mar - Apr unless said)")
print("   correlation of the 16-seed forecast with the move already made over the last 1 / 5 / 10 / 30 minutes: " + " ".join(f"{np.corrcoef(X.ens, X[f'mom{w}'])[0, 1]:+.2f}" for w in (60, 300, 600, 1800))
      + "   (training months: " + " ".join(f"{np.corrcoef(TR.ens, TR[f'mom{w}'])[0, 1]:+.2f}" for w in (60, 300, 600, 1800)) + ")")
for w in (60, 300, 600, 1800):
    a, ta = clt(np.sign(X[f"mom{w}"]) * X.mv_c15, X.date); q = X[f"mom{w}"].abs() >= TR[f"mom{w}"].abs().quantile(0.9); b, tb = clt((np.sign(X[f"mom{w}"]) * X.mv_c15)[q], X.date[q])
    a2, ta2 = clt(np.sign(TR[f"mom{w}"]) * TR.mv_c15, TR.date)
    print(f"   follow the last {w // 60:2d} min: Mar-Apr all {a * 680:+.1f}c (t {ta:+.2f}), biggest tenth {b * 680:+.1f}c (t {tb:+.2f}) | training months all {a2 * 680:+.1f}c (t {ta2:+.2f})")
Y = X[X.mv_c15.notna()]; A = np.column_stack([np.ones(len(Y))] + [Y[f"mom{w}"].values / Y[f"mom{w}"].std() for w in (60, 300, 600, 1800)]); resid = Y.ens.values - A @ np.linalg.lstsq(A, Y.ens.values, rcond=None)[0]
print(f"   share of the forecast explained by the four momentum figures: {1 - resid.var() / Y.ens.var():.0%}")
m, t = clt(np.sign(resid) * Y.mv_c15.values, Y.date.values); qq = np.abs(resid) >= np.quantile(np.abs(resid), 0.9); m2, t2 = clt((np.sign(resid) * Y.mv_c15.values)[qq], Y.date.values[qq])
print(f"   the part of the forecast NOT explained by momentum: all minutes {m * 680:+.1f}c (t {t:+.2f}), its strongest tenth {m2 * 680:+.1f}c (t {t2:+.2f})")
ag = np.sign(Y.ens.values) == np.sign(Y.mom600.values); tp = (Y.ens.abs() >= cut).values
for lab, sel in (("forecast agrees with the last 10 minutes", ag & tp), ("forecast goes against the last 10 minutes", ~ag & tp)):
    if sel.sum() > 50: m, t = clt((np.sign(Y.ens.values) * Y.mv_c15.values)[sel], Y.date.values[sel]); print(f"   strongest tenth, {lab}: {m * 680:+.1f}c (t {t:+.2f}, n {int(sel.sum())})")
print("   by period, strongest tenth, 15 min: " + " | ".join(f"{nm} {clt((np.sign(Y.ens.values) * Y.mv_c15.values)[tp & (Y.e.values >= lo) & (Y.e.values <= hi)], Y.date.values[tp & (Y.e.values >= lo) & (Y.e.values <= hi)])[0] * 680:+.1f}c (n {int((tp & (Y.e.values >= lo) & (Y.e.values <= hi)).sum())})" for nm, lo, hi in (("09:45-10:30", 585, 630), ("10:31-12:00", 631, 720), ("12:01-14:00", 721, 840), ("14:01-15:15", 841, 915))))
print(f"   long share of the strongest tenth {(Y.ens[tp] > 0).mean() * 100:.0f}% | longs {clt((np.sign(Y.ens.values) * Y.mv_c15.values)[tp & (Y.ens.values > 0)], Y.date.values[tp & (Y.ens.values > 0)])[0] * 680:+.1f}c, shorts {clt((np.sign(Y.ens.values) * Y.mv_c15.values)[tp & (Y.ens.values < 0)], Y.date.values[tp & (Y.ens.values < 0)])[0] * 680:+.1f}c | SPY's own average 15-minute drift in Mar-Apr {Y.mv_c15.mean() * 680:+.2f}c")
