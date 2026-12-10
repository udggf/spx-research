"""PREREG_2026-12-08_crypto-m3-v3_v1.md: M3 v3 = v2's chart-structure inputs + S1-base's settlement-side inputs in one mirror-trained model; S1m = S1-base's
inputs alone, same fit. Judged on the unseen Mar - Oct 2026 against S1-base walk-forward, then alone at the recorded asks 16 Nov - 4 Dec. train2."""
import datetime as dt
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import log_loss, roc_auc_score
import crypto_m3_v2_v1 as V

SF = ["H30", "H60", "H90", "late_share", "last5", "range60", "r1m", "r3m", "r5m", "r15m", "r60m", "r240m", "rsi14", "rv60", "vratio", "taker5", "taker15",
      "x_H60", "x_r5m", "hour", "wday", "is_eth"]
S = ["s_" + f for f in SF]; F3 = V.F2 + S
S_NEG = ["s_" + f for f in ("H30", "H60", "H90", "last5", "r1m", "r3m", "r5m", "r15m", "r60m", "r240m", "x_H60", "x_r5m")]


def mirror3(df, feats):
    m = V.mirror(df, [f for f in feats if not f.startswith("s_")])
    for c in feats:
        if c in S_NEG: m[c] = -df[c].values
        elif c == "s_rsi14": m[c] = 100 - df[c].values
        elif c in ("s_taker5", "s_taker15"): m[c] = 1 - df[c].values
    return m


P = pd.read_parquet("panel_dev_v1.parquet", columns=["coin", "t0"] + SF).rename(columns={f: "s_" + f for f in SF})
ALL = pd.read_parquet("m3v2_windows_v1.parquet").merge(P, on=["coin", "t0"], how="left")
need = V.F2 + [s for s in S if s not in ("s_taker5", "s_taker15", "s_vratio", "s_rsi14")] + ["y"]
D = ALL.dropna(subset=need); Fi, Ch = D[D.part == "fit"], D[D.part == "check"]
print(f"fit {len(Fi)} (of {(ALL.part == 'fit').sum()}), check Mar - Oct 2026 {len(Ch)} (of {(ALL.part == 'check').sum()})")
kw = dict(max_depth=3, n_estimators=300, learning_rate=0.05, subsample=0.8, eval_metric="logloss")
v2 = xgb.XGBClassifier(); v2.load_model("m3_v2_v1.json")
Fm = pd.concat([Fi, mirror3(Fi, F3)], ignore_index=True)
v3 = xgb.XGBClassifier(**kw).fit(Fm[F3], Fm.y); s1m = xgb.XGBClassifier(**kw).fit(Fm[S], Fm.y)
v3.save_model("m3_v3_v1.json"); s1m.save_model("m3_s1m_v1.json")
WF = pd.read_parquet("wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).merge(pd.read_parquet("wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"]), on=["coin", "t0"])
Ch = Ch.merge(WF, on=["coin", "t0"], how="left")
res = {}
print(f"== 1. unseen Mar - Oct 2026 (Up settled {Ch.y.mean():.1%})")
for nm, p in (("S1-base walk-forward", Ch.p.values), ("M2 walk-forward", Ch.p_m2.values), ("M3 v2", v2.predict_proba(Ch[V.F2])[:, 1]),
              ("S1m (S1 inputs, mirror, fit 2025)", s1m.predict_proba(Ch[S])[:, 1]), ("M3 v3 (structure + S1 inputs)", v3.predict_proba(Ch[F3])[:, 1])):
    ok = np.isfinite(p); y = Ch.y.values[ok]; q = p[ok]; ps = np.maximum(q, 1 - q); right = (q >= .5) == (y == 1)
    res[nm] = (log_loss(y, np.clip(q, 1e-4, 1 - 1e-4)), roc_auc_score(y, q))
    print(f"  {nm}: {ok.sum()} windows, log loss {res[nm][0]:.5f}, AUC {res[nm][1]:.4f}, >= 0.55: {(ps >= .55).mean():.1%} right {right[ps >= .55].mean():.1%}, "
          f">= 0.60: {(ps >= .60).mean():.1%} right {right[ps >= .60].mean():.1%}, says Up {np.mean(q >= .5):.1%}")
r3, rs, rm = res["M3 v3 (structure + S1 inputs)"], res["S1-base walk-forward"], res["S1m (S1 inputs, mirror, fit 2025)"]
bar1 = r3[1] >= rs[1] + 0.003 and r3[0] < rs[0] and r3[1] >= rm[1] + 0.003
print(f"  bar 1: {'v3 IS A BETTER CORE MODEL' if bar1 else 'v3 is not a better core model'} (v3 - S1 walk-forward AUC {r3[1] - rs[1]:+.4f}; v3 - S1m {r3[1] - rm[1]:+.4f})")
imp = pd.Series(v3.feature_importances_, index=F3).sort_values(ascending=False)
print("  v3 strongest inputs: " + ", ".join(f"{k} {v:.3f}" for k, v in imp.head(12).items()) + f" | share of importance on structure inputs: {imp[V.F2].sum():.0%}")

# ---- 2. alone at the recorded asks (the 7 Dec test), 16 Nov - 4 Dec, four coins, actual settlement
ld = {}; exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0], ld)   # noqa: S102
NOW = V.span(["BTC", "ETH", "SOL", "XRP"], dt.date(2026, 11, 15), dt.date(2026, 12, 4))
SX = pd.concat([pd.read_parquet("realask_solxrp_rows_v2.parquet")[["coin", "t0"] + SF], pd.read_parquet("panel_dev_v1.parquet", columns=["coin", "t0"] + SF)]).drop_duplicates(["coin", "t0"])
SX = SX.rename(columns={f: "s_" + f for f in SF})
J = ld["J"].merge(NOW[["coin", "t0"] + V.F2], on=["coin", "t0"], how="inner").merge(SX, on=["coin", "t0"], how="left").dropna(subset=["up_actual"]).reset_index(drop=True)
okr = J[V.F2].notna().all(axis=1) & J[["s_H60", "s_rv60"]].notna().all(axis=1)
J["v3"] = np.where(okr, v3.predict_proba(J[F3])[:, 1], np.nan); J["s1m"] = np.where(J[["s_H60", "s_rv60"]].notna().all(axis=1), s1m.predict_proba(J[S])[:, 1], np.nan)
f07 = lambda a: 0.07 * a * (1 - a)  # noqa: E731
print(f"== 2. alone at the recorded asks, 16 Nov - 4 Dec, {len(J)} coin-windows, actual settlement (the 7 Dec test)")
out = {}
for nm, col in (("S1-base", "p1"), ("M2", "p2"), ("S1m", "s1m"), ("M3 v3", "v3")):
    p = J[col].values; up = p >= .5; ps = np.maximum(p, 1 - p); ask = np.where(up, J.ask_up, J.ask_dn).astype(float)
    take = np.isfinite(p) & np.isfinite(ask) & (ask > 0) & (ps >= ask + f07(ask) + 0.03 - 1e-9)
    won = ((J.up_actual.values == 1) == up).astype(float); r = won / (ask + f07(ask)) - 1
    x = pd.DataFrame({"coin": J.coin, "t0": J.t0, "r": r, "won": won, "ask": ask})[take]
    t = x.r.mean() / x.r.std() * np.sqrt(len(x)); pw = x.groupby("t0").r.sum(); tw = pw.mean() / pw.std() * np.sqrt(len(pw)); out[nm] = (len(x), x.won.mean(), x.r.mean(), t)
    print(f"  {nm}: trades {len(x)}, won {x.won.mean():.1%}, mean ask {x.ask.mean():.3f}, {x.r.mean():+.1%} a trade, t {t:.2f} (by window {tw:.2f}); "
          + "; ".join(f"{c} {len(g)} {g.r.mean():+.1%}" for c, g in x.groupby("coin")))
n, w, mu, t = out["M3 v3"]; bar2 = bar1 and n >= 100 and mu >= 0.04 and t >= 1.5 and w >= 0.586 and mu >= 0.112
print(f"  bar 2: {'met' if (n >= 100 and mu >= 0.04 and t >= 1.5 and w >= 0.586 and mu >= 0.112) else 'not met'} -> "
      f"{'PILOT CANDIDATE (review, recorded-only, forward read, owner)' if bar2 else 'recorded-only' if bar1 else 'the structure line adds nothing beyond S1-base and M2'}")
