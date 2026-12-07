"""PREREG_2026-12-07_crypto-realask-sol-xrp_v1.md (train2 ~/mm/crypto1s): the real-ask rule on SOL / XRP, S1-base walk-forward models, actual settlements.
  python crypto_realask_solxrp_v1.py     needs books_oldrule_rich_solxrp_v1.json, books_oldrule_rich_v1.json, SOL/ XRP/ 1 s days and m1 files"""
import json, sys
import numpy as np
import pandas as pd
import xgboost as xgb

sys.argv = ["panel", "range", "2026-11-16", "2026-12-05", "unused.parquet", "to20261206"]
exec(compile(open("crypto_newrule_panel_v1.py").read().split("\ndef main():")[0], "panel_head", "exec"))   # the panel's own input code, unchanged
from crypto_newrule_wf_v1 import PARAMS, fee  # noqa: E402
from crypto_newrule_wf2_v1 import load, weights  # noqa: E402

P = {c: one_coin(c) for c in ("BTC", "SOL", "XRP")}
for c in ("SOL", "XRP"): P[c]["x_H60"] = P["BTC"]["H60"].values; P[c]["x_r5m"] = P["BTC"]["r5m"].values; P[c]["is_eth"] = 1
X = pd.concat([P["SOL"], P["XRP"]], ignore_index=True); X = X[X.ok1s].reset_index(drop=True)
feats, H, Pd = load("s1base"); X["p"] = np.nan; X["p_flag0"] = np.nan
WF = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"])
for m in ("2026-11", "2026-12"):
    te = Pd[Pd.month == m]; tr = pd.concat([H, Pd[Pd.month < m]]); bst = xgb.train(PARAMS, xgb.DMatrix(tr[feats], label=tr.up, weight=weights(tr.t0.values, te.t0.min())), 300)
    chk = te.merge(WF, on=["coin", "t0"]); print(m, "model rebuilt; largest difference from the walk-forward's own chance:", float(np.abs(bst.predict(xgb.DMatrix(chk[feats])) - chk.p).max()), flush=True)
    k = X.month == m; X.loc[k, "p"] = bst.predict(xgb.DMatrix(X.loc[k, feats])); X.loc[k, "p_flag0"] = bst.predict(xgb.DMatrix(X.loc[k, feats].assign(is_eth=0)))
B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_solxrp_v1.json"))).drop(columns=["market_id", "rules", "fee_type"])
f = lambda r: f"{r.mean():+.3f} (t {r.mean() / r.std() * np.sqrt(len(r)):.2f})" if len(r) > 5 else "-"  # noqa: E731
WK = lambda t: pd.cut(t.t0, [0, 1795305600, 1795910400, 2e9], labels=["16-22Nov", "23-29Nov", "30Nov-4Dec"])  # noqa: E731


def score(J, pcol):
    s = np.where(J[pcol] >= .5, 1, -1); pick = lambda a, b: np.where(s > 0, J[a], J[b]).astype(float)  # noqa: E731
    J = J.assign(ps=np.maximum(J[pcol], 1 - J[pcol]), ask=pick("ask_up", "ask_dn"), asz=pick("asz_up", "asz_dn"), w50=pick("w50_up", "w50_dn"), w100=pick("w100_up", "w100_dn"),
                 win=((J.up_actual == 1) == (s > 0)).astype(int)); J = J[np.isfinite(J.ask)]; J = J.assign(edge=J.ps - J.ask - fee(J.ask), ret=J.win / (J.ask + fee(J.ask)) - 1)
    return J


J = score(X.merge(B, on=["coin", "t0"]), "p")
print(f"SOL + XRP windows with inputs and a book: {len(J)} ({J.coin.value_counts().to_dict()}); rebuilt new-rule outcome equals actual settlement {np.mean(J.up == J.up_actual):.3f}; "
      f"model side wins {J.win.mean():.3f}; mean best ask of the model side {J.ask.mean():.3f}; ask_up + ask_dn - 1 mean {np.mean(J.ask_up.astype(float) + J.ask_dn.astype(float) - 1):.3f}")
for mg in (0.02, 0.03, 0.04, 0.05):
    t = J[J.edge >= mg]; print(f" margin {mg}: n {len(t)} ({len(t) / (J.t0.nunique() / 96):.1f} a day) win {t.win.mean():.3f} ask {t.ask.mean():.3f} ret {f(t.ret)}")
    if mg == 0.03:
        r = lambda px: t.win / (px + fee(px)) - 1  # noqa: E731
        print(f"   size at best ask: median ${np.median(t.ask * t.asz):.0f}; $50 fill {f(r(t.w50.fillna(t.ask + 0.05)))}, $100 fill {f(r(t.w100.fillna(t.ask + 0.05)))}")
        print("   by coin:", {k: f"n {len(g)} {f(g.ret)}" for k, g in t.groupby("coin")}); print("   by week:", {str(k): f"n {len(g)} {f(g.ret)}" for k, g in t.groupby(WK(t), observed=True)})
b = pd.cut(J.edge, [-1, -0.03, 0, 0.02, 0.04, 1]); print(" by edge bucket:", {str(a): f"n {len(g)} {f(g.ret)}" for a, g in J.groupby(b, observed=True)})
J0 = score(X.merge(B, on=["coin", "t0"]), "p_flag0"); t0_ = J0[J0.edge >= 0.03]; print(f" sensitivity, coin flag 0, margin 0.03: n {len(t0_)} win {t0_.win.mean():.3f} ret {f(t0_.ret)}")
# four coins together
B2 = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json"))).drop(columns=["market_id", "rules", "fee_type"])
J2 = score(pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p", "up"]).merge(B2, on=["coin", "t0"]), "p")
A4 = pd.concat([J[["coin", "t0", "edge", "ret", "win", "ask"]], J2[["coin", "t0", "edge", "ret", "win", "ask"]]]); t = A4[A4.edge >= 0.03]
print(f"FOUR COINS, margin 0.03: n {len(t)} ({len(t) / (A4.t0.nunique() / 96):.1f} a day) win {t.win.mean():.3f} ask {t.ask.mean():.3f} ret {f(t.ret)}; by coin {({k: f'n {len(g)} {f(g.ret)}' for k, g in t.groupby('coin')})}")
pw = t.groupby("t0").ret.mean(); print(f"   clustered by window (coins in one window move together): windows {len(pw)}, mean {pw.mean():+.3f}, t {pw.mean() / pw.std() * np.sqrt(len(pw)):.2f}")
for mg in (0.02, 0.04, 0.05): t = A4[A4.edge >= mg]; print(f"FOUR COINS, margin {mg}: n {len(t)} win {t.win.mean():.3f} ret {f(t.ret)}")
X.merge(B, on=["coin", "t0"]).to_parquet(f"{D}/realask_solxrp_rows_v1.parquet")
