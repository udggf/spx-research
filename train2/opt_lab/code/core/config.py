"""The owner's limits: strict loading, validation and the SHA-256 lock (CLAUDE.md rules 2, 8 and 9).

Every value comes from config/<env>.yaml, written by the owner. A missing, null, mistyped, duplicated or unknown
key is an error, and every problem is reported at once. Nothing in this module supplies a default.

Units: money in USD; `max_loss_per_trade` and `daily_loss_stop` are ceilings on the night's limits, which are the
owner's shares of the bot's own fund (`core/capital.py`), not of the whole account; either ceiling may be written
`none` (the owner's choice, 2 November: limits as percentages only), which is not the same as leaving it blank; `max_entry_above_mid`
and `max_quote_spread` are per-share option prices as quoted, and the `data` band distances are in the underlying's
price. Times are 24-hour ET, written in quotes.
"""
from __future__ import annotations

import hashlib
import math
import re
from dataclasses import dataclass
from datetime import date, datetime, time
from decimal import Decimal
from pathlib import Path
from typing import Any, Callable

import yaml

MODES = ("preview", "prod")
ACCOUNT_FOR = {"preview": "paper", "prod": "live"}  # rule 9: Preview can never touch Prod
SUPPORTED_UNDERLYINGS = ("SPY",)  # v1 (SPEC §17); SPX arrives as its own release
STRUCTURES = ("long_call", "long_put", "call_debit_spread", "put_debit_spread")  # the SPEC §6 menu
# IBKR market-data type codes. Recording may use delayed data, by the owner's choice; trading never does (the gate).
DATA_TYPE_CODES = {"real_time": 1, "delayed": 3}
ON_REPEATED_FAILURE = ("rule", "stand_aside", "halt")  # what happens when the agent keeps failing (SPEC §6)
ASK_ON = ("interval", "events")  # when the agent is asked (plan-ahead design, owner 2 November 2026)


class ConfigError(ValueError):
    """The config cannot be used. Each line of the message is one problem."""


@dataclass(frozen=True)
class Gateway:
    host: str
    port: int
    engine_client_id: int  # market data, read-only
    watchdog_client_id: int
    order_client_id: int | None  # the one connection that can place orders (M6); may be unset only for recording
    daily_restart: time | None  # IB Gateway's daily restart (IBC), ET; must fall outside the session (SPEC §10)


@dataclass(frozen=True)
class Session:
    entry_start: time
    no_new_entries: time
    flatten: time
    flatten_margin_minutes: int


@dataclass(frozen=True)
class Gate:
    trading_capital_usd: Decimal  # the bot's starting fund; the account may hold more (owner, 31 October)
    trading_capital_since: date  # the bot's results count from this session date
    trading_capital_floor_usd: Decimal  # below this the fund is used up: no session, and the bench stops there
    max_loss_per_trade_fraction: Decimal  # of the fund at the start of the night
    max_loss_per_trade: Decimal | None  # the ceiling, USD, or None: no cap; on a night, the limit in force
    daily_loss_stop_fraction: Decimal  # of the fund at the start of the night
    max_open_positions: int
    max_trades_per_session: int
    daily_loss_stop: Decimal | None  # the ceiling, USD, or None: no cap; on a night, the limit in force
    allowed_structures: tuple[str, ...]
    max_entry_above_mid: Decimal
    max_quote_spread: Decimal
    max_quote_age_seconds: int
    halt_quote_age_seconds: int
    commission_per_contract: Decimal  # the broker's rate per contract, per leg, each side (owner, 31 October)
    max_friction_fraction: Decimal  # most of an entry's price a round trip's friction may take (owner, 31 October)


@dataclass(frozen=True)
class Data:
    market_data_type: str  # "real_time" or "delayed"
    strike_band_half_width: Decimal
    recentre_move: Decimal
    max_market_data_lines: int
    record_from: time  # ET: when the recorder starts, e.g. the options' pre-market session; never later than the open


@dataclass(frozen=True)
class AskEvents:
    """When the agent is asked, with `agent.ask_on: events` (plan-ahead design, owner 2 November 2026)."""
    move_fraction: Decimal  # the underlying's move, as a share of its price, within move_minutes, that asks again
    move_minutes: int
    position_progress: Decimal  # an open position this share of the way to its target or its stop asks again
    heartbeat_minutes: int | None  # ask at least this often with nothing happening; None: never
    max_calls_per_night: int


@dataclass(frozen=True)
class Agent:
    decision_interval_seconds: int
    deadline_seconds: int
    max_spend_per_night_usd: Decimal
    max_consecutive_failures: int
    on_repeated_failure: str  # one of ON_REPEATED_FAILURE
    # the plan-ahead design (owner, 2 November 2026); left out of the file: today's bot, asked every interval with
    # one waiting entry (docs/decisions/PROPOSAL_2026-11-02_ai-plans-ahead.md)
    ask_on: str | None = None  # "interval" or "events"
    max_waiting_entries: int | None = None  # 1 or 2: a plan's waiting entries (one cancels the other)
    events: AskEvents | None = None  # required with ask_on: events
    # the AI's size view (owner, 2 November 2026: "approved, round down"): "use" lets an entry's size_view, a share
    # from 0 to 1, lower code's size, rounded down; left out or "ignore": code's size alone, as before
    size_view: str | None = None

    @property
    def asks_on_events(self) -> bool:
        return self.ask_on == "events"

    @property
    def waiting_entries(self) -> int:
        return self.max_waiting_entries or 1


@dataclass(frozen=True)
class Orders:
    requote_seconds: int  # an unfilled entry is re-priced after this long
    max_requotes: int  # then cancelled, and logged as a missed entry
    # the price walk (owner, 3 November 2026): each try's limit is this share of the way from the mid to the far
    # side (1 = the ask), one share per try, re-priced every requote_seconds; left out: the mid plus
    # gate.max_entry_above_mid each time, as before
    walk_fractions: tuple[Decimal, ...] | None = None

    def tries(self) -> int:
        """Re-prices after the first price: the walk's steps, or max_requotes."""
        return len(self.walk_fractions) - 1 if self.walk_fractions else self.max_requotes


@dataclass(frozen=True)
class Watchdog:
    heartbeat_seconds: int  # the engine writes a heartbeat this often
    stale_seconds: int  # no heartbeat for this long: the watchdog cancels everything, flattens and halts


@dataclass(frozen=True)
class EventRule:
    mode: str  # window, all_day or flag_only (core/events.py)
    before_minutes: int | None  # window only
    after_minutes: int | None


@dataclass(frozen=True)
class Events:
    calendar: str  # the event calendar: a path inside the repository, or absolute
    rules: dict[str, EventRule]  # event type → what it does to new entries


EVENT_MODES = ("window", "all_day", "flag_only")


@dataclass(frozen=True)
class Config:
    mode: str
    underlyings: tuple[str, ...]
    eventlog: Path
    gateway: Gateway
    session: Session
    gate: Gate
    data: Data
    agent: Agent
    orders: Orders
    watchdog: Watchdog
    events: Events


@dataclass(frozen=True)
class Loaded:
    config: Config
    sha256: str  # of the exact bytes the values were parsed from
    path: Path


class _Invalid(Exception):
    pass


def _choice(options: tuple[str, ...]) -> Callable[[Any], str]:
    def check(value: Any) -> str:
        if not isinstance(value, str) or value not in options:
            raise _Invalid(f"must be one of: {', '.join(options)}")
        return value
    return check


def _choices(options: tuple[str, ...]) -> Callable[[Any], tuple[str, ...]]:
    def check(value: Any) -> tuple[str, ...]:
        if not isinstance(value, list) or not value:
            raise _Invalid("must be a non-empty list")
        unsupported = [item for item in value if not isinstance(item, str) or item not in options]
        if unsupported:
            raise _Invalid(f"unsupported {unsupported}; allowed: {', '.join(options)}")
        if len(set(value)) != len(value):
            raise _Invalid("lists an entry twice")
        return tuple(value)
    return check


def _whole(lowest: int, highest: int | None = None) -> Callable[[Any], int]:
    def check(value: Any) -> int:
        if isinstance(value, bool) or not isinstance(value, int):
            raise _Invalid("must be a whole number")
        if value < lowest or (highest is not None and value > highest):
            bounds = f"{lowest}–{highest}" if highest is not None else f"at least {lowest}"
            raise _Invalid(f"must be {bounds}")
        return value
    return check


def _share(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < 1:
        raise _Invalid("must be a number above 0 and below 1 (0.15 is 15%)")
    return Decimal(str(value))


def _portion(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value <= 1:
        raise _Invalid("must be a number above 0, up to 1 (0.5 is 50%)")
    return Decimal(str(value))


def _usd_cap(value: Any) -> Decimal | None:
    """A USD ceiling above zero, or the word `none`: no ceiling, the fund's share alone (owner, 2 November). Blank is
    still missing: no cap must be written, never assumed."""
    if isinstance(value, str) and value.strip().lower() == "none":
        return None
    try:
        return _usd(zero_allowed=False)(value)
    except _Invalid as exc:
        raise _Invalid(f"{exc}, or none for no USD cap") from None


def _between(low: int, high: int) -> Callable[[Any], int]:
    def check(value: Any) -> int:
        if isinstance(value, bool) or not isinstance(value, int) or not low <= value <= high:
            raise _Invalid(f"must be a whole number from {low} to {high}")
        return value
    return check


def _whole_or_none(value: Any) -> int | None:
    if isinstance(value, str) and value.strip().lower() == "none":
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise _Invalid("must be a whole number of 1 or more, or none")
    return value


def _walk_fractions(value: Any) -> list[Decimal]:
    if not isinstance(value, list) or not value or len(value) > 10:
        raise _Invalid("must be a list of 1 to 10 shares, like [0.25, 0.5, 0.75, 1]")
    out = []
    for v in value:
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 < v <= 1:
            raise _Invalid("each share must be above 0, up to 1 (1 = the far side)")
        out.append(Decimal(str(v)))
    if any(b <= a for a, b in zip(out, out[1:])):
        raise _Invalid("the shares must rise from one try to the next")
    return out


def _day(value: Any) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):  # YAML reads an unquoted 2026-11-02 as a date
        return value
    if isinstance(value, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        try:
            return date.fromisoformat(value)
        except ValueError:
            pass
    raise _Invalid("must be a date, YYYY-MM-DD")


def _usd(zero_allowed: bool) -> Callable[[Any], Decimal]:
    def check(value: Any) -> Decimal:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise _Invalid("must be a number in USD")
        if isinstance(value, float) and not math.isfinite(value):
            raise _Invalid("must be a finite number in USD")
        amount = Decimal(str(value))  # the decimal the owner wrote, not the float's binary expansion
        if amount < 0 or (amount == 0 and not zero_allowed):
            raise _Invalid("must not be negative" if zero_allowed else "must be above zero")
        return amount
    return check


_HH_MM = re.compile(r"([01]\d|2[0-3]):([0-5]\d)")


def _et_time(value: Any) -> time:
    if not isinstance(value, str):
        # Unquoted, YAML 1.1 reads 15:30 as the number 930 (base 60).
        raise _Invalid("must be a quoted 24-hour ET time, 'HH:MM'")
    match = _HH_MM.fullmatch(value)
    if not match:
        raise _Invalid("must be a 24-hour ET time, 'HH:MM'")
    return time(int(match[1]), int(match[2]))


def _text(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise _Invalid("must be non-empty text")
    return value


def _event_rules(value: Any) -> dict[str, EventRule]:
    if not isinstance(value, dict) or not value:
        raise _Invalid("must map each event type to its rule")
    out, bad = {}, []
    for kind, rule in value.items():
        if not isinstance(kind, str) or not isinstance(rule, dict) or rule.get("mode") not in EVENT_MODES:
            bad.append(f"{kind}: needs mode {', '.join(EVENT_MODES)}")
            continue
        keys = set(rule) - {"mode"}
        if rule["mode"] == "window":
            minutes = [rule.get("before_minutes"), rule.get("after_minutes")]
            if keys != {"before_minutes", "after_minutes"} or any(
                    isinstance(m, bool) or not isinstance(m, int) or m < 0 for m in minutes):
                bad.append(f"{kind}: a window needs before_minutes and after_minutes, whole numbers of 0 or more")
                continue
            out[kind] = EventRule("window", *minutes)
        elif keys:
            bad.append(f"{kind}: {rule['mode']} takes no minutes")
        else:
            out[kind] = EventRule(rule["mode"], None, None)
    if bad:
        raise _Invalid("; ".join(bad))
    return out


def _absolute_path(value: Any) -> Path:
    if not isinstance(value, str) or not Path(value).is_absolute():
        raise _Invalid("must be an absolute file path")
    return Path(value)


_SCHEMA: dict[str, Any] = {
    "mode": _choice(MODES),
    "underlyings": _choices(SUPPORTED_UNDERLYINGS),
    "eventlog": _absolute_path,
    "gateway": {
        "host": _text,
        "port": _whole(1, 65535),
        "engine_client_id": _whole(0),
        "watchdog_client_id": _whole(0),
        "order_client_id": _whole(0),
        "daily_restart": _et_time,
    },
    "session": {
        "entry_start": _et_time,
        "no_new_entries": _et_time,
        "flatten": _et_time,
        "flatten_margin_minutes": _whole(1),  # flatten strictly before the bell (rule 7)
    },
    "gate": {
        "trading_capital_usd": _usd(zero_allowed=False),  # core/capital.py
        "trading_capital_since": _day,
        "trading_capital_floor_usd": _usd(zero_allowed=True),
        "max_loss_per_trade_fraction": _portion,
        "max_loss_per_trade": _usd_cap,
        "max_open_positions": _whole(1),
        "max_trades_per_session": _whole(1),
        "daily_loss_stop_fraction": _portion,
        "daily_loss_stop": _usd_cap,
        "allowed_structures": _choices(STRUCTURES),
        "max_entry_above_mid": _usd(zero_allowed=True),
        "max_quote_spread": _usd(zero_allowed=False),
        "max_quote_age_seconds": _whole(1),  # SPEC §5: older than this, stand aside
        "halt_quote_age_seconds": _whole(1),  # SPEC §5: older than this, halt
        "commission_per_contract": _usd(zero_allowed=True),
        "max_friction_fraction": _share,  # docs/decisions/DECISION_2026-10-31_friction-floor.md
    },
    "data": {  # SPEC §5
        "market_data_type": _choice(tuple(DATA_TYPE_CODES)),
        "strike_band_half_width": _usd(zero_allowed=False),
        "recentre_move": _usd(zero_allowed=False),
        "max_market_data_lines": _whole(3),  # the underlying, plus at least one call and one put
        "record_from": _et_time,  # the owner's start of recording; the regular open if that comes first
    },
    "agent": {  # SPEC §6
        "decision_interval_seconds": _whole(1),
        "deadline_seconds": _whole(1),  # an answer later than this is not used
        "max_spend_per_night_usd": _usd(zero_allowed=False),  # then no more agent calls tonight
        "max_consecutive_failures": _whole(1),
        "on_repeated_failure": _choice(ON_REPEATED_FAILURE),
        "ask_on": _choice(ASK_ON),  # optional (TRADING_OPTIONAL)
        "size_view": _choice(("use", "ignore")),  # optional
        "max_waiting_entries": _between(1, 2),  # optional
        "events": {  # optional; required with ask_on: events
            "move_fraction": _portion,
            "move_minutes": _whole(1),
            "position_progress": _portion,
            "heartbeat_minutes": _whole_or_none,
            "max_calls_per_night": _whole(1),
        },
    },
    "orders": {  # SPEC §8
        "requote_seconds": _whole(1),
        "max_requotes": _whole(0),
        "walk_fractions": _walk_fractions,  # optional (TRADING_OPTIONAL)
    },
    "watchdog": {  # SPEC §3, §10
        "heartbeat_seconds": _whole(1),
        "stale_seconds": _whole(1),
    },
    "events": {  # SPEC §16: market events (core/events.py)
        "calendar": _text,
        "rules": _event_rules,
    },
}


def keys() -> list[str]:
    """Every key the config must hold, dotted, in schema order."""
    def walk(schema: dict[str, Any], prefix: str) -> list[str]:
        out: list[str] = []
        for key, rule in schema.items():
            out += walk(rule, f"{prefix}{key}.") if isinstance(rule, dict) else [prefix + key]
        return out
    return walk(_SCHEMA, "")


def required_keys() -> list[str]:
    """Every key a config file must hold: all of them except the optional ones (TRADING_OPTIONAL) and their parts."""
    return [k for k in keys() if not any(k == o or k.startswith(o + ".") for o in TRADING_OPTIONAL)]


def file_sha256(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


RECORDING_KEYS = ("mode", "underlyings", "eventlog", "gateway", "data")
# Added with the plan-ahead design (2 November 2026): a config written before it behaves exactly as before.
TRADING_OPTIONAL = frozenset({"agent.ask_on", "agent.max_waiting_entries", "agent.events", "agent.size_view",
                              "orders.walk_fractions"})
RECORDING_OPTIONAL = frozenset({"gateway.order_client_id", "gateway.daily_restart"})  # added later; a recording
# config need not have them yet


@dataclass(frozen=True)
class RecordingConfig:
    """What the read-only recorder needs; the trading limits may still be unfilled."""
    mode: str
    underlyings: tuple[str, ...]
    eventlog: Path
    gateway: Gateway
    data: Data


@dataclass(frozen=True)
class RecordingLoaded:
    config: RecordingConfig
    sha256: str
    path: Path


def load(path: Path, env: str) -> Loaded:
    """Read, validate and hash one environment's whole config, or raise ConfigError listing every problem."""
    values, digest, path = _read(path, env, tuple(_SCHEMA), TRADING_OPTIONAL)
    return Loaded(config=_build(values), sha256=digest, path=path)


def load_overridden(path: Path, env: str, overrides: dict[str, Any]) -> Config:
    """The config with some values replaced (the research bench's candidates), validated as strictly as `load`.
    The file itself is never changed, so the locked trading config stays as the owner wrote it."""
    path = Path(path)
    try:
        data = yaml.load(path.read_text("utf-8"), Loader=_StrictLoader)
    except (OSError, yaml.YAMLError, UnicodeDecodeError, _DuplicateKey) as exc:
        raise ConfigError(f"{path}: cannot read: {exc}") from None
    known = set(keys())
    for dotted, value in overrides.items():
        if dotted not in known:
            raise ConfigError(f"override {dotted}: not a config key")
        node = data
        *parents, leaf = dotted.split(".")
        for key in parents:
            if not isinstance(node.get(key), dict):
                node[key] = {}
            node = node[key]
        node[leaf] = value
    values, _, _ = _parse(yaml.safe_dump(data).encode("utf-8"), f"{path} (with overrides)", env, tuple(_SCHEMA),
                          TRADING_OPTIONAL)
    return _build(values)


def _build(values: dict[str, Any]) -> Config:
    return Config(
        mode=values["mode"],
        underlyings=values["underlyings"],
        eventlog=values["eventlog"],
        gateway=Gateway(**values["gateway"]),
        session=Session(**values["session"]),
        gate=Gate(**values["gate"]),
        data=Data(**values["data"]),
        agent=Agent(**{**values["agent"], "events": None if values["agent"].get("events") is None
                       else AskEvents(**values["agent"]["events"])}),
        orders=Orders(**{**values["orders"], "walk_fractions": None if values["orders"].get("walk_fractions") is None
                         else tuple(values["orders"]["walk_fractions"])}),
        watchdog=Watchdog(**values["watchdog"]),
        events=Events(**values["events"]),
    )


def load_for_recording(path: Path, env: str) -> RecordingLoaded:
    """As load(), but only the keys the recorder uses must be filled; session and gate are not checked."""
    values, digest, path = _read(path, env, RECORDING_KEYS, RECORDING_OPTIONAL)
    config = RecordingConfig(
        mode=values["mode"],
        underlyings=values["underlyings"],
        eventlog=values["eventlog"],
        gateway=Gateway(**values["gateway"]),
        data=Data(**values["data"]),
    )
    return RecordingLoaded(config=config, sha256=digest, path=path)


def _read(path: Path, env: str, keys: tuple[str, ...],
          optional: frozenset[str] = frozenset()) -> tuple[dict[str, Any], str, Path]:
    path = Path(path)
    try:
        raw = path.read_bytes()  # read once: the hash and the values come from the same bytes
    except OSError as exc:
        raise ConfigError(f"{path}: cannot read: {exc}") from None
    values, digest, _ = _parse(raw, str(path), env, keys, optional)
    return values, digest, path


def _parse(raw: bytes, path: str, env: str, keys: tuple[str, ...],
           optional: frozenset[str]) -> tuple[dict[str, Any], str, str]:
    if env not in MODES:
        raise ConfigError(f"unknown environment {env!r}; expected one of: {', '.join(MODES)}")
    try:
        data = yaml.load(raw.decode("utf-8"), Loader=_StrictLoader)
    except (yaml.YAMLError, UnicodeDecodeError, _DuplicateKey) as exc:
        raise ConfigError(f"{path}: not valid YAML: {exc}") from None

    errors: list[str] = []
    if isinstance(data, dict):
        for key in sorted(data.keys() - _SCHEMA.keys(), key=str):
            errors.append(f"{key}: unknown key")
        data = {key: value for key, value in data.items() if key in keys}
    values = _walk({key: _SCHEMA[key] for key in keys}, data, "", errors, optional)
    if not errors:
        if "session" in values:
            session = values["session"]
            if not session["entry_start"] < session["no_new_entries"] < session["flatten"]:
                errors.append("session: times must run entry_start < no_new_entries < flatten")
        if "gate" in values:
            gate = values["gate"]
            if gate["halt_quote_age_seconds"] < gate["max_quote_age_seconds"]:
                errors.append("gate: halt_quote_age_seconds must not be below max_quote_age_seconds")
            if not gate["trading_capital_floor_usd"] < gate["trading_capital_usd"]:
                errors.append("gate: trading_capital_floor_usd must be below trading_capital_usd, or the bot never"
                              " starts")
        if "watchdog" in values:
            dog = values["watchdog"]
            if dog["stale_seconds"] <= dog["heartbeat_seconds"]:
                errors.append("watchdog: stale_seconds must be longer than heartbeat_seconds")
        if "agent" in values:
            agent = values["agent"]
            if agent["deadline_seconds"] > agent["decision_interval_seconds"]:
                errors.append("agent: deadline_seconds must not exceed decision_interval_seconds")
            if agent.get("ask_on") == "events" and agent.get("events") is None:
                errors.append("agent.events: missing; with ask_on: events every one of its numbers is yours to fill"
                              " in, there is no default")
        gateway = values["gateway"]
        ids = [gateway["engine_client_id"], gateway["watchdog_client_id"], gateway.get("order_client_id")]
        ids = [i for i in ids if i is not None]
        if len(set(ids)) != len(ids):
            errors.append("gateway: engine, watchdog and order connections need different client IDs")
        band = values["data"]
        if band["recentre_move"] > band["strike_band_half_width"]:
            errors.append("data: recentre_move must not exceed strike_band_half_width, or spot leaves the band")
        if values["mode"] != env:
            errors.append(f"mode: is {values['mode']!r} but this is the {env!r} config")
    if errors:
        raise ConfigError(f"{path}:\n  " + "\n  ".join(errors))
    return values, hashlib.sha256(raw).hexdigest(), path


def _walk(schema: dict[str, Any], data: Any, prefix: str, errors: list[str],
          optional: frozenset[str] = frozenset()) -> dict[str, Any]:
    if not isinstance(data, dict):
        errors.append(f"{prefix.rstrip('.') or 'config'}: must be a mapping of keys")
        return {}
    for key in sorted(data.keys() - schema.keys(), key=str):
        errors.append(f"{prefix}{key}: unknown key")
    out: dict[str, Any] = {}
    for key, rule in schema.items():
        name = prefix + key
        if data.get(key) is None:
            if name in optional:
                out[key] = None
            else:
                errors.append(f"{name}: missing; there is no default, fill it in")
        elif isinstance(rule, dict):
            out[key] = _walk(rule, data[key], name + ".", errors, optional)
        else:
            try:
                out[key] = rule(data[key])
            except _Invalid as exc:
                errors.append(f"{name}: {exc}")
    return out


class _DuplicateKey(yaml.YAMLError):
    pass


class _StrictLoader(yaml.SafeLoader):
    """SafeLoader that refuses a key written twice; plain YAML silently keeps the last one."""


def _mapping_without_duplicates(loader: _StrictLoader, node: yaml.MappingNode) -> dict[Any, Any]:
    seen: set[Any] = set()
    for key_node, _ in node.value:
        key = loader.construct_object(key_node, deep=True)
        if key in seen:
            raise _DuplicateKey(f"key {key!r} appears twice (line {key_node.start_mark.line + 1})")
        seen.add(key)
    return loader.construct_mapping(node, deep=True)


_StrictLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG, _mapping_without_duplicates)
