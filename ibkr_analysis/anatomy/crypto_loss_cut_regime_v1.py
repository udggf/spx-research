"""PREREG_2026-12-08_crypto-loss-cut-momentum-regime_v1.md: skip trades against the market's recent continuation / reversal regime (M1-M3) on the
574 trades. Regime from panel_dev_v1 (BTC + ETH windows closed before the trade). Rules and bar fixed before this ran."""
import numpy as np
import pandas as pd
exec(open("crypto_loss_cut_vol_usopen_v1.py").read().split("RULES = {")[0])   # noqa: S102  T, HOLD, stats, extra helpers come below

R15 = pd.concat([pd.read_parquet(f"{D}/realask_solxrp_rows_v2.parquet")[["coin", "t0", "r15m"]],  # noqa: F821
                 pd.read_parquet(f"{D}/panel_dev_v1.parquet")[["coin", "t0", "r15m"]]]).drop_duplicates(["coin", "t0"])  # noqa: F821
T = T.merge(R15, on=["coin", "t0"], how="left"); assert len(T) == 574 and T.r15m.notna().all()  # noqa: F821
P = pd.read_parquet(f"{D}/panel_dev_v1.parquet", columns=["coin", "t0", "up", "r15m"])  # noqa: F821
P = P[(P.t0 >= T.t0.min() - 2 * 86400) & (P.t0 <= T.t0.max()) & (P.r15m != 0)].sort_values("t0")
P["cont"] = ((P.up == 1) == (P.r15m > 0)).astype(float)
pt = P.t0.values; pc = P.cont.values
up = (T.side == "Up").values; with_ = up == (T.r15m.values > 0)


def regime(n):
    out = np.full(len(T), np.nan)
    for i, t in enumerate(T.t0.values):
        m = pt + 900 <= t; v = pc[m][-2 * n:]          # last n windows of each of BTC and ETH
        if len(v) == 2 * n: out[i] = v.mean()
    return out


g24, g48 = regime(24), regime(48)
print(f"trades with the coin's last 15 min: {with_.mean():.0%}; regime (6 h) median {np.nanmedian(g24):.2f}, 10-90% {np.nanpercentile(g24, 10):.2f}-{np.nanpercentile(g24, 90):.2f}")


def skip(g, lo, hi): return np.isfinite(g) & ((with_ & (g < lo)) | (~with_ & (g > hi)))


RULES = {"M1": ~skip(g24, .45, .55), "M2": ~skip(g24, .5, .5), "M3": ~skip(g48, .45, .55)}
H = stats(HOLD); L = T.win.values == 0  # noqa: F821
days = np.arange(T.t0.min() // 86400, T.t0.max() // 86400 + 1)


def extra(r):
    d = pd.Series(np.nan_to_num(r), index=T.t0 // 86400).groupby(level=0).sum().reindex(days, fill_value=0.0)
    pw = pd.Series(np.nan_to_num(r), index=T.t0).groupby(level=0).sum().sort_index(); cum = np.r_[0, pw.cumsum().values]
    return d.min(), (np.maximum.accumulate(cum) - cum).max()


wH, dH = extra(HOLD)  # noqa: F821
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
for nm, m in (("with, regime >= 0.5", with_ & (g24 >= .5)), ("with, regime < 0.5", with_ & (g24 < .5)),
              ("against, regime >= 0.5", ~with_ & (g24 >= .5)), ("against, regime < 0.5", ~with_ & (g24 < .5))):
    print(f"{nm}: trades {m.sum()}, won {T.win[m].mean():.0%}, {HOLD[m].mean():+.1%} a trade, total {HOLD[m].sum():+.1f}")  # noqa: F821
