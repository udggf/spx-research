"""
scripts/run_station_backtest.py
Replays historical weather prediction market days using DuckDB archives.
Evaluates the 6-stage WeatherExecutionEngine and computes backtest metrics.

Usage:
  python scripts/run_station_backtest.py --station KMIA --db data/weather_bot.duckdb
"""

import argparse
from datetime import datetime, timedelta
import os
import sys
from typing import List, Tuple

# Ensure repository root is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import duckdb
import pandas as pd

try:
    from src.execution.weather_replay import MetarObservation, WeatherReplayEngine, ReplayStationDayResult
except ImportError:
    from core.weather_replay import MetarObservation, WeatherReplayEngine, ReplayStationDayResult


def run_duckdb_backtest(
    db_path: str,
    station: str,
    start_date: str = "2026-10-01",
    end_date: str = "2026-11-06",
    bankroll_usd: float = 100.0,
    max_event_stake_usd: float = 10.0,
) -> List[ReplayStationDayResult]:
    """
    Connects to DuckDB and replays station days through the WeatherReplayEngine.
    """
    con = duckdb.connect(db_path, read_only=True)
    engine = WeatherReplayEngine(
        bankroll_usd=bankroll_usd,
        max_event_stake_usd=max_event_stake_usd,
    )
    results: List[ReplayStationDayResult] = []

    # Query historical truth records matching exact DuckDB schema
    df_truth = con.execute(
        """
        SELECT station_id, local_date, tmax_exact, tmax_integer, unit
        FROM daily_station_truth
        WHERE station_id = ? AND local_date BETWEEN ? AND ?
        ORDER BY local_date ASC
        """,
        [station, start_date, end_date],
    ).df()

    if df_truth.empty:
        print(f"[i] Query completed: 0 rows found for station '{station}' between {start_date} and {end_date} in {db_path}.")
        print("[i] The local database is an initialized repository replica. The full production dataset resides at /root/weatherbot/data/weather_bot.duckdb on the Stockholm VPS.")
        return []

    for _, row in df_truth.iterrows():
        day_str = str(row["local_date"])
        tmax = float(row["tmax_exact"] if pd.notnull(row["tmax_exact"]) else row["tmax_integer"])

        # Fetch METAR observations for that date
        df_metar = con.execute(
            """
            SELECT obs_time_utc, temp_f, dewpoint_c, wind_speed_kt, local_hour
            FROM metar_observations
            WHERE station_id = ? AND local_date = ?
            ORDER BY obs_time_utc ASC
            """,
            [station, day_str],
        ).df()

        metar_obs: List[MetarObservation] = []
        for _, m_row in df_metar.iterrows():
            t_dt = pd.to_datetime(m_row["obs_time_utc"])
            l_hour = float(m_row["local_hour"]) if pd.notnull(m_row["local_hour"]) else (t_dt.hour + t_dt.minute / 60.0)
            dewpoint_f = (float(m_row["dewpoint_c"]) * 9.0 / 5.0 + 32.0) if pd.notnull(m_row["dewpoint_c"]) else 50.0
            temp_f = float(m_row["temp_f"]) if pd.notnull(m_row["temp_f"]) else 70.0
            w_speed = float(m_row["wind_speed_kt"]) if pd.notnull(m_row["wind_speed_kt"]) else 5.0
            metar_obs.append(
                MetarObservation(
                    timestamp=t_dt.to_pydatetime(),
                    temp_f=temp_f,
                    dewpoint_f=dewpoint_f,
                    wind_speed_kt=w_speed,
                    solar_hour=l_hour,
                )
            )

        # Join polymarket_markets with latest orderbook_snapshots
        df_brackets = con.execute(
            """
            SELECT m.market_id, m.bucket_label, m.lower_bound, m.upper_bound, s.best_ask_yes
            FROM polymarket_markets m
            JOIN (
                SELECT market_id, best_ask_yes
                FROM orderbook_snapshots
                QUALIFY ROW_NUMBER() OVER (PARTITION BY market_id ORDER BY captured_at DESC) = 1
            ) s ON m.market_id = s.market_id
            WHERE m.station_id = ? AND m.target_date = ?
            """,
            [station, day_str],
        ).df()

        brackets: List[Tuple[str, float, float, float]] = []
        for _, b_row in df_brackets.iterrows():
            if pd.notnull(b_row["best_ask_yes"]) and pd.notnull(b_row["lower_bound"]):
                brackets.append((
                    str(b_row["bucket_label"]),
                    float(b_row["lower_bound"]),
                    float(b_row["upper_bound"]),
                    float(b_row["best_ask_yes"]),
                ))

        if not brackets:
            continue

        res = engine.replay_station_day(
            station=station,
            date_str=day_str,
            observations=metar_obs,
            available_brackets=brackets,
            actual_tmax_f=tmax,
            nwp_mean_f=tmax, # Or load from nwp_forecasts
        )
        results.append(res)

    return results


def print_backtest_report(results: List[ReplayStationDayResult]):
    """
    Prints a formatted summary table of backtest results.
    """
    if not results:
        return

    print("\n### Replay Backtest Performance Summary\n")
    print("| Date | Station | Actual High | Winning Bracket | Trades | Staked ($) | Payout ($) | Net PnL ($) | ROI (%) |")
    print("|---|---|---|---|---|---|---|---|---|")

    tot_staked = 0.0
    tot_payout = 0.0
    tot_pnl = 0.0
    wins = 0

    for r in results:
        tot_staked += r.total_staked_usd
        tot_payout += r.gross_payout_usd
        tot_pnl += r.net_pnl_usd
        if r.net_pnl_usd > 0:
            wins += 1

        print(
            f"| {r.date_str} | {r.station} | {r.actual_tmax_f:.1f}° | {r.winning_bracket_id} | "
            f"{len(r.orders_executed)} | ${r.total_staked_usd:.2f} | ${r.gross_payout_usd:.2f} | "
            f"${r.net_pnl_usd:+.2f} | {r.roi_pct:+.1f}% |"
        )

    win_rate = (wins / len(results) * 100.0) if results else 0.0
    tot_roi = (tot_pnl / tot_staked * 100.0) if tot_staked > 0 else 0.0

    print("\n**Aggregate Metrics**:")
    print(f"- Total Station Days: {len(results)}")
    print(f"- Profitable Days: {wins} ({win_rate:.1f}% win rate)")
    print(f"- Total Capital Staked: ${tot_staked:.2f}")
    print(f"- Net Realized PnL: ${tot_pnl:+.2f}")
    print(f"- Aggregate ROI: {tot_roi:+.1f}%\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Replay DuckDB Weather Trading Data")
    parser.add_argument("--station", default="KMIA", help="Station code (e.g. KMIA, KDAL)")
    parser.add_argument("--db", default="data/weather_bot.duckdb", help="Path to weather_bot.duckdb")
    parser.add_argument("--start", default="2026-10-01", help="Start date (YYYY-MM-DD)")
    parser.add_argument("--end", default="2026-11-06", help="End date (YYYY-MM-DD)")
    args = parser.parse_args()

    res = run_duckdb_backtest(args.db, args.station, args.start, args.end)
    print_backtest_report(res)
