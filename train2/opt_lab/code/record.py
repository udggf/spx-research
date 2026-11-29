"""Record tonight's quotes (SPEC §11, KICKOFF M4a): the underlying and today's options around spot, open to close.

    python record.py --env preview

The IBKR connection is read-only, so the recorder cannot place an order. Start it before the open (a systemd timer,
`docs/guides/SETUP_PREVIEW_SERVER.md`): it waits for the owner's `data.record_from` (the options' pre-market session,
say) or the regular open, whichever is earlier, by the exchange calendar, and stops at the close.
Until the engine exists it uses the engine's client ID. Exit 0: the night is recorded, or there is no session
today. A lost or refused connection is logged and retried until the close; the recorder is read-only, so a retry
can never send an order. Exit 1: any other problem (a bad config, too many lines, no options today), with the
reason in the event log. On Windows it keeps the computer awake while it runs
(`docs/guides/SETUP_RECORDING_WINDOWS.md`).

    python record.py --env preview --summary

prints the latest recorded night: its events, and how many quotes came in and of which data type.
"""
from __future__ import annotations

import argparse
import sys
import time as systime
from datetime import date, time, timedelta
from pathlib import Path
from typing import Callable

from adapters.broker import BrokerDisconnected, MarketData
from adapters.ibkr import IbkrMarketData
from core import config, delay, eventlog, release
from core.clock import BRISBANE, Clock, SystemClock, at_et
from core.keepawake import keep_awake
from core.market_hours import MarketHours, Xnys
from core.recorder import POLL_SECONDS, Recorder, RecorderError

ROOT = Path(__file__).resolve().parent
RECONNECT_SECONDS = 60  # wait between connection attempts; read-only, so retrying never sends an order


def run(
    env: str,
    config_path: Path,
    clock: Clock,
    hours: MarketHours,
    source_for: Callable[[config.RecordingConfig], MarketData],
    provenance: str,
) -> str:
    """Record one session; return a one-line summary. Raises on anything that stops the recording."""
    loaded = config.load_for_recording(config_path, env)
    cfg = loaded.config
    symbol = cfg.underlyings[0]
    day = clock.now().date()
    market = hours.hours(day)
    if market is None:
        return f"{day}: not a trading session (XNYS); nothing to record"
    if clock.now() >= market.close:
        return f"{day}: after the {market.close:%H:%M} ET close; nothing to record"

    conn = eventlog.open_log(cfg.eventlog)
    source = source_for(cfg)
    recorder: Recorder | None = None
    try:
        source.connect()
        kind = source.account_kind()
        if kind != config.ACCOUNT_FOR[env]:
            raise RecorderError(f"the {env} config reached a {kind} account; it must be {config.ACCOUNT_FOR[env]}")
        eventlog.append_recorder_event(
            conn, clock.now(), "started",
            f"{env}, {symbol}, {cfg.data.market_data_type} data, code {provenance}, config sha256 {loaded.sha256}",
        )
        start = min(at_et(day, cfg.data.record_from), market.open)  # the owner's start, never after the open
        what = "the open" if start == market.open else "the pre-open start (data.record_from)"
        if clock.now() < start:  # so a quiet window does not look stuck
            print(f"RECORDER ({env}): connected to a {kind} account; waiting for {what} at {start:%H:%M} ET "
                  f"({start.astimezone(BRISBANE):%H:%M} Brisbane). Leave this window open.", flush=True)
        while clock.now() < start:
            for notice in source.wait(POLL_SECONDS).notices:
                eventlog.append_recorder_event(conn, clock.now(), "broker", notice)
        recorder = Recorder(source, conn, clock, symbol, cfg.data, day,
                            say=lambda text: print(f"RECORDER ({env}): {text}", flush=True))
        recorder.setup()
        print(f"RECORDER ({env}): recording until the {market.close:%H:%M} ET close "
              f"({market.close.astimezone(BRISBANE):%H:%M} Brisbane).", flush=True)
        recorder.run_until(market.close)
        end = market.close
        if cfg.data.market_data_type == "delayed":  # the last minutes' delayed prices arrive after the close (bridge 3)
            late = delay.measure(eventlog.delayed_trade_times(conn, start, clock.now()))
            if late is None:
                eventlog.append_recorder_event(conn, clock.now(), "after_close", "the delay could not be measured from"
                                               " tonight's trade times: stopping at the close")
            else:
                end = market.close + late
                eventlog.append_recorder_event(conn, clock.now(), "after_close", f"delayed feed {delay.label(late)}"
                                               f" behind: recording until {end:%H:%M:%S} ET")
                print(f"RECORDER ({env}): the delayed feed runs {delay.label(late)} behind; recording until "
                      f"{end:%H:%M} ET ({end.astimezone(BRISBANE):%H:%M} Brisbane).", flush=True)
                recorder.run_until(end)
    except Exception as exc:
        eventlog.append_recorder_event(conn, clock.now(), "failed", f"{type(exc).__name__}: {exc}")
        raise
    finally:
        if recorder is not None:
            try:
                recorder.stop()
            except Exception as exc:  # the connection may already be gone
                eventlog.append_recorder_event(conn, clock.now(), "stop_failed", f"{type(exc).__name__}: {exc}")
        source.close()
        conn.close()
    return f"{day}: recorded {recorder.rows} quote rows, {start:%H:%M}–{end:%H:%M} ET"


def run_until_close(
    env: str,
    config_path: Path,
    clock: Clock,
    hours: MarketHours,
    source_for: Callable[[config.RecordingConfig], MarketData],
    provenance: str,
    sleep: Callable[[float], None],
) -> str:
    """run(), retried after a lost or refused connection until the session is over."""
    while True:
        try:
            return run(env, config_path, clock, hours, source_for, provenance)
        except BrokerDisconnected as exc:
            print(f"RECORDER ({env}): {exc}; retrying in {RECONNECT_SECONDS} s", file=sys.stderr)
            sleep(RECONNECT_SECONDS)


DATA_TYPES = {1: "real-time", 2: "frozen", 3: "delayed", 4: "delayed-frozen"}


def _events(rows) -> list[str]:
    """The night's events, one line each, except that the same data-type change for many contracts is one line."""
    lines: list[str] = []
    same: dict[str, list] = {}  # the change without its con_id -> [line index, first time, count]
    for at, kind, detail in rows:
        if kind == "data_type" and detail.startswith("con_id ") and " " in detail[7:]:
            change = detail[7:].split(" ", 1)[1]
            if change in same:
                same[change][2] += 1
                continue
            same[change] = [len(lines), at, 1]
        lines.append(f"  {at[11:19]}  {kind:<11} {detail}")
    for change, (n, at, count) in same.items():
        if count > 1:
            lines[n] = f"  {at[11:19]}  {'data_type':<11} {count} contracts: {change}"
    return lines


def summary(eventlog_path: Path, day: date | None = None, expected_type: int = 1) -> str:
    """The recorder's events for one ET day (the latest by default) and the quotes received that day."""
    if not Path(eventlog_path).exists():
        return f"No event log at {eventlog_path} yet: nothing has been recorded."
    conn = eventlog.open_log(eventlog_path)
    try:
        day = day or eventlog.latest_recorder_day(conn)
        if day is None:
            return "The event log has no recorder events yet."
        start = at_et(day, time(0, 0))
        end = start + timedelta(days=1)
        total, distinct, by_type = eventlog.quote_counts(conn, start, end)
        lines = [f"Recorder, {day} (ET):"]
        lines += _events(eventlog.recorder_events_on(conn, day))
        kinds = ", ".join(f"{DATA_TYPES.get(t, t)} {n:,}" for t, n in sorted(by_type.items())) or "none"
        lines.append(f"Quotes: {total:,} rows from {distinct} contracts ({kinds}).")
        expected = DATA_TYPES[expected_type]
        if by_type and expected_type == 3 and set(by_type) == {1, 3}:
            contracts = eventlog.contracts_by_type(conn, start, end)
            lines.append(f"  Real-time quotes from {contracts[1]} contracts and delayed from {contracts[3]}: the account"
                         " still streams some data real-time. The delayed ones run about 15 minutes behind the others,"
                         " so the two are out of step: fine for testing the setup and rough research, never for a"
                         " trading decision.")
        elif by_type and set(by_type) != {expected_type}:
            lines.append(f"  Some quotes were not {expected}: check the market-data subscription and its sharing to paper.")
        elif by_type and expected_type != 1:
            lines.append("  Delayed data: quotes run about 15 minutes behind the market. Good for testing the setup and"
                         " for rough research; never used for a trading decision.")
        lines.append(f"Event log size: {Path(eventlog_path).stat().st_size / 1e6:,.1f} MB.")
        return "\n".join(lines)
    finally:
        conn.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Record today's quotes, read-only, from the open to the close.")
    parser.add_argument("--env", required=True, choices=config.MODES)
    parser.add_argument("--config", type=Path, help="config file (default: config/<env>.yaml)")
    parser.add_argument("--summary", action="store_true", help="print the latest recorded night and exit")
    args = parser.parse_args(argv)
    config_path = args.config or ROOT / "config" / f"{args.env}.yaml"
    if args.summary:
        try:
            cfg = config.load_for_recording(config_path, args.env).config
            print(summary(cfg.eventlog, expected_type=config.DATA_TYPE_CODES[cfg.data.market_data_type]))
        except config.ConfigError as exc:
            print(f"RECORDER ({args.env}): {exc}", file=sys.stderr)
            return 1
        return 0
    clock = SystemClock()
    try:
        with keep_awake():
            result = run_until_close(
                args.env,
                config_path,
                clock,
                Xnys(),
                lambda cfg: IbkrMarketData(
                    cfg.gateway, cfg.gateway.engine_client_id, config.DATA_TYPE_CODES[cfg.data.market_data_type]
                ),
                release.describe(ROOT),
                systime.sleep,
            )
    except (config.ConfigError, RecorderError) as exc:
        print(f"RECORDER STOPPED ({args.env}): {exc}", file=sys.stderr)
        return 1
    now = clock.now()
    print(f"{result} (at {now:%H:%M} ET / {now.astimezone(BRISBANE):%H:%M} Brisbane)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
