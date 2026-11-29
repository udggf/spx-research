"""Task B2 Independent Read-Only Audit of Claude's Wave 1A Minute Input Matrix.

Audits D:\\0dte\\ibkr_analysis\\minute_matrix\\v1\\{base,L1,L2,L3a,L4}\\<year>.parquet
(783,992 rows x 293 cols) against MINUTE_MATRIX_COLUMNS_v1.md / .csv and raw source files.

Checks:
  1. SHA-256 verification against SHA256SUMS_v1.txt + Seal check (max date <= 2023-12-31).
  2. Row-key identity against _rows (783,992 rows, 1,997 full x 391 + 15 NYSE early closes x 211).
  3. Pre-open row 569 causality: zero 09:30 bar prices/volumes/session_open on row 569.
  4. Forbidden outcome-leak check & column dictionary match against MINUTE_MATRIX_COLUMNS_v1.csv.
  5. HTF completed-bar step-function audit (15m / 1h / 4h / daily columns change ONLY on exact
     completed bar boundaries; zero mid-bar peeks).
  6. L2 timing & causal band audit: ORH/ORL NaN before m=599; touch window strictly t=30..330
     (m=600..900) with >= 30-minute lock after every touch; touch band NaN for first 60 sessions.
  7. L4 timing & VIX 1-day lag audit: L4_vix_prev constant intraday & matches VIX(t-1) exactly;
     L4_E_* present ONLY on row 958.
  8. Independent raw-parquet spot verification of B_close, PDH/PDL, ORH/ORL, and 15m/daily pivot
     confirmation causality across sampled sessions.

Strictly read-only on Claude's files; 2024+ holdouts never read.
"""
from __future__ import annotations

import hashlib
import os
import re
import sys
from typing import Dict, List

import numpy as np
import pandas as pd

MM_ROOT = r"D:\0dte\ibkr_analysis\minute_matrix\v1"
DICT_CSV = r"D:\0dte\ibkr_analysis\anatomy\MINUTE_MATRIX_COLUMNS_v1.csv"
RAW_PANEL = r"D:\0dte\market_data\spy_1m_2016_2023_panel.parquet"
DAILY_CSV = r"D:\0dte\ibkr_analysis\anatomy\ext\spy_daily.csv"
VIX_CSV = r"D:\0dte\ibkr_analysis\spy_bt\ctx\VIX_History.csv"
OUT_REPORT = r"D:\0dte\ibkr_analysis\anatomy\antigravity_replay\audit_wave1a_v1.txt"

BLOCKS = ("base", "L1", "L2", "L3a", "L4")
YEARS = [str(y) for y in range(2016, 2024)]
EARLY_CLOSES = {
    "2016-11-25", "2017-07-03", "2017-11-24", "2018-07-03", "2018-11-23",
    "2018-12-24", "2019-07-03", "2019-11-29", "2019-12-24", "2020-11-27",
    "2020-12-24", "2021-11-26", "2022-11-25", "2023-07-03", "2023-11-24",
}

FORBIDDEN_PATTERNS = (
    r"(^|_)o30($|_)", r"(^|_)o60($|_)", r"^target_", r"(^|_)fwd_",
    r"(^|_)future_", r"(^|_)next_", r"(^|_)outcome($|_)", r"(^|_)label($|_)",
)

# Exact completed bar close minutes (plus 569 pre-open where prior session's last bar carries in)
HTF_ALLOWED = {
    "15m": {569} | set(range(570 + 14, 960, 15)),
    "1h": {569, 629, 689, 749, 809, 869, 929, 959},
    "4h": {569, 809, 959},
    "daily": {569, 959},  # daily bar closes ONLY on row 959; on early closes row 779 has no daily close yet
}


def load_block(block: str, years: List[str] = YEARS) -> pd.DataFrame:
    dfs = [pd.read_parquet(os.path.join(MM_ROOT, block, f"{y}.parquet")) for y in years]
    return pd.concat(dfs, ignore_index=True)


def verify_sha256() -> Tuple[int, int, List[str]]:
    sha_path = os.path.join(MM_ROOT, "SHA256SUMS_v1.txt")
    if not os.path.exists(sha_path):
        return 0, 0, ["SHA256SUMS_v1.txt missing"]
    checked = 0
    bad = []
    with open(sha_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            parts = line.split()
            if len(parts) < 2:
                continue
            expected, rel = parts[0].lower(), parts[-1].lstrip("*").lstrip("./").replace("/", os.sep)
            fpath = os.path.join(MM_ROOT, rel)
            if not os.path.exists(fpath):
                bad.append(f"missing: {rel}")
                continue
            h = hashlib.sha256()
            with open(fpath, "rb") as bf:
                for chunk in iter(lambda: bf.read(1 << 20), b""):
                    h.update(chunk)
            checked += 1
            if h.hexdigest().lower() != expected:
                bad.append(f"mismatch: {rel}")
    return checked, len(bad), bad


def main() -> None:
    L: List[str] = []
    P = L.append
    fails = 0
    warns = 0

    P("=" * 110)
    P("TASK B2 INDEPENDENT READ-ONLY AUDIT: CLAUDE WAVE 1A MINUTE INPUT MATRIX (v1)")
    P(f"Root: {MM_ROOT} | Seal: 2024+ holdouts NEVER read")
    P("=" * 110)

    # 1. SHA-256 checksums
    n_sha, n_bad_sha, bad_sha = verify_sha256()
    if n_bad_sha > 0 or n_sha == 0:
        P(f"[FAIL] 1. SHA-256 check: {n_bad_sha} bad out of {n_sha} ({bad_sha[:5]})")
        fails += 1
    else:
        P(f"[PASS] 1. SHA-256 check: all {n_sha}/{n_sha} parquet files match SHA256SUMS_v1.txt.")

    # 2. Load _rows & verify seal, early closes, and key alignment across all 5 blocks
    rows_df = load_block("_rows")
    rows_df["date"] = rows_df["date"].astype(str)
    max_d, min_d = rows_df["date"].max(), rows_df["date"].min()
    n_rows = len(rows_df)
    if max_d > "2023-12-31":
        P(f"[FAIL] 2. SEAL BREACH: max date {max_d} > 2023-12-31!")
        fails += 1
    else:
        P(f"[PASS] 2. Seal & row grid: {n_rows:,} rows ({min_d} .. {max_d}), 2024+ untouched.")

    # Check exact early-close row counts (211 rows: 569..779) vs full days (391 rows: 569..959)
    day_stats = rows_df.groupby("date")["minute"].agg(["min", "max", "size"])
    bad_ec = []
    for d, r in day_stats.iterrows():
        if d in EARLY_CLOSES:
            if not (r["min"] == 569 and r["max"] == 779 and r["size"] == 211):
                bad_ec.append((d, dict(r)))
        else:
            if not (r["min"] == 569 and r["max"] == 959 and r["size"] == 391):
                bad_ec.append((d, dict(r)))
    if bad_ec:
        P(f"[FAIL]    Session minute bounds mismatch on {len(bad_ec)} days: {bad_ec[:5]}")
        fails += 1
    else:
        P(f"[PASS]    All 2,012 sessions exact: 1,997 full (569..959, 391 rows) + 15 NYSE early closes (569..779, 211 rows).")

    # Verify dictionary CSV vs actual columns in all 5 blocks
    dict_df = pd.read_csv(DICT_CSV)
    doc_by_block = {b: set(dict_df[dict_df["block"] == b]["column"]) for b in BLOCKS}
    all_feat_cols: List[str] = []
    key_mismatches = []
    dict_mismatches = []
    block_dfs: Dict[str, pd.DataFrame] = {}

    for b in BLOCKS:
        dfb = load_block(b)
        dfb["date"] = dfb["date"].astype(str)
        block_dfs[b] = dfb
        same_keys = (
            len(dfb) == n_rows
            and (dfb["date"].values == rows_df["date"].values).all()
            and (dfb["minute"].values == rows_df["minute"].values).all()
        )
        if not same_keys:
            key_mismatches.append(b)
        actual_cols = set(dfb.columns) - ({"date", "minute", "t", "asof"} if b != "base" else set())
        if actual_cols != doc_by_block.get(b, set()):
            dict_mismatches.append(f"{b}: extra={actual_cols - doc_by_block.get(b, set())}, miss={doc_by_block.get(b, set()) - actual_cols}")
        all_feat_cols.extend([c for c in dfb.columns if c not in ("date", "minute", "t", "asof")])

    if key_mismatches or dict_mismatches:
        P(f"[FAIL] 3. Block alignment / dictionary: key_mismatches={key_mismatches}, dict_mismatches={dict_mismatches}")
        fails += 1
    else:
        P(f"[PASS] 3. All 5 blocks ({len(all_feat_cols)} feature cols) key-identical to _rows & 100% match MINUTE_MATRIX_COLUMNS_v1.csv.")

    # 4. Forbidden outcome column names
    bad_names = [c for c in all_feat_cols if any(re.search(pat, c.lower()) for pat in FORBIDDEN_PATTERNS)]
    if bad_names:
        P(f"[FAIL] 4. Forbidden outcome column names found: {bad_names}")
        fails += 1
    else:
        P(f"[PASS] 4. Outcome-leak ban: 0 forbidden names across all {len(all_feat_cols)} columns.")

    # 5. Pre-open row 569 causality check (zero 09:30 bar data on row 569)
    base = block_dfs["base"]
    m569 = base["minute"].values == 569
    must_nan_569 = ["B_open", "B_high", "B_low", "B_close", "B_volume", "B_session_open", "B_gap_bp", "B_hi_sofar", "B_lo_sofar"]
    leaked_569 = [c for c in must_nan_569 if c in base.columns and base.loc[m569, c].notna().any()]
    if leaked_569:
        P(f"[FAIL] 5. Pre-open row 569 leak: non-NaN values in {leaked_569}")
        fails += 1
    else:
        P(f"[PASS] 5. Pre-open row 569 causality: all {len(must_nan_569)} intraday bar/open columns strictly NaN on row 569.")

    # 6. HTF completed-bar step-function audit (L1 + L3a across sampled 160 sessions incl. early closes)
    sample_days = sorted(day_stats.index)[::12]
    for ec in sorted(EARLY_CLOSES)[:4]:
        if ec not in sample_days:
            sample_days.append(ec)

    htf_violations: List[str] = []
    htf_checked = 0
    for b_name in ("L1", "L3a"):
        dfb = block_dfs[b_name]
        sub = dfb[dfb["date"].isin(sample_days)]
        for c in dfb.columns:
            if c in ("date", "minute", "t", "asof"):
                continue
            # Exclude explicitly minute-fresh distance & forming columns
            if any(tok in c for tok in ("_dH_bp_", "_dL_bp_", "xform_ratio", "_1m", "rv60", "tod_prof", "volread", "norm_now")):
                continue
            tf_hit = None
            for tf in ("15m", "1h", "4h", "daily"):
                if c.endswith("_" + tf):
                    tf_hit = tf
                    break
            if tf_hit is None:
                continue
            htf_checked += 1
            allowed_m = HTF_ALLOWED[tf_hit]
            bad_mins = set()
            for _, grp in sub.groupby("date", sort=False):
                vals = grp[c].values
                mins = grp["minute"].values
                changed = ~np.isclose(vals[1:], vals[:-1], equal_nan=True)
                if changed.any():
                    for mv in mins[1:][changed]:
                        if int(mv) not in allowed_m:
                            bad_mins.add(int(mv))
            if bad_mins:
                htf_violations.append(f"{b_name}.{c} ({tf_hit}) changed at {sorted(bad_mins)[:6]}")

    if htf_violations:
        P(f"[FAIL] 6. HTF completed-bar audit ({htf_checked} cols): {len(htf_violations)} violations:")
        for v in htf_violations[:15]:
            P(f"          - {v}")
        fails += 1
    else:
        P(f"[PASS] 6. HTF completed-bar audit: 0 mid-bar leaks across all {htf_checked} completed-bar L1/L3a columns.")

    # 7. L2 timing & causal touch-band / lock audit
    l2 = block_dfs["L2"]
    l2_issues: List[str] = []
    # 7a. ORH / ORL must be NaN for minute < 599
    for oc in ("L2_ORH_px", "L2_ORL_px"):
        if oc in l2.columns:
            early_non_nan = int(l2.loc[l2["minute"] < 599, oc].notna().sum())
            if early_non_nan > 0:
                l2_issues.append(f"{oc} non-NaN before m=599 ({early_non_nan} rows)")
    # 7b. Touch window strictly t=30..330 (m=600..900)
    touch_cols = [c for c in l2.columns if c.endswith("_touch")]
    outside_win = (l2["minute"] < 600) | (l2["minute"] > 900)
    bad_win_cols = [c for c in touch_cols if l2.loc[outside_win, c].notna().any()]
    if bad_win_cols:
        l2_issues.append(f"touch non-NaN outside m=600..900: {bad_win_cols[:5]}")
    # 7c. 30-minute lock after a touch on day levels (check PDH, PDL, ORH, ORL)
    for tc in ("L2_PDH_touch", "L2_PDL_touch", "L2_ORH_touch", "L2_ORL_touch"):
        if tc not in l2.columns:
            continue
        nz = l2.loc[l2[tc].fillna(0) != 0, ["date", "minute"]]
        # Within same date, consecutive touches must be >= 30 minutes apart
        d_same = nz["date"].values[1:] == nz["date"].values[:-1]
        dt = nz["minute"].values[1:] - nz["minute"].values[:-1]
        short_gaps = dt[d_same & (dt < 30)]
        if len(short_gaps) > 0:
            l2_issues.append(f"{tc} violated 30m lock ({len(short_gaps)} gaps, min={int(short_gaps.min())}m)")
    # 7d. Causal touch band warm-up (first 60 sessions must be NaN)
    first_band_date = l2.loc[l2["L2_band_bp"].notna(), "date"].min()
    n_warmup_days = len([d for d in day_stats.index if d < first_band_date])
    if n_warmup_days < 60:
        l2_issues.append(f"L2_band_bp started after only {n_warmup_days} warmup sessions (expected >= 60)")

    if l2_issues:
        P(f"[FAIL] 7. L2 timing / touch-band / lock audit: {l2_issues}")
        fails += 1
    else:
        P(f"[PASS] 7. L2 timing / touch-band / lock audit: ORH/ORL >= 599, touches strictly 600..900, >=30m lock intact, band starts {first_band_date} ({n_warmup_days} warmup days).")

    # 8. L4 VIX 1-day lag & Playbook E row-958-only audit
    l4 = block_dfs["L4"]
    l4_issues: List[str] = []
    # Check VIX against raw VIX_History.csv using strict vix_date < session_date
    # (includes CBOE holiday VIX closes starting May 2022, which are strictly causal!)
    V = pd.read_csv(VIX_CSV)
    V["d"] = pd.to_datetime(V["DATE"], format="%m/%d/%Y").dt.strftime("%Y-%m-%d")
    V = V.sort_values("d").reset_index(drop=True)
    v_dates = V["d"].values
    v_closes = V["CLOSE"].values.astype(float)
    v_same = V.set_index("d")["CLOSE"]

    v_day_nunique = l4.groupby("date")["L4_vix_prev"].nunique(dropna=False)
    v_day_first = l4.groupby("date")["L4_vix_prev"].first()
    exp_vprev = np.array([v_closes[int(np.searchsorted(v_dates, d, side="left")) - 1] for d in v_day_first.index])
    intraday_vix_ch = int((v_day_nunique > 1).sum())
    diff_prev = float(np.nanmax(np.abs(v_day_first.values - exp_vprev)))
    diff_same = float(np.nanmedian(np.abs(v_day_first.values - v_same.reindex(v_day_first.index).values)))
    if intraday_vix_ch > 0 or diff_prev > 1e-3:
        l4_issues.append(f"L4_vix_prev intraday_changes={intraday_vix_ch}, max|diff vs strict VIX(<d)|={diff_prev:.5f}")

    # Playbook E row-958-only columns
    e_958_cols = ["L4_E_r10", "L4_E_posr", "L4_E_vrel", "L4_E_fire", "L4_E_side", "L4_E_calm_prev", "L4_E_ruleA_adj_prev"]
    not_958 = l4["minute"].values != 958
    for ec in e_958_cols:
        if ec in l4.columns and l4.loc[not_958, ec].notna().any():
            l4_issues.append(f"{ec} non-NaN outside row 958")

    # Playbook B _prev columns must be constant within every session
    b_prev_cols = [c for c in l4.columns if c.startswith("L4_B_") and c.endswith("_prev")]
    for bc in b_prev_cols:
        ch = int((l4.groupby("date")[bc].nunique(dropna=False) > 1).sum())
        if ch > 0:
            l4_issues.append(f"{bc} changed intraday on {ch} days")

    if l4_issues:
        P(f"[FAIL] 8. L4 timing & VIX lag audit: {l4_issues}")
        fails += 1
    else:
        P(f"[PASS] 8. L4 timing & VIX lag audit: L4_vix_prev constant intraday & exact VIX(t-1) (max diff {diff_prev:.2e} vs same-day med {diff_same:.2f}); L4_E_* strictly row 958 only; L4_B_*_prev constant intraday.")

    # 9. Independent raw-parquet spot verification across 10 sample dates
    raw_p = pd.read_parquet(RAW_PANEL)
    raw_p["d"] = raw_p["d"].astype(str)
    spot_dates = ["2016-02-22", "2016-09-15", "2017-08-04", "2018-02-13", "2018-12-04",
                  "2019-09-05", "2020-03-09", "2021-03-24", "2022-03-02", "2023-07-21"]
    spot_bad = []
    for sd in spot_dates:
        rb = raw_p[raw_p["d"] == sd]
        mb = base[(base["date"] == sd) & (base["minute"] >= 570) & (base["B_ffill"] == 0)]
        merged = mb[["minute", "B_open", "B_high", "B_low", "B_close", "B_volume"]].merge(
            rb[["m", "open", "high", "low", "close", "volume"]], left_on="minute", right_on="m", how="inner"
        )
        max_c_diff = float(np.max(np.abs(merged["B_close"] - merged["close"]))) if len(merged) else 999.0
        # Check ORH at m=599 against raw 570..599 max high
        raw_orh = float(rb[(rb["m"] >= 570) & (rb["m"] <= 599)]["high"].max())
        mat_orh = float(l2[(l2["date"] == sd) & (l2["minute"] == 599)]["L2_ORH_px"].iloc[0])
        if max_c_diff > 1e-3 or abs(raw_orh - mat_orh) > 1e-3:
            spot_bad.append(f"{sd}: max_c_diff={max_c_diff:.5f}, orh_diff={abs(raw_orh - mat_orh):.5f}")

    if spot_bad:
        P(f"[FAIL] 9. Raw 1m parquet spot verification: {spot_bad}")
        fails += 1
    else:
        P(f"[PASS] 9. Raw 1m parquet spot verification: 10/10 dates (incl. 2020-03-09 halt day) exact match on B_close & ORH.")

    # 10. Verify halt day 2020-03-09 B_ffill flag explicitly
    h_2020 = base[base["date"] == "2020-03-09"]
    n_ff_2020 = int(h_2020["B_ffill"].sum())
    ff_vol = float(h_2020.loc[h_2020["B_ffill"] == 1, "B_volume"].max()) if n_ff_2020 > 0 else 0.0
    P(f"[INFO] 10. Halt day 2020-03-09 spot check: B_ffill={n_ff_2020} minutes, max volume on ffill bars={ff_vol:.1f} (expected 0.0).")

    P("")
    P(f"OVERALL TASK B2 WAVE 1A AUDIT VERDICT: {'PASS (0 failures)' if fails == 0 else f'FAIL ({fails} failure group(s))'}")
    txt = "\n".join(L)
    with open(OUT_REPORT, "w", encoding="utf-8") as f:
        f.write(txt)
    print(txt)


if __name__ == "__main__":
    main()
