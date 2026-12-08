"""PREREG_2026-12-08_crypto-cap-real-fee_v1.md: R0 (fee 0.07 in the rule, 3c), R1 (published fee in the rule, 3c), R2 (published, 2c); all scored at the
published fee. Window table as crypto_exit_trades_v1.py."""
import json
import numpy as np
import pandas as pd
from crypto_newrule_wf_v1 import D

X = pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet").rename(columns={"p": "p1", "p_m2": "p2"})
B = pd.DataFrame(json.load(open(f"{D}/books_oldrule_rich_v1.json")))
W = pd.read_parquet(f"{D}/wf_s1base_preds.parquet", columns=["coin", "t0", "p"]).rename(columns={"p": "p1"}).merge(
    pd.read_parquet(f"{D}/wf_mech_base_preds.parquet", columns=["coin", "t0", "p_m2"]).rename(columns={"p_m2": "p2"}), on=["coin", "t0"]).merge(
    B.drop(columns=["market_id", "rules", "fee_type"]), on=["coin", "t0"])
c = ["coin", "t0", "p1", "p2", "up_actual", "ask_up", "ask_dn"]; J = pd.concat([X[c], W[c]], ignore_index=True)
rate_pub = np.where(J.coin == "BTC", 0.05, 0.01)
f07 = lambda a: 0.07 * a * (1 - a)  # noqa: E731
fpub = lambda a: rate_pub * a * (1 - a)  # noqa: E731
days = np.arange(J.t0.min() // 86400, J.t0.max() // 86400 + 1); WEEKS = [0, 1795305600, 1795910400, 2e9]


def trades(feefn, margin):
    e, s, a = {}, {}, {}
    for k in ("1", "2"):
        s[k] = np.where(J["p" + k] >= .5, 1, -1); a[k] = np.where(s[k] > 0, J.ask_up, J.ask_dn).astype(float)
        e[k] = np.nan_to_num(np.maximum(J["p" + k], 1 - J["p" + k]) - a[k] - feefn(a[k]), nan=-9)
    c1, c2 = e["1"] >= margin - 1e-9, e["2"] >= margin - 1e-9; take = (c1 | c2) & ~(c1 & c2 & (s["1"] != s["2"]))
    side = np.where(c1, s["1"], s["2"]); ask = np.where(c1, a["1"], a["2"])
    won = ((J.up_actual.values == 1) == (side > 0)).astype(float)
    ret = won / (ask + fpub(ask)) - 1
    return pd.DataFrame({"coin": J.coin, "t0": J.t0, "ret": ret, "won": won, "ask": ask})[take & np.isfinite(ret) & (ask > 0)]


def stats(x):
    d = x.ret.groupby(x.t0 // 86400).sum().reindex(days, fill_value=0.0); pw = x.groupby("t0").ret.sum().sort_index(); cum = np.r_[0, pw.cumsum().values]
    return dict(n=len(x), won=x.won.mean(), mean=x.ret.mean(), total=x.ret.sum(), sharpe=d.mean() / d.std() * np.sqrt(365), worst=d.min(),
                drop=(np.maximum.accumulate(cum) - cum).max(), wk=x.ret.groupby(pd.cut(x.t0, WEEKS, labels=False)).sum().reindex(range(3), fill_value=0).round(1).tolist())


chk = trades(f07, 0.03); print(f"check: fee 0.07 rule, scored at 0.07: {len(chk)} trades, total {(chk.won / (chk.ask + f07(chk.ask)) - 1).sum():+.1f} (574 / +76.2 expected)")
R = {"R0": trades(f07, 0.03), "R1": trades(fpub, 0.03), "R2": trades(fpub, 0.02)}; S = {k: stats(v) for k, v in R.items()}
for k, s_ in S.items():
    print(f"{k}: trades {s_['n']}, won {s_['won']:.1%}, {s_['mean']:+.1%} a trade, total {s_['total']:+.1f}, Sharpe {s_['sharpe']:.1f}, worst day {s_['worst']:+.1f}, "
          f"worst drop {s_['drop']:.1f}, weeks {s_['wk']}")
    print("    by coin: " + "; ".join(f"{c_} {len(g)} trades {g.ret.mean():+.1%}" for c_, g in R[k].groupby("coin")))
best = None
for k in ("R1", "R2"):
    ok = S[k]["sharpe"] > S["R0"]["sharpe"] and S[k]["total"] > S["R0"]["total"] and sum(a >= b for a, b in zip(S[k]["wk"], S["R0"]["wk"])) >= 2
    print(f"{k} {'QUALIFIES' if ok else 'does not qualify'}")
    if ok and (best is None or S[k]["sharpe"] > S[best]["sharpe"]): best = k
print("PROPOSED:", best or "none (keep R0)")
new = R["R1"].merge(R["R0"][["coin", "t0"]], on=["coin", "t0"], how="left", indicator=True); add = new[new._merge == "left_only"]
print(f"trades R1 adds over R0: {len(add)}, won {add.won.mean():.1%}, {add.ret.mean():+.1%} a trade, total {add.ret.sum():+.1f}")
