"""PREREG_2026-12-09_crypto-m3-twaprev-under-new-rule_v1.md, improvement test 1: TWAP-Rev timing-(b) signals split by the live 15-minute model's
walk-forward lean (wf_s1base_preds.parquet, Apr 2025 - 6 Dec 2026, BTC + ETH). History only, no prices. train2 ~/mm/crypto1s."""
import datetime as dt
import os
import numpy as np
import pandas as pd

os.chdir(os.path.expanduser("~/mm/crypto1s"))
src = open("crypto_m3_twaprev_newrule_v1.py").read().split("def hit(")[0].replace('if sys.argv[1] == "fetch":', 'if False:')
src = src.replace('T[f"sig_{nm}"] = (np.abs(z) >= 1.8)', 'T[f"z_{nm}"] = z; T[f"sig_{nm}"] = (np.abs(z) >= 1.8)')
exec(src)   # noqa: S102  mids, table, months
W = pd.read_parquet("wf_s1base_preds.parquet")[["coin", "t0", "p", "up"]]
H = pd.concat([table(c, a, b) for c in ("BTC", "ETH") for a, b in months(dt.date(2025, 4, 1), dt.date(2026, 12, 6))], ignore_index=True)
X = H[H.sig_b].merge(W, on=["coin", "t0"], how="inner")
X["won"] = X.up_b == (X.y_new == 1)
X["p_side"] = np.where(X.up_b, X.p, 1 - X.p); X["agree"] = X.p_side >= 0.5
ts = pd.to_datetime(X.t0, unit="s")
X["period"] = np.select([ts < "2026-01-01", ts < "2026-07-01"], ["2025 Apr - Dec", "2026 H1"], "2026 Jul - 6 Dec")
print(f"signals with a walk-forward prediction: {len(X)} (of {int(H.sig_b.sum())}); stand-in label vs panel label agree {(X.y_new == X.up).mean():.1%}")
ok = True
for per, g in list(X.groupby("period")) + [("pooled", X)]:
    a, b = g[g.agree], g[~g.agree]
    print(f"   {per:16s} all {len(g)} right {g.won.mean():.1%} | AGREE {len(a)} ({len(a) / len(g):.0%}) right {a.won.mean():.1%} | AGAINST {len(b)} right {b.won.mean():.1%}")
    if per != "pooled": ok &= a.won.mean() > b.won.mean()
a = X[X.agree]
helps = ok and a.won.mean() >= X.won.mean() + 0.02 and len(a) / len(X) >= 0.40
print(f"   LEAN HELPS: {'YES' if helps else 'no'}")
print(f"   AGREE with S1-base side chance >= 0.55: {(a.p_side >= 0.55).mean():.0%} of AGREE signals")
X["band"] = pd.cut(X.z_b.abs(), [1.8, 2.2, 2.6, 99], right=False, labels=["1.8-2.2", "2.2-2.6", ">=2.6"])
print("   by |z14| band: " + "; ".join(f"{k}: {len(g)} right {g.won.mean():.1%}" for k, g in X.groupby("band", observed=True)))
