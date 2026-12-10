"""Owner 8 Dec 2026 (after a deep-research answer saying bad stretches sit in quiet regimes): DESCRIPTIVE look - were the backtest's worst days
quiet? Quietness per trade = rv60 / the coin's median rv60 over trades of EARLIER days (no look-ahead; first two days have none)."""
import numpy as np
import pandas as pd
exec(open("crypto_loss_cut_vol_usopen_v1.py").read().split("RULES = {")[0])   # noqa: S102  T (with rv60), HOLD, top / bot / has, day

med = np.full(len(T), np.nan)  # noqa: F821
for i in range(len(T)):  # noqa: F821
    prev = T[(T.coin == T.coin[i]) & (day < day[i])]  # noqa: F821
    if len(prev) >= 15: med[i] = prev.rv60.median()
T["R"] = T.rv60.values / med; T["ret"] = HOLD; T["quiet"] = bot; T["date"] = pd.to_datetime(T.t0 + 36000, unit="s").dt.date  # noqa: F821
d = T.groupby("date").agg(trades=("ret", "size"), total=("ret", "sum"), R=("R", "median"), quiet_share=("quiet", "mean")).sort_values("total")
print("day (AEST) | trades | total | median quietness R (1 = the coin's usual) | share of trades in the quiet third")
for k, x in d.iterrows(): print(f"  {k} | {int(x.trades)} | {x.total:+.1f} | {x.R:.2f} | {x.quiet_share:.0%}")
ok = d.R.notna()
print(f"days with R: {ok.sum()}; rank correlation between a day's median R and its total: {d[ok].R.corr(d[ok].total, method='spearman'):+.2f}")
