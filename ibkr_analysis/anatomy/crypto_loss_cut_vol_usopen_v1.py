"""PREREG_2026-12-08_crypto-loss-cut-vol-and-us-open_v1.md: volatility-regime skips (V1-V3, cut points from earlier days only) and US scheduled-hour
skips (E1-E3) on the 574 trades. Loading as crypto_side_phase_v1.py; rv60 as crypto_never_ahead_v1.py. Rules and bar fixed before this ran."""
import numpy as np
import pandas as pd
exec(open("crypto_side_phase_v1.py").read().split("H = stats(HOLD)")[0])   # noqa: S102  T, HOLD, stats

X = pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet")[["coin", "t0", "rv60"]]  # noqa: F821
P = pd.read_parquet(f"{D}/panel_dev_v1.parquet")[["coin", "t0", "rv60"]]  # noqa: F821
RV = pd.concat([X, P], ignore_index=True).drop_duplicates(["coin", "t0"])
T = T.merge(RV, on=["coin", "t0"], how="left"); assert len(T) == 574  # noqa: F821
print(f"rv60 missing on {T.rv60.isna().sum()} trades (kept)")
day = (T.t0 // 86400).values; days_sorted = np.unique(day)
lo = np.full(len(T), np.nan); hi = np.full(len(T), np.nan)
for i in range(len(T)):
    prev = T[(T.coin == T.coin[i]) & (day < day[i]) & T.rv60.notna()]
    if day[i] >= days_sorted[2] and len(prev) >= 15:
        lo[i], hi[i] = np.quantile(prev.rv60, [1 / 3, 2 / 3])
rv = T.rv60.values; has = np.isfinite(lo) & np.isfinite(rv)
top = has & (rv > hi); bot = has & (rv < lo)
hm_utc = ((T.t0 % 86400) // 60).values   # minute of the UTC day
e1 = hm_utc == 13 * 60 + 30; e2 = np.isin(hm_utc, [14 * 60 + 30, 14 * 60 + 45])
RULES = {"V1": ~top, "V2": ~bot, "V3": ~(top | bot), "E1": ~e1, "E2": ~e2, "E3": ~(e1 | e2)}
print(f"trades with cut points: {has.sum()}; top third {top.sum()}, bottom third {bot.sum()}; 13:30 UTC {e1.sum()}, 14:30 / 14:45 UTC {e2.sum()}")

H = stats(HOLD); L = T.win.values == 0  # noqa: F821
days = np.arange(T.t0.min() // 86400, T.t0.max() // 86400 + 1)


def extra(r):
    d = pd.Series(np.nan_to_num(r), index=T.t0 // 86400).groupby(level=0).sum().reindex(days, fill_value=0.0)
    pw = pd.Series(np.nan_to_num(r), index=T.t0).groupby(level=0).sum().sort_index(); cum = np.r_[0, pw.cumsum().values]
    return d.min(), (np.maximum.accumulate(cum) - cum).max()


wH, dH = extra(HOLD)  # noqa: F821
print(f"HOLD: total {H['total']:+.1f}, Sharpe {H['sharpe']:.1f}, worst day {wH:+.1f}, worst drop {dH:.1f}, weeks {H['wk']}")
rng = np.random.default_rng(0); best = None
for nm, k in RULES.items():
    r = np.where(k, HOLD, np.nan); S = stats(r); wd, dd = extra(r); better = sum(a > b for a, b in zip(S["wk"], H["wk"]))  # noqa: F821
    rnd = []
    for _ in range(2000):
        kk = np.zeros(len(T), bool); kk[rng.choice(len(T), k.sum(), replace=False)] = True
        rnd.append(stats(np.where(kk, HOLD, np.nan))["sharpe"])  # noqa: F821
    pct = float(np.mean(np.array(rnd) < S["sharpe"]))
    q = S["sharpe"] >= H["sharpe"] + 1.0 and S["total"] >= 0.9 * H["total"] and dd <= dH + 1e-9 and better >= 2 and pct >= 0.95
    print(f"{nm}: trades {S['n']} | removed losses {int((~k & L).sum())}, wins {int((~k & ~L).sum())} | total {S['total']:+.1f} "
          f"({100 * S['total'] / H['total']:.0f}% of HOLD) | Sharpe {S['sharpe']:.1f} | worst day {wd:+.1f} | worst drop {dd:.1f} | weeks {S['wk']} "
          f"(better in {better}/3) | beats {pct:.0%} of random skips | {'QUALIFIES' if q else 'no'}")
    if q and (best is None or S["sharpe"] > best[1]): best = (nm, S["sharpe"])
print("BEST QUALIFYING:", best[0] if best else "none")
for nm, m in (("top third", top), ("middle third", has & ~top & ~bot), ("bottom third", bot)):
    print(f"rv60 {nm}: trades {m.sum()}, won {T.win[m].mean():.0%}, {HOLD[m].mean():+.1%} a trade, total {HOLD[m].sum():+.1f}")  # noqa: F821
