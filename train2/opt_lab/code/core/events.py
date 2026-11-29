"""Market events (SPEC §16; the owner's CPI, FOMC and election flags): which are on tonight, and when they stop new
entries.

The calendar (`data/events.yaml`, committed) is data: each event's ET date, time (or none, for one outside the
session or without a set time), type and a note, plus the date the calendar is complete through. What each type
does is the owner's, in the config's `events.rules`:

- `window`: no new entries from `before_minutes` before the event's time to `after_minutes` after it;
- `all_day`: no new entries that whole day;
- `flag_only`: the agent is told; nothing is blocked.

Fail closed: a calendar that cannot be read, is not complete through tonight, or holds a type with no rule means no
session. A `window` rule on an event with no time blocks the whole day. Open positions are never closed by an event:
their exits keep running.
"""
from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from pathlib import Path
from typing import Any, Iterable, Mapping

import yaml

from core.clock import at_et
from core.config import ConfigError, EventRule, _StrictLoader

_HH_MM = re.compile(r"([01]\d|2[0-3]):([0-5]\d)")


@dataclass(frozen=True)
class MarketEvent:
    day: date
    at: time | None  # ET; None for an event outside the session or with no set time
    type: str
    note: str


@dataclass(frozen=True)
class Calendar:
    events: tuple[MarketEvent, ...]
    complete_through: date | None
    sha256: str
    path: Path

    def on(self, day: date) -> tuple[MarketEvent, ...]:
        return tuple(e for e in self.events if e.day == day)


def _date(value: Any) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise ValueError("must be a date, YYYY-MM-DD")


def load(path: Path) -> Calendar:
    path = Path(path)
    try:
        raw = path.read_bytes()
        data = yaml.load(raw.decode("utf-8"), Loader=_StrictLoader)
    except (OSError, yaml.YAMLError, UnicodeDecodeError) as exc:
        raise ConfigError(f"{path}: cannot read the event calendar: {exc}") from None
    errors: list[str] = []
    if not isinstance(data, dict) or set(data) - {"complete_through", "events"}:
        raise ConfigError(f"{path}: must hold complete_through and events, nothing else")
    complete = None
    if data.get("complete_through") is not None:
        try:
            complete = _date(data["complete_through"])
        except ValueError as exc:
            errors.append(f"complete_through: {exc}")
    events: list[MarketEvent] = []
    for n, item in enumerate(data.get("events") or []):
        where = f"events[{n}]"
        if not isinstance(item, dict) or set(item) != {"date", "time", "type", "note"}:
            errors.append(f"{where}: needs exactly date, time, type and note")
            continue
        try:
            day = _date(item["date"])
        except ValueError as exc:
            errors.append(f"{where}.date: {exc}")
            continue
        at = None
        if item["time"] is not None:
            match = _HH_MM.fullmatch(item["time"]) if isinstance(item["time"], str) else None
            if not match:
                errors.append(f"{where}.time: must be a quoted 24-hour ET time 'HH:MM', or null")
                continue
            at = time(int(match[1]), int(match[2]))
        if not isinstance(item["type"], str) or not item["type"].strip():
            errors.append(f"{where}.type: must be text")
            continue
        events.append(MarketEvent(day, at, item["type"], str(item["note"] or "")))
    if errors:
        raise ConfigError(f"{path}:\n  " + "\n  ".join(errors))
    return Calendar(tuple(sorted(events, key=lambda e: (e.day, e.at or time(0)))), complete,
                    hashlib.sha256(raw).hexdigest(), path)


def problems(calendar: Calendar, rules: Mapping[str, EventRule], day: date) -> list[str]:
    """Why the calendar cannot be trusted for `day`; empty when it can."""
    out = []
    if calendar.complete_through is None or calendar.complete_through < day:
        through = calendar.complete_through or "no date"
        out.append(f"the event calendar is complete through {through}, not through {day}: add the events and move"
                   " complete_through on")
    missing = sorted({e.type for e in calendar.events} - set(rules))
    if missing:
        out.append(f"no rule in the config's events.rules for: {', '.join(missing)}")
    return out


def blocks(events: Iterable[MarketEvent], rules: Mapping[str, EventRule], now: datetime) -> list[str]:
    """Why new entries are blocked at `now` by tonight's events, in words; empty when they are not."""
    out = []
    for e in events:
        rule = rules.get(e.type)
        if rule is None:
            out.append(f"{e.type}: no rule for this event type")
        elif rule.mode == "all_day" or (rule.mode == "window" and e.at is None):
            out.append(f"{e.type} today ({e.note}): no new entries all day")
        elif rule.mode == "window":
            moment = at_et(now.date(), e.at)
            start = moment - timedelta(minutes=rule.before_minutes)
            end = moment + timedelta(minutes=rule.after_minutes)
            if start <= now <= end:
                out.append(f"{e.type} at {e.at:%H:%M} ET: no new entries {start:%H:%M}–{end:%H:%M} ET")
    return out


def resolve(calendar: str, repo: Path) -> Path:
    """The config's calendar path: absolute as written, otherwise inside the repository."""
    path = Path(calendar)
    return path if path.is_absolute() else Path(repo) / path
