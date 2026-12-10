"""Owner 9 Dec: "Deflated sharpe". Deflated Sharpe ratio (Bailey & Lopez de Prado 2014) of the live rule (either model, margin 0.03) on the
16 Nov - 4 Dec backtest days, against the number of rules tried. Descriptive; decides nothing. train2 ~/mm/crypto1s."""
import numpy as np
from scipy.stats import norm, skew, kurtosis
exec(open("crypto_realask_sharpe_v1.py").read().split("rng = np.random")[0])  # noqa: S102  J, trades(), ALLD

g = 0.5772156649


def daily(mode, mg):
    T = trades(mg, mode); return T.groupby(T.t0 // 86400)["ret"].sum().reindex(ALLD, fill_value=0.0).values  # noqa: F821


d = daily("either", .03); n = len(d); sr = d.mean() / d.std(ddof=1); g3 = skew(d); g4 = kurtosis(d, fisher=False)
den = np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
print(f"either 0.03: days {n}, daily SR {sr:.3f} (annualised {sr * np.sqrt(365):.1f}), skew {g3:+.2f}, kurtosis {g4:.2f}")
print(f"PSR (chance true Sharpe > 0, one rule, no selection): {norm.cdf(sr * np.sqrt(n - 1) / den):.3f}")

fam = [daily(m, mg) for m in ("either", "s1", "m2", "both") for mg in (.02, .03, .04, .05, .06)]
srs = np.array([x.mean() / x.std(ddof=1) for x in fam]); v_fam = srs.var(ddof=1); v_null = 1 / (n - 1)


def emax(N, v): return np.sqrt(v) * ((1 - g) * norm.ppf(1 - 1 / N) + g * norm.ppf(1 - 1 / (N * np.e)))


def dsr(N, v): s0 = emax(N, v); return s0, norm.cdf((sr - s0) * np.sqrt(n - 1) / den)


print(f"family of 20 (4 rules x margins 0.02-0.06): daily SRs {np.round(np.sort(srs), 2).tolist()}")
for lab, N, v in (("20 tried, spread of those 20", 20, v_fam), ("20 tried, no-skill spread 1/(T-1)", 20, v_null),
                  ("50 tried", 50, v_null), ("200 tried (crypto ledger)", 200, v_null), ("1000 tried", 1000, v_null)):
    s0, p = dsr(N, v); print(f"  {lab}: luck bar daily SR {s0:.3f} (annualised {s0 * np.sqrt(365):.1f}) -> DSR {p:.3f}")
