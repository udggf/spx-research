"""A recorded night, studied without any AI: SPY's range, how late its quotes were, quote rates, spreads, and what a
debit spread near the money cost each half hour (core/study.py).

    python tools/night_study.py --env preview --day 2026-10-30 --commission 0.65
    python tools/night_study.py --env preview --all --commission 0.65      # one line per recorded night

Read-only: it reads the event log and writes nothing. `--commission` is your broker's rate per contract per leg per
side (there is no default: check your plan). A quote counts while it is no older than your config's
`gate.max_quote_age_seconds`; until the gate section is filled, give `--max-quote-age` instead.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from adapters.replay import ReplayError  # noqa: E402
from core import config, eventlog, study  # noqa: E402
from core.market_hours import Xnys  # noqa: E402


def main(argv: list[str] | None = None, hours=None) -> int:
    parser = argparse.ArgumentParser(description="Study a recorded night: costs and moves, no AI; writes nothing.")
    parser.add_argument("--env", required=True, choices=config.MODES)
    which = parser.add_mutually_exclusive_group(required=True)
    which.add_argument("--day", type=date.fromisoformat, help="the night's ET date, YYYY-MM-DD")
    which.add_argument("--all", action="store_true", help="one line for every recorded night")
    parser.add_argument("--commission", required=True, help="USD per contract per leg per side, e.g. your plan's rate")
    parser.add_argument("--config", type=Path, help="config file (default: config/<env>.yaml)")
    parser.add_argument("--log", type=Path, help="the recorded event log (default: the config's)")
    parser.add_argument("--max-quote-age", type=float, help="seconds a quote counts for (default: the config's "
                                                            "gate.max_quote_age_seconds)")
    args = parser.parse_args(argv)
    try:
        commission = Decimal(args.commission)
    except InvalidOperation:
        parser.error("--commission must be a number")
    if commission < 0:
        parser.error("--commission must not be negative")
    path = args.config or ROOT / "config" / f"{args.env}.yaml"
    try:
        cfg = config.load_for_recording(path, args.env).config  # the recorder's part of the config is enough
        max_age = args.max_quote_age
        if max_age is None:
            try:
                max_age = config.load(path, args.env).config.gate.max_quote_age_seconds
            except config.ConfigError:
                raise config.ConfigError("give --max-quote-age: the config's gate section is not filled yet") from None
        if not max_age > 0:
            parser.error("--max-quote-age must be above 0")
        log = args.log or cfg.eventlog
        if not Path(log).exists():
            raise ReplayError(f"no event log at {log}")
        conn = eventlog.open_log(log)
        if args.all:
            days = sorted(datetime.strptime(r[0], "%Y%m%d").date() for r in conn.execute(  # each night's expiry
                "SELECT DISTINCT expiry FROM contracts WHERE symbol = ?", (cfg.underlyings[0],)))
            print(study.nights(conn, cfg.underlyings[0], hours or Xnys(), max_age, commission, days))
        else:
            print(study.night(conn, args.day, cfg.underlyings[0], hours or Xnys(), max_age, commission))
    except (config.ConfigError, ReplayError) as exc:
        print(f"STUDY STOPPED: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
