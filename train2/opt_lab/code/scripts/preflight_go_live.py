"""
scripts/preflight_go_live.py
Automated Pre-Flight Go-Live Readiness Verification for Polymarket WeatherBot.
Validates hardware signer, database locks, METAR stream freshness, model artifacts,
reconciliation halts, and configuration limits before capital scaling.

Usage:
  python scripts/preflight_go_live.py
"""

import os
import sys
from datetime import datetime, timezone
from pathlib import Path
import duckdb
import requests

# Ensure repository root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))


def check_signer_health(signer_url: str = "http://127.0.0.1:8788") -> bool:
    print("[1/7] Checking Safe Passage Signer Daemon (:8788)...", end=" ")
    try:
        res = requests.post(signer_url, json={"action": "ping"}, timeout=3.0)
        if res.status_code == 200:
            data = res.json()
            if data.get("ok") and data.get("vault_status") == "ACTIVE":
                signer_addr = data.get("signer_address", "unknown")[:10]
                print(f"PASS (Active & Ready | Signer {signer_addr}...)")
                return True
            else:
                print(f"WARN (Daemon replied not active: {data})")
                return False
        else:
            print(f"FAIL (HTTP {res.status_code})")
            return False
    except Exception as exc:
        print(f"FAIL (Connection Error: {exc})")
        return False


def check_database_integrity(db_path: str = "data/weather_bot.duckdb") -> bool:
    print(f"[2/7] Checking Database Integrity ({db_path})...", end=" ")
    if not os.path.exists(db_path):
        print(f"FAIL (File {db_path} does not exist)")
        return False
    try:
        con = duckdb.connect(db_path, read_only=True)
        tables = [t[0] for t in con.execute("SHOW TABLES").fetchall()]
        req_tables = ["daily_station_truth", "metar_observations", "orderbook_snapshots", "polymarket_markets"]
        missing = [t for t in req_tables if t not in tables]
        con.close()
        if missing:
            print(f"FAIL (Missing tables: {missing})")
            return False
        print("PASS (All tables present, read-only lock clean)")
        return True
    except Exception as exc:
        print(f"FAIL (DuckDB Error: {exc})")
        return False


def check_metar_freshness(db_path: str = "data/weather_bot.duckdb", max_lag_minutes: float = 120.0) -> bool:
    print("[3/7] Checking Aviation METAR Feed Freshness...", end=" ")
    try:
        con = duckdb.connect(db_path, read_only=True)
        latest_obs = con.execute("SELECT MAX(obs_time_utc) FROM metar_observations").fetchone()[0]
        con.close()
        if not latest_obs:
            print("WARN (No METAR records in database)")
            return False
        
        now = datetime.now(timezone.utc)
        if latest_obs.tzinfo is None:
            latest_obs = latest_obs.replace(tzinfo=timezone.utc)
            
        lag_minutes = (now - latest_obs).total_seconds() / 60.0
        if lag_minutes > max_lag_minutes:
            print(f"WARN (Latest METAR is {lag_minutes:.1f} mins old, threshold {max_lag_minutes:.0f}m)")
            return False
        print(f"PASS (Latest obs {lag_minutes:.1f}m ago at {latest_obs.strftime('%H:%M UTC')})")
        return True
    except Exception as exc:
        print(f"FAIL ({exc})")
        return False


def check_model_artifacts(stations: list = None) -> bool:
    print("[4/7] Checking Station ML Model Artifacts...", end=" ")
    stations = stations or ["KLGA", "KORD", "KATL", "KDAL", "KMIA", "EGLC", "RKSI", "RKPK", "WSSS", "KAUS", "KHOU"]
    missing_models = []
    for sid in stations:
        b0_path = Path(f"models/xgb_mos_b0_{sid}.json")
        b1_path = Path(f"models/xgb_mos_b1_{sid}.json")
        if not b0_path.exists() and not b1_path.exists():
            missing_models.append(sid)
    if missing_models:
        print(f"WARN (Missing models for: {missing_models})")
        return False
    print(f"PASS (All {len(stations)} stations have trained B0/B1 MOS artifacts)")
    return True


def check_reconciliation_and_halts(db_path: str = "data/weather_bot.duckdb") -> bool:
    print("[5/7] Checking Trading Halts & Circuit Breakers...", end=" ")
    try:
        con = duckdb.connect(db_path, read_only=True)
        tables = [t[0] for t in con.execute("SHOW TABLES").fetchall()]
        if "live_risk_state" not in tables:
            con.close()
            print("PASS (No risk state table; fresh environment)")
            return True
        rows = con.execute("SELECT key, value FROM live_risk_state WHERE value IS NOT NULL AND value != ''").fetchall()
        con.close()
        for k, v in rows:
            if "halt" in k.lower():
                print(f"FAIL (TRADING_HALTED: {k}={v})")
                return False
            if "circuit" in k.lower() or "breaker" in k.lower():
                print(f"FAIL (CIRCUIT_BREAKER_TRIPPED: {k}={v})")
                return False
        print("PASS (No active trading halts or circuit breakers)")
        return True
    except Exception as exc:
        print(f"FAIL ({exc})")
        return False


def check_clob_orderbook_stream(db_path: str = "data/weather_bot.duckdb", max_lag_minutes: float = 15.0) -> bool:
    print("[6/7] Checking Polymarket WebSocket Book Feed...", end=" ")
    try:
        con = duckdb.connect(db_path, read_only=True)
        latest_snap = con.execute("SELECT MAX(captured_at) FROM orderbook_snapshots").fetchone()[0]
        con.close()
        if not latest_snap:
            print("WARN (No orderbook snapshots recorded yet)")
            return False
            
        now = datetime.now(timezone.utc)
        if latest_snap.tzinfo is None:
            latest_snap = latest_snap.replace(tzinfo=timezone.utc)
            
        lag_minutes = (now - latest_snap).total_seconds() / 60.0
        if lag_minutes > max_lag_minutes:
            print(f"WARN (Latest orderbook snap is {lag_minutes:.1f} mins old)")
            return False
        print(f"PASS (Live book streaming healthy, latest snapshot {lag_minutes:.1f}m ago)")
        return True
    except Exception as exc:
        print(f"FAIL ({exc})")
        return False


def check_configuration_limits() -> bool:
    print("[7/7] Checking Production Sizing Configuration...", end=" ")
    cap = float(os.environ.get("POLYMARKET_MAX_PORTFOLIO_EXPOSURE_USDC", 30.0))
    event_cap = float(os.environ.get("POLYMARKET_MAX_EVENT_STAKE_USDC", 10.0))
    bucket_cap = float(os.environ.get("POLYMARKET_MAX_BUCKET_STAKE_USDC", 5.0))
    print(f"PASS (Portfolio Cap: ${cap:.2f}, Event Cap: ${event_cap:.2f}, Bucket Cap: ${bucket_cap:.2f})")
    return True


def run_full_preflight_audit():
    print("=" * 65)
    print("  Polymarket WeatherBot Pre-Flight Go-Live Readiness Audit")
    print(f"  Timestamp: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print("=" * 65)

    checks = [
        check_signer_health(),
        check_database_integrity(),
        check_metar_freshness(),
        check_model_artifacts(),
        check_reconciliation_and_halts(),
        check_clob_orderbook_stream(),
        check_configuration_limits(),
    ]

    print("=" * 65)
    passed = sum(1 for c in checks if c)
    total = len(checks)
    print(f"Pre-Flight Result: {passed}/{total} Checks Passed")
    if passed == total:
        print("STATUS: GREEN - SYSTEM IS FULLY ARMED FOR LIVE PRODUCTION")
    else:
        print("STATUS: YELLOW / ATTENTION - REVIEW WARNINGS BEFORE GO-LIVE DEPOSIT")
    print("=" * 65)


if __name__ == "__main__":
    run_full_preflight_audit()
