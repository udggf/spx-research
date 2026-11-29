"""The pre-open checks (SPEC §4), gathered from the event log, the config and the broker, all read-only.

Pure: the caller fetches the inputs; this decides. Any check that fails means no session tonight, and nothing is
sent to the broker.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta

from adapters.broker import OpenOrder, OptionContract, Position
from adapters.ibkr import REAL_TIME, last_trade
from core import config
from core.clock import at_et
from core.eventlog import Arming
from core.market_hours import Hours
from core.release import Release
from core.session import PreOpenChecks


def last_trade_time(contracts: list[OptionContract]) -> datetime | None:
    """The options' last trading time today, if every contract states the same readable one; otherwise None."""
    times = {last_trade(c.expiry, c.last_trade_time, c.time_zone) for c in contracts}
    if not contracts or None in times or len(times) != 1:
        return None
    return times.pop()


def night_refusals(cfg: config.Config, day: date, market: Hours, event_problems: list[str]) -> list[str]:
    """Why arming would refuse this trading day whatever the hour and the code: its session times against the
    exchange's hours (an early close included), the event calendar, the gateway's daily restart. Shared by arm.py,
    replay and the bench, so a night live would refuse is never scored as if it had traded (review R21)."""
    session, out = cfg.session, []
    entry_start, flatten = at_et(day, session.entry_start), at_et(day, session.flatten)
    if entry_start < market.open:
        out.append(f"entry_start {entry_start:%H:%M} ET is before the {market.open:%H:%M} ET open on {day}")
    if flatten + timedelta(minutes=session.flatten_margin_minutes) > market.close:
        out.append(f"flatten {flatten:%H:%M} ET is not {session.flatten_margin_minutes} min before the"
                   f" {market.close:%H:%M} ET close on {day}")
    out += event_problems
    restart = at_et(day, cfg.gateway.daily_restart)
    if market.open <= restart <= market.close:
        out.append(f"the gateway's daily restart at {restart:%H:%M} ET falls inside the {market.open:%H:%M}–"
                   f"{market.close:%H:%M} ET session; move it in IBC")
    return out


def restart_warning(cfg: config.Config, day: date, market: Hours) -> str | None:
    """IBC's restart time is set in the gateway computer's own clock. Unless that clock keeps US Eastern time, the
    restart moves an hour against ET at each US clock change, so one written in ET an hour or less from the session
    can fall inside it after the change (review R23). A warning only: arming refuses a restart inside the session."""
    restart = at_et(day, cfg.gateway.daily_restart)
    hour = timedelta(hours=1)
    if market.open <= restart <= market.close:
        return None  # refused outright (night_refusals)
    if market.open <= restart + hour <= market.close or market.open <= restart - hour <= market.close:
        return (f"the gateway's daily restart at {restart:%H:%M} ET is within an hour of the {market.open:%H:%M}–"
                f"{market.close:%H:%M} ET session: unless IB Gateway's computer keeps US Eastern time, a US clock change"
                " moves it into the session. Keep that computer on America/New_York, or move the restart further"
                " away")
    return None


def pre_open_checks(
    env: str,
    armings_today: list[Arming],
    config_sha256_now: str,
    account_kind: str,
    underlying_data_type: int | None,
    contracts: list[OptionContract],
    positions: list[Position],
    open_orders: list[OpenOrder],
    event_problems: list[str],
    code: Release | str,
    fund_left: bool,
) -> tuple[PreOpenChecks, datetime | None]:
    """`config_sha256_now` is the hash of the config the process loaded (not a fresh read of the file); `code` the
    release it started on (a string when the checkout is not a release); `fund_left` whether the bot's fund gives
    tonight's limits (`core/capital.py`)."""
    latest = armings_today[-1] if armings_today else None
    last_trade_at = last_trade_time(contracts)
    checks = PreOpenChecks(
        armed=latest is not None and latest.env == env,
        config_unchanged=latest is not None and latest.config_sha256 == config_sha256_now,
        account_matches_mode=account_kind == config.ACCOUNT_FOR.get(env),
        data_real_time=underlying_data_type == REAL_TIME,
        # one minimum tick for every contract, or no close could be priced (no invented tick, rule 2)
        expiry_loaded=last_trade_at is not None and len({c.min_tick for c in contracts}) == 1
        and contracts[0].min_tick is not None,
        flat=not any(p.quantity for p in positions) and not open_orders,
        events_known=not event_problems,
        release_matches=isinstance(code, Release) and latest is not None and latest.release == code.tag
        and latest.commit_sha == code.commit,
        fund_left=fund_left,
    )
    return checks, last_trade_at
