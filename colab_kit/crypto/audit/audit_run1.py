"""Independent audit of Colab run 1 (21 Nov 2026).

1. Rebuild the REAL 3-Pillar CTA from crypto_perp_cta (same signal functions, same CTAConfig) as a full backtest on 4H
   bars resampled from the 1H perp parquet: fill at the signal bar's close (as paper_engine.step), 0.10 weight deadband,
   taker fee on |delta w|, real funding events, portfolio vol governor (causal). 4 coins = exact config; 18 coins =
   point-in-time universe (coin joins after 480 4H bars), diversification divisor scaled 2.2 * sqrt(N_active / 4).
2. Same days as the Colab run: compare with the notebook's Engine 0 and with BTC; paired day bootstrap.
3. ML signal before fees: information coefficient of the OOS predictions per quarter.
4. Leverage table for the 4-coin CTA: equity multiple, max drawdown and cross-margin liquidations from the worst 1H
   high/low inside each 4H bar.

python -I audit_run1.py <crypto_dir>
"""
import sys
import numpy as np
import pandas as pd

BASE = sys.argv[1] if len(sys.argv) > 1 else r"D:\0dte\colab_kit\crypto"
sys.path.insert(0, BASE)
from crypto_perp_cta.config import CTAConfig  # noqa: E402
from crypto_perp_cta.signals import prepare_bars, sig_donchian, sig_ewmac, sig_atr_breakout, BARS_PER_YEAR  # noqa: E402

H4 = 4 * 3600 * 1000
p = pd.read_parquet(BASE + r"\crypto_18coins_1h_2021_2026.parquet")
p = p.sort_values(["symbol", "ts_ms"])
p["bar"] = (p["ts_ms"] // H4) * H4
# funding event at time T is paid by the position held over the 4H bar that ENDS at T
p["fbar"] = ((p["ts_ms"] - 1) // H4) * H4

bars, fund = {}, {}
for s, g in p.groupby("symbol"):
    b = g.groupby("bar").agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"),
                             n=("close", "size"))
    bars[s] = b[b["n"] == 4].drop(columns="n")
    f = g.groupby("fbar")["funding_rate"].sum()
    fund[s] = f
syms_all = sorted(bars)
CORE4 = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT"]


def backtest(syms, fee_bps=5.0, delay=0, div_scale=True, k=1.0, cfg=CTAConfig()):
    idx = sorted(set().union(*[bars[s].index for s in syms]))
    idx = pd.Index(idx)
    N = len(syms)
    W0 = np.zeros((len(idx), N)); R = np.zeros((len(idx), N)); F = np.zeros((len(idx), N))
    ADV_L = np.zeros((len(idx), N)); ADV_S = np.zeros((len(idx), N)); live = np.zeros((len(idx), N), bool)
    per_v = cfg.target_vol / np.sqrt(BARS_PER_YEAR); min_v = cfg.min_ann_vol / np.sqrt(BARS_PER_YEAR)
    for j, s in enumerate(syms):
        h = prepare_bars(bars[s], cfg)
        comb = ((sig_donchian(h, cfg) + sig_ewmac(h, cfg) + sig_atr_breakout(h, cfg)) / 3.0).clip(-1, 1)
        rv = h["rv14"].clip(lower=min_v)
        w = comb * (per_v / rv)            # divisor applied below (depends on N active)
        ok = pd.Series(np.arange(len(h)) >= cfg.warmup_bars, index=h.index)
        w = w.where(ok, 0.0).fillna(0.0)
        nxt = h["close"].shift(-1) / h["close"] - 1.0           # held over the NEXT bar
        # worst intrabar move of the next bar vs this close (for liquidation)
        advl = 1.0 - h["low"].shift(-1) / h["close"]
        advs = h["high"].shift(-1) / h["close"] - 1.0
        W0[:, j] = w.reindex(idx).fillna(0.0).values
        R[:, j] = nxt.reindex(idx).fillna(0.0).values
        ADV_L[:, j] = advl.reindex(idx).fillna(0.0).values
        ADV_S[:, j] = advs.reindex(idx).fillna(0.0).values
        F[:, j] = fund[s].reindex(idx + H4).fillna(0.0).values   # events inside the next bar (ending at idx + 2*H4 .. )
        live[:, j] = ok.reindex(idx).fillna(False).values
    n_act = np.maximum(1, live.sum(axis=1))
    div = cfg.diversification_div * (np.sqrt(n_act / 4.0) if div_scale else 1.0)
    W0 = np.clip(W0 / div[:, None], -cfg.max_coin_leverage, cfg.max_coin_leverage)
    raw = (np.vstack([np.zeros((1, N)), W0[:-1]]) * np.vstack([np.zeros((1, N)), R[:-1]])).sum(axis=1)
    # raw portfolio return realised on bar t = w[t-1] * r(t-1 -> t); governor uses returns up to t
    port_rv = pd.Series(raw).rolling(cfg.port_rv_window, min_periods=30).std()
    gov = (cfg.target_vol / np.sqrt(BARS_PER_YEAR) / port_rv.replace(0, np.nan)).clip(cfg.gov_min, cfg.gov_max).fillna(1.0).values
    TGT = np.clip(W0 * gov[:, None], -cfg.max_coin_leverage, cfg.max_coin_leverage) * k
    if delay:
        TGT = np.vstack([np.zeros((delay, N)), TGT[:-delay]])
    pos = np.zeros_like(TGT); cur = np.zeros(N); turn = np.zeros(len(idx))
    for t in range(len(idx)):
        upd = (np.abs(TGT[t] - cur) >= cfg.deadband * k) | ((TGT[t] == 0) & (cur != 0))
        turn[t] = np.abs(TGT[t] - cur)[upd].sum()
        cur = np.where(upd, TGT[t], cur)
        pos[t] = cur
        gr = 1.0 + (cur * R[t]).sum()
        cur = cur * (1.0 + R[t]) / gr if gr > 0 else cur * 0  # weights drift with prices
    net = (pos * R).sum(axis=1) - (pos * F).sum(axis=1) - turn * fee_bps / 1e4
    worst = (np.clip(pos, 0, None) * ADV_L + np.clip(-pos, 0, None) * ADV_S).sum(axis=1)  # all coins at their worst at once
    ts = pd.to_datetime(idx + 2 * H4, unit="ms", utc=True)   # return realised at the close of the next bar
    return pd.DataFrame({"net": net, "worst": worst, "gross_lev": np.abs(pos).sum(axis=1), "turn": turn,
                         "fund": (pos * F).sum(axis=1)}, index=ts)


def stats(d, name):
    d = d.dropna()
    sr = d.mean() / d.std() * np.sqrt(365)
    eq = (1 + d).cumprod(); cagr = eq.iloc[-1] ** (365 / len(d)) - 1; dd = (eq / eq.cummax() - 1).min()
    ex2 = np.sort(d.values)[:-2].sum()
    yrs = " ".join(f"{y}:{(1 + g).prod() - 1:+.1%}" for y, g in d.groupby(d.index.year))
    rng = np.random.default_rng(7); n = len(d)
    bs = np.array([(lambda x: x.mean() / x.std())(d.values[rng.integers(0, n, n)]) for _ in range(5000)]) * np.sqrt(365)
    print(f"  {name:44s} CAGR {cagr:+6.1%}  vol {d.std() * np.sqrt(365):5.1%}  SR {sr:+.2f}  MaxDD {dd:+6.1%}  ex2 {ex2:+.2f}  "
          f"P(SR>0) {np.mean(bs > 0):.3f}  | {yrs}")


def daily(df, col="net"):
    return df[col].resample("1D").sum()


print("=" * 150)
print("1) REAL 3-PILLAR CTA (crypto_perp_cta signal functions + CTAConfig), 4H, fill at signal close, real funding")
res = {}
for nm, syms, fee, dl in [("4-coin, 5 bps", CORE4, 5.0, 0), ("4-coin, 8 bps (package config)", CORE4, 8.0, 0),
                          ("4-coin, 10 bps (2x stress)", CORE4, 10.0, 0), ("4-coin, 5 bps, +4H delay", CORE4, 5.0, 1),
                          ("18-coin PIT, 5 bps", syms_all, 5.0, 0), ("18-coin PIT, 10 bps", syms_all, 10.0, 0),
                          ("18-coin PIT, 5 bps, +4H delay", syms_all, 5.0, 1)]:
    res[nm] = backtest(syms, fee, dl)
for per, a, b in [("FULL 2021-03..2026-10", "2021-03-01", "2026-11-01"), ("OOS 2023-01..2026-10 (Colab days)", "2023-01-01", "2026-11-01")]:
    print(f"-- {per}")
    for nm, df in res.items():
        stats(daily(df).loc[a:"2026-10-31"], nm)
    btc = bars["BTCUSDT"]["close"]; bd = btc.pct_change().shift(-1); bd.index = pd.to_datetime(bd.index + 2 * H4, unit="ms", utc=True)
    stats(bd.resample("1D").sum().loc[a:"2026-10-31"], "BTC buy & hold")
d4 = res["4-coin, 5 bps"]
print(f"  4-coin: avg gross leverage {d4['gross_lev'].mean():.2f}x, turnover {d4['turn'].sum() / ((d4.index[-1] - d4.index[0]).days / 365):.1f}x/yr, "
      f"funding paid {d4['fund'].sum():+.3f} (sum of returns)")
d18 = res["18-coin PIT, 5 bps"]
print(f"  18-coin: avg gross leverage {d18['gross_lev'].mean():.2f}x, turnover {d18['turn'].sum() / ((d18.index[-1] - d18.index[0]).days / 365):.1f}x/yr, funding paid {d18['fund'].sum():+.3f}")

print("\n2) SAME DAYS AS COLAB: real CTA vs the notebook's Engine 0, paired day bootstrap (5,000)")
sl = pd.read_csv(BASE + r"\run1\crypto_1h_daily_sleeves.csv", index_col=0, parse_dates=True)
mine = daily(res["4-coin, 5 bps"]).reindex(sl.index).fillna(0.0)
for col in ["cta4", "cta18", "ml_dir", "ml_mn", "ml_highconv", "exitnn"]:
    diff = (mine - sl[col]).values; rng = np.random.default_rng(11); n = len(diff)
    bm = np.array([diff[rng.integers(0, n, n)].mean() for _ in range(5000)])
    print(f"  real 4-coin CTA minus {col:12s}: mean daily diff {diff.mean() * 1e4:+6.1f} bp, P(real CTA better) {np.mean(bm > 0):.3f}; "
          f"corr {np.corrcoef(mine, sl[col])[0, 1]:+.2f}")

print("\n3) ML SIGNAL BEFORE FEES: OOS information coefficient (prediction vs realised vol-normalised 24H return)")
o = pd.read_parquet(BASE + r"\run1\crypto_1h_oos_predictions.parquet", columns=["qtr", "symbol", "ts_ms", "p_24h", "ml_sig", "y_24h_z"]).dropna()
q = o.groupby("qtr").apply(lambda g: pd.Series({"ic_p24": g["p_24h"].corr(g["y_24h_z"]), "ic_sig": g["ml_sig"].corr(g["y_24h_z"]),
                                                "hit": (np.sign(g["ml_sig"]) == np.sign(g["y_24h_z"])).mean()}), include_groups=False)
print(q.round(4).to_string())
# cross-sectional IC (rank within each hour) = what the market-neutral sleeve needs
cs = o.groupby("ts_ms").apply(lambda g: g["ml_sig"].rank().corr(g["y_24h_z"].rank()) if len(g) >= 8 else np.nan, include_groups=False).dropna()
print(f"  overall IC {o['ml_sig'].corr(o['y_24h_z']):+.4f}; cross-sectional rank IC mean {cs.mean():+.4f} "
      f"(t over days {cs.groupby(pd.to_datetime(cs.index, unit='ms').date).mean().pipe(lambda x: x.mean() / x.std() * np.sqrt(len(x))):+.2f})")

print("\n4) LEVERAGE on the 4-coin CTA (k x the strategy's own weights; cross margin; liquidation if the worst 1H high/low "
      "inside a 4H bar, all coins at once, would take >= 99% of equity)")
for k in (1, 2, 3, 5, 9):
    df = backtest(CORE4, 5.0, 0, k=float(k))
    eq = 1.0; peak = 1.0; mdd = 0.0; liq = 0; yr_mult = {}
    for t, (r, w) in enumerate(zip(df["net"].values, df["worst"].values)):
        if w >= 0.99:
            liq += 1; eq = 0.0
            break
        eq *= (1 + r); peak = max(peak, eq); mdd = min(mdd, eq / peak - 1)
    yrs = (df.index[-1] - df.index[0]).days / 365
    first_liq = df.index[t].strftime("%Y-%m-%d") if liq else "-"
    worst_bar = df["worst"].max()
    print(f"  {k}x: avg gross {df['gross_lev'].mean():.2f}x | $2,000 -> ${2000 * eq:,.0f} over {yrs:.1f} yrs "
          f"({(eq ** (1 / yrs) - 1) if eq > 0 else -1:+.1%}/yr) | max drawdown {mdd:+.1%} | liquidated: {'YES on ' + first_liq if liq else 'no'} "
          f"| worst intrabar loss {worst_bar:.1%} of equity")
