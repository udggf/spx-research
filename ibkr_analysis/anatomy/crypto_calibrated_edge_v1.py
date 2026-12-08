"""PREREG_2026-12-08_crypto-calibrated-edge_v1.md: isotonic recalibration (fit on BTC + ETH walk-forward windows 1 Jan - 15 Nov 2026), then the
live rule on calibrated chances; scored on all windows 16 Nov - 4 Dec at the published fee."""
import numpy as np
import pandas as pd
from sklearn.isotonic import IsotonicRegression
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J, f07, fpub, stats(), days, WEEKS

lo, hi = 1767225600, 1795219200   # 1 Jan 2026 - 16 Nov 2026 00:00 UTC
P1 = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["t0", "p", "up"]); P2 = pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["t0", "p_m2", "up"])  # noqa: F821
cal = {}
for k, P, col in (("1", P1, "p"), ("2", P2, "p_m2")):
    P = P[(P.t0 >= lo) & (P.t0 < hi)].dropna(subset=[col, "up"])
    side_p = np.maximum(P[col], 1 - P[col]); right = np.where(P[col] >= 0.5, P.up == 1, P.up == 0).astype(float)
    ir = IsotonicRegression(y_min=0.5, y_max=0.99, out_of_bounds="clip").fit(side_p, right); cal[k] = ir
    tab = pd.DataFrame({"p": side_p, "r": right}).groupby(pd.cut(side_p, [.5, .53, .56, .6, .65, 1])).agg(n=("r", "size"), said=("p", "mean"), got=("r", "mean"))
    print(f"model {k} fit windows {len(P)}: " + "; ".join(f"{i}: n {int(r.n)} said {r.said:.3f} got {r.got:.3f}" for i, r in tab.iterrows() if r.n))


def trades_c(calibrated, margin):
    e, s, a = {}, {}, {}
    for k in ("1", "2"):
        p = J["p" + k].values; s[k] = np.where(p >= .5, 1, -1); a[k] = np.where(s[k] > 0, J.ask_up, J.ask_dn).astype(float)  # noqa: F821
        ps = np.maximum(p, 1 - p); ps = cal[k].predict(np.nan_to_num(ps, nan=0.5)) if calibrated else ps
        e[k] = np.nan_to_num(ps - a[k] - f07(a[k]), nan=-9)  # noqa: F821
    c1, c2 = e["1"] >= margin - 1e-9, e["2"] >= margin - 1e-9; take = (c1 | c2) & ~(c1 & c2 & (s["1"] != s["2"]))
    side = np.where(c1, s["1"], s["2"]); ask = np.where(c1, a["1"], a["2"])
    won = ((J.up_actual.values == 1) == (side > 0)).astype(float); ret = won / (ask + fpub(ask)) - 1  # noqa: F821
    return pd.DataFrame({"coin": J.coin, "t0": J.t0, "ret": ret, "won": won, "ask": ask})[take & np.isfinite(ret) & (ask > 0)]  # noqa: F821


R = {"R0": trades_c(False, 0.03), "C1": trades_c(True, 0.03), "C2": trades_c(True, 0.02), "C3": trades_c(True, 0.01)}
S = {k: stats(v) for k, v in R.items()}  # noqa: F821
for k, s_ in S.items():
    print(f"{k}: trades {s_['n']}, won {s_['won']:.1%}, {s_['mean']:+.1%} a trade, total {s_['total']:+.1f}, Sharpe {s_['sharpe']:.1f}, worst day {s_['worst']:+.1f}, "
          f"drop {s_['drop']:.1f}, weeks {s_['wk']}")
best = None
for k in ("C1", "C2", "C3"):
    better = sum(a_ > b_ for a_, b_ in zip(S[k]["wk"], S["R0"]["wk"]))
    q = S[k]["sharpe"] >= S["R0"]["sharpe"] + 1.0 and S[k]["total"] >= 0.9 * S["R0"]["total"] and better >= 2
    print(f"{k}: better in {better}/3 weeks | {'QUALIFIES' if q else 'no'}")
    if q and (best is None or S[k]["sharpe"] > S[best]["sharpe"]): best = k
print("PROPOSED:", best or "none")
