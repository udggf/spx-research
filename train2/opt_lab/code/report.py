"""The morning report and the promotion scorecard (SPEC §12, KICKOFF M9), from the event log.

    python report.py --env preview                      # the latest night: every event, decision, gate decision,
                                                        # order, fill and trade, then the totals
    python report.py --env preview --day 2026-11-02     # a given night (ET date)
    python report.py --env preview --scorecard          # every Preview trade re-priced at the far side after
                                                        # commissions, against docs/PROMOTION.md
    python report.py --env preview --scorecard --since 2026-12-01   # only nights from a date (a lab pick, D9)

Read-only: it opens the log and writes nothing.
"""
from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

from core import config, eventlog, report, scorecard

ROOT = Path(__file__).resolve().parent


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="The morning report, or the promotion scorecard.")
    parser.add_argument("--env", required=True, choices=config.MODES)
    parser.add_argument("--config", type=Path, help="config file (default: config/<env>.yaml)")
    parser.add_argument("--log", type=Path, help="the event log (default: the config's)")
    parser.add_argument("--day", type=date.fromisoformat, help="the night's ET date (default: the latest)")
    parser.add_argument("--scorecard", action="store_true", help="the promotion scorecard across nights")
    parser.add_argument("--since", type=date.fromisoformat, help="scorecard: only nights from this date")
    args = parser.parse_args(argv)
    config_path = args.config or ROOT / "config" / f"{args.env}.yaml"
    try:
        cfg = config.load_for_recording(config_path, args.env).config
    except config.ConfigError as exc:
        print(f"REPORT ({args.env}): {exc}", file=sys.stderr)
        return 1
    log = args.log or cfg.eventlog
    if not Path(log).exists():
        print(f"REPORT ({args.env}): no event log at {log}", file=sys.stderr)
        return 1
    conn = eventlog.open_log(log)
    try:
        if args.scorecard:
            print(scorecard.scorecard(conn, args.env, cfg.underlyings[0], args.since))
            return 0
        days = scorecard.nights(conn, args.env, None)
        day = args.day or (days[-1] if days else None)
        if day is None:
            print(f"REPORT ({args.env}): the log has no nights yet", file=sys.stderr)
            return 1
        print(report.night(conn, day, args.env))
        return 0
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
