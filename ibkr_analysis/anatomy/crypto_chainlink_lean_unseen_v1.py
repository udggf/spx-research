"""PREREG_2026-12-08_crypto-chainlink-lean-unseen_v1.md: the Chainlink lean and rule S on the live-rule trades of 1 Dec 12:05 UTC - 4 Dec (AG-1 ticks)."""
import glob, gzip, os
import numpy as np
import pandas as pd
src = open("crypto_loss_id_coinbase_gap_v1.py").read()
exec(src.split("def gap(")[0])   # noqa: S102  X (574 trades), bn(), stats(), J

CL = {c: {} for c in ("BTC", "ETH", "SOL", "XRP")}
for f in sorted(glob.glob(os.path.expanduser("~/ctouch/ag1_forward/raw/ticks/ticks_2026120[1-5].csv.gz"))):
    for line in gzip.open(f, "rt"):
        p = line.split(",")
        if len(p) < 4 or p[1] != "px": continue
        t = int(p[0])
        if t % 900 == 895: CL[p[2][:-3].upper()][t] = float(p[3])


def gap(coin, t0):
    c, b = CL[coin].get(t0 - 5), bn(coin, t0 - 5)  # noqa: F821
    return (c - b) / b * 1e4 if c is not None and b else np.nan


G = pd.DataFrame([(c, t0, gap(c, t0)) for c in CL for t0 in range(1796126400, 1796428800, 900)], columns=["coin", "t0", "g"]).sort_values(["coin", "t0"])
G["med24"] = G.groupby("coin").g.transform(lambda s: s.shift(1).rolling(96, min_periods=40).median())
X = X.merge(G, on=["coin", "t0"], how="inner")  # noqa: F821
J2 = J.set_index(["coin", "t0"])  # noqa: F821
sup = []
for _, x in X.iterrows():
    au, ad = J2.loc[(x.coin, x.t0), ["ask_up", "ask_dn"]]
    sup.append(bool(np.isclose(x.ask, au)) and not (np.isclose(x.ask, ad) and not np.isclose(au, ad)))
X["sgap"] = (X.g - X.med24) * np.where(sup, 1, -1); X = X[X.sgap.notna()].reset_index(drop=True)
print(f"trades 1 - 4 Dec with a Chainlink gap: {len(X)} ({pd.to_datetime(X.t0.min(), unit='s')} to {pd.to_datetime(X.t0.max(), unit='s')} UTC)")
grp = {"against > 2 bp": X.sgap < -2, "within 2 bp": X.sgap.abs() <= 2, "our way > 2 bp": X.sgap > 2}
for k, m in grp.items(): print(f"  {k}: {m.sum()} trades, won {X.won[m].mean():.0%}, {X.ret[m].mean():+.1%} a trade")
st_ = np.where(X.sgap > 2, 1.5, np.where(X.sgap < -2, 0.5, 1.0)); st_ = st_ / st_.mean()
flat, S = X.ret.sum(), (X.ret * st_).sum()
print(f"flat total {flat:+.2f}; S total at equal average stake {S:+.2f}")
holds = X.ret[grp["our way > 2 bp"]].mean() > X.ret[grp["against > 2 bp"]].mean() and S > flat
print("HOLDS on this slice" if holds else "does NOT hold on this slice")
