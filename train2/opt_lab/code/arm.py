"""Pre-session arming (SPEC §4): validate tonight's config, hash-lock it and record the arming in the event log.

    python arm.py --env preview

Exit 0: armed, and the record is printed. Exit 1: not armed, with the reason; nothing is recorded.
"""
from __future__ import annotations

import argparse
import sqlite3
import sys
from pathlib import Path
from typing import Callable

from core import capital, config, eventlog, release
from core.clock import BRISBANE, Clock, SystemClock, at_et
from core.market_hours import MarketHours, Xnys

ROOT = Path(__file__).resolve().parent


class NotArmed(RuntimeError):
    """Arming refused; nothing was recorded."""


def arm(
    env: str,
    config_path: Path,
    clock: Clock,
    hours: MarketHours,
    current_release: Callable[[], release.Release],
    write: bool = True,
) -> eventlog.Arming:
    """Config first, so the owner sees every config problem; then the day's hours; then the release. `write`
    False: the same checks, nothing written (`--check`)."""
    try:
        loaded = config.load(config_path, env)
    except config.ConfigError as exc:
        raise NotArmed(str(exc)) from None
    session = loaded.config.session

    now = clock.now()
    day = now.date()
    try:
        market = hours.hours(day)
    except Exception as exc:  # outside the calendar's range, or the calendar failed: no session
        raise NotArmed(f"no exchange hours for {day}: {exc}") from None
    if market is None:
        raise NotArmed(f"{day} is not a trading session (XNYS holiday or weekend)")

    entry_start = at_et(day, session.entry_start)
    if now >= entry_start:
        raise NotArmed(f"too late for {day}: it is {now:%H:%M} ET and entries start at {entry_start:%H:%M} ET")

    from core import events
    from core.preopen import night_refusals
    try:
        calendar = events.load(events.resolve(loaded.config.events.calendar, ROOT))
    except config.ConfigError as exc:
        raise NotArmed(str(exc)) from None
    refusals = night_refusals(loaded.config, day, market, events.problems(calendar, loaded.config.events.rules, day))
    if refusals:
        raise NotArmed("; ".join(refusals))

    try:
        rel = current_release()
    except release.ReleaseError as exc:
        raise NotArmed(str(exc)) from None

    record = eventlog.Arming(
        session_date=day,
        env=env,
        release=rel.tag,
        commit_sha=rel.commit,
        config_sha256=loaded.sha256,
        config_path=str(loaded.path.resolve()),
        armed_at=now,
    )
    if not write:
        return record
    conn = eventlog.open_log(loaded.config.eventlog)
    try:
        eventlog.append_arming(conn, record)
    finally:
        conn.close()
    return record


def check(env: str, config_path: Path, profile_path: Path, clock: Clock | None = None,
          hours: MarketHours | None = None,
          current_release: Callable[[], release.Release] | None = None) -> tuple[bool, list[str]]:
    """Everything arming would refuse, all at once, without arming or recording anything: the config, the agent
    profile, the release, the event calendar for the session arming now would be for, and that session's times."""
    from core.decision import profile
    clock, hours = clock or SystemClock(), hours or Xnys()
    current_release = current_release or (lambda: release.current(ROOT))
    lines: list[str] = []
    ok = True
    loaded = None
    try:
        loaded = config.load(config_path, env)
        lines.append(f"{config_path}: complete")
    except config.ConfigError as exc:
        ok = False
        lines.append(str(exc))
    try:
        profile.load(profile_path, ROOT)
        lines.append(f"{profile_path}: complete")
    except config.ConfigError as exc:
        try:
            profile.load_bundle(profile_path)
            lines.append(f"{exc}\n  (the bar settings are filled: shadow and replay with --rule-only can run)")
        except config.ConfigError:
            ok = False
            lines.append(str(exc))
    try:
        rel = current_release()
        lines.append(f"release: {rel.tag} ({rel.commit[:12]})")
    except release.ReleaseError as exc:
        ok = False
        lines.append(f"release: {exc}")
    now = clock.now()
    day = now.date()
    lines.append(f"arming now would be for the US session of {day} (it is {now:%H:%M} ET, "
                 f"{now.astimezone(BRISBANE):%a %H:%M} Brisbane)")
    if loaded is not None:
        for kind, simulated in (("trading night", False), ("shadow night", True)):
            try:
                f = capital.fund_at(loaded.config.eventlog, env, day, loaded.config.gate, simulated)
            except sqlite3.Error as exc:
                ok = False
                lines.append(f"{day}: {kind}: cannot read the event log for the bot's fund: {exc}")
                continue
            lines.append(f"{day}: {kind}: {capital.describe(f, capital.night_config(loaded.config, f.balance).gate)}")
        try:
            arm(env, config_path, clock, hours, lambda: release.Release("check", "0" * 40), write=False)
            lines.append(f"{day}: the session's times, the event calendar and the gateway restart allow arming")
            from core.preopen import restart_warning
            warning = restart_warning(loaded.config, day, hours.hours(day))
            if warning:
                lines.append(f"{day}: WARNING: {warning}")
        except NotArmed as exc:
            ok = False
            lines.append(f"{day}: {exc}")
    return ok, lines


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Arm tonight's session: validate and hash-lock the config.")
    parser.add_argument("--env", required=True, choices=config.MODES)
    parser.add_argument("--config", type=Path, help="config file (default: config/<env>.yaml)")
    parser.add_argument("--check", action="store_true",
                        help="only list what is missing or invalid in the config and agent profile; arm nothing")
    args = parser.parse_args(argv)
    config_path = args.config or ROOT / "config" / f"{args.env}.yaml"
    if args.check:
        ok, lines = check(args.env, config_path, ROOT / "agent" / "profile.yaml")
        print("\n".join(lines))
        return 0 if ok else 1
    try:
        record = arm(args.env, config_path, SystemClock(), Xnys(), lambda: release.current(ROOT))
    except NotArmed as exc:
        print(f"NOT ARMED ({args.env}): {exc}", file=sys.stderr)
        return 1
    print(
        f"ARMED {record.env} for {record.session_date}: release {record.release} ({record.commit_sha[:12]}),"
        f" config sha256 {record.config_sha256},"
        f" at {record.armed_at:%H:%M} ET / {record.armed_at.astimezone(BRISBANE):%H:%M} Brisbane"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
