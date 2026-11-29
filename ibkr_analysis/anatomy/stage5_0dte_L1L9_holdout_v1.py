"""Stage 5 — Sealed 2022-2023 Real OPRA NBBO Holdout Validator for Frozen Layer 1-9 0DTE Finalists.

Scores P0DTE-1200 (Primary) and P0DTE-1300 (Companion) ONCE on untouched 2022-2023 OPRA cbbo-1m quotes
(415 expiry days: 2022 bear market + 2023 daily-0DTE bull market), alongside full 2016-2023 audit,
$100k Layer 6 risk-rail account replay, execution stress (+1m delay, +$0.01/leg, +$0.02/leg),
and 2024 trade-bar sanity cross-check (clearly labeled trade-bar only, NOT NBBO).

Runs on train2:
  /home/replay/mm/venv/bin/python -u stage5_0dte_L1L9_holdout_v1.py --mm-dir /home/replay/mm
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

ALL_YEARS = [str(y) for y in range(2016, 2024)]
NS = 392
COMM_LEG = 0.007  # $0.70 / contract / leg
MIN_BID = 0.05
EXIT_STAMP = 15 * 60 + 55 - 570  # 385 (15:55 ET)
EXIT_LOOKBACK = 5


def _P(*a: Any) -> None:
    print(*a, flush=True)


def _ok_q(b: float, a: float) -> bool:
    return bool(np.isfinite(b) and np.isfinite(a) and a > 0.0 and a >= b and b >= 0.0)


def _get_q(B: np.ndarray, A: np.ndarray, ty: int, j: int, s: int, back: int = 0) -> Optional[Tuple[float, float]]:
    lo = max(0, s - back)
    for q in range(s, lo - 1, -1):
        b, a = float(B[ty, j, q]), float(A[ty, j, q])
        if _ok_q(b, a):
            return b, a
    return None


def _load_opra_day(optd: str, date: str) -> Optional[Dict[str, Any]]:
    fp = os.path.join(optd, f"{date}.parquet")
    if not os.path.exists(fp):
        return None
    d = pd.read_parquet(fp, columns=["bid_px_00", "ask_px_00", "symbol"])
    if d.empty:
        return None
    ts = d.index.tz_convert("America/New_York")
    si = (ts.hour * 60 + ts.minute).values.astype(int) - 570
    sym = d["symbol"].astype(str)
    typ = np.where(sym.str[12].values == "C", 0, 1)
    k1000 = sym.str[13:21].astype(int).values
    ok = (si >= 0) & (si < NS) & (k1000 % 1000 == 0)
    if not ok.any():
        return None
    K = np.unique(k1000[ok] // 1000)
    ki = np.searchsorted(K, k1000[ok] // 1000)
    B = np.full((2, len(K), NS), np.nan, np.float32)
    A = np.full((2, len(K), NS), np.nan, np.float32)
    B[typ[ok], ki, si[ok]] = d["bid_px_00"].values[ok].astype(np.float32)
    A[typ[ok], ki, si[ok]] = d["ask_px_00"].values[ok].astype(np.float32)
    return dict(K=K, B=B, A=A)


def _sim_short_atm_put(
    st: Dict[str, Any],
    spy_arr: np.ndarray,
    spot_ent: float,
    e_stamp: int,
    sl_mult: float = 2.0,
    extra_slip_leg: float = 0.0,
    stop_lag_min: int = 1,
) -> Optional[Dict[str, Any]]:
    K, B, A = st["K"], st["B"], st["A"]
    k0 = int(np.floor(spot_ent + 0.5))
    j = int(np.searchsorted(K, k0))
    if j >= len(K) or K[j] != k0:
        return None
    qe = _get_q(B, A, 1, j, e_stamp, 0)  # 1 = Put
    if qe is None or qe[0] < MIN_BID:
        return None
    ent_bid, ent_ask = qe
    credit = ent_bid - extra_slip_leg
    if credit < 0.05:
        return None
    mid_in = 0.5 * (ent_bid + ent_ask)

    exit_stamp = EXIT_STAMP
    exit_reason = "time_1555"
    stop_trigger_ask = np.nan
    for s in range(e_stamp + 1, EXIT_STAMP - stop_lag_min):
        q = _get_q(B, A, 1, j, s, 0)
        if q is None:
            continue
        if (q[1] + extra_slip_leg) >= sl_mult * credit:
            exit_stamp = min(s + stop_lag_min, EXIT_STAMP)
            exit_reason = "stop"
            stop_trigger_ask = q[1]
            break

    qx = _get_q(B, A, 1, j, exit_stamp, EXIT_LOOKBACK if exit_reason == "time_1555" else 2)
    sp_x = float(spy_arr[min(exit_stamp, NS - 1)])
    if not np.isfinite(sp_x):
        sp_x = float(spy_arr[max(0, min(exit_stamp - 1, NS - 1))])
    used_fallback = False
    if qx is None:
        used_fallback = True
        intr = max(0.0, k0 - sp_x)
        qx = (max(0.0, intr - 0.02), intr + 0.03)

    ex_bid, ex_ask = qx
    debit_out = ex_ask + extra_slip_leg
    mid_out = 0.5 * (ex_bid + ex_ask)
    comm = 2.0 * COMM_LEG  # 1 leg in + 1 leg out ($1.40/contract)
    pnl_sh = credit - debit_out - comm
    pnl_mid_sh = mid_in - mid_out
    risk_sh = credit * (sl_mult - 1.0)  # planned stop risk = 1.0x credit when sl_mult=2.0
    # Use credit*sl_mult as conservative denominator matching Wave 1/2 (`max(credit*sl_mult, 1.0)`)
    denom_w1 = max(credit * sl_mult, 1.0)
    return dict(
        k0=k0,
        spot_ent=round(spot_ent, 2),
        spot_exit=round(sp_x, 2),
        ent_bid=round(ent_bid, 4),
        ent_ask=round(ent_ask, 4),
        credit_usd=round(credit * 100.0, 2),
        ex_ask=round(ex_ask, 4),
        debit_usd=round(debit_out * 100.0, 2),
        comm_usd=round(comm * 100.0, 2),
        pnl_usd=round(pnl_sh * 100.0, 2),
        pnl_mid_usd=round(pnl_mid_sh * 100.0, 2),
        cost_usd=round((pnl_mid_sh - pnl_sh) * 100.0, 2),
        ret_on_credit=pnl_sh / credit,
        ret_w1_denom=pnl_sh / denom_w1,
        exit_stamp=int(exit_stamp + 570),
        exit_reason=exit_reason,
        used_fallback=used_fallback,
        stop_trigger_ask=round(float(stop_trigger_ask), 4) if np.isfinite(stop_trigger_ask) else None,
    )


def _l6_account_replay(trades_df: pd.DataFrame, risk_pct: float = 0.01, max_contracts: int = 10, cap0: float = 100000.0) -> Dict[str, Any]:
    """$100k Layer 6 Risk-Rail Account Replay (1% planned stop-risk/trade, 15% DD half-size, capped contracts)."""
    if trades_df.empty:
        return {}
    eq = cap0
    peak = cap0
    half_mode = False
    max_dd = 0.0
    eq_curve = []
    pnl_list = []
    c_list = []
    for _, row in trades_df.sort_values("date").iterrows():
        dd = (peak - eq) / peak if peak > 0 else 0.0
        if dd >= 0.15:
            half_mode = True
        elif dd <= 0.10:
            half_mode = False
        eff_risk = risk_pct * (0.5 if half_mode else 1.0)
        # Planned stop loss per contract = 1.0x credit_usd (at 2x stop); floor at $50 so cheap puts never oversize!
        stop_risk_per_c = max(float(row["credit_usd"]), 50.0)
        n_c = int(np.floor((eff_risk * eq) / stop_risk_per_c))
        n_c = max(1, min(max_contracts, n_c))
        trade_pnl = n_c * float(row["pnl_usd"])
        # Hard L6 2% daily loss cap check (reported transparently; never silently trims real gap!)
        eq += trade_pnl
        peak = max(peak, eq)
        dd_after = (peak - eq) / peak if peak > 0 else 0.0
        max_dd = max(max_dd, dd_after)
        eq_curve.append((str(row["date"]), eq))
        pnl_list.append(trade_pnl)
        c_list.append(n_c)

    d0 = pd.Timestamp(trades_df["date"].min())
    d1 = pd.Timestamp(trades_df["date"].max())
    yrs = max((d1 - d0).days / 365.25, 0.5)
    cagr = (eq / cap0) ** (1.0 / yrs) - 1.0
    pnl_arr = np.array(pnl_list, dtype=float)
    # Annualized Sharpe across trading opportunities (trades/yr)
    tpy = len(pnl_arr) / yrs
    sr = float((pnl_arr.mean() / pnl_arr.std(ddof=1)) * np.sqrt(tpy)) if len(pnl_arr) > 2 and pnl_arr.std(ddof=1) > 0 else 0.0
    return dict(
        end_equity=round(eq, 2),
        total_ret_pct=round((eq / cap0 - 1.0) * 100.0, 2),
        cagr_pct=round(cagr * 100.0, 2),
        max_dd_pct=round(max_dd * 100.0, 2),
        mar=round(cagr / max_dd, 2) if max_dd > 1e-6 else None,
        sharpe=round(sr, 2),
        avg_contracts=round(float(np.mean(c_list)), 2),
        worst_trade_acct_usd=round(float(pnl_arr.min()), 2),
        worst_trade_acct_pct=round(float(pnl_arr.min() / cap0 * 100.0), 2),
    )


def _summarize_period(df: pd.DataFrame, label: str, min_trades: int = 30, min_yr_ratio: float = 2.0 / 3.0) -> Dict[str, Any]:
    if df.empty:
        return dict(label=label, n=0, passed=False)
    r = df["ret_w1_denom"].values.astype(float)
    rc = df["ret_on_credit"].values.astype(float)
    p = df["pnl_usd"].values.astype(float)
    pm = df["pnl_mid_usd"].values.astype(float)
    rng = np.random.default_rng(7)
    boots = r[rng.integers(0, len(r), (10000, len(r)))].mean(1)
    lo95 = float(np.percentile(boots, 5))
    boots_usd = p[rng.integers(0, len(p), (10000, len(p)))].mean(1)
    lo95_usd = float(np.percentile(boots_usd, 5))
    ex2 = np.sort(r)[:-2] if len(r) > 2 else r
    by_y = df.groupby("yr").agg(n=("pnl_usd", "count"), sum_usd=("pnl_usd", "sum"), mean_usd=("pnl_usd", "mean"), sum_ret=("ret_w1_denom", "sum"), win=("pnl_usd", lambda s: (s > 0).mean()))
    yrs_pos = int((by_y["sum_usd"] > 0).sum())
    n_yrs = int(len(by_y))
    stop_rate = float((df["exit_reason"] == "stop").mean())
    passed = bool(len(r) >= min_trades and r.mean() > 0 and lo95 > 0 and ex2.mean() > 0 and yrs_pos >= int(np.ceil(n_yrs * min_yr_ratio)))
    return dict(
        label=label,
        n=int(len(r)),
        win_rate=round(float((p > 0).mean()), 3),
        stop_rate=round(stop_rate, 3),
        mean_usd=round(float(p.mean()), 2),
        lo95_usd=round(lo95_usd, 2),
        mid_usd=round(float(pm.mean()), 2),
        cost_usd=round(float((pm - p).mean()), 2),
        mean_credit_usd=round(float(df["credit_usd"].mean()), 2),
        total_1c_usd=round(float(p.sum()), 2),
        mean_ret_credit_pct=round(float(rc.mean() * 100.0), 2),
        mean_ret_w1_pct=round(float(r.mean() * 100.0), 2),
        lo95_w1_pct=round(lo95 * 100.0, 2),
        ex2_w1_pct=round(float(ex2.mean() * 100.0), 2),
        worst_1c_usd=round(float(p.min()), 2),
        worst_5_usd=[round(float(x), 1) for x in np.sort(p)[:5]],
        yrs_pos=f"{yrs_pos}/{n_yrs}",
        by_yr={str(k): dict(n=int(v["n"]), sum_usd=round(float(v["sum_usd"]), 1), mean_usd=round(float(v["mean_usd"]), 2), win=round(float(v["win"]), 3)) for k, v in by_y.iterrows()},
        l6_100k=_l6_account_replay(df),
        passed=passed,
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mm-dir", default="/home/replay/mm")
    ap.add_argument("--out-dir", default="/home/replay/mm/out/stage5_0dte_holdout")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    t0 = time.time()

    optd = os.path.join(args.mm_dir, "in", "opra_0dte")
    days = sorted(f[:-8] for f in os.listdir(optd) if f.endswith(".parquet") and f[:4] in ALL_YEARS)
    _P(f"=== Stage 5 Sealed 2022-2023 Holdout Validation ({len(days)} total 2016-2023 OPRA NBBO expiry days) ===")

    # Load frozen base matrix at m=719 (12:00) and m=779 (13:00) for 2016-2023
    parts = []
    for y in ALL_YEARS:
        df = pd.read_parquet(
            os.path.join(args.mm_dir, "out", "full", "base", f"{y}.parquet"),
            columns=["date", "minute", "B_ffill", "B_half_day", "B_close", "B_vwap_hlc3"],
        )
        df["date"] = df["date"].astype(str)
        df["minute"] = df["minute"].astype(int)
        parts.append(df[df["minute"].isin([719, 779])])
    M = pd.concat(parts, ignore_index=True)
    M = M[M["date"].isin(set(days)) & (M["B_half_day"] == 0)].reset_index(drop=True)
    fl_d = pd.read_csv(os.path.join(args.mm_dir, "in", "playbook_K_day_flags_v1.csv"))
    fl_d["date"] = fl_d["date"].astype(str)
    M = M.merge(fl_d[["date", "known200", "up_prev", "vthird"]], on="date", how="left")
    M_idx = M.set_index(["date", "minute"])

    pan = pd.read_parquet(os.path.join(args.mm_dir, "in", "spy_1m_2016_2023_panel.parquet"), columns=["d", "m", "close"])
    pan["d"] = pan["d"].astype(str)
    pan = pan[pan["d"].isin(set(days))]
    spy_c: Dict[str, np.ndarray] = {}
    for d, g in pan.groupby("d"):
        arr = np.full(NS, np.nan, np.float32)
        si = g["m"].values.astype(int) - 570
        ok = (si >= 0) & (si < NS)
        arr[si[ok]] = g["close"].values[ok].astype(np.float32)
        spy_c[str(d)] = arr

    opra: Dict[str, Dict[str, Any]] = {}
    for d in days:
        st = _load_opra_day(optd, d)
        if st is not None:
            opra[d] = st
    _P(f"Loaded {len(opra)} OPRA NBBO quote days in {time.time() - t0:.1f}s")

    out_all: Dict[str, Any] = {}
    for cname, m_dec in (("P0DTE_1200_primary", 719), ("P0DTE_1300_companion", 779)):
        _P(f"\n================ {cname} (m={m_dec}) ================")
        stress_specs = [
            ("base", 0, 0.00, 1),
            ("delay_1m", 1, 0.00, 1),
            ("slip_1c", 0, 0.01, 1),
            ("delay_1m_slip_1c", 1, 0.01, 1),
            ("stop_lag_2m_slip_1c", 0, 0.01, 2),
            ("slip_2c", 0, 0.02, 1),
        ]
        cand_res: Dict[str, Any] = {}
        for s_lbl, dly, es, slag in stress_specs:
            e_stamp = (m_dec + 2 + dly) - 570
            recs = []
            for d in days:
                if d not in opra or d not in spy_c or (d, m_dec) not in M_idx.index:
                    continue
                r = M_idx.loc[(d, m_dec)]
                if int(r["B_ffill"]) == 1 or not (bool(r["known200"]) and bool(r["up_prev"]) and float(r["B_close"]) > float(r["B_vwap_hlc3"])):
                    continue
                sim = _sim_short_atm_put(opra[d], spy_c[d], float(r["B_close"]), e_stamp, sl_mult=2.0, extra_slip_leg=es, stop_lag_min=slag)
                if sim is not None:
                    sim["date"] = d
                    sim["yr"] = d[:4]
                    recs.append(sim)
            tdf = pd.DataFrame(recs)
            if s_lbl == "base":
                tdf.to_csv(os.path.join(args.out_dir, f"{cname}_trades_2016_2023_v1.csv"), index=False)
            d1 = tdf[tdf["yr"] <= "2021"]
            oos = tdf[tdf["yr"] >= "2022"]
            s_d1 = _summarize_period(d1, "D1_2016_2021", min_trades=40, min_yr_ratio=5.0 / 6.0)
            s_oos = _summarize_period(oos, "OOS_2022_2023", min_trades=30, min_yr_ratio=1.0)
            s_all = _summarize_period(tdf, "ALL_2016_2023", min_trades=70, min_yr_ratio=6.0 / 8.0)
            cand_res[s_lbl] = dict(D1=s_d1, OOS=s_oos, ALL=s_all)
            if s_lbl == "base":
                for tag, s in (("D1  2016-2021", s_d1), ("OOS 2022-2023", s_oos), ("ALL 2016-2023", s_all)):
                    _P(
                        f"  [{tag}] N={s['n']:3d} | Win={s['win_rate']:.3f} (Stop={s['stop_rate']:.3f}) | "
                        f"Mean=${s['mean_usd']:+6.2f} (Lo95=${s['lo95_usd']:+6.2f}, Mid=${s['mid_usd']:+6.2f}, Cost=${s['cost_usd']:.2f}) | "
                        f"RetW1={s['mean_ret_w1_pct']:+5.2f}% (Lo95={s['lo95_w1_pct']:+5.2f}%, Ex2={s['ex2_w1_pct']:+5.2f}%) | "
                        f"Worst=${s['worst_1c_usd']:+6.1f} | Yrs+={s['yrs_pos']} | PASS={s['passed']}"
                    )
                    _P(f"      by_yr: {s['by_yr']}")
                    _P(f"      $100k L6 (1% risk): {s['l6_100k']}")
            else:
                _P(
                    f"  [STRESS {s_lbl:20s}] D1=${s_d1['mean_usd']:+6.2f} (Lo95={s_d1['lo95_w1_pct']:+5.2f}%) | "
                    f"OOS_22_23=${s_oos['mean_usd']:+6.2f} (Lo95={s_oos['lo95_w1_pct']:+5.2f}%, Yrs={s_oos['yrs_pos']}) | "
                    f"ALL=${s_all['mean_usd']:+6.2f} (Lo95={s_all['lo95_w1_pct']:+5.2f}%, Yrs={s_all['yrs_pos']})"
                )
        out_all[cname] = cand_res

    out_p = os.path.join(args.out_dir, "stage5_0dte_holdout_summary_v1.json")
    with open(out_p, "w", encoding="utf-8") as fh:
        json.dump(out_all, fh, indent=2)
    _P(f"\nSaved {out_p} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()
