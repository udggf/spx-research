"""PREREG_2026-12-07_crypto-realask-variants-solxrp_v1.md (train2 ~/mm/crypto1s): S1-candle and M2 scorecard blend on SOL / XRP, then four coins."""
import json
import numpy as np
import pandas as pd
import xgboost as xgb
from crypto_newrule_wf_v1 import D, PARAMS, fee
from crypto_newrule_wf2_v1 import load, weights
from crypto_newrule_extra_v2 import candle

lg = lambda p: np.log(p / (1 - p)); sg = lambda x: 1 / (1 + np.exp(-x))  # noqa: E731
X = pd.read_parquet(f"{D}/realask_solxrp_rows_v1.parquet").reset_index(drop=True); X = candle(X)
MONTHS = ("2026-11", "2026-12")
# S1-candle
fc, Hc, Pc = load("s1candle"); WFc = pd.read_parquet(f"{D}/wf_s1candle_preds.parquet", columns=["coin", "t0", "p"]); X["p_candle"] = np.nan
for m in MONTHS:
    te = Pc[Pc.month == m]; tr = pd.concat([Hc, Pc[Pc.month < m]]); b = xgb.train(PARAMS, xgb.DMatrix(tr[fc], label=tr.up, weight=weights(tr.t0.values, te.t0.min())), 300)
    chk = te.merge(WFc, on=["coin", "t0"]); d = float(np.abs(b.predict(xgb.DMatrix(chk[fc])) - chk.p).max()); print(m, "S1-candle rebuilt, largest difference from the walk-forward:", d, flush=True); assert d < 1e-5
    k = X.month == m; X.loc[k, "p_candle"] = b.predict(xgb.DMatrix(X.loc[k, fc]))
# M2 (as crypto_newrule_mech_v1.py)
fb, H, P = load("s1base"); WFm = pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"])
for Z in (H, P, X):
    Z["s_rem"] = np.maximum(Z.rv60, 0.5) * np.sqrt(14 + 1 / 3); Z["z0"] = (55 / 60) * Z.H60 / Z.s_rem; Z["zf"] = Z.move_end / Z.s_rem
F = fb + ["z0"]; P1 = dict(PARAMS); P2 = dict(PARAMS, max_depth=1); X["p_m2"] = np.nan
for m in MONTHS:
    te = P[P.month == m]; tr = pd.concat([H, P[P.month < m]]); w = weights(tr.t0.values, te.t0.min()); zs = np.sort(tr.zf.dropna().values)
    pm = lambda z: np.clip(1 - np.searchsorted(zs, -z.values, side="right") / len(zs), 0.02, 0.98)  # noqa: E731
    btr = lg(pm(tr.z0)); m1 = xgb.train(P1, xgb.DMatrix(tr[F], label=tr.up, weight=w, base_margin=btr), 300); sc = xgb.train(P2, xgb.DMatrix(tr[F], label=tr.up, weight=w, base_margin=btr), 300)
    def p2(T):
        bt = lg(pm(T.z0)); return sg(0.5 * lg(m1.predict(xgb.DMatrix(T[F], base_margin=bt))) + 0.5 * lg(sc.predict(xgb.DMatrix(T[F], base_margin=bt))))
    chk = te.merge(WFm, on=["coin", "t0"]); d = float(np.abs(p2(chk) - chk.p_m2).max()); print(m, "M2 rebuilt, largest difference from the walk-forward:", d, flush=True); assert d < 1e-5
    k = X.month == m; X.loc[k, "p_m2"] = p2(X.loc[k])
X.to_parquet(f"{D}/realask_solxrp_rows_v2.parquet")
RATE = {"BTC": 0.05, "ETH": 0.01, "SOL": 0.01, "XRP": 0.01}; f = lambda r: f"{r.mean():+.3f} (t {r.mean() / r.std() * np.sqrt(len(r)):.2f})" if len(r) > 5 else "-"  # noqa: E731
WK = lambda t: pd.cut(t.t0, [0, 1795305600, 1795910400, 2e9], labels=["w1", "w2", "w3"])  # noqa: E731


def score(J, pcol):
    s = np.where(J[pcol] >= .5, 1, -1); pk = lambda a, b: np.where(s > 0, J[a], J[b]).astype(float)  # noqa: E731
    J = J.assign(ps=np.maximum(J[pcol], 1 - J[pcol]), ask=pk("ask_up", "ask_dn"), win=((J.up_actual == 1) == (s > 0)).astype(int)); J = J[np.isfinite(J.ask)]
    pf = J.coin.map(RATE) * J.ask * (1 - J.ask); pc = J[pcol].clip(1e-4, 1 - 1e-4)
    return J.assign(edge=J.ps - J.ask - fee(J.ask), ret=J.win / (J.ask + fee(J.ask)) - 1, retpub=J.win / (J.ask + pf) - 1, ll=-(J.up_actual * np.log(pc) + (1 - J.up_actual) * np.log(1 - pc)))


B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json"))).drop(columns=["market_id", "rules", "fee_type"])
BE = {"S1-base": pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]), "S1-candle": WFc, "M2 scorecard blend": WFm.rename(columns={"p_m2": "p"})}
for name, col in (("S1-base", "p"), ("S1-candle", "p_candle"), ("M2 scorecard blend", "p_m2")):
    J = score(X, col); print(f"== {name} on SOL + XRP: windows {len(J)}, logloss {J.ll.mean():.5f}, side right {J.win.mean():.3f}")
    for mg in (0.02, 0.03, 0.04, 0.05):
        t = J[J.edge >= mg]; ex = ""
        if mg == 0.03: ex = f" | coins {({k: f'n {len(g)} {g.ret.mean():+.3f}' for k, g in t.groupby('coin')})} weeks {({str(k): round(float(g.ret.mean()), 3) for k, g in t.groupby(WK(t), observed=True)})}"
        print(f"   margin {mg}: n {len(t)} win {t.win.mean():.3f} ask {t.ask.mean():.3f} ret {f(t.ret)} | published fee {f(t.retpub)}{ex}")
    J2 = score(BE[name].merge(B, on=["coin", "t0"]), "p"); A4 = pd.concat([J[["coin", "t0", "edge", "ret", "retpub", "win"]], J2[["coin", "t0", "edge", "ret", "retpub", "win"]]])
    for mg in (0.03, 0.05):
        t = A4[A4.edge >= mg]; pw = t.groupby("t0").ret.mean()
        print(f"   FOUR COINS margin {mg}: n {len(t)} ({len(t) / (A4.t0.nunique() / 96):.1f} a day) win {t.win.mean():.3f} ret {f(t.ret)} | by window {pw.mean():+.3f} (t {pw.mean() / pw.std() * np.sqrt(len(pw)):.2f}) | published fee {f(t.retpub)}")
