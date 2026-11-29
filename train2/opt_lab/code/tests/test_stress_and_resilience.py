"""
Stress, Concurrency, and Fault-Tolerance Regression Test Suite for WeatherBot.
Tests high concurrency, journal recovery under abrupt termination,
randomized Monte-Carlo pricing boundaries, and burst observation cancellation.
"""

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
import random
import time
import pytest

from src.storage.db import get_connection
from src.execution.paper_trader import compute_fractional_kelly_stake, MAX_ASK_PRICE, MIN_ASK_PRICE
from src.execution.live_trader import (
    LiveTrader, LiveTraderConfig, LiveOrderRecord,
    append_recovery_spool, replay_recovery_spool, get_recovery_spool_path
)
from src.config.stations import STATIONS


def test_concurrent_duckdb_lock_stress(tmp_path, monkeypatch):
    """Stress-tests DuckDB lock-contention retry across 10 concurrent threads."""
    db_file = str(tmp_path / "test_stress_lock.duckdb")
    monkeypatch.setenv("DUCKDB_PATH", db_file)

    def write_worker(worker_id: int):
        for i in range(15):
            conn = get_connection(timeout_seconds=15.0, retry_interval=0.05)
            now = datetime.now(timezone.utc).replace(tzinfo=None)
            conn.execute("""
                INSERT INTO live_orders (
                    order_id, market_id, token_id, station_id, target_date, bucket_label,
                    side, price, size, stake_usdc, order_type, status, created_at, updated_at
                ) VALUES (?, 'mkt_stress', 'tok_stress', 'KLGA', '2026-11-05', '70-71°F',
                          'BUY', 0.25, 20.0, 5.0, 'MAKER', 'RESTING', ?, ?)
            """, [f"stress_{worker_id}_{i}_{time.time_ns()}", now, now])
            # Small randomized sleep to trigger overlapping lock contention
            time.sleep(random.uniform(0.005, 0.02))
            conn.close()
        return True

    with ThreadPoolExecutor(max_workers=10) as executor:
        futures = [executor.submit(write_worker, wid) for wid in range(10)]
        results = [f.result() for f in futures]

    assert all(results)
    conn = get_connection()
    count = conn.execute("SELECT COUNT(*) FROM live_orders").fetchone()[0]
    assert count == 150
    conn.close()


def test_monte_carlo_pricing_and_sizing_invariants():
    """Fuzzes 1,000 random (model_prob, ask_price) pairs to verify math invariants."""
    random.seed(42)
    for _ in range(1000):
        model_prob = random.uniform(0.001, 0.999)
        ask_price = random.uniform(0.001, 0.999)
        bankroll = random.uniform(5.0, 500.0)

        res = compute_fractional_kelly_stake(
            model_prob=model_prob,
            ask_price=ask_price,
            bankroll_usdc=bankroll,
            shrinkage_w=0.65,
            max_trusted_edge=0.20,
        )

        stake = res["stake_usdc"]
        raw_edge = res["edge"]
        shrunk_edge = res.get("shrunk_edge", raw_edge)

        # Invariant 1: Stake can NEVER be negative
        assert stake >= 0.0

        # Invariant 2: Over-cap rejection (> 75c entry is forbidden)
        if ask_price > MAX_ASK_PRICE or ask_price < MIN_ASK_PRICE:
            assert stake == 0.0

        # Invariant 3: Negative or sub-threshold edge gets ZERO stake
        if raw_edge < 0.06 or shrunk_edge < 0.06:
            assert stake == 0.0

        # Invariant 4: Fractional Kelly sizing never exceeds bucket cap ($15.00)
        assert stake <= 15.0


def test_recovery_spool_stress_replay(tmp_path, monkeypatch):
    """Stress-tests journal crash-spool recovery under simulated power loss."""
    db_file = str(tmp_path / "test_spool_recovery.duckdb")
    monkeypatch.setenv("DUCKDB_PATH", db_file)
    monkeypatch.setenv("RECOVERY_SPOOL_PATH", str(tmp_path / "order_recovery.jsonl"))

    conn = get_connection(db_file)
    now = datetime.now(timezone.utc).replace(tzinfo=None)

    # 1. Pre-seed 50 orders in PENDING_SUBMIT state (as execute_live_order Phase 1 does)
    for i in range(50):
        conn.execute("""
            INSERT INTO live_orders (
                order_id, market_id, token_id, station_id, target_date, bucket_label,
                side, price, size, stake_usdc, order_type, status, created_at, updated_at
            ) VALUES (?, ?, ?, 'KMIA', '2026-11-05', '80-81°F',
                      'BUY', 0.25, 20.0, 5.0, 'MAKER', 'PENDING_SUBMIT', ?, ?)
        """, [f"ord_spool_{i}", f"mkt_{i}", f"tok_{i}", now, now])
    conn.close()

    # 2. Append 50 in-flight updates to WAL crash-spool (as happens before crash)
    for i in range(50):
        append_recovery_spool({
            "order_id": f"ord_spool_{i}",
            "client_order_id": f"ord_spool_{i}",
            "exchange_order_id": f"clob_ord_{i}",
            "status": "UNKNOWN_IN_FLIGHT",
            "detail": "Simulated mid-flight crash recovery",
            "filled_size": 0.0,
        })

    # 3. Replay recovery spool into DuckDB
    replayed = replay_recovery_spool(db_path=db_file)
    assert replayed == 50

    # 4. Spool file should now be cleanly unlinked/rotated
    spool_path = get_recovery_spool_path()
    assert not spool_path.exists()

    # 5. Verify all 50 orders in DB were transitioned to UNKNOWN_IN_FLIGHT with clob_order_ids
    conn = get_connection(db_file)
    count = conn.execute("SELECT COUNT(*) FROM live_orders WHERE status = 'UNKNOWN_IN_FLIGHT' AND clob_order_id IS NOT NULL").fetchone()[0]
    assert count == 50
    conn.close()


def test_burst_observation_cancel_stress(tmp_path, monkeypatch):
    """Stress-tests rapid interleaved observations and order cancellations."""
    db_file = str(tmp_path / "test_burst_cancel.duckdb")
    monkeypatch.setenv("DUCKDB_PATH", db_file)

    st = STATIONS["RKSI"]
    trader = LiveTrader(LiveTraderConfig(enabled=False, core_only=False))
    now_utc = datetime.now(timezone.utc)
    local_today = now_utc.astimezone(ZoneInfo(st.timezone)).date()
    base_time = now_utc.replace(tzinfo=None) - timedelta(minutes=45)

    # Place 30 orders at t = 0 to 29 minutes
    for i in range(30):
        t_ord = base_time + timedelta(minutes=i)
        trader._record_order(LiveOrderRecord(
            order_id=f"burst_ord_{i}",
            market_id="mkt_burst",
            token_id=f"tok_{i}",
            station_id="RKSI",
            target_date=local_today.isoformat(),
            bucket_label=f"{15+i%5}°C",
            side="BUY",
            price=0.20,
            size=10.0,
            stake_usdc=2.0,
            order_type="MAKER_POST_ONLY",
            status="RESTING",
            clob_order_id=f"dry_run_{i}",
            created_at=t_ord,
        ))

    # Observation lands at minute 15: orders 0..14 should cancel, 15..29 should remain RESTING
    obs_time = base_time + timedelta(minutes=15)
    conn = get_connection()
    conn.execute("""
        INSERT INTO metar_observations (
            station_id, obs_time_utc, temp_c, dewpoint_c, wind_dir_deg, wind_speed_kt,
            raw_metar, source
        ) VALUES ('RKSI', ?, 18.0, 10.0, 270, 5, 'METAR RKSI ...', 'aviationweather')
    """, [obs_time])
    conn.close()

    cancelled = trader.cancel_orders_on_new_report([st])
    cancelled_ids = {c[0] for c in cancelled}

    # Orders 0 through 14 were placed BEFORE minute 15 -> must be cancelled
    for i in range(15):
        assert f"burst_ord_{i}" in cancelled_ids

    # Orders 15 through 29 were placed AT or AFTER minute 15 -> must NOT be cancelled
    for i in range(15, 30):
        assert f"burst_ord_{i}" not in cancelled_ids


def test_hot_reload_model_resilience(tmp_path, monkeypatch):
    """
    Verifies that model files can be retrained and hot-swapped while the bot is running,
    and that corrupted or half-written model files gracefully fall back without crashing.
    """
    from src.models.xgboost_mos import predict_station_distribution, model_paths, _save_or_remove
    from xgboost import XGBRegressor
    import numpy as np
    import json
    import os
    import pytest

    fake_models_dir = tmp_path / "models"
    fake_models_dir.mkdir()
    monkeypatch.setenv("MODEL_DIR", str(fake_models_dir))

    X = np.random.randn(20, 2)
    y = np.random.randn(20)
    xgb = XGBRegressor(n_estimators=2, max_depth=1)
    xgb.fit(X, y)

    target_path = fake_models_dir / "KLGA_stage_A.json"
    _save_or_remove(xgb, target_path)
    assert target_path.exists()

    target_path.write_text("{invalid_json_corrupted:", encoding="utf-8")

    try:
        dist = predict_station_distribution("KLGA", "2026-11-06", unit="F")
    except Exception as exc:
        pytest.fail(f"predict_station_distribution crashed on corrupted model file: {exc}")


def test_sap_staging_isolation_quality_gate_and_rollback(tmp_path, monkeypatch):
    """
    SAP-style DEV/QAS -> PRD Transport & Rollback stress test:
    1. Training/writing to `models_staging/` never alters live `models/` (PRD).
    2. Quality Gate blocks promoting a model whose MAE regressed beyond threshold.
    3. Smoke-test blocks promoting a corrupted `.json` model even when `force=True`.
    4. Promoting a valid improved model atomically updates PRD and backs up the prior PRD to `models_archive/`.
    5. `rollback_station_model` atomically restores the prior PRD model from `models_archive/`.
    """
    from src.models.xgboost_mos import (
        _read_meta,
        _save_or_remove,
        compare_staged_vs_prod,
        model_paths,
        promote_station_model,
        rollback_station_model,
    )
    from xgboost import XGBRegressor
    import numpy as np
    import json

    prd_dir = tmp_path / "models_prd"
    stg_dir = tmp_path / "models_staging"
    arc_dir = tmp_path / "models_archive"
    prd_dir.mkdir()
    stg_dir.mkdir()
    arc_dir.mkdir()

    monkeypatch.setenv("MODEL_DIR", str(prd_dir))
    monkeypatch.setenv("MODEL_STAGING_DIR", str(stg_dir))
    monkeypatch.setenv("MODEL_ARCHIVE_DIR", str(arc_dir))

    X = np.random.randn(24, 3)
    y = np.random.randn(24)
    xgb_prod = XGBRegressor(n_estimators=2, max_depth=1)
    xgb_prod.fit(X, y)

    # 1. Seed initial Production (PRD) model for KLGA (B2 MAE = 0.80)
    prd_paths = model_paths("KLGA", base_dir=prd_dir)
    _save_or_remove(xgb_prod, prd_paths["A"])
    _save_or_remove(xgb_prod, prd_paths["B2"])
    prd_paths["meta"].write_text(json.dumps({
        "station_id": "KLGA",
        "total_days": 120,
        "prior_mos_mae": 1.10,
        "xgb_mos_mae": 0.80,
        "calibrated_sigma": 1.05,
    }), encoding="utf-8")

    # 2. Write a degraded candidate model in Staging (B2 MAE = 1.25 -> +0.45 worse)
    stg_paths = model_paths("KLGA", base_dir=stg_dir)
    _save_or_remove(xgb_prod, stg_paths["A"])
    _save_or_remove(xgb_prod, stg_paths["B2"])
    stg_paths["meta"].write_text(json.dumps({
        "station_id": "KLGA",
        "total_days": 121,
        "prior_mos_mae": 1.35,
        "xgb_mos_mae": 1.25,
        "calibrated_sigma": 1.40,
    }), encoding="utf-8")

    # Live PRD must be completely untouched by staging writes
    assert _read_meta("KLGA")["xgb_mos_mae"] == 0.80

    # Quality Gate must block the degraded model
    res_degraded = promote_station_model("KLGA", force=False)
    assert res_degraded["gate_passed"] is False
    assert res_degraded["promoted"] is False
    assert _read_meta("KLGA")["xgb_mos_mae"] == 0.80

    # 3. Corrupt the staged B2 model file -> even force=True must refuse corrupt binary/JSON
    stg_paths["B2"].write_text("{corrupt_model_payload", encoding="utf-8")
    res_corrupt = promote_station_model("KLGA", force=True)
    assert res_corrupt["promoted"] is False
    assert "failed XGBoost load check" in res_corrupt["gate_reason"]
    assert _read_meta("KLGA")["xgb_mos_mae"] == 0.80

    # 4. Write a valid improved candidate model in Staging (B2 MAE = 0.72)
    _save_or_remove(xgb_prod, stg_paths["B2"])
    stg_paths["meta"].write_text(json.dumps({
        "station_id": "KLGA",
        "total_days": 125,
        "prior_mos_mae": 1.02,
        "xgb_mos_mae": 0.72,
        "calibrated_sigma": 0.98,
    }), encoding="utf-8")

    res_ok = promote_station_model("KLGA", force=False)
    assert res_ok["gate_passed"] is True
    assert res_ok["promoted"] is True
    assert res_ok["archived_previous_prod"] is True
    assert _read_meta("KLGA")["xgb_mos_mae"] == 0.72

    # 5. Rollback to previous PRD model (0.80)
    rb_res = rollback_station_model("KLGA")
    assert rb_res["rolled_back"] is True
    assert _read_meta("KLGA")["xgb_mos_mae"] == 0.80


def test_single_station_failure_bulkhead_holds_other_stations(tmp_path, monkeypatch):
    """
    Bulkhead Isolation Test:
    If one station (KLGA) throws an unexpected internal exception during market evaluation,
    the bulkhead catches it, marks KLGA as `SKIP (EVAL_ERROR: ...)`, and still evaluates
    and prices all other healthy stations (e.g. KORD) without crashing the loop.
    """
    from datetime import date, datetime, timezone
    from src.config.stations import STATIONS
    from src.execution.paper_trader import evaluate_markets_for_paper_trading
    from src.models.xgboost_mos import StationForecastDistribution
    from src.storage.db import get_connection

    db_file = tmp_path / "bulkhead_eval.duckdb"
    monkeypatch.setenv("DUCKDB_PATH", str(db_file))

    conn = get_connection()
    now_naive = datetime.now(timezone.utc).replace(tzinfo=None)
    tomorrow = date(2026, 11, 8)

    # Seed complete 3-bucket partitions for both KLGA and KORD
    buckets = [
        ("b1", "59°F or below", -999.0, 59.0, 0.15),
        ("b2", "60-64°F", 60.0, 64.0, 0.20),
        ("b3", "65°F or higher", 65.0, 999.0, 0.65),
    ]
    for sid in ("KLGA", "KORD"):
        for suffix, label, lo, hi, ask in buckets:
            mid = f"{sid}_{suffix}"
            conn.execute("""
                INSERT INTO polymarket_markets (
                    market_id, event_slug, station_id, target_date, bucket_label,
                    lower_bound, upper_bound, yes_token_id, no_token_id, active
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, TRUE)
            """, [mid, f"evt_{sid}", sid, tomorrow, label, lo, hi, f"tok_{mid}", f"no_{mid}"])
            conn.execute("""
                INSERT INTO orderbook_snapshots (
                    market_id, captured_at, best_bid_yes, best_ask_yes, midpoint_yes, bid_size_yes, ask_size_yes
                ) VALUES (?, ?, ?, ?, ?, 100.0, 100.0)
            """, [mid, now_naive, round(ask - 0.02, 2), ask, round(ask - 0.01, 2)])
    conn.close()

    monkeypatch.setattr("src.execution.paper_trader.lead_days_for", lambda sid, td: 0)
    monkeypatch.setattr("src.execution.paper_trader.detect_prefrontal_thermal_compression", lambda sid, td: False)

    def faulty_predict(station_id, target_date, unit="F", lead_days=None):
        if station_id == "KLGA":
            raise RuntimeError("Simulated corrupt feature matrix on KLGA")
        return StationForecastDistribution(
            station_id=station_id,
            target_date=target_date,
            raw_nwp_mean=62.0,
            predicted_bias=0.5,
            mu_corrected=62.5,
            sigma_calibrated=1.5,
            unit=unit,
            is_trained=True,
            stage="A",
        )

    monkeypatch.setattr("src.execution.paper_trader.predict_station_distribution", faulty_predict)

    df_eval = evaluate_markets_for_paper_trading(
        [STATIONS["KLGA"], STATIONS["KORD"]],
        require_trained_model=True,
    )
    assert not df_eval.empty
    klga_decisions = set(df_eval[df_eval["station_id"] == "KLGA"]["decision"])
    kord_decisions = set(df_eval[df_eval["station_id"] == "KORD"]["decision"])

    assert klga_decisions == {"SKIP (EVAL_ERROR: RuntimeError)"}
    assert len(kord_decisions) > 0
    assert all("EVAL_ERROR" not in d for d in kord_decisions)


def test_collector_outage_bulkhead_in_paper_scan(tmp_path, monkeypatch):
    """
    Proves that simultaneous outages in METAR polling, HKO polling, and single-station NWP
    fetching do NOT prevent stale-order cancellation or market evaluation from running.
    """
    import argparse
    import pandas as pd
    import cli

    called = {"cancel_checked": False, "evaluated": False, "nwp_Attempts": []}

    def boom_metar(*_a, **_kw):
        raise ConnectionError("NOAA AviationWeather 503 Service Unavailable")

    def boom_hko(*_a, **_kw):
        raise TimeoutError("HKO API read timed out")

    def flaky_nwp(st, **_kw):
        called["nwp_Attempts"].append(st.station_id)
        if st.station_id == "KLGA":
            raise RuntimeError("Open-Meteo 429 rate limit on KLGA")

    class DummyLiveTrader:
        def cancel_orders_on_new_report(self, stations):
            called["cancel_checked"] = True
            return []

    def fake_scan_markets(stations, snapshot_books=True):
        return pd.DataFrame()

    def fake_evaluate(stations, require_trained_model=True, core_only=False):
        called["evaluated"] = True
        return pd.DataFrame()

    monkeypatch.setattr(cli, "poll_live_metar", boom_metar)
    monkeypatch.setattr(cli, "poll_hko_latest", boom_hko)
    monkeypatch.setattr(cli, "fetch_nwp_for_station", flaky_nwp)
    monkeypatch.setattr(cli, "scan_active_weather_markets", fake_scan_markets)
    monkeypatch.setattr(cli, "evaluate_markets_for_paper_trading", fake_evaluate)
    monkeypatch.setattr("src.execution.live_trader.LiveTrader", DummyLiveTrader)

    args = argparse.Namespace(core_only=False, allow_untrained=False)
    # Must complete without raising despite METAR, HKO, and KLGA NWP throwing exceptions
    cli.cmd_paper_scan(args)

    assert called["cancel_checked"] is True
    assert called["evaluated"] is True
    assert "KLGA" in called["nwp_Attempts"]
    assert "KORD" in called["nwp_Attempts"]


def test_vault_daemon_outage_bulkhead_fails_closed(tmp_path, monkeypatch):
    """
    Proves that if the Safe Passage Signer Daemon is unreachable (e.g. crashed or port closed),
    LiveTrader fails closed cleanly without throwing unhandled exceptions that crash the bot.
    """
    from datetime import datetime, timezone
    from src.execution.live_trader import LiveTrader, LiveTraderConfig

    live_db = tmp_path / "vault_outage_live.duckdb"
    mkt_db = tmp_path / "vault_outage_mkt.duckdb"

    cfg = LiveTraderConfig(
        enabled=True,
        dry_run=False,
        private_key=None,
        safe_passage_url="http://127.0.0.1:59997",  # closed port
        live_db_path=str(live_db),
        market_db_path=str(mkt_db),
        core_only=False,
    )
    trader = LiveTrader(cfg)

    # 1. Reconcile against dead daemon must return structured error report, never raise
    rec = trader.reconcile_with_exchange()
    assert rec.error is not None
    assert "exchange query failed" in rec.error

    # 2. Force last_reconciled_at to test order placement when vault goes down mid-cycle
    trader._last_reconciled_at = datetime.now(timezone.utc).replace(tzinfo=None)
    res = trader.place_maker_order(
        market_id="mkt_1",
        token_id="tok_1",
        station_id="HKO",
        target_date="2026-11-08",
        bucket_label="28°C",
        model_prob=0.45,
        best_bid=0.10,
        best_ask=0.12,
        desired_stake_usdc=2.0,
        quote_captured_at=datetime.now(timezone.utc),
        refresh_realtime_quote=False,
    )
    assert res["success"] is False
    assert "CLOB_SUBMISSION_UNKNOWN" in res["reason"]
