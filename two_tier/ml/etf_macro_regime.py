"""Pre-registered Low-Turnover ETF & Macro-Regime Strategies (2018-2023, 2024+ LOCKED).
PREREG: D:\\0dte\\two_tier\\PREREG_2026-11-19_etf-macro-regime.md
"""
from pathlib import Path
import time
import numpy as np
import pandas as pd

t0 = time.time()
HERE = Path(__file__).parent
HF = HERE.parent.parent / "market_data" / "hf_gemini"


def load_daily_from_1m(path):
    df = pd.read_parquet(path, columns=["ts", "open", "close"])
    et = df["ts"].dt.tz_convert("America/New_York")
    m = et.dt.hour * 60 + et.dt.minute
    keep = (et >= "2016-01-01") & (et < "2024-01-01") & (m >= 570) & (m < 960)
    df = df.loc[keep].copy()
    df["date"] = et.loc[keep].dt.strftime("%Y-%m-%d").values
    df["m"] = m.loc[keep].values
    assert df["date"].max() < "2024-01-01"
    df = df.sort_values(["date", "m"])
    out = df.groupby("date").agg(open=("open", "first"), close=("close", "last"), n=("m", "size"))
    return out[out["n"] >= 180][["open", "close"]]


spy = load_daily_from_1m(HERE / "spy_stock_to2023.parquet")
gld = load_daily_from_1m(HF / "gld_stock_1m_pre20251103.parquet")
svxy = load_daily_from_1m(HF / "svxy_stock_1m_pre20251103.parquet")

# Exact SPY dividends (2018-2023)
divs = pd.read_csv(HF / "batch3" / "spy_dividends.csv")
div_s = pd.Series(divs["amount"].values, index=divs["ex_date"].astype(str)).reindex(spy.index).fillna(0.0)

# Open-to-open total return (since rebalances execute at next-day 09:30 open!)
# If day t+1 is ex-div, holding from open[t] to open[t+1] receives open[t+1] + div[t+1]
D = pd.DataFrame(index=spy.index)
D["spy_o"] = spy["open"]
D["spy_c"] = spy["close"]
D["spy_div"] = div_s
D["gld_o"] = gld["open"].reindex(D.index).ffill()
D["gld_c"] = gld["close"].reindex(D.index).ffill()
D["svxy_o"] = svxy["open"].reindex(D.index).ffill()
D["svxy_c"] = svxy["close"].reindex(D.index).ffill()

# Daily open-to-open returns for executing weight w_t set at close[t-1] -> held open[t] -> open[t+1]
D["r_spy_oo"] = (D["spy_o"].shift(-1) + D["spy_div"].shift(-1)) / D["spy_o"] - 1.0
D["r_gld_oo"] = D["gld_o"].shift(-1) / D["gld_o"] - 1.0
D["r_svxy_oo"] = D["svxy_o"].shift(-1) / D["svxy_o"] - 1.0

# Daily close-to-close return for rv20 & SMA200 (strictly known at close[t])
D["r_spy_cc"] = (D["spy_c"] + D["spy_div"]) / D["spy_c"].shift(1) - 1.0
D["rv20"] = D["r_spy_cc"].rolling(20).std() * np.sqrt(252.0)
D["spy_sma200"] = D["spy_c"].rolling(200).mean()
D["gld_sma200"] = D["gld_c"].rolling(200).mean()

# VIX & VIX3M (< 2024-01-01)
vix = pd.read_csv(HF / "cboe_vix_daily_pre20251103.csv")
vix["date"] = pd.to_datetime(vix["DATE"]).dt.strftime("%Y-%m-%d")
vix = vix[vix["date"] < "2024-01-01"].set_index("date")["CLOSE"]
vix3m = pd.read_csv(HF / "cboe_vix3m_daily_pre20251103.csv")
vix3m["date"] = pd.to_datetime(vix3m["DATE"]).dt.strftime("%Y-%m-%d")
vix3m = vix3m[vix3m["date"] < "2024-01-01"].set_index("date")["CLOSE"]
D["vix"] = vix.reindex(D.index).ffill()
D["vix3m"] = vix3m.reindex(D.index).ffill()
D["vix_ratio"] = D["vix"] / D["vix3m"]

# FedFunds daily cash yield (annualized % -> daily rate / 252)
ff = pd.read_parquet(HF / "fedfunds_daily_pre20251103.parquet")
ff["date"] = pd.to_datetime(ff["ts"]).dt.strftime("%Y-%m-%d")
ff = ff[ff["date"] < "2024-01-01"].drop_duplicates("date").set_index("date")["close"]
D["rf_day"] = (ff.reindex(D.index).ffill() / 100.0) / 252.0

# Week-end flag (last trading day of ISO week)
wk_id = pd.to_datetime(D.index).strftime("%G-%V")
D["is_wk_end"] = pd.Series(wk_id, index=D.index) != pd.Series(wk_id, index=D.index).shift(-1)

# --- Build target weights decided at close[t-1], executed at open[t], held open[t] -> open[t+1] ---
# Note: signal computed at close[t-1] -> shift(1) aligns with open[t] -> open[t+1] return!

# Benchmark: 100% SPY
w_bh = pd.DataFrame({"spy": 1.0, "gld": 0.0, "svxy": 0.0}, index=D.index)

# M1: Vol-Managed SPY (weekly Friday close rebalance -> Monday open)
w1_raw = np.clip(0.12 / D["rv20"], 0.20, 1.00)
w1_wk = w1_raw.where(D["is_wk_end"]).ffill().shift(1)
w_m1 = pd.DataFrame({"spy": w1_wk, "gld": 0.0, "svxy": 0.0}, index=D.index)

# M2: VIX Term Structure with 2-day confirmation hysteresis (daily close -> next open)
vr = D["vix_ratio"].to_numpy()
reg = np.ones(len(D), dtype=float)
state = 1.0
for i in range(2, len(D)):
    if state == 1.0 and vr[i] >= 1.0 and vr[i - 1] >= 1.0:
        state = 0.0
    elif state == 0.0 and vr[i] < 1.0 and vr[i - 1] < 1.0:
        state = 1.0
    reg[i] = state
w_m2 = pd.DataFrame({"spy": pd.Series(reg, index=D.index).shift(1), "gld": 0.0, "svxy": 0.0}, index=D.index)

# M3: Dual-Regime SPY / GLD / Cash Rotation (weekly Friday close -> Monday open)
m3_spy = np.where((D["spy_c"] > D["spy_sma200"]) & (D["vix_ratio"] < 1.0), 1.0, 0.0)
m3_gld = np.where((m3_spy == 0.0) & (D["gld_c"] > D["gld_sma200"]), 0.5, 0.0)
w_m3 = pd.DataFrame({
    "spy": pd.Series(m3_spy, index=D.index).where(D["is_wk_end"]).ffill().shift(1),
    "gld": pd.Series(m3_gld, index=D.index).where(D["is_wk_end"]).ffill().shift(1),
    "svxy": 0.0,
}, index=D.index)

# M4: VIX Contango SVXY (25% SVXY / 75% Cash when VIX/VIX3M < 0.92 and VIX < 25; post-Volmageddon 2018-04-01+)
m4_svxy = np.where((D["vix_ratio"] < 0.92) & (D["vix"] < 25.0), 0.25, 0.0)
w_m4 = pd.DataFrame({"spy": 0.0, "gld": 0.0, "svxy": pd.Series(m4_svxy, index=D.index).shift(1)}, index=D.index)


def eval_strat(w_df, start_date="2018-01-02", cost_bp_rt=0.5):
    sub = D[(D.index >= start_date) & (D.index <= "2023-12-28")].copy()
    w = w_df.reindex(sub.index).fillna(0.0)
    w_cash = 1.0 - (w["spy"] + w["gld"] + w["svxy"])
    gross = (
        w["spy"] * sub["r_spy_oo"]
        + w["gld"] * sub["r_gld_oo"]
        + w["svxy"] * sub["r_svxy_oo"]
        + w_cash * sub["rf_day"]
    )
    # One-way turnover = 0.5 * sum(|dw|) across risky assets; RT cost = cost_bp_rt * 1e-4 * (sum(|dw|) / 2)?
    # Actually: buying 100% SPY then selling 100% SPY has sum(|dw|) = 2.0, which is 1 round-trip = cost_bp_rt.
    dw = w.diff().abs().sum(axis=1).fillna(0.0)
    cost = (cost_bp_rt * 1e-4) * (dw / 2.0)
    net = gross - cost
    return pd.DataFrame({"net": net, "gross": gross, "rf": sub["rf_day"], "ex": net - sub["rf_day"], "turn": dw / 2.0}, index=sub.index).dropna()


def metrics(res):
    n = len(res)
    yrs = n / 252.0
    eq = (1.0 + res["net"]).cumprod()
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0) * 100.0
    vol = float(res["net"].std() * np.sqrt(252.0)) * 100.0
    ex = res["ex"]
    sharpe = float((ex.mean() / ex.std()) * np.sqrt(252.0)) if ex.std() > 0 else np.nan
    peak = eq.cummax()
    dd = float(((peak - eq) / peak).max()) * 100.0
    # Month-clustered t-stat on excess return over FedFunds
    mo = res.index.str[:7]
    y = ex.to_numpy(float)
    mu = float(np.mean(y))
    gs = pd.Series(y - mu).groupby(mo).sum().to_numpy()
    G = len(gs)
    se = np.sqrt(float(np.sum(gs ** 2)) / (n * n) * (G / (G - 1.0))) if G >= 2 else np.nan
    t_ex = mu / se if se and se > 0 else np.nan
    ann_turn = float(res["turn"].sum() / yrs)
    end_2k = float(2000.0 * eq.iloc[-1])
    return dict(cagr=cagr, vol=vol, sharpe=sharpe, dd=dd, t_ex=t_ex, turn=ann_turn, end_2k=end_2k)


bh_res = eval_strat(w_bh, "2018-01-02", 0.5)
bh_d = metrics(bh_res[bh_res.index < "2022-01-01"])
bh_v = metrics(bh_res[bh_res.index >= "2022-01-01"])
bh_f = metrics(bh_res)

lines = ["Low-Turnover ETF & Macro-Regime Strategies (2018-2023, 2024+ LOCKED) | $2,000 Paper Account | 0.5bp RT ETF Cost"]
lines.append(
    f"BENCHMARK SPY B&H (div-adj): Disc(18-21) CAGR {bh_d['cagr']:+.1f}% Vol {bh_d['vol']:.1f}% Sh {bh_d['sharpe']:+.2f} DD {bh_d['dd']:.1f}% | "
    f"Val(22-23) CAGR {bh_v['cagr']:+.1f}% Vol {bh_v['vol']:.1f}% Sh {bh_v['sharpe']:+.2f} DD {bh_v['dd']:.1f}% | "
    f"Full CAGR {bh_f['cagr']:+.1f}% Sh {bh_f['sharpe']:+.2f} DD {bh_f['dd']:.1f}% ($2k->${bh_f['end_2k']:.0f})"
)

passed = []
for name, w_df, sdate in [
    ("M1_VOL_MANAGED_SPY", w_m1, "2018-01-02"),
    ("M2_VIX_TERM_SPY", w_m2, "2018-01-02"),
    ("M3_TREND_VOL_ROTATION", w_m3, "2018-01-02"),
    ("M4_VIX_CONTANGO_SVXY", w_m4, "2018-04-02"),
]:
    res = eval_strat(w_df, sdate, 0.5)
    res2 = eval_strat(w_df, sdate, 2.0)
    md = metrics(res[res.index < "2022-01-01"])
    mv = metrics(res[res.index >= "2022-01-01"])
    mf = metrics(res)
    mf2 = metrics(res2)

    # Compare against SPY over exact same start_date
    b_sub = eval_strat(w_bh, sdate, 0.5)
    bd = metrics(b_sub[b_sub.index < "2022-01-01"])
    bv = metrics(b_sub[b_sub.index >= "2022-01-01"])

    disc_ok = (md["t_ex"] >= 2.00) and (
        (md["sharpe"] > bd["sharpe"]) or (md["sharpe"] >= bd["sharpe"] - 0.05 and md["dd"] <= bd["dd"] * 0.65)
    )
    val_ok = (mv["sharpe"] > bv["sharpe"]) and (mv["dd"] < bv["dd"])
    full_ok = (md["cagr"] > 0) and (mv["cagr"] > 0) and (mf["dd"] < 20.0)
    ok = disc_ok and val_ok and full_ok
    if ok:
        passed.append(name)

    # Year-by-year net return %
    yrs_s = []
    for y_ in range(2018, 2024):
        ys = res[res.index.str.startswith(str(y_))]
        if len(ys):
            yr_ret = (float((1.0 + ys["net"]).prod()) - 1.0) * 100.0
            yrs_s.append(f"{y_}:{yr_ret:+.1f}%")

    lines.append(f"\n=== {name} -> {'PASS' if ok else 'FAIL'} ===")
    lines.append(f"  Disc(18-21): CAGR {md['cagr']:+.1f}% Vol {md['vol']:.1f}% Sharpe {md['sharpe']:+.2f} (t_ex={md['t_ex']:+.2f}) MaxDD {md['dd']:.1f}% (SPY Sh {bd['sharpe']:+.2f} DD {bd['dd']:.1f}%)")
    lines.append(f"  Val (22-23): CAGR {mv['cagr']:+.1f}% Vol {mv['vol']:.1f}% Sharpe {mv['sharpe']:+.2f} (t_ex={mv['t_ex']:+.2f}) MaxDD {mv['dd']:.1f}% (SPY Sh {bv['sharpe']:+.2f} DD {bv['dd']:.1f}%)")
    lines.append(f"  Full(18-23): CAGR {mf['cagr']:+.1f}% Vol {mf['vol']:.1f}% Sharpe {mf['sharpe']:+.2f} MaxDD {mf['dd']:.1f}% | $2k -> ${mf['end_2k']:.0f} | turn {mf['turn']:.1f}x/yr | 2bp-cost Sh {mf2['sharpe']:+.2f}")
    lines.append("  By year: " + "  ".join(yrs_s))

lines.append(f"\nOVERALL PASSED: {passed if passed else 'none (0 of 4)'}")
lines.append(f"Runtime: {time.time() - t0:.1f}s")
out = "\n".join(lines)
print(out)
(HERE / "etf_macro_regime.log").write_text(out + "\n", encoding="utf-8")
