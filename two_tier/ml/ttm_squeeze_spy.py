"""Pre-registered John Carter TTM Squeeze on SPY (30m & D1, 2018-2023, 2024+ LOCKED).
PREREG: D:\\0dte\\two_tier\\PREREG_2026-11-19_ttm-squeeze-spy.md
"""
from pathlib import Path
import time
import numpy as np
import pandas as pd

t0 = time.time()
HERE = Path(__file__).parent
HF = HERE.parent.parent / "market_data" / "hf_gemini"

s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "open", "high", "low", "close"])
s["et"] = s.ts.dt.tz_convert("America/New_York")
s = s[(s.et >= "2017-10-01") & (s.et < "2024-01-01")].copy()
s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(s.m >= 570) & (s.m < 960)].copy()
s["night"] = s.et.dt.strftime("%Y-%m-%d")
assert s["night"].max() < "2024-01-01"

cnt = s.groupby("night").size()
full_days = set(cnt[cnt >= 380].index)
s = s[s["night"].isin(full_days)].copy()

divs = pd.read_csv(HF / "batch3" / "spy_dividends.csv")
div_map = dict(zip(divs["ex_date"].astype(str), divs["amount"].astype(float)))


def compute_squeeze(df):
    c = df["close"]
    h = df["high"]
    l = df["low"]
    pc = c.shift(1)
    tr = pd.concat([(h - l), (h - pc).abs(), (l - pc).abs()], axis=1).max(axis=1)
    sma20 = c.rolling(20).mean()
    std20 = c.rolling(20).std(ddof=0)
    bb_up = sma20 + 2.0 * std20
    bb_lo = sma20 - 2.0 * std20
    ema20 = c.ewm(span=20, adjust=False).mean()
    atr20 = tr.rolling(20).mean()
    kc_up = ema20 + 1.5 * atr20
    kc_lo = ema20 - 1.5 * atr20
    sq_on = (bb_up < kc_up) & (bb_lo > kc_lo)
    sq_fire = sq_on.shift(1).fillna(False) & (~sq_on)
    ema21 = c.ewm(span=21, adjust=False).mean()
    direction = np.sign(c - ema21)
    return sq_on, sq_fire, direction


def week_mean_t(series, wks):
    df = pd.DataFrame({"y": series, "wk": wks}).dropna()
    n = len(df)
    if n < 5:
        return np.nan, np.nan, n
    mu = float(df["y"].mean())
    e = df["y"].to_numpy(float) - mu
    gs = pd.Series(e).groupby(df["wk"].to_numpy()).sum().to_numpy()
    G = len(gs)
    if G < 2:
        return mu, np.nan, n
    var = float(np.sum(gs ** 2)) / (n * n) * (G / (G - 1.0))
    se = np.sqrt(var) if var > 0 else np.nan
    return mu, (mu / se if se and se > 0 else np.nan), n


def week_ols_t(x, y, wks):
    df = pd.DataFrame({"x": x, "y": y, "wk": wks}).dropna()
    n = len(df)
    if n < 10 or df["x"].std() == 0:
        return np.nan, np.nan, n
    X = np.column_stack([np.ones(n), df["x"].to_numpy(float)])
    yv = df["y"].to_numpy(float)
    XtX = np.linalg.inv(X.T @ X)
    b = XtX @ (X.T @ yv)
    e = yv - X @ b
    meat = np.zeros((2, 2))
    for _, idx in pd.Series(range(n)).groupby(df["wk"].to_numpy()).indices.items():
        sc = X[idx].T @ e[idx]
        meat += np.outer(sc, sc)
    G = df["wk"].nunique()
    V = XtX @ meat @ XtX * (G / (G - 1.0)) * ((n - 1.0) / (n - 2.0))
    se = np.sqrt(V[1, 1]) if V[1, 1] > 0 else np.nan
    return float(b[1]), (float(b[1] / se) if se and se > 0 else np.nan), n


# --- 1. Native 30m RTH bars ---
s["b30"] = ((s["m"] - 570) // 30) * 30 + 570
b30 = (
    s.sort_values(["night", "m"])
    .groupby(["night", "b30"], as_index=False)
    .agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"))
    .sort_values(["night", "b30"])
    .reset_index(drop=True)
)
b30["sq_on"], b30["sq_fire"], b30["dir"] = compute_squeeze(b30)
# Entry at next bar open (b30 + 30) -> exit 4 bars later (b30 + 150) within same day
b30["next_open"] = b30.groupby("night")["open"].shift(-1)
b30["exit_open"] = b30.groupby("night")["open"].shift(-5)
b30["ret_2h"] = (b30["exit_open"] / b30["next_open"] - 1.0) * 1e4
b30["abs_2h"] = b30["ret_2h"].abs()
b30["yr"] = b30["night"].str[:4].astype(int)
b30["wk"] = pd.to_datetime(b30["night"]).dt.strftime("%G-%V")
e30 = b30[(b30["night"] >= "2018-01-01") & (b30["night"] <= "2023-12-31") & b30["ret_2h"].notna()].copy()

# --- 2. Daily bars ---
d1 = (
    s.sort_values(["night", "m"])
    .groupby("night", as_index=False)
    .agg(open=("open", "first"), high=("high", "max"), low=("low", "min"), close=("close", "last"))
    .sort_values("night")
    .reset_index(drop=True)
)
d1["sq_on"], d1["sq_fire"], d1["dir"] = compute_squeeze(d1)
# Dividend-adjusted 5d return: open[t+1] -> close[t+5] + sum(div in t+2..t+5)
d1["div"] = d1["night"].map(div_map).fillna(0.0)
d1["cum_div"] = d1["div"].cumsum()
d1["entry_open"] = d1["open"].shift(-1)
d1["exit_close"] = d1["close"].shift(-5)
# Dividends paid with ex_date in (t+1 .. t+5] strictly AFTER open[t+1]
d1["div_hold"] = d1["cum_div"].shift(-5) - d1["cum_div"].shift(-1)
d1["ret_5d"] = ((d1["exit_close"] + d1["div_hold"]) / d1["entry_open"] - 1.0) * 1e4
d1["abs_5d"] = d1["ret_5d"].abs()
d1["yr"] = d1["night"].str[:4].astype(int)
d1["wk"] = pd.to_datetime(d1["night"]).dt.strftime("%G-%V")
ed1 = d1[(d1["night"] >= "2018-01-01") & (d1["night"] <= "2023-12-31") & d1["ret_5d"].notna()].copy()

lines = [f"TTM Squeeze on SPY (2018-2023, 2024+ LOCKED) | 30m eligible bars={len(e30)} | D1 eligible days={len(ed1)}"]
passed = []

for label, df, ret_col, abs_col in [
    ("SQ_30M", e30, "ret_2h", "abs_2h"),
    ("SQ_D1", ed1, "ret_5d", "abs_5d"),
]:
    # Directional test
    tr = df[df["sq_fire"] & (df["dir"] != 0)].copy()
    tr["pnl"] = tr["dir"] * tr[ret_col]
    md, td, nd = week_mean_t(tr.loc[tr.yr <= 2021, "pnl"], tr.loc[tr.yr <= 2021, "wk"])
    mv, tv, nv = week_mean_t(tr.loc[tr.yr >= 2022, "pnl"], tr.loc[tr.yr >= 2022, "wk"])
    mf, tf, nf = week_mean_t(tr["pnl"], tr["wk"])
    win_f = float((tr["pnl"] > 0).mean()) if nf > 0 else np.nan
    yr_s = []
    npos = 0
    for y_ in range(2018, 2024):
        sub = tr[tr.yr == y_]
        my = float(sub["pnl"].mean()) if len(sub) else np.nan
        if my == my and my > 0:
            npos += 1
        yr_s.append(f"{y_}:{my:+.1f}(n={len(sub)})" if my == my else f"{y_}:na(n=0)")
    ok_dir = (md > 0 and td >= 2.50 and mv > 0 and tv >= 1.50 and npos >= 4 and (mf - 0.5) > 0)
    if ok_dir:
        passed.append(f"{label}_DIR")
    lines.append(f"\n=== {label}_DIR -> {'PASS' if ok_dir else 'FAIL'} ===")
    lines.append(f"  Disc(18-21): {md:+.2f}bp (t={td:+.2f}, n={nd}) | Val(22-23): {mv:+.2f}bp (t={tv:+.2f}, n={nv}) | Full: {mf:+.2f}bp (t={tf:+.2f}, n={nf}, win={win_f:.1%})")
    lines.append(f"  Net SPY(-0.5bp): {mf - 0.5:+.2f}bp | pos_yrs={npos}/6 | " + " ".join(yr_s))

    # Move-size expansion test
    x = df["sq_fire"].astype(float)
    bd, btd, _ = week_ols_t(x[df.yr <= 2021], df.loc[df.yr <= 2021, abs_col], df.loc[df.yr <= 2021, "wk"])
    bv, btv, _ = week_ols_t(x[df.yr >= 2022], df.loc[df.yr >= 2022, abs_col], df.loc[df.yr >= 2022, "wk"])
    bf, btf, _ = week_ols_t(x, df[abs_col], df["wk"])
    base_sz = float(df.loc[~df["sq_fire"], abs_col].mean())
    ok_sz = (bd > 0 and btd >= 2.50 and bv > 0 and btv >= 1.50)
    if ok_sz:
        passed.append(f"{label}_SIZE")
    lines.append(f"=== {label}_SIZE (Extra Move Size vs Non-Fire baseline {base_sz:.1f}bp) -> {'PASS' if ok_sz else 'FAIL'} ===")
    lines.append(f"  Disc(18-21): {bd:+.2f}bp (t={btd:+.2f}) | Val(22-23): {bv:+.2f}bp (t={btv:+.2f}) | Full: {bf:+.2f}bp (t={btf:+.2f})")

lines.append(f"\nOVERALL PASSED: {passed if passed else 'none (0 of 4)'}")
lines.append(f"Runtime: {time.time() - t0:.1f}s")
out = "\n".join(lines)
print(out)
(HERE / "ttm_squeeze_spy.log").write_text(out + "\n", encoding="utf-8")
