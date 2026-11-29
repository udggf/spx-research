"""Pre-registered 178-Stock Daily Cross-Sectional Reversal & Momentum (2016-2023, 2024+ LOCKED).
PREREG: D:\\0dte\\mag7\\PREREG_2026-11-19_univ178-cross-section.md
"""
from pathlib import Path
import time
import numpy as np
import pandas as pd

t0 = time.time()
ROOT = Path(r"D:\0dte\mag7")
df = pd.read_parquet(ROOT / "data" / "univ178_daily_2015_2023.parquet")
assert df["date"].max() <= "2023-12-31"
df = df.sort_values(["ticker", "date"]).reset_index(drop=True)

# Pivot to dates x tickers
adj = df.pivot(index="date", columns="ticker", values="adjclose").sort_index()
opn = df.pivot(index="date", columns="ticker", values="open").sort_index()
cls = df.pivot(index="date", columns="ticker", values="close").sort_index()
# Adjust open using adjclose/close ratio on same day
adj_fac = adj / cls
adj_open = opn * adj_fac

ret1 = adj.pct_change(1)
ret5 = adj.pct_change(5)
rv20 = ret1.rolling(20, min_periods=15).std()
mom12_1 = adj.shift(21) / adj.shift(252) - 1.0

# Forward returns (in bp)
fwd1_cc = (adj.shift(-1) / adj - 1.0) * 1e4
fwd1_oc = (adj.shift(-1) / adj_open.shift(-1) - 1.0) * 1e4
fwd5_cc = (adj.shift(-5) / adj - 1.0) * 1e4

dates = pd.to_datetime(adj.index)
# Weekly rebalance dates: last trading day of each ISO week
wk_id = dates.strftime("%G-%V")
is_wk_end = pd.Series(wk_id, index=adj.index) != pd.Series(wk_id, index=adj.index).shift(-1)
# Monthly rebalance dates: last trading day of each calendar month
mo_id = dates.strftime("%Y-%m")
is_mo_end = pd.Series(mo_id, index=adj.index) != pd.Series(mo_id, index=adj.index).shift(-1)


def run_ls(signal_df, rebal_mask, fwd_ret_df, cost_bp_rt=2.0):
    """Equal-weight Top 20% Long minus Bottom 20% Short, 0.5*(L - S) basis.
    Turnover-adjusted cost: cost_bp_rt * 0.5 * sum(|w_t - w_{t-1}|) / 2.0
    (At 100% turnover of both L and S legs, sum(|dw|)=2.0 on 0.5 L / 0.5 S -> cost = cost_bp_rt).
    """
    rebal_dates = signal_df.index[rebal_mask]
    rows = []
    prev_w = pd.Series(0.0, index=signal_df.columns)
    for d in rebal_dates:
        if d < "2016-01-01" or d > "2023-12-31":
            continue
        sig = signal_df.loc[d].dropna()
        fut = fwd_ret_df.loc[d].reindex(sig.index).dropna()
        sig = sig.reindex(fut.index)
        if len(sig) < 50:
            continue
        n_leg = max(10, int(len(sig) * 0.20))
        rk = sig.rank(method="first")
        longs = rk > (len(sig) - n_leg)
        shorts = rk <= n_leg
        w = pd.Series(0.0, index=signal_df.columns)
        w.loc[sig.index[longs]] = 0.5 / longs.sum()
        w.loc[sig.index[shorts]] = -0.5 / shorts.sum()
        gross = float(0.5 * (fut[longs].mean() - fut[shorts].mean()))
        # One-way turnover fraction in [0, 1] for 0.5 L + 0.5 S book (gross notional = 1.0)
        turn = float((w - prev_w).abs().sum() / 2.0)
        net = gross - cost_bp_rt * turn
        prev_w = w
        rows.append({"date": d, "gross": gross, "net": net, "turn": turn, "n_univ": len(sig)})
    return pd.DataFrame(rows)


def month_mean_t(res_df, col="net"):
    if len(res_df) < 5:
        return np.nan, np.nan, len(res_df)
    y = res_df[col].to_numpy(float)
    mo = res_df["date"].str[:7].to_numpy()
    n = len(y)
    mu = float(np.mean(y))
    gs = pd.Series(y - mu).groupby(mo).sum().to_numpy()
    G = len(gs)
    if G < 2:
        return mu, np.nan, n
    var = float(np.sum(gs ** 2)) / (n * n) * (G / (G - 1.0))
    se = np.sqrt(var) if var > 0 else np.nan
    return mu, (mu / se if se and se > 0 else np.nan), n


# Compute 1-month forward return for monthly rebalance
mo_dates = adj.index[is_mo_end]
fwd_mo = pd.DataFrame(index=adj.index, columns=adj.columns, dtype=float)
for i in range(len(mo_dates) - 1):
    d0, d1 = mo_dates[i], mo_dates[i + 1]
    fwd_mo.loc[d0] = (adj.loc[d1] / adj.loc[d0] - 1.0) * 1e4

# Weekly forward return aligned to exact next week-end
wk_dates = adj.index[is_wk_end]
fwd_wk = pd.DataFrame(index=adj.index, columns=adj.columns, dtype=float)
for i in range(len(wk_dates) - 1):
    d0, d1 = wk_dates[i], wk_dates[i + 1]
    fwd_wk.loc[d0] = (adj.loc[d1] / adj.loc[d0] - 1.0) * 1e4

tests = [
    ("XS_REV1D (daily C->C)", -ret1, pd.Series(True, index=adj.index), fwd1_cc),
    ("XS_REV1D_OC (open->close check)", -ret1, pd.Series(True, index=adj.index), fwd1_oc),
    ("XS_REV5D (weekly Fri)", -ret5, is_wk_end, fwd_wk),
    ("XS_VOLREV5D (weekly Fri)", -ret5 / rv20.replace(0, np.nan), is_wk_end, fwd_wk),
    ("XS_MOM12_1 (monthly)", mom12_1, is_mo_end, fwd_mo),
]

lines = [f"178-Stock Daily Cross-Sectional L-S (2016-2023, 2024+ LOCKED) | tickers={adj.shape[1]} | dates={adj.index.min()}..{adj.index.max()}"]
lines.append("Basis: 0.5*(Top20% - Bot20%) equal-weight | Cost: 2.0 bp RT * turnover | Month-clustered t-stats")
passed = []

for name, sig, mask, fwd in tests:
    res = run_ls(sig, mask, fwd, cost_bp_rt=2.0)
    res["yr"] = res["date"].str[:4].astype(int)
    disc = res[res["yr"] <= 2021]
    val = res[res["yr"] >= 2022]

    gd, gtd, nd = month_mean_t(disc, "gross")
    nd_m, nd_t, _ = month_mean_t(disc, "net")
    gv, gtv, nv = month_mean_t(val, "gross")
    nv_m, nv_t, _ = month_mean_t(val, "net")
    nf_m, nf_t, nf = month_mean_t(res, "net")
    gf_m, gf_t, _ = month_mean_t(res, "gross")
    y22 = float(res.loc[res["yr"] == 2022, "net"].mean())
    y23 = float(res.loc[res["yr"] == 2023, "net"].mean())
    avg_turn = float(res["turn"].mean())
    # Annualized Sharpe (approx)
    ann_fac = 252.0 if "REV1D" in name else (52.0 if "weekly" in name else 12.0)
    sh_d = (nd_m / disc["net"].std()) * np.sqrt(ann_fac) if disc["net"].std() > 0 else np.nan
    sh_v = (nv_m / val["net"].std()) * np.sqrt(ann_fac) if val["net"].std() > 0 else np.nan

    ok = (nd_m > 0 and nd_t >= 2.50 and nv_m > 0 and nv_t >= 1.50 and y22 > 0 and y23 > 0)
    is_main = "OC" not in name
    if ok and is_main:
        passed.append(name)

    yr_s = " ".join(f"{y_}:{res.loc[res.yr==y_,'net'].mean():+.1f}" for y_ in range(2016, 2024))
    tag = "CHECK" if not is_main else ("PASS" if ok else "FAIL")
    lines.append(f"\n=== {name} -> {tag} ===")
    lines.append(f"  Disc(16-21, n={nd}): gross {gd:+.2f}bp (t={gtd:+.2f}) | NET {nd_m:+.2f}bp (t={nd_t:+.2f}, Sharpe {sh_d:+.2f})")
    lines.append(f"  Val (22-23, n={nv}): gross {gv:+.2f}bp (t={gtv:+.2f}) | NET {nv_m:+.2f}bp (t={nv_t:+.2f}, Sharpe {sh_v:+.2f}) | 2022:{y22:+.1f} 2023:{y23:+.1f}")
    lines.append(f"  Full(16-23, n={nf}): gross {gf_m:+.2f}bp | NET {nf_m:+.2f}bp (t={nf_t:+.2f}) | avg_turn={avg_turn:.2f}")
    lines.append(f"  Net by year (bp/period): {yr_s}")

lines.append(f"\nOVERALL PASSED (4 main tests): {passed if passed else 'none (0 of 4)'}")
lines.append(f"Runtime: {time.time() - t0:.1f}s")
out = "\n".join(lines)
print(out)
(ROOT / "ml" / "univ178_cross_section.log").write_text(out + "\n", encoding="utf-8")
