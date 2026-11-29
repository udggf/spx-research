"""
Polymarket Weather Trading Bot — Command Line Interface.

Usage examples:
  python cli.py status
  python cli.py poll-metar
  python cli.py poll-nwp
  python cli.py scan-markets
  python cli.py backfill --days 730
  python cli.py backfill --helpers --days 730
  python cli.py train
  python cli.py paper-scan
  python cli.py portfolio
  python cli.py watch --interval 15
  python cli.py backfill --audit-alternates --days 365
  python cli.py audit-settlements --days 365 --save audit.csv
"""

import argparse
from datetime import datetime, timedelta, timezone
import os
import time
import pandas as pd

from src.config.stations import (
    AUDIT_ALTERNATES,
    AUDIT_ALTERNATE_STATIONS,
    HELPER_STATIONS,
    STATIONS,
    WeatherStation,
    get_active_stations,
    get_core_stations,
)
from src.collectors.polymarket_results import POLYMARKET_CITY_SLUGS, collect_results
from src.models.settlement_audit import DEFAULT_MIN_COVERAGE, current_by_era, run_audit
from src.collectors.hko_collector import (
    backfill_hko_daily_extremes,
    extract_station_records,
    fetch_latest_records,
    poll_hko_latest,
)
from src.collectors.metar_collector import (
    backfill_helper_stations,
    backfill_iem_history,
    poll_live_metar,
    rebuild_daily_truth,
)
from src.collectors.nwp_collector import fetch_nwp_for_station, fetch_previous_runs_for_station
from src.collectors.polymarket_scanner import scan_active_weather_markets
from src.collectors.polymarket_stream import PolymarketLiveFeed
from src.execution.live_trader import LiveTrader
from src.execution.paper_trader import (
    evaluate_markets_for_paper_trading,
    exit_paper_positions,
    settle_and_summarize_portfolio,
)
from src.models.nowcaster import compute_nowcast_bucket_prob, get_intraday_running_high
from src.models.xgboost_mos import (
    compare_staged_vs_prod,
    predict_station_distribution,
    promote_station_model,
    rollback_station_model,
    train_station_model,
)
from src.storage.db import get_connection, get_live_connection

# `.env` is loaded by `src/__init__.py` on first import, before any module reads settings.


def cmd_status(_args) -> None:
    conn = get_connection(read_only=True)
    tables = [
        "metar_observations",
        "daily_station_truth",
        "nwp_forecasts",
        "polymarket_markets",
        "orderbook_snapshots",
        "paper_trades",
        "live_orders",
        "polymarket_event_results",
    ]
    print("=== Polymarket Weather Bot Database Status ===")
    for t in tables:
        cnt = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
        print(f"  {t:24}: {cnt:,} rows")
    active_mkt_cnt = conn.execute("SELECT COUNT(*) FROM polymarket_markets WHERE active = TRUE").fetchone()[0]
    print(f"  {'active_markets':24}: {active_mkt_cnt:,} rows")
    active_paper_cnt = conn.execute("SELECT COUNT(*) FROM paper_trades").fetchone()[0]
    print(f"  {'logged_paper_trades':24}: {active_paper_cnt:,} rows")
    try:
        live_conn = get_live_connection(read_only=True)
        active_live_cnt = live_conn.execute("SELECT COUNT(*) FROM live_orders").fetchone()[0]
        live_conn.close()
    except Exception:
        active_live_cnt = 0
    print(f"  {'live_orders_recorded':24}: {active_live_cnt:,} rows (live db)")

    core_stations = get_core_stations()
    print(f"\nCore 6 Pilot Stations      : {[s.station_id for s in core_stations]}")
    all_stations = get_active_stations(include_extended=True)
    print(f"Extended Sandbox Stations  : {[s.station_id for s in all_stations if s not in core_stations]}")
    print(f"Mesoscale Helper Stations : {list(HELPER_STATIONS.keys())}")
    conn.close()


def cmd_poll_metar(args) -> None:
    stations = get_active_stations(include_extended=True)
    hours = getattr(args, "hours", 18)
    print(f"Polling real-time METAR observations for {[s.station_id for s in stations]} + helpers {list(HELPER_STATIONS.keys())} ({hours}h back)...")
    df = poll_live_metar(stations, hours_back=hours)
    print(f"Inserted/updated {len(df)} METAR records across airport stations.")


def cmd_poll_nwp(_args) -> None:
    stations = get_active_stations(include_extended=True)
    today = datetime.now(timezone.utc).date()
    start_dt = today - timedelta(days=1)
    end_dt = today + timedelta(days=3)
    print(f"Fetching live ECMWF, GFS, and HRRR forecasts for {[s.station_id for s in stations]} ({start_dt} to {end_dt})...")
    total = 0
    for st in stations:
        df = fetch_nwp_for_station(st, start_date=start_dt, end_date=end_dt, historical=False)
        total += len(df)
        print(f"  [{st.station_id}] Updated {len(df)} forecast rows.")
    print(f"Total live NWP forecasts stored: {total}")


def cmd_scan_markets(_args) -> None:
    stations = get_active_stations(include_extended=True)
    print(f"Scanning Polymarket Gamma API for active weather contracts ({[s.station_id for s in stations]})...")
    df = scan_active_weather_markets(stations, snapshot_books=True)
    if df.empty:
        print("No active temperature bucket markets currently found on Polymarket.")
        return
    cols = ["station_id", "target_date", "bucket_label", "lower_bound", "upper_bound", "best_bid_yes", "best_ask_yes"]
    print(f"\nDiscovered {len(df)} active temperature bucket contracts:")
    print(df[cols].sort_values(["target_date", "station_id", "lower_bound"]).to_string(index=False))


def cmd_backfill(args) -> None:
    if getattr(args, "station", None):
        sid = args.station.upper()
        if sid in STATIONS:
            stations = [STATIONS[sid]]
        elif sid in HELPER_STATIONS:
            stations = [HELPER_STATIONS[sid]]
        elif sid in AUDIT_ALTERNATE_STATIONS:
            stations = [AUDIT_ALTERNATE_STATIONS[sid]]
        else:
            raise ValueError(
                f"Unknown station '{sid}'. Available: "
                f"{list(STATIONS) + list(HELPER_STATIONS) + list(AUDIT_ALTERNATE_STATIONS)}"
            )
    elif getattr(args, "audit_alternates", False):
        # Alternate stations for the settlement audit (KMDW is a helper station).
        codes = sorted({c for alts in AUDIT_ALTERNATES.values() for c in alts})
        stations = [AUDIT_ALTERNATE_STATIONS.get(c) or HELPER_STATIONS[c] for c in codes]
    elif getattr(args, "all", False):
        stations = get_active_stations(include_extended=True)
    elif getattr(args, "helpers", False):
        stations = list(HELPER_STATIONS.values())
    else:
        stations = get_active_stations()

    end_dt = datetime.now(timezone.utc).replace(tzinfo=None) - timedelta(days=1)
    start_dt = end_dt - timedelta(days=args.days)
    print(f"Backfilling {args.days} days ({start_dt.date()} -> {end_dt.date()}) for {[s.station_id for s in stations]}...")

    if getattr(args, "previous_runs_only", False):
        for st in stations:
            if st.station_id in STATIONS:
                print(f"Downloading Open-Meteo previous-run forecasts (D+1, D+2 leads) for {st.station_id}...")
                df_prev = fetch_previous_runs_for_station(st, start_dt.date(), end_dt.date())
                print(f"      Stored {len(df_prev):,} lead-specific model-day rows for {st.station_id}.")
        return

    for st in stations:
        if st.obs_source == "hko":
            print(f"\n[1/2] Downloading Hong Kong Observatory daily max/min records ({st.hko_station_code})...")
            n_days = backfill_hko_daily_extremes(st, start_dt.date(), end_dt.date())
            print(f"      Stored {n_days:,} HKO daily records for {st.station_id}.")
        else:
            print(f"\n[1/2] Downloading IEM ASOS historical METAR archive for {st.station_id} (in 180-day chunks)...")
            n_obs = backfill_iem_history(st, start_dt, end_dt)
            print(f"      Stored {n_obs:,} METAR reports for {st.station_id}.")

        # Only download Open-Meteo NWP forecasts for primary Polymarket settlement stations
        if st.station_id in STATIONS:
            print(f"[2/2] Downloading Open-Meteo Historical Forecasts (ECMWF, GFS, HRRR) for {st.station_id}...")
            df_nwp = fetch_nwp_for_station(st, start_date=start_dt.date(), end_date=end_dt.date(), historical=True)
            print(f"      Stored {len(df_nwp):,} model-day forecast rows for {st.station_id}.")
            if not getattr(args, "no_previous_runs", False):
                print(f"[2b/2] Downloading Open-Meteo previous-run forecasts (D+1, D+2 leads) for {st.station_id}...")
                df_prev = fetch_previous_runs_for_station(st, start_dt.date(), end_dt.date())
                print(f"      Stored {len(df_prev):,} lead-specific model-day rows for {st.station_id}.")


def cmd_train(args) -> None:
    station_filter = getattr(args, "station", None)
    direct_to_prod = getattr(args, "prod", False)
    use_staging = not direct_to_prod
    stations = get_active_stations(include_extended=True)
    if station_filter:
        stations = [s for s in stations if s.station_id.upper() == station_filter.upper()]

    # Refresh per-window report counts so morning features use the complete-window rule.
    metar_ids = [s.station_id for s in stations if s.obs_source == "metar"]
    if metar_ids:
        rebuild_daily_truth(metar_ids)

    target_label = "STAGING (models_staging/)" if use_staging else "PRODUCTION (models/)"
    print(f"Training XGBoost NWP Bias-Correction (MOS) models -> [{target_label}]...")
    if use_staging:
        print("  [SAP Gate] Live production models in `models/` remain UNTOUCHED until `python cli.py promote-models`.")

    for st in stations:
        try:
            m = train_station_model(st.station_id, staging=use_staging)
        except Exception as exc:
            print(f"  [{st.station_id}] Training skipped: {exc}")
            continue
        u = f"°{st.unit}"
        print(
            f"  [{st.station_id}] Days: {m['total_days']} | Stage A MAE {m['prior_mos_mae']}{u} "
            f"(raw {m['raw_nwp_mae']}{u}, sigma {m['prior_sigma']})"
        )
        b1 = f"{m['b1_mos_mae']}{u} (sigma {m['b1_sigma']})" if m["b1_mos_mae"] is not None else "not trained"
        b2 = (f"{m['xgb_mos_mae']}{u} ({m['mae_improvement_pct']}% vs raw, sigma {m['calibrated_sigma']})"
              if m["xgb_mos_mae"] is not None else "not trained")
        print(f"      Stage B1 (09h window): {b1} | Stage B2 (09h+12h windows): {b2}")
        if m["lead_models"]:
            for lead, lm in sorted(m["lead_models"].items()):
                print(f"      Lead D+{lead}: {lm['rows']} days, MAE {lm['mos_mae']}{u} "
                      f"(raw {lm['raw_nwp_mae']}{u}), sigma {lm['sigma']}")
        else:
            print("      Lead D+1/D+2 models: not trained (run `backfill --previous-runs-only` for "
                  "lead-specific forecasts). D+1/D+2 markets are skipped until they exist.")


def cmd_promote_models(args) -> None:
    station_filter = getattr(args, "station", None)
    force = getattr(args, "force", False)
    dry_run = getattr(args, "dry_run", False)
    stations = get_active_stations(include_extended=True)
    if station_filter:
        stations = [s for s in stations if s.station_id.upper() == station_filter.upper()]

    mode_str = "DRY-RUN CHECK" if dry_run else ("FORCED TRANSPORT" if force else "QUALITY-GATED TRANSPORT")
    print(f"=== SAP Model Transport Gate: STAGING (`models_staging/`) -> PRODUCTION (`models/`) [{mode_str}] ===")
    rows = []
    for st in stations:
        if dry_run:
            res = compare_staged_vs_prod(st.station_id)
            res["promoted"] = False
        else:
            res = promote_station_model(st.station_id, force=force)
        rows.append(res)

    if rows:
        df_out = pd.DataFrame(rows)[[
            "station_id", "has_staged", "staged_a_mae", "prod_a_mae",
            "staged_b2_mae", "prod_b2_mae", "gate_passed", "promoted", "gate_reason"
        ]]
        print(df_out.to_string(index=False))


def cmd_rollback_models(args) -> None:
    station_filter = getattr(args, "station", None)
    stations = get_active_stations(include_extended=True)
    if station_filter:
        stations = [s for s in stations if s.station_id.upper() == station_filter.upper()]

    print("=== SAP Model Rollback: ARCHIVE (`models_archive/`) -> PRODUCTION (`models/`) ===")
    rows = [rollback_station_model(st.station_id) for st in stations]
    if rows:
        print(pd.DataFrame(rows).to_string(index=False))


def cmd_paper_scan(args) -> None:
    core_only = getattr(args, "core_only", False)
    stations = get_core_stations() if core_only else get_active_stations(include_extended=True)
    station_map = {s.station_id: s for s in stations}

    # Bulkhead 1: METAR Collector
    try:
        poll_live_metar(stations, hours_back=18)
    except Exception as exc:
        print(f"[Bulkhead Warning] METAR poll failed ({exc}); continuing with cached observations.")

    # Bulkhead 2: HKO Collector
    try:
        poll_hko_latest(stations)
    except Exception as exc:
        print(f"[Bulkhead Warning] HKO poll failed ({exc}); continuing with METAR stations.")

    # Bulkhead 3: Safety Nowcast Cancellation (always runs even if upstream API polls degraded)
    try:
        from src.execution.live_trader import LiveTrader
        live_trader = LiveTrader()
        cancelled_reports = live_trader.cancel_orders_on_new_report(stations)
        if cancelled_reports:
            print(f"[Watch/Scanner] Cancelled {len(cancelled_reports)} stale resting order(s) due to new observation report:")
            for oid, reason in cancelled_reports:
                print(f"  - Order {oid}: {reason}")
    except Exception as exc:
        print(f"[Bulkhead Warning] Stale-order cancellation check encountered error ({exc}).")

    # Bulkhead 4: Polymarket Gamma Market & Orderbook Scanner
    try:
        mkt_df = scan_active_weather_markets(stations, snapshot_books=True)
    except Exception as exc:
        print(f"[Bulkhead Warning] Market scanner failed ({exc}); evaluating existing DB snapshots.")
        mkt_df = pd.DataFrame()

    # Bulkhead 5: Per-Station NWP Forecast Collector (1 station failing never blocks the other 11)
    today = datetime.now(timezone.utc).date()
    target_station_ids = set(s.station_id for s in stations)
    if not mkt_df.empty and "station_id" in mkt_df.columns:
        target_station_ids.update(mkt_df["station_id"].unique())
    for sid in sorted(target_station_ids):
        if sid in station_map:
            try:
                fetch_nwp_for_station(
                    station_map[sid],
                    start_date=today - timedelta(days=1),
                    end_date=today + timedelta(days=3),
                    historical=False,
                )
            except Exception as exc:
                print(f"[Bulkhead Warning] NWP fetch failed for {sid} ({exc}); continuing remaining stations.")

    require_trained = not getattr(args, "allow_untrained", False)
    eval_df = evaluate_markets_for_paper_trading(stations, require_trained_model=require_trained, core_only=core_only)
    if eval_df.empty:
        title = "Core 6" if core_only else "active"
        print(f"No {title} markets with both NWP forecasts and orderbook prices to evaluate.")
        return
    title = "Core 6 Portfolio" if core_only else "Full 11 Portfolio"
    print(f"\n=== Dual-Engine ({title}) Market Evaluation ===")
    print(eval_df.to_string(index=False))


def cmd_portfolio(args) -> None:
    core_only = getattr(args, "core_only", False)
    stations = get_core_stations() if core_only else get_active_stations(include_extended=True)
    reset = getattr(args, "reset", False)
    if not reset:
        poll_live_metar(stations, hours_back=24)
        poll_hko_latest(stations)
        try:
            PolymarketLiveFeed(persist_to_db=True).push_live_portfolio_quotes()
        except Exception:
            pass

    positions_df, summary = settle_and_summarize_portfolio(reset=reset, core_only=core_only)
    title = "Core 6 Portfolio (Live Micro-Pilot Focus)" if core_only else "Full 11 Portfolio (Research Sandbox)"
    if positions_df.empty:
        print(f"No paper trades in {title}.")
        return

    print(f"\n=== {title} & Settlement Ledger ===")
    print(positions_df.to_string(index=False))

    win_str = f"{summary['win_rate_pct']:.1f}% ({summary['settled_wins']}/{summary['settled_positions']})" if summary["win_rate_pct"] is not None else "N/A (0 settled)"
    if summary.get("brier_score") is not None and summary.get("market_brier_score") is not None:
        brier_str = f"Model {summary['brier_score']:.4f} | Market {summary['market_brier_score']:.4f}"
    elif summary.get("brier_score") is not None:
        brier_str = f"Model {summary['brier_score']:.4f}"
    else:
        brier_str = "N/A (awaiting settlement)"

    print(f"\n=== {title} Performance & Calibration Summary ===")
    print(f"  Total Positions       : {summary['total_positions']} ({summary['open_positions']} Open | {summary['settled_positions']} Settled)")
    print(f"  Total Stake Deployed  : ${summary['total_stake_usdc']:.2f} USDC (${summary['open_stake_usdc']:.2f} Open | ${summary['settled_stake_usdc']:.2f} Settled)")
    print(f"  Mean Entry Edge       : +{summary['mean_entry_edge_cents']:.1f}c")
    print(f"  Realized PnL (Settled): ${summary['realized_pnl_usdc']:+.2f} USDC")
    print(f"  Unrealized MtM PnL    : ${summary['unrealized_pnl_usdc']:+.2f} USDC")
    print(f"  Net Total PnL         : ${summary['total_pnl_usdc']:+.2f} USDC")
    print(f"  Settled Win Rate      : {win_str}")
    print(f"  Brier Score           : {brier_str}")

    # Auto-redemption check for winning positions (Item C)
    try:
        from src.execution.redemption import PositionRedeemer
        redeemer = PositionRedeemer()
        unredeemed = redeemer.find_unredeemed_winning_positions()
        if unredeemed:
            print(f"\n[Redemption] {len(unredeemed)} unredeemed winning position(s) detected. Executing auto-redemption...")
            red_res = redeemer.redeem_all_unredeemed(dry_run=not redeemer.is_live)
            print(f"[Redemption] Reclaimed ${red_res['total_usdc']:.2f} USDC across {red_res['succeeded']} position(s).")
    except Exception as exc:
        print(f"[Redemption Warning] Auto-redemption check skipped: {exc}")


def cmd_redeem(args) -> None:
    from src.execution.redemption import PositionRedeemer
    dry_run = getattr(args, "dry_run", False)
    redeemer = PositionRedeemer()
    mode_str = "DRY-RUN (Simulated)" if (dry_run or not redeemer.is_live) else "LIVE (On-Chain)"
    print(f"\n=== Polymarket Position Redemption Engine [{mode_str}] ===")

    unredeemed = redeemer.find_unredeemed_winning_positions()
    if not unredeemed:
        print("No unredeemed winning positions found in database.")
        return

    print(f"Found {len(unredeemed)} unredeemed winning position(s):")
    for pos in unredeemed:
        oid = pos["order_id"]
        sid = pos.get("station_id")
        td = pos.get("target_date")
        bkt = pos.get("bucket_label")
        shares = pos.get("filled_size") or pos.get("size")
        print(f" - Order {oid}: {sid} {td} [{bkt}] -> {shares:g} shares (${shares:.2f} USDC)")

    res = redeemer.redeem_all_unredeemed(dry_run=dry_run)
    print(f"\nRedemption Summary:")
    print(f" - Attempted: {res['attempted']}")
    print(f" - Succeeded: {res['succeeded']}")
    print(f" - Total USDC Reclaimed: ${res['total_usdc']:.2f}")
    for r in res["results"]:
        status_flag = "[OK]" if r.status in ("CONFIRMED", "SIMULATED") else "[FAIL]"
        tx_info = f"tx: {r.tx_hash}" if r.tx_hash else f"error: {r.error}"
        print(f"   {status_flag} Order {r.order_id} ({r.shares:g} shares) -> {r.status} ({tx_info})")


def cmd_watch(args) -> None:
    interval_min = max(1, int(getattr(args, "interval", 15)))
    print(f"Starting continuous Dual-Engine watch loop (every {interval_min} min). Press Ctrl+C to stop.")
    cycle = 0
    try:
        while True:
            cycle += 1
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"\n==================== [Cycle #{cycle} @ {now_str}] ====================")
            try:
                cmd_paper_scan(args)
                cmd_portfolio(args)
            except Exception as cycle_exc:
                print(f"[Watch Daemon] Cycle #{cycle} warning: transient error encountered ({cycle_exc}). Continuing to next interval.")
            print(f"\nSleeping {interval_min} minutes until next scan (Ctrl+C to exit)...")
            time.sleep(interval_min * 60)
    except KeyboardInterrupt:
        print("\nStopped watch loop.")


def cmd_backtest_model(args) -> None:
    era = getattr(args, "era", None)
    station = getattr(args, "station", None)
    eras = [era] if era else None
    stations = [station] if station else None
    lead_days = int(getattr(args, "lead", 0))

    from src.models.model_backtester import run_model_backtest
    rows_df, summary_df = run_model_backtest(eras=eras, station_ids=stations, lead_days=lead_days)

    if summary_df.empty:
        print("No resolved events found matching the specified criteria.")
        return

    print("\n=== Model-vs-Market Historical Backtest (Scored on Paid Buckets) ===")
    print(summary_df.to_string(index=False))

    show_n = getattr(args, "show", 15)
    if show_n and not rows_df.empty:
        print(f"\n--- Latest {show_n} Event Results ---")
        cols = ["station_id", "target_date", "rules_era", "winning_label", "model_prob", "nwp_prob", "model_brier", "nwp_brier"]
        print(rows_df[cols].tail(int(show_n)).to_string(index=False))


def cmd_forecast(_args) -> None:
    from zoneinfo import ZoneInfo

    stations = get_active_stations(include_extended=True)
    now_utc = datetime.now(timezone.utc)
    print("=== Model Output Statistics Forecasts (each station's local today) ===")
    for st in stations:
        local_today = now_utc.astimezone(ZoneInfo(st.timezone)).date()
        dist = predict_station_distribution(st.station_id, local_today.isoformat(), unit=st.unit)
        if not dist:
            print(f"  [{st.station_id}] No forecast available (run `python cli.py poll-nwp` first).")
            continue
        running_high = get_intraday_running_high(st.station_id, local_today)
        status_str = f"Trained XGBoost MOS, stage {dist.stage}" if dist.is_trained else "Untrained Fallback"
        rh_str = f" | Running High: {running_high}°{st.unit}" if running_high is not None else ""
        print(
            f"\n  Station: {st.station_id} ({st.city_name}) {local_today} [{status_str}]{rh_str}\n"
            f"    Raw NWP Mean : {dist.raw_nwp_mean:.1f}°{st.unit}\n"
            f"    Predicted Bias: {dist.predicted_bias:+.2f}°{st.unit}\n"
            f"    Calibrated Mu : {dist.mu_corrected:.1f}°{st.unit}\n"
            f"    Calibrated Sig: {dist.sigma_calibrated:.2f}°{st.unit}"
        )


def _fmt_p(p) -> str:
    if p is None or pd.isna(p):
        return ""
    return "p<0.001" if p < 0.001 else f"p={p:.3f}"


def _counts(series) -> str:
    return ", ".join(f"{k} {v}" for k, v in series.value_counts().items()) or "none"


def cmd_audit_settlements(args) -> None:
    if getattr(args, "station", None):
        sid = args.station.upper()
        if sid not in POLYMARKET_CITY_SLUGS:
            raise ValueError(f"Unknown settlement station '{sid}'. Available: {list(POLYMARKET_CITY_SLUGS)}")
        station_ids = [sid]
    else:
        station_ids = [sid for sid in STATIONS if sid in POLYMARKET_CITY_SLUGS]
    end = datetime.now(timezone.utc).date() - timedelta(days=1)
    start = end - timedelta(days=args.days - 1)
    print(f"=== Settlement audit: {start} -> {end} ({args.days} days) for {station_ids} ===")
    if not getattr(args, "no_fetch", False):
        print("Fetching Polymarket results (resolved days are cached, so later runs are quick)...")
        collect_results(station_ids, start, end, refresh=getattr(args, "refresh", False))

    rows, summary = run_audit(station_ids, start, end, min_coverage=args.min_coverage, era=args.era)
    if summary.empty:
        print("No resolved markets to compare. Run without --no-fetch, or widen --days / drop --era.")
        return
    by_era = current_by_era(rows)

    for sid in station_ids:
        st_rows = rows[rows["station_id"] == sid]
        if st_rows.empty:
            continue
        per_market = st_rows.drop_duplicates("target_date")
        routine_only = int(per_market["rules_routine_only"].eq(True).sum())
        print(f"\n[{sid}] {STATIONS[sid].city_name}: {len(per_market)} resolved markets")
        print(f"  rules source: {_counts(per_market['rules_era'])} | station named in rules: "
              f"{_counts(per_market['rules_station'].fillna('none'))} | rules exclude SPECI: {routine_only}")
        other = per_market[per_market["rules_station"].notna() & (per_market["rules_station"] != sid)]
        if not other.empty:
            print(f"  ! rules name another station on {len(other)} days: {_counts(other['rules_station'])}")
        era_bits = [f"{r['rules_era']} {r['matches']}/{r['with_data']}"
                    + (f" ({r['match_rate']:.1f}%)" if pd.notna(r["match_rate"]) else "")
                    for _, r in by_era[by_era["station_id"] == sid].iterrows()]
        if era_bits:
            print(f"  current rule by source: {', '.join(era_bits)}")
        print(f"    {'variant':16} {'days':>5} {'match':>6} {'rate':>7}   vs current: current only / this only")
        for _, r in summary[summary["station_id"] == sid].iterrows():
            mark = "*" if r["current"] else " "
            rate = f"{r['match_rate']:.1f}%" if pd.notna(r["match_rate"]) else "-"
            vs = "" if r["current"] or pd.isna(r["both_days"]) else (
                f"{int(r['only_current'])} / {int(r['only_this'])}  {_fmt_p(r['sign_p'])}")
            print(f"  {mark} {r['variant']:16} {r['with_data']:>5} {r['matches']:>6} {rate:>7}   {vs}")
        per_code = summary[summary["station_id"] == sid].groupby("station_code", sort=False)["with_data"].max()
        for code in per_code[per_code == 0].index:
            how = (f"--audit-alternates --days {args.days}" if code in AUDIT_ALTERNATE_STATIONS or code in HELPER_STATIONS
                   else f"--station {code} --days {args.days}")
            print(f"    (no usable observations for {code}: python cli.py backfill {how})")
        bad = st_rows[st_rows["is_current"].astype(bool) & st_rows["match"].eq(False) & ~st_rows["thin"].astype(bool)]
        if not bad.empty:
            print("  current rule misses (paid bucket vs our value):")
        for _, r in bad.head(args.show).iterrows():
            print(f"    {r['target_date']}: paid {r['winning_label']}, ours {r['value']} [{r['rules_era']}]")
        if len(bad) > args.show:
            print(f"    ... {len(bad) - args.show} more (use --save for all)")

    print(f"""
* = current configuration. days = resolved markets with usable observations: days with fewer
routine reports than {args.min_coverage:.0%} of the station's usual count, and provisional HKO values, are left out.
current only / this only = days when exactly one of the two landed in the paid bucket; p = two-sided
sign test on those days (a small p means the difference is unlikely to be chance).""")
    if getattr(args, "save", None):
        rows.to_csv(args.save, index=False)
        print(f"Saved {len(rows)} rows to {args.save}")


def cmd_live_reconcile(_args) -> None:
    trader = LiveTrader()
    report = trader.reconcile_with_exchange()
    print(f"=== Exchange Reconciliation ({report.mode}) @ {report.run_at}Z ===")
    if report.error:
        print(f"  Exchange unreachable: {report.error}")
        print("  Not halted, but live placement stays blocked until a reconcile succeeds.")
        return
    print(f"  Fills detected   : {report.fills}")
    print(f"  Status changes   : {report.status_changes}")
    print(f"  Adopted ids      : {report.adopted}")
    print(f"  Pending unknown  : {report.pending_unknown}")
    print(f"  Orphans cancelled: {report.orphans_cancelled}")
    if report.unexplained:
        print("  UNEXPLAINED STATE (trading halted):")
        for item in report.unexplained:
            print(f"    - {item}")
    else:
        print("  No unexplained state.")


def cmd_live_clear_halt(_args) -> None:
    trader = LiveTrader()
    reason = trader.halt_reason()
    if reason is None:
        print("No trading halt is set.")
        return
    trader.clear_halt()
    print(f"Cleared trading halt: {reason}")


def cmd_poll_hko(args) -> None:
    stations = [s for s in get_active_stations(include_extended=True) if s.obs_source == "hko"]
    if not stations:
        print("No HKO-sourced stations configured.")
        return
    if getattr(args, "dry_run", False):
        # Fetch and parse only, so the live format can be checked before anything is stored.
        maxmin, temps = fetch_latest_records()
        print(f"Parsed {len(maxmin)} since-midnight max/min records and {len(temps)} 1-minute records.")
        for st in stations:
            rows = extract_station_records(st.hko_station_code, maxmin, temps)
            print(f"\n[{st.station_id} / HKO code {st.hko_station_code}] {len(rows)} matching records")
            for r in rows:
                print(f"  {r['source']:22} {r['obs_time_utc']}Z  temp={r['temp_c']}  "
                      f"max_since_midnight={r['max_since_midnight_c']}  min_since_midnight={r['min_since_midnight_c']}")
            if not rows:
                names = sorted({str(r['station']) for r in maxmin + temps})
                print(f"  Station names in the files: {names}")
        return
    df = poll_hko_latest(stations)
    print(f"Stored {len(df)} HKO observation records for {[s.station_id for s in stations]}.")


def cmd_live_status(_args) -> None:
    trader = LiveTrader()
    summary = trader.get_live_summary()
    print("=== Phase 3 Live Execution Engine Status ===")
    print(f"  Live Trading Enabled   : {summary['live_enabled']}")
    print(f"  Mode                   : {summary['mode']} (client ready: {summary['client_ready']})")
    print(f"  Circuit Breaker Tripped: {summary['circuit_breaker_tripped']}")
    print(f"  Today's Net Loss (UTC) : ${summary['daily_loss_usdc']:.2f} USDC (Max Allowed: ${summary['max_daily_drawdown_usdc']:.2f})")
    print(f"  Committed Exposure     : ${summary['portfolio_exposure_usdc']:.2f} USDC (Cap: ${summary['max_portfolio_exposure_usdc']:.2f})")
    print(f"  Trading Halt           : {summary['halt_reason'] or 'none'}")
    print(f"  Station Event Caps     : {trader.config.station_event_stake_caps}")
    print(f"  Orders Breakdown       : {summary['orders_breakdown']}")


def cmd_cancel_orders(args) -> None:
    if not any([args.station, args.market_id, args.bucket, args.all]):
        print("Specify --station <ID>, --market-id <ID>, --bucket <LABEL>, or --all to cancel orders.")
        return
    trader = LiveTrader()
    cancelled = trader.cancel_operator_orders(
        station_id=args.station,
        market_id=args.market_id,
        bucket_label=args.bucket,
        all_orders=args.all,
    )
    print(f"=== Operator Order Cancellation ({len(cancelled)} cancelled) ===")
    if not cancelled:
        print("  No matching working orders found.")
        return
    print(pd.DataFrame(cancelled).to_string(index=False))


def cmd_exit_position(args) -> None:
    if not any([args.station, args.market_id, args.bucket, args.all]):
        print("Specify --station <ID>, --market-id <ID>, --bucket <LABEL>, or --all to exit positions.")
        return

    trader = LiveTrader()
    live_res = trader.exit_position(
        station_id=args.station,
        market_id=args.market_id,
        bucket_label=args.bucket,
        all_positions=args.all,
    )
    cancelled = live_res["cancelled_orders"]
    exited_live = live_res["exited_positions"]

    exited_paper = []
    if not getattr(args, "live_only", False):
        exited_paper = exit_paper_positions(
            station_id=args.station,
            market_id=args.market_id,
            bucket_label=args.bucket,
            all_positions=args.all,
        )

    print("=== Operator Emergency Position Exit ===")
    print(f"  Working Live Orders Cancelled : {len(cancelled)}")
    if cancelled:
        print(pd.DataFrame(cancelled).to_string(index=False))

    print(f"\n  Live Positions Liquidated     : {len(exited_live)}")
    if exited_live:
        print(pd.DataFrame(exited_live).to_string(index=False))

    if not getattr(args, "live_only", False):
        print(f"\n  Paper Positions Liquidated    : {len(exited_paper)}")
        if exited_paper:
            print(pd.DataFrame(exited_paper).to_string(index=False))


def cmd_live_feed(args) -> None:
    feed = PolymarketLiveFeed(persist_to_db=True)
    loops = max(1, int(getattr(args, "loops", 1)))
    interval_sec = max(1, int(getattr(args, "interval_sec", 5)))
    for i in range(1, loops + 1):
        df = feed.push_live_portfolio_quotes(station_id=args.station)
        now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
        print(f"\n=== Real-Time CLOB Portfolio Order Feed [Push #{i} @ {now_str}] ===")
        if df.empty:
            print("  No active open positions found.")
        else:
            print(df.to_string(index=False))
            total_mtm = df["live_mtm_pnl"].sum()
            print(f"\n  Real-Time Aggregate Unrealized MtM PnL: ${total_mtm:+.2f} USDC")
        if i < loops:
            time.sleep(interval_sec)


def cmd_safe_passage_daemon(args) -> None:
    from src.security.signer_daemon import run_signer_http_daemon
    run_signer_http_daemon(host=args.host, port=args.port, key_file=args.key_file)


def main() -> None:
    parser = argparse.ArgumentParser(description="Polymarket Weather Trading Bot CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Show active stations and DuckDB row counts")
    sub.add_parser("live-status", help="Show Phase 3 live trading safety configuration and circuit breaker state")
    p_au = sub.add_parser("audit-settlements", help="Compare Polymarket's paid buckets with our daily highs per station and rule")
    p_au.add_argument("--days", type=int, default=180, help="Days back from yesterday (default: 180)")
    p_au.add_argument("--station", type=str, default=None, help="One settlement station (e.g. KDAL)")
    p_au.add_argument("--refresh", action="store_true", help="Fetch results again even if cached")
    p_au.add_argument("--no-fetch", action="store_true", help="Use stored results only")
    p_au.add_argument("--era", choices=["noaa", "wunderground", "aviationweather", "hko", "other", "unknown"], default=None,
                      help="Only markets whose rules cite this resolution source")
    p_au.add_argument("--min-coverage", type=float, default=DEFAULT_MIN_COVERAGE,
                      help="Share of the station's usual daily routine reports a day needs to count (default: 0.75)")
    p_au.add_argument("--show", type=float, default=8, help="Current-rule misses to list per station")
    p_au.add_argument("--save", type=str, default=None, help="Write every comparison row to this CSV")
    sub.add_parser("live-reconcile", help="Reconcile live orders, fills and positions with the exchange")
    sub.add_parser("live-clear-halt", help="Owner action: clear a trading halt after reviewing it")

    p_co = sub.add_parser("cancel-orders", help="Operator action: immediately cancel working maker orders")
    p_co.add_argument("--station", type=str, default=None, help="Cancel orders for station (e.g. KAUS)")
    p_co.add_argument("--market-id", type=str, default=None, help="Cancel orders for specific market ID")
    p_co.add_argument("--bucket", type=str, default=None, help="Cancel orders for specific bucket label")
    p_co.add_argument("--all", action="store_true", help="Cancel all working orders across all stations")

    p_ex = sub.add_parser("exit-position", help="Operator action: cancel working orders and liquidate held positions at best bid")
    p_ex.add_argument("--station", type=str, default=None, help="Exit positions for station (e.g. KAUS)")
    p_ex.add_argument("--market-id", type=str, default=None, help="Exit position for specific market ID")
    p_ex.add_argument("--bucket", type=str, default=None, help="Exit position for specific bucket label")
    p_ex.add_argument("--all", action="store_true", help="Emergency exit all open positions across all stations")
    p_ex.add_argument("--live-only", action="store_true", help="Only exit live positions (leave paper sandbox untouched)")

    p_lf = sub.add_parser("live-feed", help="Push real-time CLOB quotes for active positions without 15m delay")
    p_lf.add_argument("--station", type=str, default=None, help="Filter by station ID")
    p_lf.add_argument("--loops", type=int, default=1, help="Number of real-time push iterations (default: 1)")
    p_lf.add_argument("--interval-sec", type=int, default=5, help="Seconds between push iterations (default: 5)")

    p_sp = sub.add_parser("safe-passage-daemon", help="Run the isolated Zero-Knowledge Signer Vault Daemon")
    p_sp.add_argument("--host", type=str, default="127.0.0.1", help="Loopback bind host (default: 127.0.0.1)")
    p_sp.add_argument("--port", type=int, default=8788, help="Loopback bind port (default: 8788)")
    p_sp.add_argument("--key-file", type=str, default=None, help="Path to chmod 400 private key file")

    sub.add_parser("poll-metar", help="Poll real-time NOAA METAR observations for active stations")
    p_hko = sub.add_parser("poll-hko", help="Poll the latest Hong Kong Observatory readings")
    p_hko.add_argument("--dry-run", action="store_true", help="Fetch and parse only; print what would be stored")
    sub.add_parser("poll-nwp", help="Fetch live ECMWF, GFS, and HRRR forecasts")
    sub.add_parser("scan-markets", help="Discover active Polymarket temperature markets and snapshot orderbooks")

    p_bt = sub.add_parser("backtest-model", help="Run historical Model-vs-Market backtest scored on paid buckets")
    p_bt.add_argument("--era", type=str, default=None, help="Filter by rules era (aviationweather, hko, noaa, wunderground)")
    p_bt.add_argument("--station", type=str, default=None, help="Filter by station ID")
    p_bt.add_argument("--lead", type=int, default=0, help="Forecast lead days (0=same-day, 1=D+1, 2=D+2)")
    p_bt.add_argument("--show", type=int, default=15, help="Number of individual events to display")

    p_bf = sub.add_parser("backfill", help="Backfill historical IEM METAR + Open-Meteo NWP archives")
    p_bf.add_argument("--days", type=int, default=365, help="Number of historical days to backfill (default: 365)")
    p_bf.add_argument("--station", type=str, default=None, help="Optional single station ID to backfill (e.g. KATL or KEWR)")
    p_bf.add_argument("--all", action="store_true", help="Backfill all core and extended global stations (KDAL, KMIA, EGLC, RKSI, etc.)")
    p_bf.add_argument("--helpers", action="store_true", help="Backfill local mesoscale helper stations (KEWR, KJFK, KDTO, KMWL)")
    p_bf.add_argument("--audit-alternates", action="store_true", help="Backfill the alternate stations used by audit-settlements (KDFW, EGLL, KNYC, RKSS, KMDW)")
    p_bf.add_argument("--no-previous-runs", action="store_true", help="Skip the Open-Meteo previous-run (D+1/D+2 lead) download")
    p_bf.add_argument("--previous-runs-only", action="store_true", help="Only download previous-run (D+1/D+2 lead) forecasts")

    p_tr = sub.add_parser("train", help="Train XGBoost NWP Bias-Correction models (writes to models_staging/ by default)")
    p_tr.add_argument("--station", type=str, default=None, help="Train only a specific station ID (e.g. KLGA)")
    p_tr.add_argument("--prod", action="store_true", help="Write directly to live models/ instead of models_staging/")

    p_pm = sub.add_parser("promote-models", help="SAP Transport Gate: validate and promote staged models to live production")
    p_pm.add_argument("--station", type=str, default=None, help="Promote only a specific station ID")
    p_pm.add_argument("--force", action="store_true", help="Bypass MAE regression quality gate")
    p_pm.add_argument("--dry-run", action="store_true", help="Compare staged vs live models without promoting")

    p_rb = sub.add_parser("rollback-models", help="SAP Rollback: restore previous production models from models_archive/")
    p_rb.add_argument("--station", type=str, default=None, help="Rollback only a specific station ID")
    sub.add_parser("forecast", help="Print calibrated bucket probability distributions and target buy prices")

    p_ps = sub.add_parser("paper-scan", help="Run full Dual-Engine evaluation and log +EV paper trades")
    p_ps.add_argument("--allow-untrained", action="store_true", help="Also log paper trades for stations without a trained XGBoost model")
    p_ps.add_argument("--core-only", action="store_true", help="Scan strictly Core 6 high-predictability stations")

    p_pf = sub.add_parser("portfolio", help="Settle finished paper trades against METAR truth and display PnL")
    p_pf.add_argument("--reset", action="store_true", help="Clear all paper trades in DuckDB")
    p_pf.add_argument("--core-only", action="store_true", help="Display only Core 6 stations (RKSI, RKPK, EGLC, KMIA, WSSS, HKO)")

    p_st = sub.add_parser("settle", help="Alias for `portfolio`: grade and display paper-trading PnL")
    p_st.add_argument("--reset", action="store_true", help="Clear all paper trades in DuckDB")
    p_st.add_argument("--core-only", action="store_true", help="Display only Core 6 stations")

    p_wt = sub.add_parser("watch", help="Continuously run paper-scan and portfolio grading every N minutes")
    p_wt.add_argument("--interval", type=int, default=15, help="Minutes between scan cycles (default: 15)")
    p_wt.add_argument("--allow-untrained", action="store_true", help="Also log paper trades for stations without a trained XGBoost model")

    p_red = sub.add_parser("redeem", help="Redeem winning resolved weather market positions for USDC collateral")
    p_red.add_argument("--dry-run", action="store_true", default=False, help="Simulate redemption without sending transactions")

    args = parser.parse_args()
    dispatch = {
        "status": cmd_status,
        "live-status": cmd_live_status,
        "audit-settlements": cmd_audit_settlements,
        "backtest-model": cmd_backtest_model,
        "live-reconcile": cmd_live_reconcile,
        "live-clear-halt": cmd_live_clear_halt,
        "cancel-orders": cmd_cancel_orders,
        "exit-position": cmd_exit_position,
        "live-feed": cmd_live_feed,
        "safe-passage-daemon": cmd_safe_passage_daemon,
        "poll-metar": cmd_poll_metar,
        "poll-hko": cmd_poll_hko,
        "poll-nwp": cmd_poll_nwp,
        "scan-markets": cmd_scan_markets,
        "backfill": cmd_backfill,
        "train": cmd_train,
        "promote-models": cmd_promote_models,
        "rollback-models": cmd_rollback_models,
        "forecast": cmd_forecast,
        "paper-scan": cmd_paper_scan,
        "portfolio": cmd_portfolio,
        "settle": cmd_portfolio,
        "watch": cmd_watch,
        "redeem": cmd_redeem,
    }
    dispatch[args.command](args)


if __name__ == "__main__":
    main()
