"""Pre-registered SPY Flow Mechanisms Batch (2018-2023, 2024+ LOCKED).
PREREG: D:\0dte\two_tier\PREREG_2026-11-19_spy-flow-mechanisms.md
Tests 6 signals across 3 academic/practitioner flow families:
  F1A/F1B: Overnight Drift & Inventory Risk (NY Fed; Lou-Polk-Skouras JFE 2019)
  F2A/F2B: Dollar-Scaled Leveraged ETF (LETF) EOD Rebalancing (Barbon & Beckmeyer)
  F3A/F3B: Dealer Second-Order Greeks (Vanna opening flow & Charm intraday drift)
"""
from math import pi
from pathlib import Path
import time
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

t0 = time.time()
HERE = Path(__file__).parent
DATA = HERE.parent.parent / "market_data"
HF = DATA / "hf_gemini"

# 1. Load SPY 1m bars (2018-2023 strictly) + SSGA dividends
s = pd.read_parquet(HERE / "spy_stock_to2023.parquet", columns=["ts", "open", "close", "volume"])
s["et"] = s.ts.dt.tz_convert("America/New_York")
s = s[(s.et >= "2017-10-01") & (s.et < "2024-01-01")].copy()
s["m"] = s.et.dt.hour * 60 + s.et.dt.minute
s = s[(s.m >= 570) & (s.m < 960)].copy()
s["night"] = s.et.dt.strftime("%Y-%m-%d")
assert s["night"].max() < "2024-01-01"

cnt = s.groupby("night").size()
full_days = set(cnt[cnt >= 380].index)
s = s[s["night"].isin(full_days)].copy()

C = s.pivot_table(index="night", columns="m", values="close", aggfunc="last").sort_index()
O_open = s[s.m == 570].set_index("night")["open"].sort_index()
C_close = s.sort_values("m").groupby("night")["close"].last().sort_index()
DV_spy = (s["close"] * s["volume"]).groupby(s["night"]).sum().sort_index()

D = pd.DataFrame({"open": O_open, "close": C_close, "dv_spy": DV_spy}).sort_index()
# Bar at minute m-1 closes at minute m
def px_at(m):
    return C[m - 1].reindex(D.index)

D["p935"] = px_at(575)
D["p1030"] = px_at(630)
D["p1530"] = px_at(930)

# Dividend adjustment (exact total return on invested capital)
divs = pd.read_csv(HF / "batch3" / "spy_dividends.csv")
div_map = pd.Series(divs["amount"].values, index=divs["ex_date"].astype(str)).reindex(D.index).fillna(0.0)
D["div"] = div_map
D["prev_close"] = D["close"].shift(1)
D["next_open"] = D["open"].shift(-1)
D["next_div"] = D["div"].shift(-1)

# Returns in bp
D["r_rth"] = (D["close"] / D["open"] - 1.0) * 1e4
D["r_ov_next"] = ((D["next_open"] + D["next_div"]) / D["close"] - 1.0) * 1e4
D["r_prev_to_1530"] = ((D["p1530"] + D["div"]) / D["prev_close"] - 1.0) * 1e4
D["r_1530_1600"] = (D["close"] / D["p1530"] - 1.0) * 1e4
D["r_935_1030"] = (D["p1030"] / D["p935"] - 1.0) * 1e4
D["r_935_1530"] = (D["p1530"] / D["p935"] - 1.0) * 1e4

# 2. Load LETF daily RTH dollar volume (SPXL, TQQQ, SQQQ), strictly < 2024-01-01
dv_letf = pd.Series(0.0, index=D.index)
for sym in ["spxl", "tqqq", "sqqq"]:
    p = HF / f"{sym}_stock_1m_pre20251103.parquet"
    lf = pd.read_parquet(p, columns=["ts", "close", "volume"])
    et = lf.ts.dt.tz_convert("America/New_York")
    lf = lf[(et >= "2017-10-01") & (et < "2024-01-01")].copy()
    et = lf.ts.dt.tz_convert("America/New_York")
    m = et.dt.hour * 60 + et.dt.minute
    lf = lf[(m >= 570) & (m < 960)].copy()
    lf["night"] = et.loc[lf.index].dt.strftime("%Y-%m-%d")
    assert lf["night"].max() < "2024-01-01"
    dv = (lf["close"] * lf["volume"]).groupby(lf["night"]).sum()
    dv_letf = dv_letf.add(dv.reindex(D.index).fillna(0.0), fill_value=0.0)

D["dv_ratio_raw"] = dv_letf / D["dv_spy"]
# Strictly past-only rolling 20-day median ratio
D["dv_ratio"] = D["dv_ratio_raw"].shift(1).rolling(20, min_periods=10).median()
D["letf_demand"] = D["r_prev_to_1530"] * D["dv_ratio"]
D["letf_q75"] = D["letf_demand"].abs().shift(1).rolling(60, min_periods=20).quantile(0.75)

# 3. Load VIX daily (< 2024-01-01)
vix = pd.read_csv(HF / "cboe_vix_daily_pre20251103.csv")
vix["night"] = pd.to_datetime(vix["DATE"]).dt.strftime("%Y-%m-%d")
vix = vix[vix["night"] < "2024-01-01"].sort_values("night").set_index("night")
vix["dvix_ov"] = vix["OPEN"] - vix["CLOSE"].shift(1)
D["dvix_ov"] = vix["dvix_ov"].reindex(D.index)

# 4. Compute Dealer Net Vanna & Charm at 09:30 ET open (2018-2023 strictly)
OI_PATH = HF / "batch4" / "spy_oi_by_strike_kaggle.parquet"
open_map = D["open"].to_dict()
vanna_rows = []
prev_df = None
for y in range(2017, 2024):
    lo = "2017-12-01" if y == 2017 else f"{y}-01-01"
    hi = f"{y + 1}-01-01"
    t = pq.read_table(
        OI_PATH,
        columns=["date", "expiry", "strike", "right", "open_interest", "implied_volatility"],
        filters=[("date", ">=", lo), ("date", "<", hi)],
    ).to_pandas()
    t["date"] = t["date"].astype(str).str[:10]
    t["expiry"] = t["expiry"].astype(str).str[:10]
    t["cp"] = np.where(t["right"].astype(str).str[0].str.lower() == "c", 1.0, -1.0)
    assert t["date"].max() < "2024-01-01"
    for d, g in t.groupby("date"):
        if prev_df is not None and d >= "2017-12-15" and d in open_map:
            S0 = float(open_map[d])
            j = g.merge(
                prev_df[["expiry", "strike", "cp", "implied_volatility"]],
                on=["expiry", "strike", "cp"],
                how="left",
                suffixes=("", "_prev"),
            )
            j = j[
                (j["expiry"] >= d)
                & (j["open_interest"] > 0)
                & j["implied_volatility_prev"].notna()
                & (j["strike"] > S0 * 0.90)
                & (j["strike"] < S0 * 1.10)
            ]
            if len(j) >= 50:
                dte = (pd.to_datetime(j["expiry"]) - pd.Timestamp(d)).dt.days.to_numpy(float)
                m_dte = dte <= 60
                j = j[m_dte]
                dte = dte[m_dte]
                if len(j) >= 50:
                    K = j["strike"].to_numpy(float)
                    oi = j["open_interest"].to_numpy(float)
                    cp = j["cp"].to_numpy(float)
                    iv = np.clip(j["implied_volatility_prev"].to_numpy(float), 0.03, 3.0)
                    tau = np.maximum((dte + 390.0 / 1440.0) / 365.0, 5.0 / (60.0 * 24.0 * 365.0))
                    sq = iv * np.sqrt(tau)
                    d1 = (np.log(S0 / K) + 0.5 * iv * iv * tau) / sq
                    d2 = d1 - sq
                    phi = np.exp(-0.5 * d1 * d1) / np.sqrt(2.0 * pi)
                    # BS Vanna = -phi(d1) * d2 / iv
                    vanna_i = -phi * d2 / iv
                    # BS Charm = dDelta/dt = +phi(d1) * d2 / (2 * tau)
                    charm_i = phi * d2 / (2.0 * tau)
                    # Dealer assumed +1 calls, -1 puts
                    net_vanna = float(np.sum(cp * oi * 100.0 * S0 * vanna_i) / 1e9)
                    charm_hedge = float(-np.sum(cp * oi * 100.0 * S0 * charm_i * (1.0 / 365.0)) / 1e9)
                    vanna_rows.append({"night": d, "net_vanna": net_vanna, "charm_hedge": charm_hedge})
        prev_df = g

VG = pd.DataFrame(vanna_rows).set_index("night")
D["net_vanna"] = VG["net_vanna"].reindex(D.index)
D["charm_hedge"] = VG["charm_hedge"].reindex(D.index)
# Vanna hedge flow = -NetVanna * (dVIX / 100)
D["vanna_hedge"] = -D["net_vanna"] * (D["dvix_ov"] / 100.0)
D["charm_med"] = D["charm_hedge"].abs().shift(1).rolling(60, min_periods=20).median()

# Restrict strictly to 2018-01-01 .. 2023-12-31 for scoring
E = D[(D.index >= "2018-01-01") & (D.index <= "2023-12-31")].copy()
E["yr"] = E.index.str[:4].astype(int)
E["wk"] = pd.to_datetime(E.index).strftime("%G-%V")


def week_mean_t(series, wks):
    df = pd.DataFrame({"y": series, "wk": wks}).dropna()
    n = len(df)
    if n < 5:
        return np.nan, np.nan, n
    mu = float(df["y"].mean())
    e = df["y"].to_numpy(float) - mu
    g_sums = pd.Series(e).groupby(df["wk"].to_numpy()).sum().to_numpy()
    G = len(g_sums)
    if G < 2:
        return mu, np.nan, n
    var = float(np.sum(g_sums ** 2)) / (n * n) * (G / (G - 1.0))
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


lines = []
lines.append(f"SPY Flow Mechanisms Batch (2018-2023, 2024+ LOCKED) | full sessions={len(E)} ({E.index.min()} .. {E.index.max()})")
lines.append(f"Options Vanna/Charm coverage: {E['net_vanna'].notna().mean():.1%} ({int(E['net_vanna'].notna().sum())} days)")

# Unconditional overnight baseline
ov_d_m, ov_d_t, ov_d_n = week_mean_t(E.loc[E.yr <= 2021, "r_ov_next"], E.loc[E.yr <= 2021, "wk"])
ov_v_m, ov_v_t, ov_v_n = week_mean_t(E.loc[E.yr >= 2022, "r_ov_next"], E.loc[E.yr >= 2022, "wk"])
ov_f_m, ov_f_t, ov_f_n = week_mean_t(E["r_ov_next"], E["wk"])
lines.append(f"Baseline: Unconditional SPY Overnight (16:00->09:30, div-adj) | Disc {ov_d_m:+.2f}bp (t={ov_d_t:+.2f}, n={ov_d_n}) | Val {ov_v_m:+.2f}bp (t={ov_v_t:+.2f}, n={ov_v_n}) | Full {ov_f_m:+.2f}bp (t={ov_f_t:+.2f})")
lines.append("")

# Define the 6 pre-registered tests: (name, direction_series, target_series, extra_excess_check)
tests = [
    (
        "F1A_PostSelloff_Overnight",
        pd.Series(np.where(E["r_rth"] <= -50.0, 1.0, 0.0), index=E.index),
        E["r_ov_next"],
        True,
    ),
    (
        "F1B_IntradayToOvernight_Rev",
        pd.Series(np.where(E["r_rth"].abs() >= 30.0, -np.sign(E["r_rth"]), 0.0), index=E.index),
        E["r_ov_next"],
        False,
    ),
    (
        "F2A_LETF_EOD_Mom_1530_1600",
        pd.Series(
            np.where(
                E["letf_demand"].notna() & E["letf_q75"].notna() & (E["letf_demand"].abs() >= E["letf_q75"]),
                np.sign(E["r_prev_to_1530"]),
                0.0,
            ),
            index=E.index,
        ),
        E["r_1530_1600"],
        False,
    ),
    (
        "F2B_LETF_Overnight_Rev",
        pd.Series(
            np.where(
                E["letf_demand"].notna() & E["letf_q75"].notna() & (E["letf_demand"].abs() >= E["letf_q75"]),
                -np.sign(E["r_prev_to_1530"]),
                0.0,
            ),
            index=E.index,
        ),
        E["r_ov_next"],
        False,
    ),
    (
        "F3A_Vanna_OpenFlow_935_1030",
        pd.Series(
            np.where(
                E["vanna_hedge"].notna() & (E["dvix_ov"].abs() >= 0.50),
                np.sign(E["vanna_hedge"]),
                0.0,
            ),
            index=E.index,
        ),
        E["r_935_1030"],
        False,
    ),
    (
        "F3B_Charm_Drift_935_1530",
        pd.Series(
            np.where(
                E["charm_hedge"].notna() & E["charm_med"].notna() & (E["charm_hedge"].abs() >= E["charm_med"]),
                np.sign(E["charm_hedge"]),
                0.0,
            ),
            index=E.index,
        ),
        E["r_935_1530"],
        False,
    ),
]

passed = []
for name, sig, tgt, check_excess in tests:
    df = pd.DataFrame({"dir": sig, "ret": tgt, "yr": E["yr"], "wk": E["wk"]}).dropna()
    tr = df[df["dir"] != 0].copy()
    tr["pnl"] = tr["dir"] * tr["ret"]

    d_tr = tr[tr["yr"] <= 2021]
    v_tr = tr[tr["yr"] >= 2022]

    md, td, nd = week_mean_t(d_tr["pnl"], d_tr["wk"])
    mv, tv, nv = week_mean_t(v_tr["pnl"], v_tr["wk"])
    mf, tf, nf = week_mean_t(tr["pnl"], tr["wk"])
    win_f = float((tr["pnl"] > 0).mean()) if nf > 0 else np.nan
    net_spy = mf - 0.5
    net_mes = mf - 2.0

    yr_stats = []
    npos = 0
    for y_ in range(2018, 2024):
        sub = tr[tr["yr"] == y_]
        my = float(sub["pnl"].mean()) if len(sub) >= 1 else np.nan
        if my == my and my > 0:
            npos += 1
        yr_stats.append(f"{y_}:{my:+.1f}(n={len(sub)})" if my == my else f"{y_}:na(n=0)")

    excess_ok = True
    excess_str = ""
    if check_excess:
        bd, btd, _ = week_ols_t(df.loc[df.yr <= 2021, "dir"], df.loc[df.yr <= 2021, "ret"], df.loc[df.yr <= 2021, "wk"])
        bv, btv, _ = week_ols_t(df.loc[df.yr >= 2022, "dir"], df.loc[df.yr >= 2022, "ret"], df.loc[df.yr >= 2022, "wk"])
        bf, btf, _ = week_ols_t(df["dir"], df["ret"], df["wk"])
        excess_str = f" | Excess vs Always-Long OV: Disc {bd:+.2f}bp (t={btd:+.2f}), Val {bv:+.2f}bp (t={btv:+.2f}), Full {bf:+.2f}bp (t={btf:+.2f})"
        excess_ok = (bd > 0 and btd >= 2.50)

    ok = (md > 0 and td >= 2.50 and mv > 0 and tv >= 1.50 and npos >= 4 and net_spy > 0 and excess_ok)
    if ok:
        passed.append(name)

    lines.append(f"=== {name} -> {'PASS' if ok else 'FAIL'} ===")
    lines.append(
        f"  Disc(18-21): {md:+.2f}bp (t={td:+.2f}, n={nd}) | Val(22-23): {mv:+.2f}bp (t={tv:+.2f}, n={nv}) | "
        f"Full: {mf:+.2f}bp (t={tf:+.2f}, n={nf}, win={win_f:.1%})"
    )
    lines.append(f"  Net full: SPY(-0.5bp) {net_spy:+.2f}bp | MES(-2.0bp) {net_mes:+.2f}bp | pos_yrs={npos}/6{excess_str}")
    lines.append("  By year: " + "  ".join(yr_stats))

lines.append("")
lines.append(f"OVERALL PASSED: {passed if passed else 'none (0 of 6)'}")
lines.append(f"Runtime: {time.time() - t0:.1f}s")
out = "\n".join(lines)
print(out)
(HERE / "spy_flow_mechanisms.log").write_text(out + "\n", encoding="utf-8")
