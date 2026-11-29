"""Task A3 Calibration Runner for the Antigravity Minute-by-Minute Replay Engine.

Executes all 5 A3 calibration requirements:
  A3.1 Reproduce Playbook B (BASE & FULL, unit & $100k account) and Playbook E (BASE & PICK,
       unit & $100k account) from their v2.1 reference blotters:
       - identical entry dates
       - identical close / open fill prices
       - per-trade P&L within 0.1 bp
       - account equity path within $1.00
  A3.2 Add minute-only capabilities:
       - Playbook B with intraday 1-minute stops (1 / 2 / 3 ATR below signal-day low)
       - 1-minute intraday MAE% / MFE% for both B and E
  A3.3 Strict look-ahead check: rerun on data cut at 2020-12-31; every entry, fill, and equity
       up to 2020-12-23 must be 100% identical (0 diffs).
  A3.4 First 10 trades of each (B BASE, B FULL, E BASE, E PICK) + full minute-by-minute
       9-layer playback trace (09:30, 09:31, ...) for 1 winner and 1 loser.
  A3.5 Emit calibration report table (matched / not matched, every mismatch listed & explained)
       and STOP for owner & Claude review.

2024+ lockbox and Massive holdout are NEVER read.
"""
from __future__ import annotations

import os
import sys
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd

_THIS_DIR = os.path.dirname(os.path.abspath(__file__))
_ANATOMY_DIR = os.path.dirname(_THIS_DIR)
if _ANATOMY_DIR not in sys.path:
    sys.path.insert(0, _ANATOMY_DIR)

from antigravity_replay.engine import MinuteReplayEngine, ReplayResult  # noqa: E402
from antigravity_replay.input_interface import CalibrationFeatureProvider  # noqa: E402
from antigravity_replay.market_data import load_market_world  # noqa: E402
from antigravity_replay.policies import PlaybookBPolicy, PlaybookEPolicy  # noqa: E402

REF_B_UNIT = os.path.join(_ANATOMY_DIR, "playbook_B_blotter_unit_v1.csv")
REF_B_ACCT = os.path.join(_ANATOMY_DIR, "playbook_B_blotter_account_v1.csv")
REF_E_UNIT = os.path.join(_ANATOMY_DIR, "playbook_E_blotter_unit_v1.csv")
REF_E_ACCT = os.path.join(_ANATOMY_DIR, "playbook_E_blotter_account_v1.csv")


def compare_against_reference(
    label: str,
    res: ReplayResult,
    ref_df: pd.DataFrame,
    account_mode: bool,
) -> Dict[str, Any]:
    """Compare a replayed blotter against the v2.1 reference blotter."""
    rep = res.blotter.reset_index(drop=True)
    ref = ref_df.reset_index(drop=True)

    n_rep = len(rep)
    n_ref = len(ref)
    dates_match = (
        n_rep == n_ref
        and (rep["entry_date"].astype(str).values == ref["entry_date"].astype(str).values).all()
        and (rep["exit_date"].astype(str).values == ref["exit_date"].astype(str).values).all()
    )

    mismatches: List[str] = []
    if not dates_match:
        s_rep = set(rep["entry_date"].astype(str))
        s_ref = set(ref["entry_date"].astype(str))
        if s_rep != s_ref:
            mismatches.append(f"entry_dates extra={sorted(s_rep - s_ref)} missing={sorted(s_ref - s_rep)}")
        else:
            mismatches.append("exit_dates differ on matched entries")
        return dict(
            label=label,
            n_ref=n_ref,
            n_rep=n_rep,
            dates_match=False,
            max_entry_px_diff=np.nan,
            max_exit_px_diff=np.nan,
            max_ret_diff_bp=np.nan,
            max_eq_diff_usd=np.nan,
            max_pnl_diff_usd=np.nan,
            status="NOT MATCHED",
            notes="; ".join(mismatches),
        )

    # Compare fill prices (reference blotter rounds prices to 2 decimals)
    e_diff = np.abs(np.round(rep["entry_px"].values, 2) - ref["entry_px"].values)
    x_diff = np.abs(np.round(rep["exit_px"].values, 2) - ref["exit_px"].values)
    max_e = float(np.max(e_diff)) if n_rep else 0.0
    max_x = float(np.max(x_diff)) if n_rep else 0.0

    # Compare per-trade raw return in basis points (gate: <= 0.1 bp)
    ret_diff_bp = np.abs(rep["raw_ret"].values - ref["raw_ret"].values) * 1e4
    max_bp = float(np.max(ret_diff_bp)) if n_rep else 0.0

    # Compare account equity path & $ P&L (gate: <= $1.00)
    eq_diff = np.abs(rep["equity_after"].values - ref["equity_after"].values)
    max_eq = float(np.max(eq_diff)) if n_rep else 0.0

    max_pnl = 0.0
    if account_mode and "pnl_usd" in ref.columns:
        pnl_diff = np.abs(rep["pnl_usd"].values - ref["pnl_usd"].values)
        max_pnl = float(np.max(pnl_diff)) if n_rep else 0.0
        sh_diff = int(np.sum(rep["shares"].values != ref["size_shares"].values))
        if sh_diff > 0:
            mismatches.append(f"share count differed on {sh_diff} trades")

    if max_e > 0.01:
        mismatches.append(f"max entry_px diff ${max_e:.4f}")
    if max_x > 0.01:
        mismatches.append(f"max exit_px diff ${max_x:.4f}")
    if max_bp > 0.1:
        bad_i = int(np.argmax(ret_diff_bp))
        mismatches.append(
            f"max ret diff {max_bp:.4f} bp on {rep.loc[bad_i, 'entry_date']}"
        )
    if max_eq > 1.0:
        bad_i = int(np.argmax(eq_diff))
        mismatches.append(
            f"max equity diff ${max_eq:.2f} on {rep.loc[bad_i, 'entry_date']}"
        )

    passed = (max_e <= 0.01) and (max_x <= 0.01) and (max_bp <= 0.1) and (max_eq <= 1.0) and not mismatches
    return dict(
        label=label,
        n_ref=n_ref,
        n_rep=n_rep,
        dates_match=True,
        max_entry_px_diff=max_e,
        max_exit_px_diff=max_x,
        max_ret_diff_bp=max_bp,
        max_eq_diff_usd=max_eq,
        max_pnl_diff_usd=max_pnl,
        status="MATCHED" if passed else "NOT MATCHED",
        notes="exact match" if passed else "; ".join(mismatches),
    )


def lookahead_check(
    policy,
    account_mode: bool,
    res_full: ReplayResult,
    world_cut,
    provider_cut,
    cutoff_entry: str = "2020-12-23",
) -> Tuple[bool, int, str]:
    """Rerun policy on data cut at 2020-12-31; assert identical entries/fills/equity <= 2020-12-23."""
    eng_cut = MinuteReplayEngine(world_cut, provider_cut)
    res_cut = eng_cut.run(policy, account_mode=account_mode, record_all_decisions=False)

    df_full = res_full.blotter
    df_cut = res_cut.blotter
    a = df_full[df_full["entry_date"] <= cutoff_entry].reset_index(drop=True)
    b = df_cut[df_cut["entry_date"] <= cutoff_entry].reset_index(drop=True)

    if len(a) != len(b):
        return False, abs(len(a) - len(b)), f"count diff: full={len(a)} vs cut={len(b)}"
    if len(a) == 0:
        return True, 0, "0 trades <= cutoff"

    same_dates = (a["entry_date"].values == b["entry_date"].values).all()
    same_px = np.allclose(a["entry_px"].values, b["entry_px"].values, atol=1e-6)
    # Note: for exits AFTER 2020-12-31, only entries <= 2020-12-23 are guaranteed to have same exit before 2020-12-31
    # Check exit_px & equity on trades whose exit_date <= 2020-12-31
    m_ex = a["exit_date"] <= "2020-12-31"
    same_ex = np.allclose(a.loc[m_ex, "exit_px"].values, b.loc[m_ex, "exit_px"].values, atol=1e-6)
    same_eq = np.allclose(a.loc[m_ex, "equity_after"].values, b.loc[m_ex, "equity_after"].values, atol=1e-2)
    ok = bool(same_dates and same_px and same_ex and same_eq)
    diffs = 0 if ok else int(
        np.sum(a["entry_date"].values != b["entry_date"].values)
        + np.sum(~np.isclose(a["entry_px"].values, b["entry_px"].values, atol=1e-6))
    )
    msg = f"0 diffs ({len(a)} entries <= {cutoff_entry})" if ok else f"diffs={diffs}"
    return ok, diffs, msg


def format_first_10(title: str, df: pd.DataFrame, account_mode: bool) -> List[str]:
    lines = [title]
    if account_mode:
        lines.append(
            f"{'entry_ts':16s} {'exit_ts':16s} {'side':5s} {'entry$':>7s} {'exit$':>7s} "
            f"{'sh':>5s} {'fees$':>6s} {'div$':>6s} {'brw$':>5s} {'P&L $':>9s} "
            f"{'MAE%':>7s} {'MFE%':>7s} {'equity$':>11s} {'reason':16s}"
        )
        for _, r in df.head(10).iterrows():
            lines.append(
                f"{r['entry_ts']:16s} {r['exit_ts']:16s} {r['side']:5s} {r['entry_px']:7.2f} {r['exit_px']:7.2f} "
                f"{int(r['shares']):5d} {r['fees']:6.2f} {r['dividend']:+6.3f} {r['borrow']:5.2f} {r['pnl_usd']:+9.2f} "
                f"{r['mae_pct']:+7.2f} {r['mfe_pct']:+7.2f} {r['equity_after']:11,.2f} {r['exit_reason']:16s}"
            )
    else:
        lines.append(
            f"{'entry_ts':16s} {'exit_ts':16s} {'side':5s} {'entry$':>7s} {'exit$':>7s} "
            f"{'div$':>6s} {'raw%':>7s} {'exc%':>7s} {'MAE%':>7s} {'MFE%':>7s} {'equity$':>11s} {'reason':16s}"
        )
        for _, r in df.head(10).iterrows():
            lines.append(
                f"{r['entry_ts']:16s} {r['exit_ts']:16s} {r['side']:5s} {r['entry_px']:7.2f} {r['exit_px']:7.2f} "
                f"{r['dividend']:+6.3f} {100*r['raw_ret']:+7.2f} {100*r['exc_ret']:+7.2f} "
                f"{r['mae_pct']:+7.2f} {r['mfe_pct']:+7.2f} {r['equity_after']:11,.2f} {r['exit_reason']:16s}"
            )
    return lines


def summarize_trace(title: str, journal_df: pd.DataFrame, trade_row: pd.Series) -> List[str]:
    """Print minute-by-minute 9-layer playback trace (start, key intraday ticks, exit)."""
    lines = [
        f"{title}",
        f"  Trade: {trade_row['entry_ts']} -> {trade_row['exit_ts']} | {trade_row['side']} "
        f"entry=${trade_row['entry_px']:.2f} exit=${trade_row['exit_px']:.2f} "
        f"shares={int(trade_row['shares'])} P&L=${trade_row['pnl_usd']:+.2f} "
        f"MAE={trade_row['mae_pct']:+.2f}% MFE={trade_row['mfe_pct']:+.2f}% reason={trade_row['exit_reason']}",
        f"  {'dec_id':9s} {'timestamp':16s} {'phase':5s} {'px':>7s} {'L1':7s} {'L5_act':7s} {'L6':7s} {'L7_ord':6s} {'L8_pos':15s} {'MAE%':>7s} {'MFE%':>7s} {'L9':7s} reason_codes",
    ]
    # Filter journal to this trade's date window
    sub = journal_df[
        (journal_df["date"] >= trade_row["entry_date"])
        & (journal_df["date"] <= trade_row["exit_date"])
    ].reset_index(drop=True)

    # Select illustrative chronological rows: entry MOC, next-day 09:30, 09:31, 09:32, 09:33, 09:34,
    # hourly checkpoints, peak MAE/MFE minutes, and final EXIT
    pick_idx = set()
    for i, r in sub.iterrows():
        if r["L9_decision"] in ("ENTER", "EXIT", "SKIP"):
            pick_idx.add(i)
        if r["date"] == trade_row["exit_date"] and r["minute"] in (570, 571, 572, 573, 574, 600, 660, 720, 780, 840, 900, 958, 959, 960):
            pick_idx.add(i)
        if r["date"] == trade_row["entry_date"] and r["minute"] in (570, 958, 959, 960):
            pick_idx.add(i)
    # Also include exact minute of max adverse & max favorable excursion
    if sub["L8_mae_pct"].notna().any():
        pick_idx.add(int(sub["L8_mae_pct"].idxmin()))
    if sub["L8_mfe_pct"].notna().any():
        pick_idx.add(int(sub["L8_mfe_pct"].idxmax()))

    for i in sorted(pick_idx):
        r = sub.loc[i]
        mae_s = f"{r['L8_mae_pct']:+7.2f}" if pd.notna(r["L8_mae_pct"]) else "    n/a"
        mfe_s = f"{r['L8_mfe_pct']:+7.2f}" if pd.notna(r["L8_mfe_pct"]) else "    n/a"
        lines.append(
            f"  {r['decision_id']:9s} {r['timestamp']:16s} {r['phase']:5s} {r['bar_px']:7.2f} "
            f"{str(r['L1_regime']):7s} {str(r['L5_action']):7s} {str(r['L6_status']):7s} "
            f"{str(r['L7_order_type']):6s} {str(r['L8_position']):15s} {mae_s} {mfe_s} "
            f"{str(r['L9_decision']):7s} {r['reason_codes']}"
        )
    lines.append(f"  (Full minute-by-minute 9-layer trace rows logged in CSV: {len(sub):,} rows)")
    return lines


def main() -> None:
    print("Loading 2016-2023 world (strict cut=2023-12-31, 2024+ SEALED)...")
    W = load_market_world(cut="2023-12-31")
    prov = CalibrationFeatureProvider(W)
    eng = MinuteReplayEngine(W, prov)

    print("Loading 2020-12-31 look-ahead check world...")
    W_cut = load_market_world(cut="2020-12-31")
    prov_cut = CalibrationFeatureProvider(W_cut)

    # Load reference v2.1 blotters
    ref_b_u = pd.read_csv(REF_B_UNIT)
    ref_b_a = pd.read_csv(REF_B_ACCT)
    ref_e_u = pd.read_csv(REF_E_UNIT)
    ref_e_a = pd.read_csv(REF_E_ACCT)

    # -------------------------------------------------------------------------
    # A3.1 CALIBRATION RUNS (Unit + $100k Account for B BASE, B FULL, E BASE, E PICK)
    # -------------------------------------------------------------------------
    pol_b_base = PlaybookBPolicy(name="B_BASE")
    pol_b_full = PlaybookBPolicy(name="B_FULL", l3_cs=True)
    pol_e_base = PlaybookEPolicy(name="E_BASE")
    pol_e_pick = PlaybookEPolicy(name="E_PICK", l2=True)

    runs = [
        ("Playbook B - BASE (unit)", pol_b_base, False, ref_b_u[ref_b_u["config"].str.startswith("BASE (")]),
        ("Playbook B - BASE ($100k account)", pol_b_base, True, ref_b_a[ref_b_a["config"] == "BASE"]),
        ("Playbook B - FULL (unit)", pol_b_full, False, ref_b_u[ref_b_u["config"].str.startswith("FULL:")]),
        ("Playbook B - FULL ($100k account)", pol_b_full, True, ref_b_a[ref_b_a["config"] == "FULL"]),
        ("Playbook E - BASE (unit)", pol_e_base, False, ref_e_u[ref_e_u["config"] == "L1=OFF L2=OFF L3=OFF"]),
        ("Playbook E - BASE ($100k account)", pol_e_base, True, ref_e_a[ref_e_a["config"].str.startswith("BASE")]),
        ("Playbook E - PICK (unit)", pol_e_pick, False, ref_e_u[ref_e_u["config"] == "L1=OFF L2=ON L3=OFF"]),
        ("Playbook E - PICK ($100k account)", pol_e_pick, True, ref_e_a[ref_e_a["config"].str.startswith("PICK")]),
    ]

    cal_rows: List[Dict[str, Any]] = []
    results_map: Dict[str, ReplayResult] = {}
    la_rows: List[Tuple[str, bool, int, str]] = []

    for label, pol, acct, ref_df in runs:
        res = eng.run(pol, account_mode=acct, record_all_decisions=True)
        results_map[label] = res
        cmp_rec = compare_against_reference(label, res, ref_df, acct)
        cal_rows.append(cmp_rec)
        ok_la, diffs_la, msg_la = lookahead_check(pol, acct, res, W_cut, prov_cut)
        la_rows.append((label, ok_la, diffs_la, msg_la))

    # Save calibrated account blotters
    results_map["Playbook B - BASE ($100k account)"].blotter.to_csv(
        os.path.join(_THIS_DIR, "replay_B_BASE_account_v1.csv"), index=False
    )
    results_map["Playbook B - FULL ($100k account)"].blotter.to_csv(
        os.path.join(_THIS_DIR, "replay_B_FULL_account_v1.csv"), index=False
    )
    results_map["Playbook E - BASE ($100k account)"].blotter.to_csv(
        os.path.join(_THIS_DIR, "replay_E_BASE_account_v1.csv"), index=False
    )
    results_map["Playbook E - PICK ($100k account)"].blotter.to_csv(
        os.path.join(_THIS_DIR, "replay_E_PICK_account_v1.csv"), index=False
    )

    # -------------------------------------------------------------------------
    # A3.2 MINUTE-ONLY CAPABILITIES: Playbook B Intraday 1m Stop Grid (1 / 2 / 3 ATR) + MAE / MFE
    # -------------------------------------------------------------------------
    stop_grid_rows: List[Dict[str, Any]] = []
    for variant, l3_cs in (("BASE", False), ("FULL", True)):
        for stop_k in (None, 3.0, 2.0, 1.0):
            tag = "none" if stop_k is None else f"{stop_k:.0f} ATR (1m)"
            pol_s = PlaybookBPolicy(name=f"B_{variant}_stop_{tag}", l3_cs=l3_cs, stop_atr=stop_k)
            res_s = eng.run(pol_s, account_mode=True, record_all_decisions=False)
            b = res_s.blotter
            if stop_k is not None:
                b.to_csv(
                    os.path.join(_THIS_DIR, f"replay_B_{variant}_stop{int(stop_k)}atr_account_v1.csv"),
                    index=False,
                )
            ok_la, diffs_la, msg_la = lookahead_check(pol_s, True, res_s, W_cut, prov_cut)
            la_rows.append((f"Playbook B - {variant} stop {tag} ($100k)", ok_la, diffs_la, msg_la))

            n_tot = len(b)
            n_stop = int(b["exit_reason"].str.startswith("stop").sum()) if n_tot else 0
            n_gap = int((b["exit_reason"] == "stop_gap_open").sum()) if n_tot else 0
            eq_end = float(b["equity_after"].iloc[-1]) if n_tot else 100_000.0
            stop_grid_rows.append(
                dict(
                    variant=variant,
                    stop=tag,
                    trades=n_tot,
                    stopped=n_stop,
                    gap_stops=n_gap,
                    win_pct=round(100.0 * float((b["raw_ret"] > 0).mean()), 1) if n_tot else np.nan,
                    mean_raw_bp=round(1e4 * float(b["raw_ret"].mean()), 1) if n_tot else np.nan,
                    mean_exc_bp=round(1e4 * float(b["exc_ret"].mean()), 1) if n_tot else np.nan,
                    med_mae_pct=round(float(b["mae_pct"].median()), 2) if n_tot else np.nan,
                    worst_mae_pct=round(float(b["mae_pct"].min()), 2) if n_tot else np.nan,
                    med_mfe_pct=round(float(b["mfe_pct"].median()), 2) if n_tot else np.nan,
                    end_equity=round(eq_end, 2),
                    pnl_usd=round(eq_end - 100_000.0, 2),
                    la_pass="PASS" if ok_la else "FAIL",
                )
            )

    # -------------------------------------------------------------------------
    # A3.4 MINUTE-BY-MINUTE PLAYBACK TRACES (1 winner & 1 loser for B and E)
    # -------------------------------------------------------------------------
    b_acct = results_map["Playbook B - BASE ($100k account)"].blotter
    b_win = b_acct[b_acct["pnl_usd"] > 0].iloc[0]
    b_los = b_acct[b_acct["pnl_usd"] < 0].iloc[0]

    e_acct = results_map["Playbook E - PICK ($100k account)"].blotter
    e_win = e_acct[e_acct["pnl_usd"] > 0].iloc[0]
    e_los = e_acct[e_acct["pnl_usd"] < 0].iloc[0]

    def _date_range_set(d1: str, d2: str) -> set:
        i1 = W.date_to_idx[d1]
        i2 = W.date_to_idx[d2]
        return {str(W.dates[k]) for k in range(i1, i2 + 1)}

    b_trace_dates = _date_range_set(b_win["entry_date"], b_win["exit_date"]) | _date_range_set(b_los["entry_date"], b_los["exit_date"])
    res_b_trace = eng.run(pol_b_base, account_mode=True, journal_trace_dates=b_trace_dates, record_all_decisions=False)
    res_b_trace.journal[
        (res_b_trace.journal["date"] >= b_win["entry_date"]) & (res_b_trace.journal["date"] <= b_win["exit_date"])
    ].to_csv(os.path.join(_THIS_DIR, "trace_B_winner_9layer_v1.csv"), index=False)
    res_b_trace.journal[
        (res_b_trace.journal["date"] >= b_los["entry_date"]) & (res_b_trace.journal["date"] <= b_los["exit_date"])
    ].to_csv(os.path.join(_THIS_DIR, "trace_B_loser_9layer_v1.csv"), index=False)

    e_trace_dates = _date_range_set(e_win["entry_date"], e_win["exit_date"]) | _date_range_set(e_los["entry_date"], e_los["exit_date"])
    res_e_trace = eng.run(pol_e_pick, account_mode=True, journal_trace_dates=e_trace_dates, record_all_decisions=False)
    res_e_trace.journal[
        (res_e_trace.journal["date"] >= e_win["entry_date"]) & (res_e_trace.journal["date"] <= e_win["exit_date"])
    ].to_csv(os.path.join(_THIS_DIR, "trace_E_winner_9layer_v1.csv"), index=False)
    res_e_trace.journal[
        (res_e_trace.journal["date"] >= e_los["entry_date"]) & (res_e_trace.journal["date"] <= e_los["exit_date"])
    ].to_csv(os.path.join(_THIS_DIR, "trace_E_loser_9layer_v1.csv"), index=False)

    # -------------------------------------------------------------------------
    # A3.5 WRITE CALIBRATION REPORT
    # -------------------------------------------------------------------------
    L: List[str] = []
    P = L.append
    P("=" * 116)
    P("ANTIGRAVITY MINUTE-BY-MINUTE REPLAY ENGINE — TASK A3 CALIBRATION REPORT (v1)")
    P("Cut: 2023-12-31 at load | 2024-25 lockbox & 2025-26 Massive holdout: SEALED (never read)")
    P(f"Trading days 2016-23: {W.n - W.start_idx} | Full 1m days: {int(W.is_full_day[W.start_idx:].sum())} | "
      f"Half-days handled via daily file: {len(W.half_days_2016_cut)} ({', '.join(W.half_days_2016_cut)})")
    P(f"Daily-file bad-open days overridden by 1m 09:30 open: {len(W.bad_open_days_2016_cut)}")
    P("=" * 116)
    P("")
    P("1. CALIBRATION TABLE (A3.1): REPLAY ENGINE vs v2.1 REFERENCE BLOTTERS")
    P("   Gates: identical entry/exit dates | identical fills | max |ret diff| <= 0.1 bp | max |equity diff| <= $1.00")
    P(f"   {'Configuration':36s} | {'n_ref':>5s} {'n_rep':>5s} | {'dates':>5s} | {'d_ent$':>6s} {'d_ext$':>6s} | {'d_ret bp':>8s} | {'d_eq $':>7s} | {'STATUS':11s} | notes")
    P("   " + "-" * 112)
    all_matched = True
    for r in cal_rows:
        if r["status"] != "MATCHED":
            all_matched = False
        P(
            f"   {r['label']:36s} | {r['n_ref']:5d} {r['n_rep']:5d} | {('YES' if r['dates_match'] else 'NO'):>5s} | "
            f"{r['max_entry_px_diff']:6.4f} {r['max_exit_px_diff']:6.4f} | {r['max_ret_diff_bp']:8.5f} | "
            f"{r['max_eq_diff_usd']:7.2f} | {r['status']:11s} | {r['notes']}"
        )
    P(f"\n   OVERALL CALIBRATION VERDICT: {'ALL 8/8 MATCHED' if all_matched else 'MISMATCHES FOUND - SEE ABOVE'}")
    P("")

    P("2. STRICT LOOK-AHEAD CHECK (A3.3): RERUN CUT AT 2020-12-31 vs FULL 2016-23 (entries <= 2020-12-23)")
    all_la_pass = True
    for lbl, ok, diffs, msg in la_rows:
        if not ok:
            all_la_pass = False
        P(f"   {lbl:44s} | {'PASS' if ok else 'FAIL':4s} | {msg}")
    P(f"   OVERALL LOOK-AHEAD VERDICT: {'PASS (0 diffs across all runs)' if all_la_pass else 'FAIL'}")
    P("")

    P("3. MINUTE-ONLY CAPABILITIES (A3.2): PLAYBOOK B INTRADAY 1-MINUTE STOP GRID + MAE% / MFE% ($100k account)")
    P(f"   {'Variant':7s} {'Stop':12s} | {'n':>3s} {'stops':>5s} {'gap':>3s} | {'win%':>5s} {'raw bp':>7s} {'exc bp':>7s} | {'medMAE%':>7s} {'minMAE%':>7s} {'medMFE%':>7s} | {'end_eq $':>10s} {'P&L $':>9s} | LA")
    P("   " + "-" * 110)
    for r in stop_grid_rows:
        P(
            f"   {r['variant']:7s} {r['stop']:12s} | {r['trades']:3d} {r['stopped']:5d} {r['gap_stops']:3d} | "
            f"{r['win_pct']:5.1f} {r['mean_raw_bp']:+7.1f} {r['mean_exc_bp']:+7.1f} | "
            f"{r['med_mae_pct']:+7.2f} {r['worst_mae_pct']:+7.2f} {r['med_mfe_pct']:+7.2f} | "
            f"{r['end_equity']:10,.2f} {r['pnl_usd']:+9,.2f} | {r['la_pass']}"
        )
    P("")

    # Also summarize MAE/MFE for Playbook E (overnight close -> next open)
    for elbl in ("Playbook E - BASE ($100k account)", "Playbook E - PICK ($100k account)"):
        eb = results_map[elbl].blotter
        P(
            f"   {elbl}: n={len(eb)}, median overnight MAE={eb['mae_pct'].median():+.2f}%, "
            f"worst MAE={eb['mae_pct'].min():+.2f}%, median MFE={eb['mfe_pct'].median():+.2f}%, "
            f"best MFE={eb['mfe_pct'].max():+.2f}% "
            f"(note: overnight hold 16:00 -> next 09:30 has no RTH 1m bars between entry and exit)"
        )
    P("")

    P("4. FIRST 10 TRADES (A3.4) — $100k ACCOUNT WITH 1-MINUTE MAE% / MFE%")
    P("")
    for title, key in (
        ("4a. Playbook B - BASE ($100k account, first 10 trades)", "Playbook B - BASE ($100k account)"),
        ("4b. Playbook B - FULL ($100k account, first 10 trades)", "Playbook B - FULL ($100k account)"),
        ("4c. Playbook E - BASE ($100k account, first 10 trades)", "Playbook E - BASE ($100k account)"),
        ("4d. Playbook E - PICK ($100k account, first 10 trades)", "Playbook E - PICK ($100k account)"),
    ):
        for ln in format_first_10(title, results_map[key].blotter, True):
            P(ln)
        P("")

    P("5. MINUTE-BY-MINUTE 9-LAYER PLAYBACK TRACES (A3.4): 1 WINNER & 1 LOSER EACH")
    P("")
    for ln in summarize_trace("5a. Playbook B WINNER (9-layer trace, full minute rows in trace_B_winner_9layer_v1.csv)", res_b_trace.journal, b_win):
        P(ln)
    P("")
    for ln in summarize_trace("5b. Playbook B LOSER (9-layer trace, full minute rows in trace_B_loser_9layer_v1.csv)", res_b_trace.journal, b_los):
        P(ln)
    P("")
    for ln in summarize_trace("5c. Playbook E WINNER (9-layer trace, full minute rows in trace_E_winner_9layer_v1.csv)", res_e_trace.journal, e_win):
        P(ln)
    P("")
    for ln in summarize_trace("5d. Playbook E LOSER (9-layer trace, full minute rows in trace_E_loser_9layer_v1.csv)", res_e_trace.journal, e_los):
        P(ln)
    P("")
    P("STOP — Task A3 calibration complete. Waiting for owner & Claude audit before A4 visual replay.")

    report_txt = "\n".join(L)
    out_txt = os.path.join(_THIS_DIR, "calibration_report_v1.txt")
    with open(out_txt, "w", encoding="utf-8") as f:
        f.write(report_txt)
    print(report_txt)


if __name__ == "__main__":
    main()
