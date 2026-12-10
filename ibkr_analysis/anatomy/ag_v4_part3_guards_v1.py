"""v4 Part 3: Fixed Guard Set (W1-W8) & Diagnostic Checks (W6 FOMC/CPI, W9 IBKR vs moomoo).

Pre-registered in PREREG_2026-11-30_v4_part3_guards_in_sample_v1.md (2026-11-30 22:46 AEST).
ALL measurements on owner_real_trades_decompose_v2.csv are IN-SAMPLE leak-removal diagnostics.
Local execution only; aggregate totals printed and saved, ZERO individual trade rows output.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd

AN = os.path.dirname(os.path.abspath(__file__))
os.chdir(AN)
sys.path.insert(0, AN)

import claude_spy0dte_quotes_v1 as Q  # noqa: E402

G = {"np": np, "math": math, "pd": pd}
_s2 = open(os.path.join(AN, "ag_midline_test_v1.py"), encoding="utf8").read()
exec(_s2.split("def norm_cdf")[1].split("def eval_part1_rule")[0].replace("(z):", "def norm_cdf(z):", 1), G)
FastMarketSimulator = G["FastMarketSimulator"]

# Official Federal Reserve FOMC announcement dates (Aug 2024 - Nov 2026, 14:00 ET rate decision)
FOMC_DATES = {
    "2024-07-31", "2024-09-18", "2024-11-07", "2024-12-18",
    "2025-01-29", "2025-03-19", "2025-05-07", "2025-06-18",
    "2025-07-30", "2025-09-17", "2025-10-29", "2025-12-10",
    "2026-01-28", "2026-03-18", "2026-04-29", "2026-06-17",
    "2026-07-29", "2026-09-16", "2026-10-28",
}

# Official BLS CPI release dates (Aug 2024 - Nov 2026, 08:30 ET release)
CPI_DATES = {
    "2024-08-14", "2024-09-11", "2024-10-10", "2024-11-13", "2024-12-11",
    "2025-01-15", "2025-02-12", "2025-03-12", "2025-04-15", "2025-05-14",
    "2025-06-11", "2025-07-15", "2025-08-13", "2025-09-10", "2025-10-15", "2025-12-18",
    "2026-01-13", "2026-02-13", "2026-03-11", "2026-04-10", "2026-05-12",
    "2026-06-10", "2026-07-14", "2026-08-12", "2026-09-11", "2026-10-14", "2026-11-10",
}


def three_way(df: pd.DataFrame, pnl_col: str = "pnl", flat_col: str = "flat", spy_col: str = "his") -> dict:
    n = int(len(df))
    if n == 0:
        return dict(n=0, actual_usd=0.0, flat_usd=0.0, spy_avg=0.0, win_pct=0.0)
    return dict(
        n=n,
        days=int(df["date"].nunique()),
        actual_usd=round(float(df[pnl_col].sum()), 0),
        actual_avg=round(float(df[pnl_col].mean()), 1),
        flat_usd=round(float(df[flat_col].sum()), 0),
        flat_avg=round(float(df[flat_col].mean()), 1),
        spy_avg=round(float(df[spy_col].mean()), 4),
        win_pct=round(float((df[flat_col] > 0).mean() * 100.0), 1),
    )


def main() -> None:
    t0 = time.time()
    spy = pd.read_parquet(os.path.join(AN, "ag_colab_chart_encoder_v1", "upload_to_colab", "spy_1m_clean_2016_2026.parquet"))
    sim = FastMarketSimulator(spy)

    # Precompute intraday range position & VWAP per SPY day
    DAY = {}
    for d, (m, o, h, l, c, v) in sim.by.items():
        tp = (h + l + c) / 3.0
        vw = np.cumsum(tp * v) / np.maximum(np.cumsum(v), 1.0)
        DAY[d] = dict(ix=sim.m2idx[d], c=c, vw=vw, hod=np.maximum.accumulate(h), lod=np.minimum.accumulate(l))

    P = pd.read_csv(os.path.join(AN, "owner_real_trades_decompose_v2.csv"))
    P["cost"] = np.where(P["ret"].abs() > 0.5, (P["pnl"] / (P["ret"] / 100.0)).abs(), np.nan)
    E = P.groupby(["date", "m"], as_index=False).agg(
        zone=("zone", "first"), src=("src", "first"), et=("et", "first"), dr=("dr", "first"),
        hold=("hold", "max"), pnl=("pnl", "sum"), cost=("cost", "sum"), ret=("ret", "mean"),
        f5=("f5", "first"), f15=("f15", "first"), f30=("f30", "first"), f60=("f60", "first"),
        his=("his", "first"), exm=("exm", "max"),
    ).sort_values(["date", "m"]).reset_index(drop=True)

    E["side"] = np.where(E["dr"] > 0, "CALL", "PUT")
    E["is_us"] = (E["zone"] == "US hours") & (E["m"] > 570)
    med_unit = float(E.loc[E["is_us"] & (E["cost"] > 50), "cost"].median())  # $2,305
    E["flat"] = E["ret"] / 100.0 * med_unit

    # Add f10 SPY move his way + pos_in_range + above_vwap for US-hours trades
    pos_list, vwap_up_list, f10_list = [], [], []
    for r in E.itertuples(index=False):
        D = DAY.get(r.date)
        if D is None or not r.is_us:
            pos_list.append(np.nan)
            vwap_up_list.append(False)
            f10_list.append(np.nan)
            continue
        k = D["ix"].get(int(r.m) - 1)
        if k is None:
            pos_list.append(np.nan)
            vwap_up_list.append(False)
            f10_list.append(np.nan)
            continue
        px = float(D["c"][k])
        rg = max(float(D["hod"][k] - D["lod"][k]), 1e-6)
        pr = (px - float(D["lod"][k])) / rg
        pos_list.append(pr)
        vwap_up_list.append(bool(px > float(D["vw"][k])))
        k10 = D["ix"].get(min(int(r.m) + 9, 959))
        sgn = 1.0 if r.dr > 0 else -1.0
        f10_list.append(sgn * (float(D["c"][k10]) / px - 1.0) * 100.0 if k10 is not None else np.nan)

    E["pos_rng"] = pos_list
    E["above_vwap"] = vwap_up_list
    E["f10"] = f10_list
    E["dow"] = pd.to_datetime(E["date"]).dt.day_name().str[:3]
    E["is_fomc"] = E["date"].isin(FOMC_DATES)
    E["is_cpi"] = E["date"].isin(CPI_DATES)

    U = E[E["is_us"]].copy().reset_index(drop=True)
    print(f"Median US-hours trade unit: ${med_unit:,.2f} | All entries: {len(E)} | US-hours entries: {len(U)}", flush=True)

    # =========================================================================
    # 1. DIAGNOSTIC W6: WEDNESDAYS vs FOMC / CPI SCHEDULED NEWS
    # =========================================================================
    wed = U[U["dow"] == "Wed"].copy()
    wed["cat"] = np.where(
        wed["is_fomc"] & wed["is_cpi"], "FOMC + CPI Wed",
        np.where(wed["is_fomc"], "FOMC Wed", np.where(wed["is_cpi"], "CPI Wed", "Normal Wed (no FOMC/CPI)"))
    )
    w6_diag = {
        "All_Wednesdays": three_way(wed),
        "FOMC_or_CPI_Wed": three_way(wed[wed["is_fomc"] | wed["is_cpi"]]),
        "FOMC_Wed_AllDay": three_way(wed[wed["is_fomc"]]),
        "FOMC_Wed_Afternoon_ge1330": three_way(wed[wed["is_fomc"] & (wed["m"] >= 810)]),
        "CPI_Wed_AllDay": three_way(wed[wed["is_cpi"]]),
        "Normal_Wed_NoNews": three_way(wed[~(wed["is_fomc"] | wed["is_cpi"])]),
        "Non_Wednesday_US": three_way(U[U["dow"] != "Wed"]),
    }
    print("\n=== DIAGNOSTIC W6: WEDNESDAY FOMC / CPI DECOMPOSITION (IN-SAMPLE, US HOURS) ===", flush=True)
    for k, v in w6_diag.items():
        print(f"  {k:28s}: n={v['n']:3d} ({v.get('days',0):2d}d) | Actual ${v['actual_usd']:+8,.0f} | Flat ${v['flat_usd']:+8,.0f} | SPY {v['spy_avg']:+.4f}% | Win {v['win_pct']:.1f}%", flush=True)

    # =========================================================================
    # 2. DIAGNOSTIC W9: IBKR vs MOOMOO BY ACCOUNT, COST SCALE & PERIOD
    # =========================================================================
    U["yr_half"] = np.where(U["date"] < "2025-07-01", "2024H2-2025H1", np.where(U["date"] < "2026-01-01", "2025H2", "2026"))
    w9_diag = {}
    print("\n=== DIAGNOSTIC W9: IBKR vs MOOMOO BY ACCOUNT & PERIOD (IN-SAMPLE, US HOURS, AGGREGATES ONLY) ===", flush=True)
    for src_v, grp in U.groupby("src", dropna=False):
        st = three_way(grp)
        st["med_cost"] = round(float(grp["cost"].median()), 0) if grp["cost"].notna().any() else 0.0
        st["p90_cost"] = round(float(grp["cost"].quantile(0.90)), 0) if grp["cost"].notna().any() else 0.0
        st["date_span"] = f"{grp['date'].min()[:7]}..{grp['date'].max()[:7]}"
        w9_diag[f"{src_v}_ALL"] = st
        print(f"  {src_v + ' ALL':20s} ({st['date_span']}): n={st['n']:3d} med_sz=${st['med_cost']:6,.0f} p90=${st['p90_cost']:6,.0f} | Actual ${st['actual_usd']:+8,.0f} | Flat ${st['flat_usd']:+8,.0f} | SPY {st['spy_avg']:+.4f}% | Win {st['win_pct']:.1f}%", flush=True)
    for (src_v, yh_v), grp in U.groupby(["src", "yr_half"]):
        st = three_way(grp)
        st["med_cost"] = round(float(grp["cost"].median()), 0) if grp["cost"].notna().any() else 0.0
        w9_diag[f"{src_v}_{yh_v}"] = st
        print(f"  {src_v + ' ' + yh_v:20s}: n={st['n']:3d} med_sz=${st['med_cost']:6,.0f} | Actual ${st['actual_usd']:+8,.0f} | Flat ${st['flat_usd']:+8,.0f} | SPY {st['spy_avg']:+.4f}% | Win {st['win_pct']:.1f}%", flush=True)

    # =========================================================================
    # 3. INDIVIDUAL MARGINAL GUARDS (ONE AT A TIME ON US-HOURS BASELINE)
    # =========================================================================
    # Enrich U with intraday sequence columns (nth, prev pnl, prev exm, consecutive failed calls)
    U["nth"] = U.groupby("date").cumcount() + 1
    U["prev_pnl"] = U.groupby("date")["pnl"].shift(1)
    U["prev_side"] = U.groupby("date")["side"].shift(1)
    U["prev_exm"] = U.groupby("date")["exm"].shift(1)
    U["prev_cost"] = U.groupby("date")["cost"].shift(1)

    fail_calls_prior = []
    for _, grp in U.groupby("date", sort=False):
        fc = 0
        for r in grp.itertuples(index=False):
            fail_calls_prior.append(fc)
            if r.side == "CALL":
                fc = (fc + 1) if r.pnl < 0 else 0
    U["fc_prior"] = fail_calls_prior

    # Helper: simulate capped dollar PnL when trade cost is capped at cap_mult * med_unit
    def capped_pnl(df_sub: pd.DataFrame, mult_vec: np.ndarray | float = 1.0) -> pd.Series:
        eff_cost = np.minimum(df_sub["cost"].fillna(med_unit), mult_vec * med_unit)
        return df_sub["ret"] / 100.0 * eff_cost

    indiv = {}
    indiv["Base_All_830"] = three_way(E)
    indiv["W7_US_Hours_Only_641"] = three_way(U)

    u_w1_1x = U.copy()
    u_w1_1x["pnl_sim"] = u_w1_1x["flat"]  # exact 1x fixed unit = $2,305
    u_w1_2x = U.copy()
    u_w1_2x["pnl_sim"] = capped_pnl(u_w1_2x, 2.0)
    indiv["W1a_Fixed_1x_Unit_2305"] = three_way(u_w1_1x, pnl_col="pnl_sim")
    indiv["W1b_Hard_2x_Cap_4610"] = three_way(u_w1_2x, pnl_col="pnl_sim")

    u_w2 = U.copy()
    w2_mult = np.where(u_w2["prev_pnl"] > 0, 0.75, 1.0)
    u_w2["pnl_sim"] = u_w2["ret"] / 100.0 * (w2_mult * med_unit)
    u_w2["flat_sim"] = u_w2["pnl_sim"]
    indiv["W2_Downsize_0.75x_After_Win"] = three_way(u_w2, pnl_col="pnl_sim", flat_col="flat_sim")

    # W3 components: (a) max 7 trades/day, (b) 10m pause on 2nd trade EXCEPT quick re-entry after failed call, (c) 3rd call 0.5x then stop
    m_pause_ok = ~((U["nth"] == 2) & ((U["m"] - U["prev_exm"]) < 10) & ~((U["prev_side"] == "CALL") & (U["prev_pnl"] < 0)))
    m_fc_keep = ~((U["side"] == "CALL") & (U["fc_prior"] >= 3))
    m_w3 = (U["nth"] <= 7) & m_pause_ok & m_fc_keep
    u_w3 = U[m_w3].copy()
    fc_mult = np.where((u_w3["side"] == "CALL") & (u_w3["fc_prior"] == 2), 0.5, 1.0)
    u_w3["pnl_sim"] = u_w3["pnl"] * fc_mult
    u_w3["flat_sim"] = u_w3["flat"] * fc_mult
    indiv["W3_Max7_Pause2nd_3rdCallHalf"] = three_way(u_w3, pnl_col="pnl_sim", flat_col="flat_sim")

    # W5: No puts in top 1/3 (and strict: puts only in bottom 1/3)
    indiv["W5a_No_Puts_Top3rd"] = three_way(U[~((U["side"] == "PUT") & (U["pos_rng"] > (2.0 / 3.0)))])
    indiv["W5b_Puts_Bottom3rd_Only"] = three_way(U[~((U["side"] == "PUT") & (U["pos_rng"] >= (1.0 / 3.0)))])

    # W8: No calls >= 12:00 unless clear uptrend (above VWAP & top third)
    m_w8 = ~((U["side"] == "CALL") & (U["m"] >= 720) & ~(U["above_vwap"] & (U["pos_rng"] > (2.0 / 3.0))))
    indiv["W8_No_Calls_After12_ExTrend"] = three_way(U[m_w8])

    # W4: Mechanical time stop on SPY % (min(hold, 5/10/15)) + exact Databento 0DTE repricing on covered 2025-11-03+ SPY trades!
    u_w4_15 = U.copy()
    u_w4_15["spy_15cap"] = np.where(u_w4_15["hold"] > 15, u_w4_15["f15"], u_w4_15["his"])
    u_w4_10 = U.copy()
    u_w4_10["spy_10cap"] = np.where(u_w4_10["hold"] > 10, u_w4_10["f10"], u_w4_10["his"])
    u_w4_5 = U.copy()
    u_w4_5["spy_5cap"] = np.where(u_w4_5["hold"] > 5, u_w4_5["f5"], u_w4_5["his"])
    indiv["W4_SPY_Cap15m"] = dict(n=len(U), spy_his=round(float(U["his"].mean()), 4), spy_cap15=round(float(u_w4_15["spy_15cap"].mean()), 4),
                                  spy_cap10=round(float(u_w4_10["spy_10cap"].mean()), 4), spy_cap5=round(float(u_w4_5["spy_5cap"].mean()), 4))

    # =========================================================================
    # 4. CUMULATIVE v4 GUARD STACK (G0 -> G6 IN FIXED PRE-REGISTERED ORDER)
    # =========================================================================
    cum = {}
    cum["G0_Raw_All_830"] = three_way(E)
    cum["G1_No_PreMarket_W7"] = three_way(U)

    g2 = U.copy()
    g2["pnl"] = g2["flat"]  # Fixed 1x unit ($2,305)
    cum["G2_Plus_FixedUnit_2305_W1"] = three_way(g2)

    g3 = g2.copy()
    w2_m = np.where(g3["prev_pnl"] > 0, 0.75, 1.0)
    g3["pnl"] = g3["pnl"] * w2_m
    g3["flat"] = g3["flat"] * w2_m
    cum["G3_Plus_NoWinUpsize_W2"] = three_way(g3)

    # Recompute sequence dynamically on kept trades for G4 -> G6!
    def apply_seq_guards(df_in: pd.DataFrame, block_put_top: bool, put_bot_only: bool, block_pm_call: bool) -> pd.DataFrame:
        kept = []
        for _, grp in df_in.groupby("date", sort=False):
            n_day = 0
            fc = 0
            prev_win = False
            prev_was_failed_call = False
            prev_ex = -999
            for r in grp.itertuples(index=False):
                # W5 filter
                if r.side == "PUT":
                    if put_bot_only and (np.isnan(r.pos_rng) or r.pos_rng >= (1.0 / 3.0)):
                        continue
                    if block_put_top and (not np.isnan(r.pos_rng) and r.pos_rng > (2.0 / 3.0)):
                        continue
                # W8 filter
                if block_pm_call and r.side == "CALL" and r.m >= 720 and not (r.above_vwap and r.pos_rng > (2.0 / 3.0)):
                    continue
                # W3: max 7 trades/day
                if n_day >= 7:
                    continue
                # W3: 10m pause on 2nd trade EXCEPT quick re-entry after failed call (S5)
                if n_day == 1 and (r.m - prev_ex) < 10 and not prev_was_failed_call:
                    continue
                # W3: 3rd call after 2 failed calls at 0.5x, 4th blocked
                if r.side == "CALL" and fc >= 3:
                    continue

                mult = 1.0
                if prev_win:
                    mult *= 0.75
                if r.side == "CALL" and fc == 2:
                    mult *= 0.50

                unit_pnl = (r.ret / 100.0) * med_unit * mult
                kept.append(dict(
                    date=r.date, m=int(r.m), exm=int(r.exm), hold=float(r.hold), side=r.side, et=r.et,
                    ret=float(r.ret), pnl=unit_pnl, flat=unit_pnl, his=float(r.his),
                    f15=float(r.f15) if np.isfinite(r.f15) else float(r.his),
                    f10=float(r.f10) if np.isfinite(r.f10) else float(r.his),
                    f5=float(r.f5) if np.isfinite(r.f5) else float(r.his),
                ))
                n_day += 1
                prev_win = (r.ret > 0)
                prev_was_failed_call = (r.side == "CALL" and r.ret < 0)
                prev_ex = int(r.exm)
                if r.side == "CALL":
                    fc = (fc + 1) if r.ret < 0 else 0
        return pd.DataFrame(kept)

    g4_df = apply_seq_guards(U, block_put_top=False, put_bot_only=False, block_pm_call=False)
    g5a_df = apply_seq_guards(U, block_put_top=True, put_bot_only=False, block_pm_call=False)
    g6a_df = apply_seq_guards(U, block_put_top=True, put_bot_only=False, block_pm_call=True)
    g6b_df = apply_seq_guards(U, block_put_top=True, put_bot_only=True, block_pm_call=True)

    cum["G4_Plus_Max7_Pause_3rdCall_W3"] = three_way(g4_df)
    cum["G5a_Plus_NoPutTop3rd_W5"] = three_way(g5a_df)
    cum["G6a_Plus_NoLateCall_W8"] = three_way(g6a_df)
    cum["G6b_Strict_PutBot3rdOnly_W5b_W8"] = three_way(g6b_df)

    # Also evaluate G6a with SPY hold capped at 15m / 10m / 5m (W4) + Databento 0DTE repricing on covered 2025-11-03+ entries
    g6a_df["spy_cap15"] = np.where(g6a_df["hold"] > 15, g6a_df["f15"], g6a_df["his"])
    g6a_df["spy_cap10"] = np.where(g6a_df["hold"] > 10, g6a_df["f10"], g6a_df["his"])
    cum["G7_SPY_Cap15_on_G6a"] = dict(
        n=int(len(g6a_df)),
        spy_own_hold=round(float(g6a_df["his"].mean()), 4),
        spy_cap15=round(float(g6a_df["spy_cap15"].mean()), 4),
        spy_cap10=round(float(g6a_df["spy_cap10"].mean()), 4),
    )

    # Check Databento SPY 0DTE repricing on covered 2025-11-03+ US-hours entries (W4 real option check!)
    cov = U[U["date"] >= "2025-11-03"].copy()
    w4_opt_rows = []
    for r in cov.itertuples(index=False):
        q = Q.load_day(r.date)
        D = DAY.get(r.date)
        if q is None or D is None:
            continue
        k0 = D["ix"].get(int(r.m) - 1)
        if k0 is None:
            continue
        s0 = float(D["c"][k0])
        rt = "C" if r.side == "CALL" else "P"
        ex_own = min(max(int(r.exm), int(r.m) + 1), 959)
        ex_15 = min(ex_own, int(r.m) + 15, 959)
        ex_10 = min(ex_own, int(r.m) + 10, 959)
        ex_05 = min(ex_own, int(r.m) + 5, 959)
        p_own = Q.price(q, int(r.m), ex_own, rt, s0)
        p_15 = Q.price(q, int(r.m), ex_15, rt, s0)
        p_10 = Q.price(q, int(r.m), ex_10, rt, s0)
        p_05 = Q.price(q, int(r.m), ex_05, rt, s0)
        if p_own and p_15 and p_10 and p_05:
            w4_opt_rows.append((p_own["ret"], p_15["ret"], p_10["ret"], p_05["ret"]))

    w4_opt_diag = {}
    if w4_opt_rows:
        arr_w4 = np.array(w4_opt_rows, dtype=np.float64)
        for idx_c, lbl in enumerate(("Own_Hold_SimATM", "Cap_15m_SimATM", "Cap_10m_SimATM", "Cap_5m_SimATM")):
            v = arr_w4[:, idx_c]
            w4_opt_diag[lbl] = dict(
                n=int(len(v)), mean_pct=round(float(v.mean()), 2),
                flat_usd=round(float((v / 100.0 * med_unit).sum()), 0),
                win_pct=round(float((v > 0).mean() * 100.0), 1),
            )

    print("\n=== CUMULATIVE IN-SAMPLE GUARD STACK (ALL 830 -> FULL v4 GUARD STACK) ===", flush=True)
    for k, v in cum.items():
        if "actual_usd" in v:
            print(f"  {k:34s}: n={v['n']:3d} | Sim/Act ${v['actual_usd']:+8,.0f} (avg ${v['actual_avg']:+6.1f}) | Flat ${v['flat_usd']:+8,.0f} | SPY {v['spy_avg']:+.4f}% | Win {v['win_pct']:.1f}%", flush=True)
        else:
            print(f"  {k:34s}: {v}", flush=True)

    print("\n=== W4 REAL DATABENTO 0DTE TIME-STOP CHECK (2025-11-03+ COVERED ENTRIES) ===", flush=True)
    for k, v in w4_opt_diag.items():
        print(f"  {k:24s}: n={v['n']:3d} | Mean {v['mean_pct']:+6.2f}% | Flat ${v['flat_usd']:+8,.0f} | Win {v['win_pct']:.1f}%", flush=True)

    out_fp = os.path.join(AN, "ag_v4_part3_results_v1.json")
    with open(out_fp, "w", encoding="utf8") as f:
        json.dump(dict(
            in_sample_warning="ALL NUMBERS IN THIS FILE ARE IN-SAMPLE ON OWNER TRADES (AGGREGATE TOTALS ONLY).",
            median_unit_usd=round(med_unit, 2),
            w6_wednesday_fomc_cpi=w6_diag,
            w9_ibkr_vs_moomoo=w9_diag,
            individual_guards=indiv,
            cumulative_guard_stack=cum,
            w4_databento_cap_check=w4_opt_diag,
        ), f, indent=2)
    print(f"\nSaved {out_fp} in {time.time() - t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
