"""The research bench (`docs/research/BENCH_PLAN.md`, approved by the owner 2026-10-29): candidates compared on
recorded nights by what they would have done to the account.

The objective is the owner's: the account's ending balance, after commissions and the AI bill, from a starting
balance of the owner's; every candidate runs inside the owner's config limits, which stay hard constraints. Beside
the balance, every report shows the worst night and the largest drawdown, because the same ending balance reached
through a deeper hole is a worse bet.

Honesty rules, from the plan:

- nights are split once, by date, into development nights (tune freely) and sealed evaluation nights; a night may
  move from evaluation to development as the split walks forward, never back; delayed nights are development only;
- every run on evaluation nights is a counted trial in an append-only ledger, and needs a clean tagged checkout;
- a candidate that changes after its first evaluation trial is a new candidate, under a new name;
- runs are kept, so a candidate is never paid for twice on the same night and sizing.

Sizing: each night's max loss per trade and daily loss stop are the owner's shares of the balance at the start of
the night, under the owner's USD ceilings, as a live night's come from the bot's fund (`core/capital.py`), so the
curve compounds. A candidate may also set `risk_fraction` (bench only): its max loss per trade is then that fraction
of the balance, still under the owner's share.
"""
from __future__ import annotations

import hashlib
import json
import re
import sqlite3
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from decimal import ROUND_DOWN, Decimal
from pathlib import Path
from typing import Any, Callable

import yaml

from adapters.replay import ReplayError, load_night
from core import capital, config, delay, eventlog, events, gate
from core.clock import at_et
from core.config import ConfigError, _StrictLoader, _usd, _whole, _Invalid
from core.decision import profile, rule as rules
from core.decision.agent import Backend

SETS = ("development", "evaluation")
_NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,47}")


class BenchError(RuntimeError):
    """The bench refuses to run as asked."""


@dataclass(frozen=True)
class Candidate:
    name: str
    sha256: str  # of its spec, so a changed candidate is never mistaken for the old one
    spec: dict
    rule_data: dict
    profile: profile.Profile | None
    bar_seconds: int
    bars_lookback: int
    overrides: dict
    risk_fraction: Decimal | None
    bench_structures: tuple[str, ...] = ()  # bench-only credit structures turned on for this candidate

    def new_rule(self) -> rules.Rule:
        return rules.from_data(self.rule_data, f"candidate {self.name}: rule")  # fresh state each night

    def new_menu(self) -> rules.Menu | None:
        """The rule menu for an agent that picks from it (`decides: menu`), fresh each night; otherwise None."""
        if self.profile is None or self.profile.decides != "menu":
            return None
        return rules.menu_from_data(self.rule_data, f"candidate {self.name}: rule")


@dataclass(frozen=True)
class Spec:
    env: str
    config_path: Path
    recorded_log: Path
    ledger: Path
    starting_balance: Decimal
    commission: Decimal  # per contract, per leg, per side
    budget: Decimal  # USD of fresh AI answers per bench run
    development_nights: int
    evaluation_nights: int
    candidates: tuple[Candidate, ...]
    repo: Path  # where relative paths in the config resolve (the event calendar)
    spot_from_options: bool  # SPY's price from the real-time options (replay.py --spot-from-options)
    shift_delayed: bool  # delayed quotes moved back by each night's measured delay (replay.py --shift-delayed)
    # Optional (owner, 3 November 2026: idle money could earn interest instead, and running the bot costs money):
    cash_rate: Decimal | None = None  # `cash_rate_per_year`: what the fund would earn in the bank, a share a year
    fixed_costs_month: Decimal | None = None  # `fixed_costs_usd_per_month`: data, subscriptions, servers, tokens

    @property
    def runs(self) -> Path:
        return self.ledger.parent / f"{self.ledger.stem}-runs"


def _path(value: Any, repo: Path, what: str) -> Path:
    if not isinstance(value, str) or not value.strip():
        raise BenchError(f"{what}: must be a path")
    path = Path(value)
    return path if path.is_absolute() else Path(repo) / path


def _fraction(value: Any) -> Decimal:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 < value < 1:
        raise _Invalid("must be a number above 0 and below 1")
    return Decimal(repr(float(value)))


def load_spec(path: Path, repo: Path) -> Spec:
    path = Path(path)
    try:
        data = yaml.load(path.read_text("utf-8"), Loader=_StrictLoader)
    except (OSError, yaml.YAMLError, UnicodeDecodeError) as exc:
        raise BenchError(f"{path}: cannot read: {exc}") from None
    top = {"env", "config", "recorded_log", "ledger", "starting_balance_usd", "commission_per_contract_usd",
           "budget_usd", "split", "candidates", "spot_from_options", "shift_delayed"}
    optional = {"cash_rate_per_year", "fixed_costs_usd_per_month"}
    if not isinstance(data, dict):
        raise BenchError(f"{path}: must be a mapping of keys")
    errors = [f"{k}: unknown key" for k in sorted(set(data) - top - optional, key=str)]
    errors += [f"{k}: missing; there is no default, fill it in" for k in sorted(top) if data.get(k) is None]
    if errors:
        raise BenchError(f"{path}:\n  " + "\n  ".join(errors))
    numbers: dict[str, Any] = {}
    for key, check in (("starting_balance_usd", _usd(zero_allowed=False)),
                       ("commission_per_contract_usd", _usd(zero_allowed=True)),
                       ("budget_usd", _usd(zero_allowed=True))):
        try:
            numbers[key] = check(data[key])
        except _Invalid as exc:
            errors.append(f"{key}: {exc}")
    if data.get("cash_rate_per_year") is not None:
        rate = data["cash_rate_per_year"]
        if isinstance(rate, bool) or not isinstance(rate, (int, float)) or not 0 <= rate < 1:
            errors.append("cash_rate_per_year: must be a share a year, from 0 and below 1 (5% is 0.05)")
        else:
            numbers["cash_rate"] = Decimal(repr(float(rate)))
    if data.get("fixed_costs_usd_per_month") is not None:
        try:
            numbers["fixed_costs"] = _usd(zero_allowed=True)(data["fixed_costs_usd_per_month"])
        except _Invalid as exc:
            errors.append(f"fixed_costs_usd_per_month: {exc}")
    split = data["split"] if isinstance(data["split"], dict) else {}
    for key in ("development_nights", "evaluation_nights"):
        try:
            numbers[key] = _whole(0)(split.get(key))
        except _Invalid as exc:
            errors.append(f"split.{key}: {exc}")
    if data["env"] not in config.MODES:
        errors.append(f"env: must be one of {', '.join(config.MODES)}")
    for key in ("spot_from_options", "shift_delayed"):
        if not isinstance(data[key], bool):
            errors.append(f"{key}: must be true or false")
    candidates: list[Candidate] = []
    if not isinstance(data["candidates"], list) or not data["candidates"]:
        errors.append("candidates: must be a non-empty list")
    else:
        for n, item in enumerate(data["candidates"]):
            try:
                candidates.append(_candidate(item, repo, f"candidates[{n}]"))
            except (BenchError, ConfigError) as exc:
                errors.append(str(exc))
        names = [c.name for c in candidates]
        if len(set(names)) != len(names):
            errors.append("candidates: two have the same name")
    if errors:
        raise BenchError(f"{path}:\n  " + "\n  ".join(errors))
    return Spec(data["env"], _path(data["config"], repo, "config"), _path(data["recorded_log"], repo, "recorded_log"),
                _path(data["ledger"], repo, "ledger"), numbers["starting_balance_usd"],
                numbers["commission_per_contract_usd"], numbers["budget_usd"], numbers["development_nights"],
                numbers["evaluation_nights"], tuple(candidates), Path(repo), data["spot_from_options"],
                data["shift_delayed"], numbers.get("cash_rate"), numbers.get("fixed_costs"))


def _candidate(item: Any, repo: Path, where: str) -> Candidate:
    allowed = {"name", "rule", "agent", "bar_seconds", "bars_lookback", "overrides", "risk_fraction",
               "bench_structures"}
    if not isinstance(item, dict):
        raise BenchError(f"{where}: must be a mapping")
    unknown = sorted(set(item) - allowed, key=str)
    if unknown:
        raise BenchError(f"{where}: unknown keys {unknown}")
    name = item.get("name")
    if not isinstance(name, str) or not _NAME.fullmatch(name):
        raise BenchError(f"{where}.name: lower-case letters, digits, - and _ only")
    if "rule" not in item:
        raise BenchError(f"{where}.rule: missing (the baseline beside an agent, or the candidate itself)")
    rules.from_data(item["rule"], f"{where}.rule")  # checked now; built afresh for each night
    prof = None
    if item.get("agent") is not None:
        prof = profile.from_data(item["agent"], repo, f"{where}.agent")
        if prof.decides == "menu" and rules.menu_from_data(item["rule"], f"{where}.rule") is None:
            raise BenchError(f"{where}.rule: an agent that decides from the menu needs a menu block listing setups")
        if "bar_seconds" in item or "bars_lookback" in item:
            raise BenchError(f"{where}: an agent candidate takes its bar settings from its agent section")
        bar_seconds, lookback = prof.bar_seconds, prof.bars_lookback
    else:
        try:
            bar_seconds, lookback = _whole(1)(item.get("bar_seconds")), _whole(1)(item.get("bars_lookback"))
        except _Invalid as exc:
            raise BenchError(f"{where}: bar_seconds and bars_lookback {exc}") from None
    overrides = item.get("overrides", {})
    if not isinstance(overrides, dict):
        raise BenchError(f"{where}.overrides: must map config keys to values")
    if "gate.max_loss_per_trade" in overrides and "risk_fraction" in item:
        raise BenchError(f"{where}: risk_fraction and an override of gate.max_loss_per_trade cannot both size it")
    fraction = None
    if "risk_fraction" in item:
        try:
            fraction = _fraction(item["risk_fraction"])
        except _Invalid as exc:
            raise BenchError(f"{where}.risk_fraction: {exc}") from None
    sold = item.get("bench_structures", [])
    if not isinstance(sold, list) or not all(x in gate.BENCH_SHAPES for x in sold) or len(set(sold)) != len(sold):
        raise BenchError(f"{where}.bench_structures: a list from {', '.join(gate.BENCH_SHAPES)} "
                         f"({gate.BENCH_LABEL})")
    if item.get("agent") is not None and sold:
        raise BenchError(f"{where}.bench_structures: for a rule candidate only; the agent never sells")
    if item["rule"].get("name") in rules.BENCH_ONLY_RULES and not sold:
        raise BenchError(f"{where}: rule {item['rule']['name']} sells: name its structures in bench_structures")
    canonical = json.dumps(item, sort_keys=True, default=str)
    if prof is not None:
        canonical += prof.prompt  # the prompt's text is part of the candidate
    sha = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    return Candidate(name, sha, item, item["rule"], prof, bar_seconds, lookback, overrides, fraction, tuple(sold))


# --- what a candidate may change ---

# The owner's limits stay hard constraints on every candidate (BENCH_PLAN): an override may tighten one, never
# loosen it, and may change a tuning setting; nothing else (review R19). `risk_fraction` is the plan's one approved
# way to size from the balance instead of the fixed max loss.
LOWER_ONLY = ("gate.max_loss_per_trade", "gate.daily_loss_stop", "gate.max_loss_per_trade_fraction",
              "gate.daily_loss_stop_fraction", "gate.max_open_positions",
              "gate.max_trades_per_session", "gate.max_entry_above_mid", "gate.max_quote_spread",
              "gate.max_quote_age_seconds", "gate.halt_quote_age_seconds", "agent.deadline_seconds",
              "agent.max_spend_per_night_usd", "agent.max_consecutive_failures", "orders.max_requotes")
HIGHER_ONLY = ("session.flatten_margin_minutes",)
EARLIER_ONLY = ("session.no_new_entries", "session.flatten")
LATER_ONLY = ("session.entry_start",)
FEWER_ONLY = ("gate.allowed_structures",)
TUNING = ("agent.decision_interval_seconds", "orders.requote_seconds", "data.strike_band_half_width",
          "data.recentre_move",
          # the plan-ahead design (owner, 2 November 2026): when the agent is asked and how many entries may wait, so
          # the same agent can be compared asked every interval and asked on events, on the same nights
          "agent.ask_on", "agent.max_waiting_entries", "agent.events.move_fraction", "agent.events.move_minutes",
          "agent.events.position_progress", "agent.events.heartbeat_minutes", "agent.events.max_calls_per_night",
          # the AI's size view, which can only lower code's size: compared on and off on the same nights
          "agent.size_view")


def _value(cfg: config.Config, dotted: str) -> Any:
    node: Any = cfg
    for part in dotted.split("."):
        node = getattr(node, part)
    return node


def limits_kept(spec: Spec, c: Candidate) -> None:
    """Refuse a candidate whose overrides would loosen the owner's config or change anything but tuning."""
    if not c.overrides:
        return
    base = config.load(spec.config_path, spec.env).config
    mine = config.load_overridden(spec.config_path, spec.env, c.overrides)
    problems = []
    for key in sorted(c.overrides):
        if key in TUNING:
            continue
        was, now = _value(base, key), _value(mine, key)
        if key in LOWER_ONLY and (was is None or now is None):  # None: no USD cap, the loosest there is
            ok, may = was is None or now is not None, "lower it"
        elif key in LOWER_ONLY or key in EARLIER_ONLY:
            ok, may = now <= was, "lower it" if key in LOWER_ONLY else "make it earlier"
        elif key in HIGHER_ONLY or key in LATER_ONLY:
            ok, may = now >= was, "raise it" if key in HIGHER_ONLY else "make it later"
        elif key in FEWER_ONLY:
            ok, may = set(now) <= set(was), "leave some out"
        else:
            problems.append(f"{key}: not a setting a candidate may change (your limits and the night's plumbing"
                            " stay as you wrote them)")
            continue
        if not ok:
            problems.append(f"{key}: {now} would loosen your {was}; a candidate may only {may}")
    if problems:
        raise BenchError(f"candidate {c.name}: overrides\n  " + "\n  ".join(problems))


# --- the ledger ---

_LEDGER = {
    "assignments": "CREATE TABLE IF NOT EXISTS assignments (id INTEGER PRIMARY KEY, night TEXT NOT NULL,"
                   " night_set TEXT NOT NULL, at TEXT NOT NULL)",
    "candidates": "CREATE TABLE IF NOT EXISTS candidates (id INTEGER PRIMARY KEY, name TEXT NOT NULL,"
                  " sha256 TEXT NOT NULL, spec TEXT NOT NULL, at TEXT NOT NULL)",
    "runs": "CREATE TABLE IF NOT EXISTS runs (id INTEGER PRIMARY KEY, at TEXT NOT NULL, candidate TEXT NOT NULL,"
            " sha256 TEXT NOT NULL, night_set TEXT NOT NULL, release TEXT NOT NULL, nights TEXT NOT NULL,"
            " result TEXT NOT NULL)",
}


class Ledger:
    """Append-only: the split, the candidates and every run. Nothing is ever changed or removed."""

    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        for table, ddl in _LEDGER.items():
            self.conn.executescript(f"""
                {ddl};
                CREATE TRIGGER IF NOT EXISTS {table}_no_update BEFORE UPDATE ON {table}
                BEGIN SELECT RAISE(ABORT, '{table} is append-only'); END;
                CREATE TRIGGER IF NOT EXISTS {table}_no_delete BEFORE DELETE ON {table}
                BEGIN SELECT RAISE(ABORT, '{table} is append-only'); END;
            """)

    def assignment(self) -> dict[date, str]:
        out: dict[date, str] = {}
        for night, night_set in self.conn.execute("SELECT night, night_set FROM assignments ORDER BY id"):
            out[date.fromisoformat(night)] = night_set
        return out

    def assign(self, real_time: list[date], delayed: list[date], development: int, evaluation: int,
               now: datetime) -> dict[date, str]:
        """Apply the split: the first `development` real-time nights by date develop, the next `evaluation` are
        sealed; delayed nights only ever develop. Assigned nights stay assigned; evaluation may become development
        (the split walking forward), never the other way."""
        ordered = sorted(real_time)
        want = {d: "development" for d in ordered[:development]}
        want.update({d: "evaluation" for d in ordered[development:development + evaluation]})
        want.update({d: "development" for d in delayed})
        now_held = self.assignment()
        moves = []
        for night, target in sorted(want.items()):
            held = now_held.get(night)
            if held == target:
                continue
            if held == "development" and target == "evaluation":
                raise BenchError(f"{night} is a development night: it has been seen and can never be sealed;"
                                 " raise split.development_nights to cover it")
            moves.append((night.isoformat(), target, now.isoformat()))
        with self.conn:
            self.conn.executemany("INSERT INTO assignments (night, night_set, at) VALUES (?, ?, ?)", moves)
        return self.assignment()

    def register(self, c: Candidate, now: datetime) -> None:
        rows = self.conn.execute("SELECT sha256 FROM candidates WHERE name = ? ORDER BY id", (c.name,)).fetchall()
        if rows and rows[-1][0] == c.sha256:
            return
        if rows and self.trials(c.name):
            raise BenchError(f"candidate {c.name} has changed since its evaluation trial: a changed candidate is a"
                             " new candidate; give it a new name")
        with self.conn:
            self.conn.execute("INSERT INTO candidates (name, sha256, spec, at) VALUES (?, ?, ?, ?)",
                              (c.name, c.sha256, json.dumps(c.spec, sort_keys=True, default=str), now.isoformat()))

    def trials(self, name: str | None = None) -> int:
        """Counted trials: runs on evaluation nights (of one candidate, or all)."""
        if name is None:
            return self.conn.execute("SELECT COUNT(*) FROM runs WHERE night_set = 'evaluation'").fetchone()[0]
        return self.conn.execute("SELECT COUNT(*) FROM runs WHERE night_set = 'evaluation' AND candidate = ?",
                                 (name,)).fetchone()[0]

    def record(self, now: datetime, c: Candidate, night_set: str, release: str, result: "Result") -> None:
        with self.conn:
            self.conn.execute(
                "INSERT INTO runs (at, candidate, sha256, night_set, release, nights, result) VALUES (?, ?, ?, ?, ?,"
                " ?, ?)", (now.isoformat(), c.name, c.sha256, night_set, release,
                           json.dumps([n.night.isoformat() for n in result.nights]),
                           json.dumps(result.totals(), sort_keys=True, default=str)))


def recorded_nights(conn: sqlite3.Connection, symbol: str) -> tuple[list[date], list[date]]:
    """(real-time nights, delayed nights) the log holds, by ET date."""
    days = sorted({datetime.fromisoformat(at).date() for at, kind, _ in eventlog.recorder_events(conn)
                   if kind == "contracts"})
    real, delayed = [], []
    for day in days:
        try:
            night = load_night(conn, day, symbol)
        except ReplayError:
            continue
        (delayed if night.delayed else real).append(day)
    return real, delayed


# --- running a candidate ---

@dataclass(frozen=True)
class NightResult:
    night: date
    night_set: str
    trades: int
    gross: Decimal  # the trades' P&L at the far side
    commissions: Decimal
    agent_cost: Decimal
    max_loss_used: Decimal
    balance_after: Decimal
    final_state: str
    trade_nets: tuple[Decimal, ...] = ()  # each trade's P&L after its commissions, in the order they closed

    @property
    def net(self) -> Decimal:
        return self.gross - self.commissions - self.agent_cost


@dataclass
class Result:
    candidate: Candidate
    starting_balance: Decimal
    nights: list[NightResult] = field(default_factory=list)
    wins: Decimal = Decimal(0)
    losses: Decimal = Decimal(0)
    stopped: str | None = None

    @property
    def ending_balance(self) -> Decimal:
        return self.nights[-1].balance_after if self.nights else self.starting_balance

    def drawdown(self) -> tuple[Decimal, Decimal]:
        """The largest fall from a high of the balance, in USD and as a fraction of that high."""
        peak, worst, worst_pct = self.starting_balance, Decimal(0), Decimal(0)
        for n in self.nights:
            peak = max(peak, n.balance_after)
            fall = peak - n.balance_after
            if fall > worst:
                worst, worst_pct = fall, fall / peak
        return worst, worst_pct

    def totals(self) -> dict:
        dd, dd_pct = self.drawdown()
        worst = min((n.net for n in self.nights), default=Decimal(0))
        return {
            "ending_balance": self.ending_balance,
            "return": (self.ending_balance - self.starting_balance) / self.starting_balance,
            "max_drawdown_usd": dd, "max_drawdown": dd_pct, "worst_night": worst,
            "trades": sum(n.trades for n in self.nights),
            "commissions": sum((n.commissions for n in self.nights), Decimal(0)),
            "agent_cost": sum((n.agent_cost for n in self.nights), Decimal(0)),
            "gross_wins": self.wins, "gross_losses": self.losses, "nights": len(self.nights),
            "stopped": self.stopped,
        }


def _cents(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_DOWN)


def night_result(out: sqlite3.Connection, day: date, env: str, night_set: str, commission: Decimal,
                 max_loss: Decimal, balance: Decimal, result: Result) -> NightResult:
    trades = out.execute("SELECT legs, quantity, pnl_usd FROM trades WHERE session_date = ? AND env = ? ORDER BY id",
                         (day.isoformat(), env)).fetchall()
    gross = commissions = Decimal(0)
    nets: list[Decimal] = []
    for legs, qty, pnl in trades:
        trade_commission = commission * qty * len(json.loads(legs)) * 2  # every leg bought and sold
        net = Decimal(pnl) - trade_commission
        nets.append(net)
        result.wins += max(net, Decimal(0))
        result.losses += max(-net, Decimal(0))
        gross += Decimal(pnl)
        commissions += trade_commission
    cost = sum((Decimal(r[0]) for r in out.execute(
        "SELECT cost_usd FROM agent_calls WHERE session_date = ? AND env = ? AND source = 'agent' AND cost_usd IS NOT"
        " NULL", (day.isoformat(), env))), Decimal(0))
    logged = eventlog.events_for(out, day, env)
    finals = [d for _, k, d in logged if k == "final_state"]
    refused = [d for _, k, d in logged if k == "refused"]  # live would not have armed it: no session, not 0 by luck
    final = refused[0] if refused else finals[-1] if finals else "not finished"
    return NightResult(day, night_set, len(trades), gross, commissions, cost, max_loss,
                       balance + gross - commissions - cost, final, tuple(nets))


def _night_key(spec: Spec, base: config.Config, overrides: dict, code: str, source: sqlite3.Connection,
               day: date) -> str:
    """Everything a replayed night depends on beyond the candidate itself: the config as the owner wrote it, this
    night's overrides (sizing included), the code, the event calendar, the night's recorded quotes and where SPY's
    price comes from. A kept night is reused only while all of these are the same (review R19)."""
    calendar = events.resolve(base.events.calendar, spec.repo)
    start = at_et(day, time(0))
    quotes, _, _ = eventlog.quote_counts(source, start, start + timedelta(days=1))
    parts = {"config": config.file_sha256(spec.config_path), "overrides": overrides, "code": code,
             "calendar": config.file_sha256(calendar) if calendar.is_file() else "none", "quotes": quotes,
             "spot_from_options": spec.spot_from_options, "shift": str(_shift(spec, source, day))}
    return hashlib.sha256(json.dumps(parts, sort_keys=True, default=str).encode("utf-8")).hexdigest()


def _shift(spec: Spec, source: sqlite3.Connection, day: date) -> timedelta | None:
    """The night's delayed-quote shift when the spec asks for it: its measured delay, None on a night with no delayed
    quotes, and a refusal when a delayed night's delay cannot be measured."""
    if not spec.shift_delayed:
        return None
    start = at_et(day, time(0))
    late = delay.measure(eventlog.delayed_trade_times(source, start, start + timedelta(days=1)))
    if late is None and load_night(source, day, config.load(spec.config_path, spec.env).config.underlyings[0]).delayed:
        raise BenchError(f"{day}: shift_delayed is on, but this night's delay cannot be measured (too few delayed "
                         "quotes carry an exchange trade time)")
    return late


def _remove(db: Path) -> None:
    for path in (db, Path(f"{db}-wal"), Path(f"{db}-shm")):
        path.unlink(missing_ok=True)


def run(spec: Spec, c: Candidate, nights: list[tuple[date, str]], source: sqlite3.Connection, hours,
        backend_for: Callable[[profile.Profile], Backend] | None, replay_night: Callable,
        spent: list[Decimal], code: str, say: Callable[[str], None] | None = None) -> Result:
    """One candidate over the nights, in date order. `spent` carries this bench run's fresh AI spend across
    candidates; once it reaches the budget, agent candidates stop and say so. `code` names the code running
    (release.fingerprint): a night kept from other code is run again, never reused."""
    limits_kept(spec, c)
    result = Result(c, spec.starting_balance)
    balance = spec.starting_balance
    base = config.load(spec.config_path, spec.env).config
    folder = spec.runs / f"{c.name}-{c.sha256[:12]}"
    folder.mkdir(parents=True, exist_ok=True)
    for day, night_set in nights:
        overrides = dict(c.overrides)
        if c.risk_fraction is not None:
            overrides["gate.max_loss_per_trade"] = float(_cents(balance * c.risk_fraction))
            if not overrides["gate.max_loss_per_trade"] > 0:
                result.stopped = f"{day}: the balance {balance} leaves no risk to size a trade with"
                break
        # the night's limits from the balance, as a live night's come from the bot's fund (core/capital.py)
        sized = config.load_overridden(spec.config_path, spec.env, overrides) if overrides else base
        if balance < sized.gate.trading_capital_floor_usd:  # a live night would not start either
            result.stopped = (f"{day}: the balance {balance:.2f} is below your floor of "
                              f"{sized.gate.trading_capital_floor_usd} USD: stopped here")
            break
        max_loss, daily = capital.limits(sized.gate, balance)
        if not (max_loss > 0 and daily > 0):
            result.stopped = f"{day}: the balance {balance} leaves no risk to size a trade with"
            break
        overrides["gate.max_loss_per_trade"], overrides["gate.daily_loss_stop"] = float(max_loss), float(daily)
        path = folder / f"{day}-maxloss{max_loss}-{_night_key(spec, base, overrides, code, source, day)[:16]}.db"
        kept = path.exists()
        if not kept:
            if c.profile is not None:
                left = spec.budget - spent[0]
                if left <= 0:
                    result.stopped = f"{day}: the bench budget {spec.budget} USD is spent"
                    break
                own = Decimal(str(overrides.get("agent.max_spend_per_night_usd",
                                                base.agent.max_spend_per_night_usd)))
                overrides["agent.max_spend_per_night_usd"] = float(min(own, left))
            cfg = config.load_overridden(spec.config_path, spec.env, overrides)
            backend = backend_for(c.profile) if c.profile is not None else None
            # replayed into a scratch file that becomes the kept night only once the night has finished: an
            # interrupted night is never kept, and the next run starts it afresh (review R19)
            partial = path.with_name(path.stem + ".partial.db")
            _remove(partial)
            out = eventlog.scratch(eventlog.open_log(partial))
            replay_night(cfg, c.sha256, day, source, out, hours, c.bar_seconds, c.bars_lookback,
                         c.profile.prompt if c.profile else "", backend, c.profile,
                         "bench: agent" if backend else "bench: rule", str(spec.recorded_log), c.new_rule(),
                         spot_from_options=spec.spot_from_options, delayed_shift=_shift(spec, source, day),
                         bench_structures=c.bench_structures, menu=c.new_menu())
            spent[0] += sum((Decimal(r[0]) for r in out.execute(
                "SELECT cost_usd FROM agent_calls WHERE source = 'agent' AND cost_usd IS NOT NULL")), Decimal(0))
            refused = out.execute("SELECT COUNT(*), MIN(detail) FROM agent_calls WHERE source = 'agent' AND status = 'error'"
                                  ).fetchone()
            if refused[0]:  # the provider refused or failed (a daily limit, an outage): not the model's decision
                out.close()
                _remove(partial)
                result.stopped = (f"{day}: the AI provider failed {refused[0]} call{'s' if refused[0] != 1 else ''} "
                                  f"({(refused[1] or '')[:120]}); this night was not kept. Run the bench again later: "
                                  "finished nights are kept")
                break
            finished = any(k == "final_state" for _, k, _ in eventlog.events_for(out, day, spec.env))
            if finished:
                eventlog.settle(out)  # on disk in full before it is kept
            out.close()
            if not finished:
                raise BenchError(f"{day}: the replay ended without finishing the night; nothing was kept")
            partial.replace(path)
        out = eventlog.open_log(path)
        n = night_result(out, day, spec.env, night_set, spec.commission, max_loss, balance, result)
        out.close()
        result.nights.append(n)
        balance = n.balance_after
        if say is not None:  # one line a night as it goes, so a long run is seen to move
            say(f"{c.name}  {day}  {len(result.nights)}/{len(nights)}  {n.trades} trades, net {n.net:+.2f} -> "
                f"{n.balance_after:.2f}" + ("  (kept from an earlier run)" if kept else ""))
    return result


# The reports live in core/bench_report.py (outside the code fingerprint); kept here under their old names.
from core.bench_report import (TRADING_DAYS, against_cash, breakdown, frequency, night_tags,  # noqa: E402,F401
                               report, risk_stats)
