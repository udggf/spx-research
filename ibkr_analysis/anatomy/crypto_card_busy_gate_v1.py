"""PREREG_2026-12-08_crypto-card-busy-gate_v1.md: the frozen 1m/5m card in busy windows only (G1-G3), and a plain fade baseline (B1), at the recorded
asks 16 Nov - 4 Dec 2026. Window table from crypto_1m5m_card_own_trades_v1.py (run up to its rule reads)."""
import numpy as np
import pandas as pd
exec(open("crypto_1m5m_card_own_trades_v1.py").read().split("base = W.act")[0])   # noqa: S102  W (windows, card, asks, won, ret, model), read()

RV = pd.concat([pd.read_parquet("realask_solxrp_rows_v2.parquet")[["coin", "t0", "rv60", "r5m"]],
                pd.read_parquet("panel_dev_v1.parquet", columns=["coin", "t0", "rv60", "r5m"])]).drop_duplicates(["coin", "t0"])
W = W.merge(RV, on=["coin", "t0"], how="left")  # noqa: F821
day = W.t0 // 86400; first2 = np.sort(day.unique())[:2]
hi = np.full(len(W), np.nan)
for c in W.coin.unique():
    for d in np.sort(day.unique()):
        if d in first2: continue
        m = (W.coin == c) & (day == d); prev = W.rv60[(W.coin == c) & (day < d)]
        hi[m.values] = np.quantile(prev, 2 / 3)
busy = np.isfinite(hi) & (W.rv60.values > hi)
ok = W.ask.notna() & (W.ask <= 0.60)
print(f"busy windows: {busy.sum()} of {np.isfinite(hi).sum()} with a cut")
res = {}
for nm, m in (("G1", W.act & busy), ("G2", W.act & busy & W.side_up), ("G3", W.act & busy & ~W.side_up)):
    read(nm, ok & m); res[nm] = read(nm + "b", ok & m & ~W.model)  # noqa: F821
# B1: fade the last 5 minutes in busy windows (own side and ask)
fade_up = W.r5m < 0
W["ask"] = np.where(fade_up, W.ask_up, W.ask_dn); W["won"] = np.where(fade_up, W.up_actual == 1, W.up_actual == 0).astype(float)
W["ret"] = W.won / (W.ask + fee7(W.ask)) - 1  # noqa: F821
okb = W.ask.notna() & (W.ask <= 0.60) & (W.r5m != 0)
read("B1", okb & busy); _, nb, mub, tb, wkb = read("B1b", okb & busy & ~W.model)  # noqa: F821
for nm in ("G1", "G2", "G3"):
    _, n, mu, t, wk = res[nm]
    p = n >= 60 and mu >= 0.04 and t >= 2.0 and sum(w > 0 for w in wk) >= 2 and mu > mub
    print(f"{nm}b {'PASSES' if p else 'does not pass'}")
