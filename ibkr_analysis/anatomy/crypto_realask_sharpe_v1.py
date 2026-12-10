"""Owner 7 Dec: "The highest Sharpe ratio". Daily and per-window Sharpe of the four named rules (margin 0.03) on 16 Nov - 4 Dec, four coins.
PREREG_2026-12-07_crypto-newrule-total-profit-read_v1.md, Sharpe addition. train2 ~/mm/crypto1s."""
import json
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D, fee

RATE = {"BTC": 0.05, "ETH": 0.01, "SOL": 0.01, "XRP": 0.01}
X = pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet").rename(columns={"p": "p1", "p_m2": "p2"})
B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json"))).drop(columns=["market_id", "rules", "fee_type"])
W = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).rename(columns={"p": "p1"}).merge(
    pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"]).rename(columns={"p_m2": "p2"}), on=["coin", "t0"]).merge(B, on=["coin", "t0"])
c = ["coin", "t0", "p1", "p2", "up_actual", "ask_up", "ask_dn", "w10_up", "w10_dn"]; J = pd.concat([X[c], W[c]], ignore_index=True)
ALLW = np.sort(J.t0.unique()); ALLD = np.arange(ALLW.min() // 86400, ALLW.max() // 86400 + 1)
for k in ("1", "2"):
    s = np.where(J["p" + k] >= .5, 1, -1); a = np.where(s > 0, J.ask_up, J.ask_dn).astype(float)
    J["s" + k] = s; J["a" + k] = a; J["e" + k] = (np.maximum(J["p" + k], 1 - J["p" + k]) - a - fee(a)); J["e" + k] = J["e" + k].fillna(-9)


def trades(mg, mode):
    c1, c2 = J.e1 >= mg, J.e2 >= mg; opp = c1 & c2 & (J.s1 != J.s2)
    take = ((c1 | c2) & ~opp) if mode == "either" else (c1 & c2 & ~opp) if mode == "both" else c1 if mode == "s1" else c2
    T = J[take].copy(); u = (T.e1 >= mg) if mode != "m2" else pd.Series(False, index=T.index)
    T["side"] = np.where(u, T.s1, T.s2); T["ask"] = np.where(u, T.a1, T.a2); T["w10"] = pd.Series(np.where(T.side > 0, T.w10_up, T.w10_dn), index=T.index).astype(float).fillna(T.ask + 0.05)
    T["win"] = ((T.up_actual == 1) == (T.side > 0)).astype(int); pf = T.coin.map(RATE)
    T["ret"] = T.win / (T.ask + fee(T.ask)) - 1; T["ret10"] = T.win / (T.w10 + fee(T.w10)) - 1; T["retpub"] = T.win / (T.ask + pf * T.ask * (1 - T.ask)) - 1; return T


def sh(T, col):
    d = T.groupby(T.t0 // 86400)[col].sum().reindex(ALLD, fill_value=0.0); w = T.groupby("t0")[col].sum().reindex(ALLW, fill_value=0.0)
    return d.mean() / d.std() * np.sqrt(365), w.mean() / w.std() * np.sqrt(96 * 365), d


rng = np.random.default_rng(7); DD = {}
for name, mode, mg in (("either model", "either", .03), ("S1-base alone", "s1", .03), ("M2 alone", "m2", .03), ("both models clear", "both", .03),
                       ("shown only: either 0.04", "either", .04), ("shown only: either 0.05", "either", .05), ("shown only: M2 0.02", "m2", .02), ("shown only: M2 0.04", "m2", .04)):
    T = trades(mg, mode); a, b, d = sh(T, "ret"); a10, b10, _ = sh(T, "ret10"); ap, bp, _ = sh(T, "retpub"); DD[name] = d
    print(f"{name}: n {len(T)} total {T.ret.sum():+.1f} | daily Sharpe {a:.1f} (per day {d.mean():+.2f} sd {d.std():.2f}) | window Sharpe {b:.1f} | $10 fill daily {a10:.1f} window {b10:.1f} | published fee daily {ap:.1f} window {bp:.1f}")
names = list(DD)[:4]; M = np.array([DD[n].values for n in names]); idx = rng.integers(0, M.shape[1], (20000, M.shape[1])); S = M[:, idx]; sr = S.mean(2) / S.std(2, ddof=1); best = sr.argmax(0)
print("bootstrap by day (20,000): share of resamples in which each rule has the highest daily Sharpe:", {n: round(float((best == i).mean()), 3) for i, n in enumerate(names)})
print("daily Sharpe 90% range:", {n: [round(float(q) * np.sqrt(365), 1) for q in np.quantile(sr[i], [.05, .95])] for i, n in enumerate(names)})
print("correlation of daily profit, either vs M2 alone:", round(float(np.corrcoef(M[0], M[2])[0, 1]), 2), "| S1-base alone vs M2 alone:", round(float(np.corrcoef(M[1], M[2])[0, 1]), 2))
