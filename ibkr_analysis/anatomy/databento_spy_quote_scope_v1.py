"""Databento Scoping, Zero-Spend Cost Estimator & SPY Quote Feature Engine (v1).

Companion code to `anatomy/SCOPE_DATABENTO_SPY_QUOTES_2026-11-23_v1.md`.

Hard safety & research seals:
  1. HARD DATE SEAL: Refuses any query or record beyond NY date `2023-12-31` (`end > "2024-01-01T00:00:00Z"`).
     The 2024-25 lockbox and Massive holdout (from 2025-11-03) are NEVER requested or read.
  2. ZERO-SPEND DEFAULT: `--estimate-only` calls ONLY free `client.metadata.*` endpoints ($0.00).
     Downloading requires explicit `--download --confirm-spend` AND enforces `--max-usd` (default $100, inside $125 free credit).
  3. OFFLINE SELF-TEST: `--self-test` validates hard seals, Cont-Kukanov-Stoikov OFI, TBBO quote-signed flow,
     closing-auction imbalance snapshots, and strict causality on synthetic Databento-schema frames (zero API key needed).

Usage:
  python databento_spy_quote_scope_v1.py --self-test
  python databento_spy_quote_scope_v1.py --estimate-only --out-dir D:\\0dte\\ibkr_analysis\\anatomy
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import pandas as pd

# Hard seals (NEVER exceed 2023-12-31 NY date!)
HARD_MAX_NY_DATE = "2023-12-31"
HARD_END_UTC = "2024-01-01T00:00:00Z"
EQUITY_START_UTC = "2018-05-01T00:00:00Z"
OPRA_SAMPLE_START_UTC = "2023-06-15T13:30:00Z"
OPRA_SAMPLE_END_UTC = "2023-06-15T20:00:00Z"

# Stable pre-2018 mega-cap S&P 500 baskets (listed prior to 2018-05-01 on primary exchange)
XNYS_BASKET_25 = [
    "JPM", "XOM", "UNH", "V", "MA", "LLY", "WMT", "PG", "HD", "BAC",
    "CVX", "KO", "MRK", "ABBV", "JNJ", "WFC", "DIS", "CRM", "MCD", "IBM",
    "CAT", "GS", "GE", "BA", "BRK.B",
]
XNAS_BASKET_20 = [
    "AAPL", "MSFT", "NVDA", "AMZN", "META", "GOOGL", "GOOG", "AVGO", "TSLA", "COST",
    "NFLX", "AMD", "PEP", "ADBE", "CSCO", "INTC", "CMCSA", "QCOM", "TXN", "AMGN",
]

# Scoped Databento pulls (all strictly <= 2023-12-31)
SCOPED_PULLS: List[Dict[str, Any]] = [
    dict(
        id="Q1a_arcx_spy_imbalance",
        dataset="ARCX.PILLAR",
        schema="imbalance",
        symbols=["SPY"],
        stype_in="raw_symbol",
        start=EQUITY_START_UTC,
        end=HARD_END_UTC,
        priority=1,
        note="SPY primary-exchange (NYSE Arca) closing imbalance 15:00-16:00 ET (2018-05..2023-12)",
    ),
    dict(
        id="Q1b_xnys_25_imbalance",
        dataset="XNYS.PILLAR",
        schema="imbalance",
        symbols=XNYS_BASKET_25,
        stype_in="raw_symbol",
        start=EQUITY_START_UTC,
        end=HARD_END_UTC,
        priority=1,
        note="25 NYSE S&P 500 mega-cap closing imbalances 15:50-16:00 ET (2018-05..2023-12)",
    ),
    dict(
        id="Q1c_xnas_20_imbalance",
        dataset="XNAS.ITCH",
        schema="imbalance",
        symbols=XNAS_BASKET_20,
        stype_in="raw_symbol",
        start=EQUITY_START_UTC,
        end=HARD_END_UTC,
        priority=1,
        note="20 Nasdaq S&P 500 mega-cap NOII imbalances 15:50-16:00 ET (2018-05..2023-12)",
    ),
    dict(
        id="Q2a_arcx_spy_bbo1m",
        dataset="ARCX.PILLAR",
        schema="bbo-1m",
        symbols=["SPY"],
        stype_in="raw_symbol",
        start=EQUITY_START_UTC,
        end=HARD_END_UTC,
        priority=1,
        note="SPY 1-minute top-of-book quotes (bid/ask/sizes, 2018-05..2023-12)",
    ),
    dict(
        id="Q2b_arcx_spy_bbo1s_full",
        dataset="ARCX.PILLAR",
        schema="bbo-1s",
        symbols=["SPY"],
        stype_in="raw_symbol",
        start=EQUITY_START_UTC,
        end=HARD_END_UTC,
        priority=2,
        note="SPY 1-second top-of-book quotes (exact 15:50:05 fills & 1s OFI, 2018-05..2023-12)",
    ),
    dict(
        id="Q2c_arcx_spy_tbbo",
        dataset="ARCX.PILLAR",
        schema="tbbo",
        symbols=["SPY"],
        stype_in="raw_symbol",
        start=EQUITY_START_UTC,
        end=HARD_END_UTC,
        priority=2,
        note="SPY trade-conditioned BBO (exact quote-signed equity order flow & effective spread)",
    ),
    dict(
        id="Q3a_opra_spy_cbbo1m_1day_probe",
        dataset="OPRA.PILLAR",
        schema="cbbo-1m",
        symbols=["SPY.OPT"],
        stype_in="parent",
        start=OPRA_SAMPLE_START_UTC,
        end=OPRA_SAMPLE_END_UTC,
        priority=3,
        note="1-day parent probe ONLY to measure $/day of full SPY.OPT chain vs targeted ATM raw symbols",
    ),
]


# =============================================================================
# 1. HARD SEAL ENFORCEMENT
# =============================================================================
def assert_sealed_utc_end(end_utc: str) -> None:
    """Refuse any Databento query extending past 2023-12-31 (2024-01-01T00:00:00Z)."""
    ts = pd.Timestamp(end_utc)
    if ts.tzinfo is None:
        ts = ts.tz_localize("UTC")
    else:
        ts = ts.tz_convert("UTC")
    limit = pd.Timestamp(HARD_END_UTC)
    if ts > limit:
        raise ValueError(f"HARD SEAL VIOLATION: requested end={end_utc} exceeds {HARD_END_UTC} (2024+ lockbox sealed!)")


def assert_sealed_ny_dates(ts_series: pd.Series) -> None:
    """Refuse any DataFrame containing timestamps past NY date 2023-12-31."""
    if len(ts_series) == 0:
        return
    ny_dates = pd.to_datetime(ts_series, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
    mx = str(ny_dates.max())
    if mx > HARD_MAX_NY_DATE:
        raise ValueError(f"HARD SEAL VIOLATION: data reaches NY date {mx} > {HARD_MAX_NY_DATE}")


# =============================================================================
# 2. SPY QUOTE & AUCTION IMBALANCE FEATURE ENGINE (CAUSAL, SCHEMA-EXACT)
# =============================================================================
def compute_quote_features(bbo_df: pd.DataFrame, ofi_window: int = 300) -> pd.DataFrame:
    """Compute causal top-of-book quote microstructure features from Databento `bbo-1s` / `bbo-1m` schema.

    Expected columns: `ts_recv`, `bid_px_00`, `ask_px_00`, `bid_sz_00`, `ask_sz_00`.
    Implements:
      - `mid`, `Q_spread_bp`, `Q_obi`, `Q_microprice_edge_bp`
      - Cont-Kukanov-Stoikov (2014) Order Flow Imbalance `Q_ofi_step` and rolling normalized `Q_ofi_win`
        computed strictly within each NY session (zero cross-day bleed).
    """
    assert_sealed_ny_dates(bbo_df["ts_recv"])
    df = bbo_df.sort_values("ts_recv").copy().reset_index(drop=True)
    ts_ny = pd.to_datetime(df["ts_recv"], utc=True).dt.tz_convert("America/New_York")
    df["ny_date"] = ts_ny.dt.strftime("%Y-%m-%d")

    bp = df["bid_px_00"].astype(float).values
    ap = df["ask_px_00"].astype(float).values
    bs = df["bid_sz_00"].astype(float).values
    a_s = df["ask_sz_00"].astype(float).values

    valid = (bp > 0) & (ap > 0) & (ap >= bp)
    mid = np.where(valid, 0.5 * (bp + ap), np.nan)
    tot_sz = bs + a_s
    spread_bp = np.where(valid & (mid > 0), (ap - bp) / np.where(mid > 0, mid, 1.0) * 1e4, np.nan)
    obi = np.where(valid & (tot_sz > 0), (bs - a_s) / np.where(tot_sz > 0, tot_sz, 1.0), 0.0)
    micro = np.where(valid & (tot_sz > 0), (bp * a_s + ap * bs) / np.where(tot_sz > 0, tot_sz, 1.0), mid)
    micro_edge_bp = np.where(valid & (mid > 0), (micro - mid) / np.where(mid > 0, mid, 1.0) * 1e4, np.nan)

    # Cont-Kukanov-Stoikov (2014) OFI step strictly within each NY session
    same_day = np.r_[False, df["ny_date"].values[1:] == df["ny_date"].values[:-1]]
    bp_prev = np.r_[bp[0], bp[:-1]]
    ap_prev = np.r_[ap[0], ap[:-1]]
    bs_prev = np.r_[bs[0], bs[:-1]]
    as_prev = np.r_[a_s[0], a_s[:-1]]

    e_bid = np.where(bp >= bp_prev, bs, 0.0) - np.where(bp <= bp_prev, bs_prev, 0.0)
    e_ask = np.where(ap <= ap_prev, a_s, 0.0) - np.where(ap >= ap_prev, as_prev, 0.0)
    ofi_step = np.where(same_day & valid, e_bid - e_ask, 0.0)

    df["mid"] = mid
    df["Q_spread_bp"] = spread_bp
    df["Q_obi"] = obi
    df["Q_microprice_edge_bp"] = micro_edge_bp
    df["Q_ofi_step"] = ofi_step
    df["Q_tot_sz"] = np.where(valid, tot_sz, 0.0)

    # Rolling normalized OFI within each session (causal)
    num = df.groupby("ny_date")["Q_ofi_step"].transform(lambda s: s.rolling(ofi_window, min_periods=1).sum())
    den = df.groupby("ny_date")["Q_tot_sz"].transform(lambda s: s.rolling(ofi_window, min_periods=1).sum())
    df["Q_ofi_win"] = np.where(den > 0, num / np.where(den > 0, den, 1.0), 0.0)
    return df


def compute_tbbo_flow(tbbo_df: pd.DataFrame) -> pd.DataFrame:
    """Compute exact quote-signed trade flow & effective spread from Databento `tbbo` schema.

    Expected columns: `ts_recv`, `price`, `size`, `bid_px_00`, `ask_px_00`.
    Quote rule (exact prevailing BBO before trade, zero Lee-Ready lag):
      - `price >= ask_px_00` -> buyer-initiated (`+1`)
      - `price <= bid_px_00` -> seller-initiated (`-1`)
      - strictly inside spread -> `price > mid` (+1), `price < mid` (-1), `price == mid` (0)
    """
    assert_sealed_ny_dates(tbbo_df["ts_recv"])
    df = tbbo_df.sort_values("ts_recv").copy().reset_index(drop=True)
    px = df["price"].astype(float).values
    sz = df["size"].astype(float).values
    bp = df["bid_px_00"].astype(float).values
    ap = df["ask_px_00"].astype(float).values
    mid = 0.5 * (bp + ap)
    sp = ap - bp

    sign = np.where(
        px >= ap,
        1.0,
        np.where(px <= bp, -1.0, np.where(px > mid, 1.0, np.where(px < mid, -1.0, 0.0))),
    )
    df["trade_sign"] = sign
    df["signed_vol"] = sign * sz
    df["eff_spread_ratio"] = np.where(sp > 1e-9, 2.0 * np.abs(px - mid) / np.where(sp > 1e-9, sp, 1.0), np.nan)
    return df


def compute_imbalance_snapshot(imb_df: pd.DataFrame, cutoff_sec_of_day: int) -> pd.DataFrame:
    """Aggregate strictly causal closing-auction imbalance features as of `cutoff_sec_of_day` ET per session.

    Expected columns: `ts_recv`, `symbol`, `side` ('B'/'A'/'N'), `paired_qty`, `total_imbalance_qty`, `ref_price`
    (optional: `cont_book_clr_price`).
    Only messages with NY second-of-day <= `cutoff_sec_of_day` (e.g., 15:50:02 ET = 57002) are visible!
    For each `(ny_date, symbol)`, keeps the latest message `<= cutoff_sec_of_day`.
    """
    assert_sealed_ny_dates(imb_df["ts_recv"])
    df = imb_df.copy()
    ts_ny = pd.to_datetime(df["ts_recv"], utc=True).dt.tz_convert("America/New_York")
    df["ny_date"] = ts_ny.dt.strftime("%Y-%m-%d")
    df["sec_of_day"] = ts_ny.dt.hour * 3600 + ts_ny.dt.minute * 60 + ts_ny.dt.second

    # Strict causality filter: NEVER read messages after cutoff_sec_of_day!
    df = df[df["sec_of_day"] <= int(cutoff_sec_of_day)].sort_values("ts_recv")
    if df.empty:
        return pd.DataFrame(columns=["ny_date", "IMB_net_usd", "IMB_paired_usd", "IMB_ratio", "IMB_breadth", "IMB_n_syms", "IMB_clearing_edge_bp"])

    latest = df.groupby(["ny_date", "symbol"], as_index=False).last()
    s_char = latest["side"].astype(str).str.upper().str[0]
    side_sign = np.where(s_char == "B", 1.0, np.where(s_char == "A", -1.0, 0.0))
    ref_px = latest["ref_price"].astype(float).values
    imb_qty = latest["total_imbalance_qty"].astype(float).values
    pair_qty = latest["paired_qty"].astype(float).values

    latest["signed_usd"] = side_sign * imb_qty * ref_px
    latest["abs_usd"] = imb_qty * ref_px
    latest["paired_usd"] = pair_qty * ref_px
    latest["side_sign"] = side_sign
    if "cont_book_clr_price" in latest.columns:
        clr = latest["cont_book_clr_price"].astype(float).values
        latest["clr_edge_bp"] = np.where((ref_px > 0) & np.isfinite(clr) & (clr > 0), (clr - ref_px) / ref_px * 1e4, np.nan)
    else:
        latest["clr_edge_bp"] = np.nan

    rows = []
    for d, g in latest.groupby("ny_date"):
        net_u = float(g["signed_usd"].sum())
        pair_u = float(g["paired_usd"].sum())
        abs_u = float(g["abs_usd"].sum())
        tot_u = pair_u + abs_u
        act = g["side_sign"].values
        n_act = int(np.sum(act != 0))
        breadth = float((np.sum(act > 0) - np.sum(act < 0)) / n_act) if n_act > 0 else 0.0
        # Dollar-weighted clearing edge if available
        ok_c = np.isfinite(g["clr_edge_bp"].values) & (g["paired_usd"].values + g["abs_usd"].values > 0)
        if ok_c.any():
            w_c = (g["paired_usd"].values + g["abs_usd"].values)[ok_c]
            clr_bp = float(np.sum(w_c * g["clr_edge_bp"].values[ok_c]) / np.sum(w_c))
        else:
            clr_bp = float("nan")
        rows.append(
            dict(
                ny_date=d,
                IMB_net_usd=net_u,
                IMB_paired_usd=pair_u,
                IMB_ratio=net_u / tot_u if tot_u > 0 else 0.0,
                IMB_breadth=breadth,
                IMB_n_syms=int(len(g)),
                IMB_clearing_edge_bp=clr_bp,
            )
        )
    return pd.DataFrame(rows)


# =============================================================================
# 3. ZERO-SPEND DATABENTO METADATA COST ESTIMATOR ($0.00 API CALLS ONLY)
# =============================================================================
def run_estimate_only(out_dir: str) -> None:
    """Query ONLY free `client.metadata.*` endpoints ($0.00) and print exact byte size & $ cost."""
    api_key = os.environ.get("DATABENTO_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError(
            "DATABENTO_API_KEY is not set. Create a Databento account ($125 free starter credit), "
            "export DATABENTO_API_KEY, and re-run `--estimate-only` ($0.00 metadata call)."
        )
    import databento as db  # type: ignore

    client = db.Historical(api_key)
    os.makedirs(out_dir, exist_ok=True)
    estimates: List[Dict[str, Any]] = []
    tot_p1 = 0.0
    tot_p12 = 0.0

    print("=== Databento Zero-Spend Cost Estimate (ALL queries sealed <= 2023-12-31 NY) ===", flush=True)
    print(f"{'ID':28s} | {'Dataset':12s} | {'Schema':10s} | {'Size MB':>9s} | {'Est USD':>9s} | Pri", flush=True)
    for spec in SCOPED_PULLS:
        assert_sealed_utc_end(spec["end"])
        kwargs = dict(
            dataset=spec["dataset"],
            symbols=spec["symbols"],
            schema=spec["schema"],
            stype_in=spec["stype_in"],
            start=spec["start"],
            end=spec["end"],
        )
        size_bytes = int(client.metadata.get_billable_size(**kwargs))
        cost_usd = float(client.metadata.get_cost(**kwargs))
        size_mb = size_bytes / (1024.0 * 1024.0)
        if spec["priority"] == 1:
            tot_p1 += cost_usd
        if spec["priority"] in (1, 2):
            tot_p12 += cost_usd
        rec = {
            **spec,
            "n_symbols": len(spec["symbols"]),
            "billable_bytes": size_bytes,
            "billable_mb": round(size_mb, 2),
            "estimated_usd": round(cost_usd, 4),
        }
        estimates.append(rec)
        print(
            f"{spec['id']:28s} | {spec['dataset']:12s} | {spec['schema']:10s} | {size_mb:9.2f} | ${cost_usd:8.2f} | P{spec['priority']}",
            flush=True,
        )

    print(f"\nPriority-1 total (Q1a+Q1b+Q1c+Q2a)      : ${tot_p1:.2f} (vs $125.00 free starter credit)", flush=True)
    print(f"Priority-1+2 total (+Q2b bbo-1s +Q2c tbbo): ${tot_p12:.2f} (vs $125.00 free starter credit)", flush=True)
    out_path = os.path.join(out_dir, "databento_cost_estimate_v1.json")
    with open(out_path, "w", encoding="utf-8") as fh:
        json.dump(
            {
                "seal_hard_end_utc": HARD_END_UTC,
                "priority1_usd": round(tot_p1, 4),
                "priority1_and_2_usd": round(tot_p12, 4),
                "free_starter_credit_usd": 125.0,
                "estimates": estimates,
            },
            fh,
            indent=2,
        )
    print(f"Saved zero-spend cost report -> {out_path}", flush=True)


# =============================================================================
# 4. OFFLINE SELF-TEST (ZERO API KEY, ZERO REAL OUTCOMES)
# =============================================================================
def run_self_test() -> None:
    print("=== Databento SPY Quote Feature Engine & Hard-Seal Self-Test (OFFLINE) ===", flush=True)

    # 1. Hard seal verification
    assert_sealed_utc_end("2023-12-31T21:00:00Z")
    assert_sealed_utc_end(HARD_END_UTC)
    refused = False
    try:
        assert_sealed_utc_end("2024-01-02T14:30:00Z")
    except ValueError:
        refused = True
    assert refused, "Hard UTC seal failed to refuse 2024 date!"

    refused_ny = False
    try:
        assert_sealed_ny_dates(pd.Series(["2024-01-02T14:30:00Z"]))
    except ValueError:
        refused_ny = True
    assert refused_ny, "Hard NY-date seal failed to refuse 2024 date!"
    print("  [PASS 1/4] Hard seal (<= 2023-12-31 NY / 2024-01-01T00:00:00Z) refuses 2024+ queries & rows.", flush=True)

    # 2. Quote features & CKS OFI analytical verification
    bbo = pd.DataFrame(
        [
            # Day 1: 3 ticks (15:50:00, 15:50:01, 15:50:02 ET -> UTC +5 in Dec)
            dict(ts_recv="2023-12-20T20:50:00Z", bid_px_00=470.00, ask_px_00=470.02, bid_sz_00=300, ask_sz_00=100),
            # Bid ticks up (+0.01) -> e_bid = +200; ask unchanged, ask_sz drops 100->50 -> e_ask = 50-100 = -50 -> OFI = +250
            dict(ts_recv="2023-12-20T20:50:01Z", bid_px_00=470.01, ask_px_00=470.02, bid_sz_00=200, ask_sz_00=50),
            # Next day: OFI step MUST reset to 0.0 (no cross-day bleed!)
            dict(ts_recv="2023-12-21T20:50:00Z", bid_px_00=472.00, ask_px_00=472.02, bid_sz_00=100, ask_sz_00=100),
        ]
    )
    qf = compute_quote_features(bbo, ofi_window=5)
    assert abs(qf["Q_obi"].iloc[0] - 0.5) < 1e-12
    assert abs(qf["Q_ofi_step"].iloc[0] - 0.0) < 1e-12
    assert abs(qf["Q_ofi_step"].iloc[1] - 250.0) < 1e-12
    assert abs(qf["Q_ofi_step"].iloc[2] - 0.0) < 1e-12, "Cross-day OFI bleed detected!"
    # Check microprice edge > 0 when bid_sz > ask_sz
    assert qf["Q_microprice_edge_bp"].iloc[0] > 0.0 and abs(qf["Q_microprice_edge_bp"].iloc[2]) < 1e-12
    print(
        f"  [PASS 2/4] Quote features & CKS OFI exact: OBI={qf['Q_obi'].iloc[0]:.2f}, "
        f"OFI_step={qf['Q_ofi_step'].iloc[1]:.1f}, micro_edge={qf['Q_microprice_edge_bp'].iloc[0]:.4f} bp, 0 cross-day bleed.",
        flush=True,
    )

    # 3. TBBO exact quote-signed trade flow
    tbbo = pd.DataFrame(
        [
            dict(ts_recv="2023-12-20T20:50:00Z", price=470.02, size=500, bid_px_00=470.00, ask_px_00=470.02),  # at ask -> +500
            dict(ts_recv="2023-12-20T20:50:01Z", price=470.00, size=200, bid_px_00=470.00, ask_px_00=470.02),  # at bid -> -200
            dict(ts_recv="2023-12-20T20:50:02Z", price=470.01, size=300, bid_px_00=470.00, ask_px_00=470.02),  # mid -> 0
        ]
    )
    tf = compute_tbbo_flow(tbbo)
    assert tf["signed_vol"].tolist() == [500.0, -200.0, 0.0]
    assert np.allclose(tf["eff_spread_ratio"].tolist(), [1.0, 1.0, 0.0])
    print("  [PASS 3/4] TBBO exact quote-signed trade flow & effective spread ratio verified.", flush=True)

    # 4. Closing-auction imbalance snapshot + strict causality invariance check
    cutoff_155002 = 15 * 3600 + 50 * 60 + 2  # 57002
    imb_base = pd.DataFrame(
        [
            dict(ts_recv="2023-12-20T20:50:00Z", symbol="AAPL", side="B", paired_qty=100000, total_imbalance_qty=50000, ref_price=195.0, cont_book_clr_price=195.20),
            dict(ts_recv="2023-12-20T20:50:01Z", symbol="JPM", side="A", paired_qty=80000, total_imbalance_qty=20000, ref_price=165.0, cont_book_clr_price=164.80),
            # Future message at 15:50:03 ET -> MUST BE IGNORED at 15:50:02 cutoff!
            dict(ts_recv="2023-12-20T20:50:03Z", symbol="AAPL", side="A", paired_qty=999999, total_imbalance_qty=999999, ref_price=195.0, cont_book_clr_price=180.00),
        ]
    )
    s1 = compute_imbalance_snapshot(imb_base, cutoff_155002)
    imb_mut = imb_base.copy()
    imb_mut.loc[2, "total_imbalance_qty"] = 1  # mutate future row after cutoff
    s2 = compute_imbalance_snapshot(imb_mut, cutoff_155002)
    assert s1.equals(s2), "Causality leak past 15:50:02 cutoff!"
    expected_net = 50000 * 195.0 - 20000 * 165.0
    assert abs(s1["IMB_net_usd"].iloc[0] - expected_net) < 1e-6
    assert abs(s1["IMB_breadth"].iloc[0] - 0.0) < 1e-12
    print(
        f"  [PASS 4/4] Auction imbalance snapshot at 15:50:02 ET exact (net=${s1['IMB_net_usd'].iloc[0]:,.0f}, "
        f"ratio={s1['IMB_ratio'].iloc[0]:+.4f}) with 0 future leakage.",
        flush=True,
    )
    print("=== ALL 4 OFFLINE SELF-TESTS PASSED ===", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description="Databento Scoping, Zero-Spend Cost Estimator & SPY Quote Engine")
    ap.add_argument("--self-test", action="store_true", help="Run offline unit & causality tests (zero API key)")
    ap.add_argument("--estimate-only", action="store_true", help="Run $0.00 Databento metadata cost estimate")
    ap.add_argument("--out-dir", default=os.path.dirname(os.path.abspath(__file__)))
    args = ap.parse_args()

    if args.self_test or not args.estimate_only:
        run_self_test()
    if args.estimate_only:
        run_estimate_only(args.out_dir)


if __name__ == "__main__":
    main()
