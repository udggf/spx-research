"""Cycle A5: Multi-day (21-35 DTE) VRP & Max-Dollar-Skew Defined-Risk SPY Spreads on 12-Year Real Quotes.
STRICT SEALED GUARD: Loads ONLY date <= '2023-12-31' via PyArrow pushdown filter.
  - Discovery: 2014-01-02 .. 2021-12-31 (8 full years)
  - Validation: 2022-01-03 .. 2023-12-29 (2 full years)
  - SEALED (2024-01-02 .. 2025-12-31): NEVER LOADED HERE.
Design logged in CYCLE_LOG_0dte_v1.md BEFORE running (1 Dec 13:37 AEST).
Standing pricing rule:
  - Sold leg (entry short, exit long): missing bid = $0.
  - Bought leg (entry long, exit short): finite ask > 0 required only (never drop for missing bid).
  - Full crossing + $0.70/contract/leg ($2.80 RT for 2-leg spread, $5.60 RT for 4-leg IC).
  - Laptop CPU only (does NOT touch laptop GPU or ~/mm/conf_v1).
"""
import json
import math
import os
import numpy as np
import pandas as pd
import pyarrow.parquet as pq

AN = os.path.dirname(os.path.abspath(__file__))
OPT_PARQ = r"D:\0dte\market_data\hf_gemini\batch4\spy_oi_by_strike_kaggle.parquet"
SPY_TO23 = os.path.join(AN, "spy_daily_to2023_local.csv")
SPY_EXT = os.path.join(AN, "ext", "spy_daily.csv")
VIX_CSV = r"D:\0dte\market_data\hf_gemini\cboe_vix_daily_pre20251103.csv"
VIX3M_CSV = r"D:\0dte\market_data\hf_gemini\cboe_vix3m_daily_pre20251103.csv"
VVIX_CSV = r"D:\0dte\market_data\hf_gemini\cboe_vvix_daily_pre20251103.csv"
OUT_JSON = os.path.join(AN, "ag_a5_multiday_vrp_skew_results_v1.json")

COMM_LEG = 0.007  # $0.70/contract/leg in $/share (x100 = $0.70)
DIV_YIELD = 0.015


def norm_cdf(x):
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bsm_put(S, K, T, sigma, q=DIV_YIELD, r=0.0):
    if T <= 0 or sigma <= 0:
        return max(K - S, 0.0)
    sq = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / sq
    d2 = d1 - sq
    return K * math.exp(-r * T) * norm_cdf(-d2) - S * math.exp(-q * T) * norm_cdf(-d1)


def bsm_call(S, K, T, sigma, q=DIV_YIELD, r=0.0):
    if T <= 0 or sigma <= 0:
        return max(S - K, 0.0)
    sq = sigma * math.sqrt(T)
    d1 = (math.log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / sq
    d2 = d1 - sq
    return S * math.exp(-q * T) * norm_cdf(d1) - K * math.exp(-r * T) * norm_cdf(d2)


def load_daily_regime():
    # Merge spy_daily_to2023_local.csv (for 2013-2014 warmup) + ext/spy_daily.csv
    s1 = pd.read_csv(SPY_TO23)
    s1.columns = [c.lower() for c in s1.columns]
    dcol = "date" if "date" in s1.columns else s1.columns[0]
    ccol = "close" if "close" in s1.columns else ("adj close" if "adj close" in s1.columns else "c")
    s1 = s1[[dcol, ccol]].rename(columns={dcol: "date", ccol: "close"})
    s2 = pd.read_csv(SPY_EXT)[["date", "close"]]
    spy = pd.concat([s1, s2], ignore_index=True)
    spy["date"] = pd.to_datetime(spy["date"]).dt.strftime("%Y-%m-%d")
    spy = spy.drop_duplicates("date", keep="last").sort_values("date").reset_index(drop=True)
    spy = spy[spy["date"] <= "2023-12-31"].copy()

    spy["ret"] = np.log(spy["close"] / spy["close"].shift(1))
    spy["rv20"] = spy["ret"].rolling(20, min_periods=15).std() * np.sqrt(252.0) * 100.0
    spy["sma200"] = spy["close"].rolling(200, min_periods=150).mean()
    spy["sma50"] = spy["close"].rolling(50, min_periods=40).mean()
    spy["above200"] = spy["close"] > spy["sma200"]

    vix = pd.read_csv(VIX_CSV)
    vix["date"] = pd.to_datetime(vix["DATE"]).dt.strftime("%Y-%m-%d")
    vix = vix[["date", "CLOSE"]].rename(columns={"CLOSE": "vix"})
    v3m = pd.read_csv(VIX3M_CSV)
    v3m["date"] = pd.to_datetime(v3m["DATE"]).dt.strftime("%Y-%m-%d")
    v3m = v3m[["date", "CLOSE"]].rename(columns={"CLOSE": "vix3m"})
    vvix = pd.read_csv(VVIX_CSV)
    vvix["date"] = pd.to_datetime(vvix["DATE"]).dt.strftime("%Y-%m-%d")
    vvix = vvix[["date", "VVIX"]].rename(columns={"VVIX": "vvix"})

    D = spy.merge(vix, on="date", how="left").merge(v3m, on="date", how="left").merge(vvix, on="date", how="left")
    D["vix"] = D["vix"].ffill()
    D["vix3m"] = D["vix3m"].ffill()
    D["vvix"] = D["vvix"].ffill()
    D["vrp"] = D["vix"] - D["rv20"]
    D["contango"] = D["vix"] < D["vix3m"]
    D["gate_all"] = (D["vrp"] > 0) & D["contango"] & D["above200"]
    return D.set_index("date").to_dict("index")


def load_options_pre2024():
    print("Loading spy_oi_by_strike_kaggle.parquet STRICTLY date <= 2023-12-31 (2024-25 sealed, NEVER loaded)...", flush=True)
    tbl = pq.read_table(
        OPT_PARQ,
        columns=["date", "expiry", "right", "strike", "bid", "ask", "implied_volatility", "delta"],
        filters=[("date", "<=", "2023-12-31")],
    )
    df = tbl.to_pandas()
    assert df["date"].max() <= "2023-12-31", "SEALED LEAK GUARD TRIPPED!"
    d_dt = pd.to_datetime(df["date"])
    e_dt = pd.to_datetime(df["expiry"])
    df["dte"] = (e_dt - d_dt).dt.days
    # Keep only DTE 0..45 (saves RAM and speeds up indexing 5x)
    df = df[(df["dte"] >= 0) & (df["dte"] <= 45)].copy()
    df["right"] = np.where(df["right"].str.lower().str.startswith("p"), "P", "C")
    df["bid"] = df["bid"].fillna(0.0).astype(float)
    df["ask"] = df["ask"].astype(float)
    df["strike"] = df["strike"].astype(float)
    df["iv"] = df["implied_volatility"].astype(float)
    df["delta"] = df["delta"].astype(float)
    print(f"Loaded {len(df):,} rows (0..45 DTE), {df['date'].nunique()} days ({df['date'].min()}..{df['date'].max()})", flush=True)

    # Index by date -> DataFrame (fast per-day lookup) and fast quote dict per day
    by_day = {}
    q_map = {}
    for d, g in df.groupby("date", sort=True):
        by_day[d] = g[["expiry", "dte", "right", "strike", "bid", "ask", "iv", "delta"]].reset_index(drop=True)
        q_map[d] = {
            (exp, r, float(k)): (float(b), float(a))
            for exp, r, k, b, a in zip(g["expiry"].values, g["right"].values, g["strike"].values, g["bid"].values, g["ask"].values)
        }
    return sorted(by_day.keys()), by_day, q_map


def pick_expiry(g_day, dte_lo, dte_hi, dte_tgt):
    sub = g_day[(g_day["dte"] >= dte_lo) & (g_day["dte"] <= dte_hi)]
    if not len(sub):
        return None, None
    exps = sub[["expiry", "dte"]].drop_duplicates()
    best = exps.iloc[(exps["dte"] - dte_tgt).abs().argsort().iloc[0]]
    return str(best["expiry"]), int(best["dte"])


def atm_iv_for_expiry(g_exp, spot):
    # Median IV of options closest to spot (within 1% of spot, finite iv > 0.02)
    near = g_exp[(g_exp["iv"] > 0.02) & (g_exp["iv"] < 3.0) & ((g_exp["strike"] - spot).abs() <= max(2.0, 0.015 * spot))]
    if not len(near):
        near = g_exp[(g_exp["iv"] > 0.02) & (g_exp["iv"] < 3.0)]
    if not len(near):
        return np.nan
    idx = (near["strike"] - spot).abs().nsmallest(4).index
    return float(near.loc[idx, "iv"].median())


def select_short_strike(g_exp, right, spot, dte, method):
    """Select short OTM strike by Sinclair Max Dollar Skew (Method 5.10) or fixed 25-delta."""
    sub = g_exp[(g_exp["right"] == right) & (g_exp["ask"] > 0) & (g_exp["bid"] >= 0) & (g_exp["ask"] >= g_exp["bid"])].copy()
    if right == "P":
        sub = sub[sub["delta"].between(-0.35, -0.15)]
    else:
        sub = sub[sub["delta"].between(0.15, 0.35)]
    if not len(sub):
        return None

    if method == "fix25d":
        tgt = -0.25 if right == "P" else 0.25
        row = sub.iloc[(sub["delta"] - tgt).abs().argsort().iloc[0]]
        return float(row["strike"])

    # Sinclair Method 5.10: argmax_K [Mid(K) - BSM(S, K, T, IV_ATM)]
    iv_atm = atm_iv_for_expiry(g_exp, spot)
    if not np.isfinite(iv_atm):
        tgt = -0.25 if right == "P" else 0.25
        row = sub.iloc[(sub["delta"] - tgt).abs().argsort().iloc[0]]
        return float(row["strike"])
    T = max(dte, 1) / 365.0
    mids = 0.5 * (sub["bid"].values + sub["ask"].values)
    bsms = np.array([
        (bsm_put(spot, k, T, iv_atm) if right == "P" else bsm_call(spot, k, T, iv_atm))
        for k in sub["strike"].values
    ])
    skew_prem = mids - bsms
    best_i = int(np.argmax(skew_prem))
    return float(sub["strike"].values[best_i])


def get_sell(qm, exp, r, k):
    v = qm.get((exp, r, float(k)))
    if v is None:
        return None
    b, a = v
    b0 = b if np.isfinite(b) else 0.0
    if b0 >= 0 and (np.isnan(a) or a >= b0):
        return b0, a
    return None


def get_buy(qm, exp, r, k):
    v = qm.get((exp, r, float(k)))
    if v is None:
        return None
    b, a = v
    b0 = b if np.isfinite(b) else 0.0
    if np.isfinite(a) and a > 0 and b0 >= 0 and a >= b0:
        return b0, a
    return None


def mid_v(q):
    b, a = q
    return 0.5 * (b + a) if np.isfinite(a) else b


def simulate_rule(days, by_day, q_map, reg_map, cfg):
    """
    cfg keys: name, gated, method ('skew'|'fix25d'), W, dte_lo, dte_hi, dte_tgt,
              exit_dte, tp_frac, struct ('PCS'|'CCS'|'IC'), delay1d (bool), overlap (bool)
    """
    trades = []
    drops = {}
    day_idx = {d: i for i, d in enumerate(days)}

    # Entry candidate days: last trading day of each ISO week (Fridays, or Thu on holiday)
    wk_last = {}
    for d in days:
        iso = pd.Timestamp(d).isocalendar()
        wk_last[(iso.year, iso.week)] = d
    entry_days = sorted(wk_last.values())

    busy_until = ""
    for d_sig in entry_days:
        rg = reg_map.get(d_sig)
        if rg is None or not np.isfinite(rg.get("close", np.nan)):
            continue
        if cfg["gated"] and not rg.get("gate_all", False):
            continue

        # Entry date (same-day 16:14 close, or 1-trading-day delay)
        if cfg["delay1d"]:
            i0 = day_idx[d_sig] + 1
            if i0 >= len(days):
                continue
            d_ent = days[i0]
        else:
            d_ent = d_sig

        if (not cfg["overlap"]) and d_ent <= busy_until:
            continue

        rg_ent = reg_map.get(d_ent)
        if rg_ent is None or not np.isfinite(rg_ent.get("close", np.nan)):
            drops["no_spot"] = drops.get("no_spot", 0) + 1
            continue
        spot_ent = float(rg_ent["close"])
        g_day = by_day[d_ent]
        qm_ent = q_map[d_ent]

        exp, dte0 = pick_expiry(g_day, cfg["dte_lo"], cfg["dte_hi"], cfg["dte_tgt"])
        if exp is None:
            drops["no_expiry"] = drops.get("no_expiry", 0) + 1
            continue
        g_exp = g_day[g_day["expiry"] == exp]

        W = float(cfg["W"])
        legs = []  # list of (right, K_short, K_long)
        if cfg["struct"] in ("PCS", "IC"):
            kp = select_short_strike(g_exp, "P", spot_ent, dte0, cfg["method"])
            if kp is None:
                drops["no_short_put"] = drops.get("no_short_put", 0) + 1
                continue
            legs.append(("P", kp, kp - W))
        if cfg["struct"] in ("CCS", "IC"):
            kc = select_short_strike(g_exp, "C", spot_ent, dte0, cfg["method"])
            if kc is None:
                drops["no_short_call"] = drops.get("no_short_call", 0) + 1
                continue
            legs.append(("C", kc, kc + W))

        # Price entry (standing pricing rule)
        cr_cross, cr_mid = 0.0, 0.0
        ok_ent = True
        for r, ks, kl in legs:
            qs = get_sell(qm_ent, exp, r, ks)
            ql = get_buy(qm_ent, exp, r, kl)
            if qs is None:
                drops[f"ent_no_short_{r}"] = drops.get(f"ent_no_short_{r}", 0) + 1
                ok_ent = False
                break
            if ql is None:
                drops[f"ent_no_long_{r}"] = drops.get(f"ent_no_long_{r}", 0) + 1
                ok_ent = False
                break
            cr_cross += qs[0] - ql[1]
            cr_mid += mid_v(qs) - mid_v(ql)
        if not ok_ent:
            continue

        n_legs = 2 * len(legs)
        net_cr = cr_cross - n_legs * COMM_LEG
        if net_cr <= 0.15 or net_cr >= W - 0.15:
            drops["credit_oob"] = drops.get("credit_oob", 0) + 1
            continue
        max_risk = W - net_cr

        # Walk forward trading days until exit condition
        i_ent = day_idx[d_ent]
        exited = False
        for j in range(i_ent + 1, len(days)):
            dj = days[j]
            dte_j = (pd.Timestamp(exp) - pd.Timestamp(dj)).days
            if dte_j < 0:
                # Expired between trading days -> settle intrinsic using prior day close
                prev_d = days[j - 1]
                spot_ex = float(reg_map[prev_d]["close"])
                close_cost = 0.0
                for r, ks, kl in legs:
                    if r == "P":
                        close_cost += max(ks - spot_ex, 0.0) - max(kl - spot_ex, 0.0)
                    else:
                        close_cost += max(spot_ex - ks, 0.0) - max(spot_ex - kl, 0.0)
                pnl_cross = net_cr - close_cost
                pnl_mid = cr_mid - close_cost
                exit_d, exit_why = prev_d, "expiry_intrinsic"
                exited = True
                break

            qmj = q_map[dj]
            cost_cross, cost_mid = 0.0, 0.0
            can_price = True
            for r, ks, kl in legs:
                # Exit: BUY back K_short (require ask > 0 ONLY!), SELL K_long (missing bid = $0)
                qs_ex = get_buy(qmj, exp, r, ks)
                ql_ex = get_sell(qmj, exp, r, kl)
                if qs_ex is None:
                    can_price = False
                    break
                ql_bid = ql_ex[0] if ql_ex is not None else 0.0
                ql_mid = mid_v(ql_ex) if ql_ex is not None else 0.0
                cost_cross += qs_ex[1] - ql_bid
                cost_mid += mid_v(qs_ex) - ql_mid

            if not can_price:
                if dte_j <= 0:
                    spot_ex = float(reg_map[dj]["close"])
                    close_cost = 0.0
                    for r, ks, kl in legs:
                        if r == "P":
                            close_cost += max(ks - spot_ex, 0.0) - max(kl - spot_ex, 0.0)
                        else:
                            close_cost += max(spot_ex - ks, 0.0) - max(spot_ex - kl, 0.0)
                    pnl_cross = net_cr - close_cost
                    pnl_mid = cr_mid - close_cost
                    exit_d, exit_why = dj, "expiry_intrinsic"
                    exited = True
                    break
                continue

            total_close_cross = cost_cross + n_legs * COMM_LEG
            hit_tp = total_close_cross <= (1.0 - cfg["tp_frac"]) * net_cr
            hit_dte = dte_j <= cfg["exit_dte"]
            if hit_tp or hit_dte:
                pnl_cross = net_cr - total_close_cross
                pnl_mid = cr_mid - cost_mid
                exit_d = dj
                exit_why = "TP50" if hit_tp else f"DTE{cfg['exit_dte']}"
                exited = True
                break

        if not exited:
            drops["no_exit_before_end"] = drops.get("no_exit_before_end", 0) + 1
            continue

        busy_until = exit_d
        hold_days = (pd.Timestamp(exit_d) - pd.Timestamp(d_ent)).days
        trades.append(dict(
            entry_date=d_ent, exit_date=exit_d, year=int(d_ent[:4]), exp=exp, dte0=dte0,
            hold_days=hold_days, exit_why=exit_why, credit=round(net_cr, 3),
            risk=round(max_risk, 3), pnl_pts=round(pnl_cross, 3),
            ret_risk=pnl_cross / max_risk * 100.0,
            ret_mid_risk=pnl_mid / (W - cr_mid) * 100.0 if (W - cr_mid) > 0.1 else np.nan,
            usd=pnl_cross * 100.0, usd_mid=pnl_mid * 100.0,
        ))

    return pd.DataFrame(trades), drops


def eval_split(df, label):
    if len(df) < 5:
        return dict(label=label, n=int(len(df)))
    r = df["ret_risk"].values
    u = df["usd"].values
    rng = np.random.default_rng(11)
    idx = rng.integers(0, len(r), size=(4000, len(r)))
    b95 = float(np.quantile(r[idx].mean(axis=1), 0.05))
    sd = float(r.std(ddof=1))
    tstat = float(r.mean() / (sd / np.sqrt(len(r)))) if sd > 0 else float("nan")
    wo3 = float(np.sort(r)[:-3].mean()) if len(r) > 5 else float("nan")
    wo2 = float(np.sort(r)[:-2].mean()) if len(r) > 4 else float("nan")
    yr_m = df.groupby("year")["ret_risk"].mean()
    yr_u = df.groupby("year")["usd"].sum()
    cum = np.cumsum(u)
    mdd = float((cum - np.maximum.accumulate(np.r_[0.0, cum])[1:]).min())
    return dict(
        label=label,
        n=int(len(df)),
        win=round(float((r > 0).mean() * 100.0), 1),
        mean=round(float(r.mean()), 2),
        mid=round(float(df["ret_mid_risk"].dropna().mean()), 2),
        t=round(tstat, 2),
        b95=round(b95, 2),
        wo3=round(wo3, 2),
        wo2=round(wo2, 2),
        yrs_pos=f"{int((yr_m > 0).sum())}/{len(yr_m)}",
        risk_usd=round(float(df["risk"].mean() * 100.0), 0),
        cr_usd=round(float(df["credit"].mean() * 100.0), 0),
        usd_mean=round(float(u.mean()), 1),
        usd_tot=round(float(u.sum()), 0),
        mdd_usd=round(mdd, 0),
        worst_usd=round(float(u.min()), 0),
        hold_d=round(float(df["hold_days"].mean()), 1),
        by_year={int(k): round(float(v), 1) for k, v in yr_u.items()},
    )


def main():
    reg_map = load_daily_regime()
    days, by_day, q_map = load_options_pre2024()

    CONFIGS = [
        dict(name="A5_PRIMARY_PCS_SKEW_W5", gated=True,  method="skew",   W=5,  dte_lo=21, dte_hi=35, dte_tgt=28, exit_dte=7, tp_frac=0.50, struct="PCS", delay1d=False, overlap=False),
        dict(name="PCS_UNFILTERED_W5",      gated=False, method="skew",   W=5,  dte_lo=21, dte_hi=35, dte_tgt=28, exit_dte=7, tp_frac=0.50, struct="PCS", delay1d=False, overlap=False),
        dict(name="PCS_FIX25D_W5",          gated=True,  method="fix25d", W=5,  dte_lo=21, dte_hi=35, dte_tgt=28, exit_dte=7, tp_frac=0.50, struct="PCS", delay1d=False, overlap=False),
        dict(name="PCS_SKEW_W10",           gated=True,  method="skew",   W=10, dte_lo=21, dte_hi=35, dte_tgt=28, exit_dte=7, tp_frac=0.50, struct="PCS", delay1d=False, overlap=False),
        dict(name="IC_SYMM_W5",             gated=True,  method="skew",   W=5,  dte_lo=21, dte_hi=35, dte_tgt=28, exit_dte=7, tp_frac=0.50, struct="IC",  delay1d=False, overlap=False),
        dict(name="PCS_14DTE_W5",           gated=True,  method="skew",   W=5,  dte_lo=11, dte_hi=20, dte_tgt=14, exit_dte=3, tp_frac=0.50, struct="PCS", delay1d=False, overlap=False),
        dict(name="PCS_DELAY1D_W5",         gated=True,  method="skew",   W=5,  dte_lo=21, dte_hi=35, dte_tgt=28, exit_dte=7, tp_frac=0.50, struct="PCS", delay1d=True,  overlap=False),
        dict(name="CCS_PLACEBO_W5",         gated=True,  method="skew",   W=5,  dte_lo=21, dte_hi=35, dte_tgt=28, exit_dte=7, tp_frac=0.50, struct="CCS", delay1d=False, overlap=False),
        dict(name="PCS_SKEW_W5_WEEKLY_OVL", gated=True,  method="skew",   W=5,  dte_lo=21, dte_hi=35, dte_tgt=28, exit_dte=7, tp_frac=0.50, struct="PCS", delay1d=False, overlap=True),
    ]

    results = {}
    print("\n================ CYCLE A5: DISCOVERY (2014-2021) & VALIDATION (2022-2023) ================")
    print("2024-2025 SEALED (never loaded). Full crossing + $0.70/leg comm; missing bid = $0.")

    for cfg in CONFIGS:
        df, drp = simulate_rule(days, by_day, q_map, reg_map, cfg)
        d1 = df[df["year"] <= 2021]
        d2 = df[df["year"] >= 2022]
        s1 = eval_split(d1, "2014-2021")
        s2 = eval_split(d2, "2022-2023")
        results[cfg["name"]] = dict(disc=s1, val=s2, drops=drp)
        tag = " <<< PRIMARY" if cfg["name"] == "A5_PRIMARY_PCS_SKEW_W5" else ""
        print(f"\n[{cfg['name']}]{tag}  drops={drp}")
        for sp, s in (("DISC 14-21", s1), ("VAL  22-23", s2)):
            if s["n"] >= 5:
                print(
                    f"  {sp} | n={s['n']:3d} win={s['win']:4.1f}% hold={s['hold_d']:4.1f}d | "
                    f"net={s['mean']:+6.2f}% (mid {s['mid']:+6.2f}%) | t={s['t']:+5.2f} b95={s['b95']:+6.2f}% "
                    f"wo3={s['wo3']:+6.2f}% wo2={s['wo2']:+6.2f}% | yrs+={s['yrs_pos']} | "
                    f"risk=${s['risk_usd']:.0f} cr=${s['cr_usd']:.0f} $/tr=${s['usd_mean']:+.1f} tot=${s['usd_tot']:+.0f} mdd=${s['mdd_usd']:.0f}"
                )
                print(f"             by_year ($): {s['by_year']}")
            else:
                print(f"  {sp} | n={s['n']}")
        if cfg["name"] == "A5_PRIMARY_PCS_SKEW_W5":
            df.to_csv(os.path.join(AN, "ag_a5_primary_trades_2014_2023.csv"), index=False)

    # Check PASS bar explicitly on PRIMARY
    p1 = results["A5_PRIMARY_PCS_SKEW_W5"]["disc"]
    p2 = results["A5_PRIMARY_PCS_SKEW_W5"]["val"]
    dl1 = results["PCS_DELAY1D_W5"]["disc"]
    checks = {
        "DISC n >= 80": p1["n"] >= 80,
        "DISC net > 0%": p1["mean"] > 0,
        "DISC b95 > 0% and t >= 2.0": p1["b95"] > 0 and p1["t"] >= 2.0,
        "DISC yrs+ >= 6/8": int(p1["yrs_pos"].split("/")[0]) >= 6,
        "DISC wo3 > 0%": p1["wo3"] > 0,
        "DISC 1d delay > 0%": dl1["mean"] > 0,
        "VAL net > 0%": p2["mean"] > 0,
        "VAL wo2 > 0%": p2["wo2"] > 0,
        "VAL mdd > -$1,500": p2["mdd_usd"] > -1500,
    }
    passed = all(checks.values())
    print("\n================ A5 PRIMARY PASS-BAR CHECK ================")
    for k, v in checks.items():
        print(f"  {k:28s}: {'PASS' if v else 'FAIL'}")
    print(f"OVERALL A5 VERDICT: {'QUALIFIER -> SEND FOR CLAUDE AUDIT BEFORE SEALED 2024-25' if passed else 'FAIL / CLOSED'}")

    json.dump(dict(results=results, primary_checks=checks, primary_passed=passed), open(OUT_JSON, "w"), indent=1)
    print(f"Saved {OUT_JSON}", flush=True)


if __name__ == "__main__":
    main()
