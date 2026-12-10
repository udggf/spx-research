"""PREREG_2026-12-08_crypto-chainlink-gap-input_v1.md: logistic stage on logit(p1), logit(p2), Chainlink gap, walk-forward by day; rules A / B / C."""
import gzip, glob, os
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss, roc_auc_score
exec(open("crypto_cap_real_fee_v1.py").read().split("chk = trades")[0])   # noqa: S102  J, stats(), days, WEEKS

CL = {c: {} for c in ("BTC", "ETH", "SOL", "XRP")}
for line in gzip.open("cl_sec_rtds_v1.csv.gz", "rt"):
    t, c, v = line.rstrip().split(",")
    if int(t) % 900 == 895: CL[c][int(t)] = float(v)
for f in sorted(glob.glob(os.path.expanduser("~/ctouch/ag1_forward/raw/ticks/ticks_2026120[1-5].csv.gz"))):
    for line in gzip.open(f, "rt"):
        p = line.split(",")
        if len(p) >= 4 and p[1] == "px" and int(p[0]) % 900 == 895: CL[p[2][:-3].upper()][int(p[0])] = float(p[3])
bnd = {}


def bn(coin, ts):
    day = pd.to_datetime(ts, unit="s").strftime("%Y-%m-%d")
    if (coin, day) not in bnd:
        f = f"{coin}/{day}.parquet"; d = pd.read_parquet(f) if os.path.exists(f) else None
        bnd[(coin, day)] = dict(zip(d.ts, (d.high + d.low) / 2)) if d is not None else {}
    return bnd[(coin, day)].get(ts)


G = []
for c in CL:
    for t0 in range(1795132800, 1796428800, 900):
        a, b = CL[c].get(t0 - 5), bn(c, t0 - 5); G.append((c, t0, (a - b) / b * 1e4 if a is not None and b else np.nan))
G = pd.DataFrame(G, columns=["coin", "t0", "g"]).sort_values(["coin", "t0"])
G["gap_up"] = G.g - G.groupby("coin").g.transform(lambda s: s.shift(1).rolling(96, min_periods=40).median())
D = J.merge(G[["coin", "t0", "gap_up"]], on=["coin", "t0"], how="inner").dropna(subset=["gap_up", "p1", "p2", "up_actual"]).reset_index(drop=True)  # noqa: F821
lg = lambda p: np.log(np.clip(p, 1e-4, 1 - 1e-4) / (1 - np.clip(p, 1e-4, 1 - 1e-4)))  # noqa: E731
D["x1"], D["x2"], D["alt"] = lg(D.p1), lg(D.p2), (D.coin.isin(["SOL", "XRP"])).astype(float); D["gx"] = D.gap_up * D.alt
D["day"] = D.t0 // 86400; dsort = np.sort(D.day.unique()); D["p3"] = np.nan; coefs = []
for d in dsort[5:]:
    tr, te = D.day < d, D.day == d
    m = LogisticRegression(C=1.0, max_iter=2000).fit(D.loc[tr, ["x1", "x2", "gap_up", "gx"]], D.up_actual[tr])
    D.loc[te, "p3"] = m.predict_proba(D.loc[te, ["x1", "x2", "gap_up", "gx"]])[:, 1]; coefs.append(m.coef_[0])
print(f"coin-windows with a gap: {len(D)}; predicted (walk-forward) {D.p3.notna().sum()} on {len(dsort) - 5} days")
print("fit weights (last fit): logit p1 {:+.2f}, logit p2 {:+.2f}, gap {:+.3f} a bp, gap x SOL/XRP {:+.3f}".format(*coefs[-1]))
E = D[D.p3.notna()].reset_index(drop=True); y = E.up_actual.values
for nm, p in (("p1 S1-base", E.p1), ("p2 M2", E.p2), ("new chance", E.p3)):
    print(f"  {nm}: log loss {log_loss(y, np.clip(p, 1e-4, 1 - 1e-4)):.5f}, AUC {roc_auc_score(y, p):.4f}")
fpubE = lambda a: np.where(E.coin == "BTC", 0.05, 0.01) * a * (1 - a)  # noqa: E731


def rule(models):
    cl, s, a = {}, {}, {}
    for k in models:
        p = E[k].values; s[k] = p >= 0.5; a[k] = np.where(s[k], E.ask_up, E.ask_dn).astype(float); ps = np.maximum(p, 1 - p)
        cap = np.minimum(np.floor((ps - 0.0175 - 0.03) * 100 + 1e-9) / 100, 0.60); cl[k] = np.nan_to_num(a[k], nan=9) <= cap + 1e-9
    anyc = np.zeros(len(E), bool); side = np.zeros(len(E), bool); ask = np.full(len(E), np.nan); conflict = np.zeros(len(E), bool)
    for k in models:
        new = cl[k] & ~anyc; side = np.where(new, s[k], side); ask = np.where(new, a[k], ask)
        conflict |= cl[k] & anyc & (s[k] != side); anyc |= cl[k]
    take = anyc & ~conflict & (ask > 0)
    won = ((y == 1) == side).astype(float); ret = won / (ask + fpubE(ask)) - 1
    return pd.DataFrame({"coin": E.coin, "t0": E.t0, "ret": ret, "won": won, "ask": ask})[take]


days = np.arange(E.t0.min() // 86400, E.t0.max() // 86400 + 1)
S = {}
for nm, models in (("A now (p1, p2)", ["p1", "p2"]), ("B add new chance", ["p1", "p2", "p3"]), ("C new chance alone", ["p3"])):
    S[nm] = stats(rule(models)); s_ = S[nm]  # noqa: F821
    print(f"{nm}: trades {s_['n']}, won {s_['won']:.1%}, {s_['mean']:+.1%} a trade, total {s_['total']:+.1f}, Sharpe {s_['sharpe']:.1f}, worst day {s_['worst']:+.1f}, drop {s_['drop']:.1f}")
ll = {k: log_loss(y, np.clip(E[k], 1e-4, 1 - 1e-4)) for k in ("p1", "p2", "p3")}
A = S["A now (p1, p2)"]
ok_rule = any(S[k]["sharpe"] >= A["sharpe"] + 1.0 and S[k]["total"] >= 0.9 * A["total"] for k in ("B add new chance", "C new chance alone"))
print("WORTH THE FORWARD READ" if ll["p3"] < min(ll["p1"], ll["p2"]) and ok_rule else "not worth the forward read")
